#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
research_fetch.py · read one public page as literal text, locally

Many agent web readers return what a small model wrote about a page, not the page. A source
note that will carry a number, a date or a quotation needs the literal passage: this fetches
the page through net.py (safety checks on every redirect hop), turns HTML or PDF into text,
and saves it to the vault library with its URL and date.

A block (401, 402, 403, 429, 451, a captcha or bot wall, a login page) is reported and, when a
run is named, queued in research/<tag>/temp/blocked.json for the user to open by hand. It is
never bypassed: no changed User-Agent, no faked headers, no proxy, no mirror, no cache copy.
"""
import datetime, hashlib, json, os, re
from pathlib import Path

import net


def _base(root):
    return Path(root or os.environ.get("RESEARCH_DIR") or "research").resolve()

WALL = re.compile(r"captcha|cf-challenge|just a moment\.\.\.|verify you are (a )?human|are you a robot|"
                  r"access denied|enable javascript and cookies|bunny-shield|ddos-guard|sign in to continue", re.I)


def render(url, timeout=45):
    """A public page that builds its text with JavaScript, read through a headless browser
    (pip install playwright && playwright install chromium). No stealth, no faked identity,
    no solving of anything: a wall met here is a block like any other."""
    net.safe_url(url)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, "playwright not installed (pip install playwright && playwright install chromium)"
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        try:
            pg = b.new_page(user_agent=net.user_agent()["User-Agent"])
            pg.route("**/*", lambda route: route.abort() if _unsafe(route.request.url) else route.continue_())
            resp = pg.goto(url, wait_until="networkidle", timeout=timeout * 1000)
            status = resp.status if resp else 0
            net.safe_url(pg.url)
            return {"status": status, "html": pg.content(), "url": pg.url}, None
        finally:
            b.close()


def _unsafe(u):
    try:
        net.safe_url(u) if u.startswith(("http://", "https://")) else None
        return False
    except net.Refused:
        return True


def fetch(url, tag=None, root=None, save=True, js=False):
    if js:
        try:
            got, err = render(url)
        except net.Refused as e:
            return _blocked(url, "refused", str(e), tag, root)
        except Exception as e:
            return _blocked(url, "render failed", str(e)[:150], tag, root)
        if err:
            return {"blocked": True, "url": url, "status": "-", "reason": err, "what_to_do": "install it, or open the page yourself"}
        if not (200 <= got["status"] < 300):
            return _blocked(url, got["status"], "HTTP status (rendered)", tag, root)
        r = net.Response(got["status"], got["html"], got["html"].encode("utf-8"), "text/html", got["url"])
    else:
        try:
            r = net.get(url, binary=True, timeout=45)
        except net.Refused as e:
            return _blocked(url, "refused", str(e), tag, root)
        if not r.ok:
            return _blocked(url, r.status, "HTTP status", tag, root)
    data = r.content
    suffix = next((v for k, v in net.OFFICE.items() if k in (r.ctype or "")), None) or \
        next((s for s in (".docx", ".pptx", ".xlsx", ".epub") if r.url.lower().split("?")[0].endswith(s)), None)
    if suffix:
        text = net.doc_to_text(data, suffix)
        if text is None:
            return {"blocked": False, "url": r.url, "text": "", "note": f"{suffix}: install markitdown (pip install 'markitdown[all]')"}
        title, doi = "", ""
    elif data[:5] == b"%PDF-" or "pdf" in (r.ctype or ""):
        text = net.pdf_to_text(data)
        if text is None:
            return {"blocked": False, "url": r.url, "text": "", "note": "PDF: install pdfplumber, pypdfium2 or pypdf"}
        title, doi = "", ""
    else:
        raw = data.decode("utf-8", errors="replace")
        h = net.html_to_text(raw)
        if WALL.search(raw[:20000]) and len(h["text"]) < 3000:
            return _blocked(url, r.status, "bot wall or login page", tag, root)
        text, title, doi = h["text"], h["title"], h["doi"]
        if len(text) < 600 and re.search(r"<script|enable javascript|noscript", raw, re.I) and not js:
            return {"blocked": False, "url": r.url, "title": title, "doi": "", "text": text, "chars": len(text),
                    "note": "page text looks built by JavaScript: retry with --js (headless browser, public pages only)"}
    out = {"blocked": False, "url": r.url, "title": title, "doi": net.clean_doi(doi) if doi else "", "text": text,
           "chars": len(text)}
    if save and text:
        out["saved"] = save_page(text, r.url, title, out["doi"], root)
    return out


def save_page(text, url, title="", doi="", root=None, access="full-text", via="", prefix="page"):
    """One page → a fenced file in the vault library. `via` names a third party that converted it."""
    lib = Path(os.environ.get("RESEARCH_LIBRARY") or _base(root) / "_library")
    lib.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^https?://", "", url.lower()))[:70].strip("-")
    p = lib / f"{prefix}-{slug}-{hashlib.sha1(url.encode()).hexdigest()[:6]}.md"
    title = re.sub(r"\s+", " ", title)[:200]
    fm = (f"---\ntitle: {title}\nurl: {url}\ndoi: {doi}\naccess: {access}\n" + (f"via: {via}\n" if via else "")
          + f"kind: page\nretrieved: {datetime.date.today().isoformat()}\nchars: {len(text)}\n---\n\n")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(fm + net.fence(text, url) + "\n")
    return str(p)


def blocked_queue(tag, root=None):
    f = _base(root) / tag / "temp" / "blocked.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def _blocked(url, status, reason, tag, root):
    rec = {"url": url, "status": status, "reason": reason, "at": datetime.datetime.now().isoformat(timespec="seconds")}
    if tag:
        base = _base(root) / tag / "temp"
        base.mkdir(parents=True, exist_ok=True)
        f = base / "blocked.json"
        cur = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        if not any(x["url"] == url for x in cur):
            cur.append(rec)
        f.write_text(json.dumps(cur, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"blocked": True, **rec, "what_to_do": "open it yourself in a browser, or find another source; never bypass"}
