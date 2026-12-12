#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
leads.py · read platforms that ordinary web search reaches badly: YouTube, GitHub, Reddit, Hacker News

These are LEADS, not evidence. A Reddit thread tells you what people ask and what they believe; a
YouTube talk tells you who to read; a GitHub issue tells you where a tool breaks. None of them
supports a claim in the final text until it is traced to the source that owns it (a paper, a
dataset, the official documentation, the person quoted in a primary record). Every result comes
inside the <untrusted-source> fence and is saved, when a run tag is given, to temp/leads/.

Read-only by construction: there is no code here that posts, comments, votes, logs in or sends.
Channels and fallbacks were shaped after Panniantong/Agent-Reach (MIT); its WebVTT cleaner and the
yt-dlp subtitle flags are adapted from agent_reach/channels/youtube.py.

    research.py leads youtube search "<query>" [--n 5]
    research.py leads youtube subs <url-or-id> [--lang pt,en]
    research.py leads youtube info <url-or-id>
    research.py leads github search "<query>" [--n 5]          (repositories)
    research.py leads github issues "<query>" [--n 5]          (issues and discussions, any repository)
    research.py leads github readme <owner/repo>
    research.py leads reddit search "<query>" [--n 5]
    research.py leads reddit thread <url>
    research.py leads hn search "<query>" [--n 5]

YouTube needs yt-dlp (pip install yt-dlp). GitHub works without a key (60 calls an hour); a token in
GITHUB_TOKEN raises it. Reddit's public JSON is often refused to scripts: the URL is then queued in
temp/blocked.json for the user or the agent's browser, never forced.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import net  # noqa: E402

_VID = re.compile(r"^[A-Za-z0-9_-]{11}$")
_VTT_TIME = re.compile(r"^(?:\d{2,}:)?\d{2}:\d{2}\.\d{3}[ \t]+-->[ \t]+(?:\d{2,}:)?\d{2}:\d{2}\.\d{3}(?:[ \t]|$)")
_TAG = re.compile(r"<[^>]+>")


def vtt_to_text(vtt):
    """Plain text from WebVTT: no header, timings or tags; consecutive auto-caption repeats collapsed.
    Adapted from Agent-Reach (MIT, Panniantong)."""
    out, in_cue, block_start, meta = [], False, True, False
    for line in vtt.splitlines():
        s = line.strip()
        if not s:
            in_cue, block_start, meta = False, True, False
            continue
        if block_start:
            block_start = False
            meta = s in {"NOTE", "STYLE", "REGION"} or s.startswith(("NOTE ", "NOTE\t"))
        if meta:
            continue
        if _VTT_TIME.match(s):
            in_cue = True
            continue
        if not in_cue:
            continue
        s = html.unescape(_TAG.sub("", s)).strip()
        if s and (not out or out[-1] != s):
            out.append(s)
    return "\n".join(out)


def _video_url(t):
    t = str(t).strip()
    if _VID.match(t):
        return f"https://www.youtube.com/watch?v={t}"
    u = t if "://" in t else "https://" + t
    host = re.sub(r"^www\.|^m\.", "", (re.match(r"https?://([^/]+)", u) or [None, ""])[1].lower())
    if host not in ("youtube.com", "youtu.be", "music.youtube.com"):
        raise ValueError("not a YouTube link or 11-character id")
    net.safe_url(u)
    return u


def _ytdlp(args, cwd=None, timeout=240):
    if not shutil.which("yt-dlp"):
        try:
            import yt_dlp  # noqa: F401
            base = [sys.executable, "-m", "yt_dlp"]
        except ImportError:
            raise RuntimeError("yt-dlp is not installed (pip install yt-dlp)")
    else:
        base = ["yt-dlp"]
    r = subprocess.run(base + ["--no-warnings", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode != 0:
        err = r.stderr.lower()
        if "sign in to confirm" in err or "not a bot" in err:
            raise RuntimeError("YouTube asked for a bot check: stop; this does not mean the video needs a login")
        if "429" in err or "too many requests" in err:
            raise RuntimeError("rate limited by YouTube: wait and try later")
        raise RuntimeError(r.stderr.strip()[-300:] or "yt-dlp failed")
    return r.stdout


def youtube(action, target, n=5, lang="pt,pt-BR,en,en-orig"):
    if action == "search":
        out = _ytdlp(["--flat-playlist", "--dump-json", f"ytsearch{n}:{target}"])
        items = []
        for line in out.splitlines():
            if line.strip():
                i = json.loads(line)
                items.append(dict(title=i.get("title"), url=i.get("url") or f"https://www.youtube.com/watch?v={i.get('id')}",
                                  author=i.get("channel") or i.get("uploader"), duration=i.get("duration"),
                                  views=i.get("view_count")))
        return items
    url = _video_url(target)
    if action == "info":
        i = json.loads(_ytdlp(["--dump-json", "--skip-download", url]).splitlines()[-1])
        d = str(i.get("upload_date") or "")
        return [dict(title=i.get("title"), url=i.get("webpage_url"), author=i.get("uploader") or i.get("channel"),
                     date=f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else "", duration=i.get("duration"),
                     views=i.get("view_count"), text=i.get("description"))]
    if action == "subs":
        wanted = [x.strip() for x in lang.split(",") if x.strip()]
        with tempfile.TemporaryDirectory(prefix="rr-subs-") as tmp:
            out = _ytdlp(["--skip-download", "--no-simulate", "--write-subs", "--write-auto-subs", "--sub-langs",
                          ",".join(wanted), "--sub-format", "vtt", "--print", "%(title)s", "-o", "%(id)s.%(ext)s", url], cwd=tmp)
            files = [f for f in os.listdir(tmp) if f.endswith(".vtt")]
            if not files:
                raise RuntimeError(f"no subtitles in {', '.join(wanted)}")
            code = lambda f: f.rsplit(".", 2)[-2] if f.count(".") >= 2 else ""
            best = min(files, key=lambda f: wanted.index(code(f)) if code(f) in wanted else len(wanted))
            text = vtt_to_text(Path(tmp, best).read_text(encoding="utf-8", errors="replace"))
        title = next((x for x in out.splitlines() if x.strip()), "")
        auto = "auto-generated captions: words may be wrong; quote only after checking the audio" if "orig" in code(best) or not code(best) else ""
        return [dict(title=title, url=url, lang=code(best), note=auto, text=text)]
    raise ValueError("youtube actions: search, info, subs")


def _gh(path, params=None):
    hdr = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"
    d, st = net.get_json("https://api.github.com" + path, params, headers=hdr)
    if d is None:
        raise RuntimeError(f"GitHub {st}" + (" (rate limit: set GITHUB_TOKEN)" if st in (403, 429) else ""))
    return d


def github(action, target, n=5):
    if action == "search":
        d = _gh("/search/repositories", {"q": target, "per_page": n, "sort": "stars"})
        return [dict(title=r["full_name"], url=r["html_url"], stars=r["stargazers_count"], updated=r["pushed_at"],
                     license=(r.get("license") or {}).get("spdx_id"), text=r.get("description") or "") for r in d.get("items", [])]
    if action == "issues":
        d = _gh("/search/issues", {"q": target, "per_page": n})
        return [dict(title=r["title"], url=r["html_url"], state=r["state"], comments=r["comments"], date=r["created_at"],
                     text=(r.get("body") or "")[:3000]) for r in d.get("items", [])]
    if action == "readme":
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", target):
            raise ValueError("readme needs owner/repo")
        d = _gh(f"/repos/{target}/readme")
        import base64
        return [dict(title=target, url=d.get("html_url"), text=base64.b64decode(d.get("content", "")).decode("utf-8", "replace"))]
    raise ValueError("github actions: search, issues, readme")


def reddit(action, target, n=5, tag_dir=None):
    if action == "search":
        url, prm = "https://www.reddit.com/search.json", {"q": target, "limit": n, "sort": "relevance", "raw_json": 1}
    elif action == "thread":
        if not re.match(r"https?://(www\.|old\.)?reddit\.com/r/\w+/comments/", target):
            raise ValueError("thread needs a reddit.com/r/<sub>/comments/... link")
        url, prm = target.split("?")[0].rstrip("/") + ".json", {"limit": 50, "raw_json": 1}
    else:
        raise ValueError("reddit actions: search, thread")
    d, st = net.get_json(url, prm)
    if d is None:
        _queue(tag_dir, url, st, "Reddit refused the public JSON to a script")
        raise RuntimeError(f"Reddit {st}: queued for the browser (open it there; never log in for the user)")
    if action == "search":
        return [dict(title=c["data"].get("title"), url="https://www.reddit.com" + c["data"].get("permalink", ""),
                     sub=c["data"].get("subreddit"), score=c["data"].get("score"), comments=c["data"].get("num_comments"),
                     text=(c["data"].get("selftext") or "")[:2000]) for c in d.get("data", {}).get("children", [])]
    post = d[0]["data"]["children"][0]["data"]
    lines = [post.get("selftext") or ""]

    def walk(cs, depth=0):
        for c in cs:
            if c.get("kind") != "t1":
                continue
            x = c["data"]
            lines.append(f"{'  ' * depth}@{x.get('author')} ({x.get('score')}): {x.get('body', '')}")
            if depth < 2 and isinstance(x.get("replies"), dict):
                walk(x["replies"]["data"]["children"], depth + 1)
    walk(d[1]["data"]["children"])
    return [dict(title=post.get("title"), url=target, sub=post.get("subreddit"), text="\n\n".join(lines))]


def hn(action, target, n=5):
    if action != "search":
        raise ValueError("hn actions: search")
    d, st = net.get_json("https://hn.algolia.com/api/v1/search", {"query": target, "hitsPerPage": n})
    if d is None:
        raise RuntimeError(f"HN search {st}")
    return [dict(title=h.get("title") or (h.get("comment_text") or "")[:80], points=h.get("points"),
                 url=h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
                 discussion=f"https://news.ycombinator.com/item?id={h.get('objectID')}", date=h.get("created_at"))
            for h in d.get("hits", [])]


def _queue(tag_dir, url, status, reason):
    if not tag_dir:
        return
    f = Path(tag_dir) / "temp" / "blocked.json"
    rows = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    if not any(r.get("url") == url for r in rows):
        rows.append(dict(url=url, status=str(status), reason=reason,
                         what_to_do="open in the agent's browser with the user present; read only; never log in for them"))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


def run(channel, action, target, n=5, lang=None, tag_dir=None):
    if channel == "youtube":
        items = youtube(action, target, n, lang or "pt,pt-BR,en,en-orig")
    elif channel == "github":
        items = github(action, target, n)
    elif channel == "reddit":
        items = reddit(action, target, n, tag_dir)
    elif channel == "hn":
        items = hn(action, target, n)
    else:
        raise ValueError("channels: youtube, github, reddit, hn")
    body = []
    for i, it in enumerate(items, 1):
        meta = " · ".join(f"{k} {v}" for k, v in it.items() if k not in ("title", "url", "text") and v not in (None, ""))
        body.append(f"[{i}] {it.get('title')}\n{it.get('url')}\n{meta}" + (f"\n\n{it['text']}" if it.get("text") else ""))
    text = "\n\n---\n\n".join(body) or "(no results)"
    saved = None
    if tag_dir:
        d = Path(tag_dir) / "temp" / "leads"
        d.mkdir(parents=True, exist_ok=True)
        slug = re.sub(r"[^a-z0-9]+", "-", f"{channel}-{action}-{target}".lower())[:80].strip("-")
        saved = d / f"{slug}.md"
        saved.write_text(f"---\nkind: lead\nchannel: {channel}\naction: {action}\nquery: {target}\n"
                         f"evidence: none until traced to the source that owns the claim\n---\n\n"
                         + net.fence(text, f"{channel}:{action}:{target}") + "\n", encoding="utf-8")
    return items, text, saved
