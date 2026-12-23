#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
research.py · local engine of the rigorous-research skill

Everything in a deep research run that is mechanical, done on disk without a model:
run manifest, scholarly search, retraction check, source independence, citation-sentence
check, quote integrity, bibliography numbering, formula validation, final gate, export.

Workspace: ./research/<tag>/ (override with --dir or RESEARCH_DIR). Python 3.9+.
Needs `requests` for the network commands; `python-docx` + `lxml` for Word export;
`matplotlib` (optional) to draw formulas; `pdfplumber` / `pypdfium2` (optional) to check PDFs.

COMMANDS
  init <slug> [--profile P] [--level light|standard|deep]   create the run folder
  step <tag> <id> --status running|done|skipped [--note ..] record a step (resume memory)
  resume [tag]                                              what is done, what is next
  scholar "<query>" [--n 10] [--since YEAR] [--lang xx] [--type article|book] [--order relevance|citations]
                                                            OpenAlex (no key), Crossref fallback
  bio trial|paper|preprint|cite|drug|variant|disease|related "<target>" [--tag T]
                                                            public biomedical registries (biomed.py)
  trace <tag> <script.py> --data F.. --out F..              run a script; tie each figure to its code and data
  crawl <url> [--limit 25] [--map] [--dry-run]              optional, off by default: one site through Firecrawl
  doi <file-or-DOIs...>                                     retracted?, citations, open access
  independence <sources-dir>                                sources that are one voice
  meta <sources-dir>                                        title, author, year, venue vs Crossref;
                                                            preprints; corrections/retractions; ISBN
  cites <draft.md> <sources-dir> [--all]                    citation-sentence triage + quote check
  number <draft.md> <sources-dir> --out <file.md> [--refs-title "References"]
                                                            [sNN] → [N] + one pruned bibliography
  formulas <file.md> [--png DIR]                            validate LaTeX; draw each formula
  gate <tag> [--file report.md]                             final gate
  export <file.md> [--formats md,docx,pdf] [--template ref.docx] [--png DIR] [--force]
                                                            md → docx (native equations) → pdf
Aliases in Portuguese: iniciar, passo, retomar, academico, independencia, citacoes, numerar,
formulas, portao, exportar.
"""
import argparse, datetime, hashlib, json, os, re, secrets, shutil, subprocess, sys, time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
UA = {"User-Agent": "rigorous-research/1.0 (academic search; local script)"}

STEPS = {
    "0": ("Frame: question, decomposition, coverage, profile", "frame.md"),
    "1": ("Prior knowledge first (your notes, your library)", "frame.md"),
    "2": ("Search plan in five lenses", "sweep.md"),
    "3": ("Sweep: researchers in parallel → sources/", "sweep.md"),
    "4": ("Coverage, independence and dispute map", "map-and-critic.md"),
    "5": ("Corpus critic and one gap round", "map-and-critic.md"),
    "6": ("Draft in the chosen profile (draft.md with [sNN])", "drafting.md"),
    "7": ("Adversarial critics", "critics-and-patch.md"),
    "8": ("Surgical patch (never regenerate)", "critics-and-patch.md"),
    "9": ("Citation-sentence check and second patch", "critics-and-patch.md"),
    "10": ("Formulas and numbers", "formulas-and-numbers.md"),
    "11": ("Number, voice and status gates, final gate", "gate-and-delivery.md"),
    "12": ("Delivery and export", "gate-and-delivery.md"),
}
SEQ = {"light": ["0", "1", "2", "3", "6", "10", "11", "12"],
       "standard": [str(i) for i in range(13)], "deep": [str(i) for i in range(13)]}


def root():
    return Path(os.environ.get("RESEARCH_DIR") or ARGS_DIR or "research").resolve()


ARGS_DIR = None


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def write(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")


def front_matter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    d = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line)
        if mm:
            k, v = mm.group(1).strip(), mm.group(2).strip()
            d[k] = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") and v.endswith("]") else v.strip("\"'")
    return d, text[m.end():]


def run_dir(tag):
    base = root()
    if tag:
        p = base / tag
        if not p.exists():
            c = sorted(base.glob(tag + "*"))
            p = c[0] if len(c) == 1 else p
        if not (p / "run.json").exists():
            sys.exit(f"ERROR: run '{tag}' not found in {base}")
        return p
    runs = sorted(base.glob("*/run.json"), key=lambda x: x.stat().st_mtime)
    if not runs:
        sys.exit(f"ERROR: no runs in {base}")
    return runs[-1].parent


def load_run(p):
    return json.loads(read(p / "run.json"))


def save_run(p, d):
    write(p / "run.json", json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def http_json(url, params=None, timeout=25):
    """Every metadata call goes through net.py: URL safety, courtesy rate limit, shared cache."""
    import net
    params = dict(params or {})
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if "openalex.org" in url:
        if key:
            params["api_key"] = key
        elif net.contact_email():
            params["mailto"] = net.contact_email()
    try:
        d, st = net.get_json(url, params, timeout=timeout)
    except net.Refused as e:
        return None, f"refused: {e}"
    if st == 429 and "openalex" in url:
        return None, "OpenAlex rate limit or daily budget used up (a free key in OPENALEX_API_KEY raises it)"
    return d, st


import net  # noqa: E402  (network layer: safety checks, rate limit, cache, fence, DOI parsing)

DOI_RE = net.DOI_RE  # keeps balanced parentheses: 10.1016/S0140-6736(97)11096-0
clean_doi = net.clean_doi


# ─────────────── manifest ───────────────
def cmd_init(a):
    slug = re.sub(r"[^a-z0-9]+", "-", a.slug.lower()).strip("-")[:40] or "research"
    root().mkdir(parents=True, exist_ok=True)
    while True:
        tag = f"{slug}-{secrets.token_hex(3)}"
        if not (root() / tag).exists():
            break
    parent = run_dir(a.extends) if a.extends else None
    p = root() / tag
    (p / "sources").mkdir(parents=True)
    (p / "temp").mkdir()
    lim = {k: v for k, v in (("max_sources", a.max_sources), ("max_notes", a.max_notes)) if v}
    save_run(p, {"tag": tag, "created": now(), "profile": a.profile, "level": a.level, "state": "running", "steps": {},
                 **({"limits": lim} if lim else {}), **({"extends": parent.name} if parent else {})})
    if parent:
        write(p / "temp" / "earlier.md", earlier(parent))
        print(f"extends: {parent.name} · read {p / 'temp' / 'earlier.md'} before planning the search")
    print(f"tag: {tag}\nfolder: {p}\nlevel: {a.level} · steps: {' → '.join(SEQ[a.level])}"
          + (f"\nceilings: {lim}" if lim else ""))


def earlier(parent):
    """What an earlier run leaves to the one that continues it: its question, its open points and its
    notes with their age. Nothing is copied: a note enters the new run by `vault copy`, re-read if old."""
    q = read(parent / "query.md").strip() if (parent / "query.md").exists() else "(no query.md)"
    rep = parent / "report.md"
    opened = [re.sub(r"^\s*>\s*", "", l).strip() for l in (read(rep).splitlines() if rep.exists() else []) if "[!question]" in l]
    today, rows = datetime.date.today(), []
    for sid, s in sorted(load_sources(parent / "sources").items()):
        fm = s["fm"]
        try:
            age = f"{(today - datetime.date.fromisoformat(str(fm.get('accessed', ''))[:10])).days} days"
        except ValueError:
            age = "unknown"
        rows.append(f"| {sid} | {str(fm.get('title', '')).replace('|', '/')[:90]} | {fm.get('doi') or fm.get('url') or ''} | "
                    f"{fm.get('editorial-state', '')} | {age} | `{parent.name}/sources/{s['file']}` |")
    return "\n".join([f"# Earlier run: {parent.name}", "",
                      f"State: {load_run(parent).get('state')} · report: {rep if rep.exists() else 'none'}", "",
                      "## Its question", q, "", "## Left open", *([f"- {o}" for o in opened] or ["- nothing marked"]), "",
                      "## Its notes", "| id | title | DOI or URL | editorial state | read | path |", "|---|---|---|---|---|---|", *rows, "",
                      "Bring a note over with `vault copy <path> <new tag> --id sNN`; run `meta` again on it. Where an old note and a new",
                      "source disagree, the new source is weighed first, and the new report says what changed."]) + "\n"


def _ceilings(p, d):
    """Count ceilings checked at step boundaries (hyperresearch's --max-sources/--max-notes idea: a
    deterministic cap that needs no token pricing). Returns a list of breaches."""
    lim = d.get("limits") or {}
    n_src = len(list((p / "sources").glob("*.md")))
    n_notes = n_src + len(list((p / "temp").glob("*.md"))) + len(list((p / "temp" / "leads").glob("*.md")))
    out = []
    if lim.get("max_sources") and n_src > lim["max_sources"]:
        out.append(f"sources {n_src} > ceiling {lim['max_sources']}")
    if lim.get("max_notes") and n_notes > lim["max_notes"]:
        out.append(f"notes {n_notes} > ceiling {lim['max_notes']}")
    return out


def cmd_step(a):
    p = run_dir(a.tag)
    d = load_run(p)
    if a.id not in STEPS:
        sys.exit("ERROR: step must be 0 to 12")
    breach = _ceilings(p, d)
    if breach and a.status == "running" and int(a.id) > 3 and not a.force:
        sys.exit(f"CEILING: {'; '.join(breach)}. Cut the weakest sources (lowest tier, duplicates, abstract-only) "
                 f"before step {a.id}, or raise the ceiling with the user's agreement and pass --force.")
    d["steps"][a.id] = {"status": a.status, "at": now(), **({"note": a.note} if a.note else {})}
    save_run(p, d)
    print(f"{d['tag']} · step {a.id} ({STEPS[a.id][0]}): {a.status}" + (f" · WARNING {'; '.join(breach)}" if breach else ""))


def cmd_stop_gate(a):
    """For a Stop hook: exit 2 (block the stop) while the newest run has a step marked running or the next
    step of its level pending, so a session does not end in the middle of the pipeline. The message on
    stderr tells the agent what is next. Exit 0 when there is no run, the run is done, or it is paused."""
    try:
        p = run_dir(a.tag)
    except SystemExit:
        return
    d = load_run(p)
    if d.get("state") in ("done", "paused"):
        return
    pending = [s for s in SEQ[d["level"]] if d["steps"].get(s, {}).get("status") not in ("done", "skipped")]
    if not pending or not d["steps"]:
        return
    print(f"Research run {d['tag']} is mid-pipeline: next is step {pending[0]} ({STEPS[pending[0]][0]}), "
          f"procedure in references/{STEPS[pending[0]][1]}. Continue, or mark the run paused with "
          f"`research.py pause {d['tag']}` if the user asked to stop.", file=sys.stderr)
    sys.exit(2)


def cmd_pause(a):
    p = run_dir(a.tag)
    d = load_run(p)
    d["state"] = "paused"
    save_run(p, d)
    print(f"{d['tag']}: paused (resume with `research.py resume {d['tag']}`)")


def cmd_resume(a):
    p = run_dir(a.tag)
    d = load_run(p)
    print(f"run: {d['tag']} · profile {d.get('profile')} · level {d['level']} · state {d['state']}\nfolder: {p}"
          + (f"\nextends: {d['extends']} (temp/earlier.md)" if d.get("extends") else ""))
    nxt = None
    for s in SEQ[d["level"]]:
        st = d["steps"].get(s, {}).get("status", "pending")
        print(f"  [{st:>8}] {s:>2} · {STEPS[s][0]}")
        if nxt is None and st not in ("done", "skipped"):
            nxt = s
    print("ALL STEPS DONE." if nxt is None else f"NEXT: step {nxt} · read references/{STEPS[nxt][1]}")
    print(f"sources: {len(list((p / 'sources').glob('*.md')))}")


# ─────────────── scholarly ───────────────
def cmd_scholar(a):
    import scholar
    recs, rep = scholar.search(a.query, a.sources, a.n, since=a.since, lang=a.lang, type=a.type, order=a.order)
    ok = {k: v for k, v in rep.items() if not v.startswith(("skipped", "gap", "unknown"))}
    print(f"{len(recs)} works from {len(ok)} source(s) · " + " · ".join(f"{k} {v}" for k, v in ok.items()))
    for k, v in rep.items():
        if k not in ok:
            print(f"  {k}: {v}")
    if a.json:
        print(json.dumps(recs, ensure_ascii=False, indent=1))
        return
    for r in recs[: a.n * 3]:
        au = ", ".join(r["authors"][:2]) + (" et al." if len(r["authors"]) > 2 else "")
        also = f" (+{', '.join(r['also_in'])})" if r["also_in"] else ""
        print(f"{r['year'] or '?':>4} | cit {r['cites'] if r['cites'] is not None else '-':>6} | {r['work_type'][:9]:<9} | "
              f"{r['doi'] or r['url'] or 'no id'}\n       {r['title'][:160]} · {au}{' · ' + r['venue'] if r['venue'] else ''}"
              f" · [{r['provider']}{also}]{' · OA: ' + r['oa_url'] if r['oa_url'] else ''}{'  ‼ RETRACTED' if r['retracted'] else ''}")


def cmd_sources(a):
    import scholar
    print(scholar.sources())


def cmd_fulltext(a):
    """Legal open-access full text for a DOI, a note, or every abstract-only note of a folder."""
    import oa, vault
    targets = []
    for x in a.inputs:
        p = Path(x)
        if p.is_dir():
            targets += [(q, None) for q in sorted(p.glob("*.md"))]
        elif p.exists():
            targets.append((p, None))
        else:
            targets.append((None, net.clean_doi(x)))
    lib = __import__("vault").library()
    got = 0
    for path, doi in targets:
        fm = {}
        if path:
            fm, body = front_matter(read(path))
            doi = clean_doi(str(fm.get("doi", ""))) if str(fm.get("doi", "")).startswith("10.") else ""
            if not doi or (fm.get("access") or fm.get("acesso")) in ("full-text", "full-text-oa", "texto-integral", "texto-integral-oa"):
                continue
        res = oa.recover(doi, min_chars=a.min_chars)
        if not res["text"]:
            print(f"none      {doi} · {res['attempts'][-1]}")
            continue
        out = oa.save(doi, res, lib, source_url=fm.get("url", ""))
        got += 1
        print(f"FULL TEXT {doi} · {len(res['text'])} chars · {res['via']} · {res.get('version') or 'version unknown'}\n          → {out}")
        if path and a.update_notes:
            pt = "acesso" in fm or "titulo" in fm  # a note written with Portuguese keys keeps them
            try:
                rel = str(out.relative_to(root())).replace("\\", "/")
            except ValueError:
                rel = str(out).replace("\\", "/")
            for k, v in ((("acesso" if pt else "access"), ("texto-integral-oa" if pt else "full-text-oa")),
                         ("oa_url", res["url"]), ("oa_source", res["via"]),
                         ("oa_version", res.get("version") or "unknown"), ("oa_license", res.get("license") or "unknown"),
                         (("texto-integral" if pt else "fulltext"), rel)):
                vault.set_front(path, k, v)
            print(f"          note updated: {path.name} (read the full text and re-check its claims against it)")
    print(f"--- {got} full text(s) recovered of {len(targets)} target(s) · library: {lib}")
    vault.sync()


def cmd_fetch(a):
    import research_fetch
    out = research_fetch.fetch(a.url, tag=a.tag, root=root(), js=a.js)
    if out.get("note"):
        print(f"note: {out['note']}")
    if out.get("blocked"):
        print(f"BLOCKED {out['status']} · {out['reason']} · {a.url}\n  {out['what_to_do']}"
              + (f"\n  queued in {root() / a.tag / 'temp' / 'blocked.json'}" if a.tag else ""))
        sys.exit(2)
    print(f"{out['chars']} chars · {out.get('title', '')[:100]}" + (f" · doi {out['doi']}" if out.get("doi") else "")
          + (f"\nsaved: {out['saved']}" if out.get("saved") else ""))
    if not a.quiet:
        print(net.fence(out["text"][: a.max_chars], out["url"]))


def cmd_bio(a):
    import biomed
    target = " ".join(a.target)
    try:
        d = biomed.lookup(a.what, target, a.n)
    except (biomed.Unavailable, net.Refused) as e:
        sys.exit(f"NOT CHECKED: {e}. Nothing follows from this, not even an absence: try again later.")
    except ValueError as e:
        sys.exit(f"ERROR: {e}")
    if not d:
        print(f"no record for {target!r}. {biomed.NOTE[a.what]}")
        sys.exit(1)
    text = json.dumps(d, ensure_ascii=False, indent=1)
    print(net.fence(text, f"bio {a.what}: {target}"))
    print(f"→ {biomed.NOTE[a.what]}")
    if a.tag:
        f = run_dir(a.tag) / "temp" / "bio" / (re.sub(r"[^a-z0-9]+", "-", f"{a.what}-{target}".lower()).strip("-")[:70] + ".json")
        write(f, json.dumps({"at": now(), "query": [a.what, target], "result": d}, ensure_ascii=False, indent=1))
        print(f"saved: {f}")


def cmd_crawl(a):
    """Optional, off by default: many pages of one public site through the user's Firecrawl."""
    import site_crawl as sc
    if a.dry_run:
        print("Nothing sent. The request would be:\n" + json.dumps(sc.plan(a.url, a.limit, a.depth, a.include, a.exclude),
                                                                  ensure_ascii=False, indent=1))
        return
    tag = run_dir(a.tag).name if a.tag else None
    try:
        out = sc.site_map(a.url, tag, root(), search=a.search) if a.map else sc.crawl(
            a.url, tag, root(), a.limit, a.depth, a.include, a.exclude, max_wait=a.max_wait, log=lambda s: print("  " + s))
    except sc.Off as e:
        sys.exit(str(e))
    except sc.Failed as e:
        sys.exit(f"Firecrawl: {e}")
    if out["blocked"]:
        print(f"NOT CRAWLED {out['status']} · {out['reason']} · {a.url}\n  {out['what_to_do']}")
        sys.exit(2)
    if a.map:
        print(f"{len(out['links'])} address(es) on the site; read the ones you need with `fetch`")
        print(net.fence("\n".join(f"{x['url']}  {x['title'][:100]}" for x in out["links"]), a.url))
        return
    print(f"{len(out['saved'])} page(s) saved · {out['state']} · credits used: {out['credits'] if out['credits'] is not None else 'not reported'}")
    for u, why in out["skipped"]:
        print(f"  skipped: {why} · {u}")
    for x in out["saved"]:
        print(f"  {x['chars']:>7} chars · {x['url']}\n          → {x['saved']}")
    print("EXTRACTS, converted by a third party: search them with `vault search`, then read the page you will cite with `fetch`.")
    import vault
    vault.sync()

def cmd_read(a):
    """A document the user handed over (PDF, Word, PowerPoint, Excel, EPUB, HTML, text) → literal
    text in the vault library, so a note can quote it and the next run can find it."""
    import vault
    lib = __import__("vault").library()
    lib.mkdir(parents=True, exist_ok=True)
    for f in a.files:
        p = Path(f)
        data = p.read_bytes()
        suf = p.suffix.lower()
        if suf == ".pdf" or data[:5] == b"%PDF-":
            text = net.pdf_to_text(data)
        elif suf in (".docx", ".pptx", ".xlsx", ".epub", ".doc", ".xls"):
            text = net.doc_to_text(data, suf)
        elif suf in (".html", ".htm"):
            text = net.html_to_text(data.decode("utf-8", errors="replace"))["text"]
        else:
            text = data.decode("utf-8", errors="replace")
        if not text:
            print(f"cannot read {p.name}: {'install markitdown (Python 3.10+) or pdfplumber' if text is None else 'no text layer (scanned? needs OCR)'}")
            continue
        out = lib / ("doc-" + re.sub(r"[^a-z0-9]+", "-", p.stem.lower())[:70] + ".md")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"---\ntitle: {p.stem}\nkind: document\naccess: full-text\nfile: {p.name}\nchars: {len(text)}\n"
                     f"retrieved: {datetime.date.today().isoformat()}\n---\n\n" + net.fence(text, "file:" + p.name) + "\n")
        print(f"{len(text)} chars · {p.name} → {out}")
    vault.sync()


def cmd_leads(a):
    import leads
    tag_dir = run_dir(a.tag) if a.tag else None
    try:
        items, text, saved = leads.run(a.channel, a.action, " ".join(a.target), a.n, a.lang, tag_dir)
    except (RuntimeError, ValueError, net.Refused) as e:
        sys.exit(f"{a.channel} {a.action}: {e}")
    print(f"{len(items)} lead(s) · {a.channel} {a.action} · LEADS, NOT EVIDENCE: trace each to the source that owns it"
          + (f"\nsaved: {saved}" if saved else ""))
    print(net.fence(text[: a.max_chars], f"{a.channel}:{a.action}"))


def cmd_gscholar(a):
    """Google Scholar has no API and refuses scripts, so it is read in the agent's browser, one query
    at a time, with the user's session if they have one. This prints the URLs and the procedure;
    `resolve` then turns the titles the agent read there into DOIs for the legal full-text lookup."""
    from urllib.parse import urlencode
    q = " ".join(a.query)
    base = f"https://scholar.google.{a.domain}/scholar?"
    prm = {"hl": a.hl, "q": q, **({"as_ylo": a.since} if a.since else {}), **({"as_yhi": a.until} if a.until else {})}
    print("Open in the agent's browser (built-in pane or Claude in Chrome), one at a time:")
    print("  " + base + urlencode(prm))
    if a.review:
        print("  " + base + urlencode({**prm, "q": q + " review OR meta-analysis OR revisão"}))
    print("\nProcedure:\n"
          "  1. Read the result page as text. Copy each result's title (and year, first author) into\n"
          f"     research/<tag>/temp/gscholar-<n>.txt, one per line. Note '[PDF]' links: they are often the\n"
          "     author's or a repository's open copy; fetch them with `research.py fetch <url> --tag <tag>`.\n"
          "  2. 'Cited by N' and 'All N versions' are leads too: open them when a paper is central.\n"
          "  3. A CAPTCHA or 'unusual traffic' page: stop, tell the user, never solve it or retry in a loop.\n"
          "  4. `research.py resolve --file research/<tag>/temp/gscholar-<n>.txt` → DOIs, then\n"
          "     `research.py fulltext <DOIs>` for the legal open copy. Paywalled with no open copy: it goes to\n"
          "     `blocked` for the user (their institution's access, the author's own copy on request,\n"
          "     interlibrary loan). Shadow libraries are refused.")


def _title_sim(a, b):
    f = lambda s: set(re.findall(r"[a-z0-9]{3,}", fold(s)))
    x, y = f(a), f(b)
    return len(x & y) / max(len(x | y), 1)


def cmd_resolve(a):
    """Titles (from Google Scholar, a bibliography, a slide) → DOI, via Crossref then OpenAlex. A match
    below 0.75 title similarity is shown as uncertain and never used without a look."""
    titles = list(a.titles)  # each argument is one title: quote titles that have spaces
    if a.file:
        for line in read(a.file).splitlines():
            line = re.sub(r"^\s*(?:\[\w+\]|\d+[.)])\s*", "", line).strip()
            if len(line) > 12:
                titles.append(line.split(" | ")[0])
    found = []
    for raw in titles:
        # "title | year | first author": the year and author separate the paper from its reprints and chapters
        parts = [x.strip() for x in raw.split("|")]
        t = parts[0]
        year = next((x for x in parts[1:] if re.fullmatch(r"\d{4}", x)), None)
        author = next((x for x in parts[1:] if x and not re.fullmatch(r"\d{4}", x)), None)
        best = (0, None, "", "")
        prm = {"query.bibliographic": t, "rows": 5, "select": "DOI,title,issued,author,type"}
        if author:
            prm["query.author"] = author
        d, _ = http_json("https://api.crossref.org/works", prm)
        for it in ((d or {}).get("message") or {}).get("items", []):
            tt = (it.get("title") or [""])[0]
            y = str(((it.get("issued") or {}).get("date-parts") or [[""]])[0][0])
            s = _title_sim(t, tt)
            score = s + (0.1 if year and y == year else -0.1 if year else 0) + (0.02 if it.get("type") == "journal-article" else 0)
            if score > best[0]:
                best = (score, it.get("DOI"), tt, y)
        best = (min(best[0], 1.0),) + best[1:]
        if best[0] < 0.75:
            d, _ = http_json("https://api.openalex.org/works", {"search": t, "per-page": 3,
                                                                "select": "doi,display_name,publication_year"})
            for it in (d or {}).get("results", []):
                s = _title_sim(t, it.get("display_name") or "")
                if s > best[0] and it.get("doi"):
                    best = (s, it["doi"].replace("https://doi.org/", ""), it.get("display_name"), str(it.get("publication_year")))
        mark = "ok " if best[0] >= 0.75 else "?? "
        print(f"{mark}{best[0]:.2f} {best[1] or '—':<40} {best[3]:<5} {best[2][:90]}\n      asked: {t[:100]}")
        if best[0] >= 0.75 and best[1]:
            found.append(best[1])
    if found:
        print("\nnext: research.py fulltext " + " ".join(found))


def cmd_blocked(a):
    f = run_dir(a.tag) / "temp" / "blocked.json"
    rows = json.loads(read(f)) if f.exists() else []
    print(f"{len(rows)} blocked URL(s) for the user to open by hand (never bypassed):")
    for r in rows:
        print(f"  {r['status']} · {r['reason']} · {r['url']}")
    if rows:
        print("\nDrain the queue in ONE message to the user, grouped by site: what each page is for, and what they can do\n"
              "  · a login or bot wall: open it in the agent's browser while they sign in themselves (never type their\n"
              "    password, never solve a CAPTCHA); then `research.py fetch` is not needed: read the page there and save\n"
              "    a note with access: full-text (browser, user session);\n"
              "  · a paywalled paper: their institution's access (proxy or VPN), the author's own copy (repository,\n"
              "    personal page, or a short request by e-mail, which most authors answer), or interlibrary loan;\n"
              "  · anything still closed stays out of the text, or enters as abstract-only with access: abstract.")


def cmd_vault(a):
    import vault
    if a.action != "sync":
        vault.sync()
    act, arg = a.action, a.args
    if act == "sync":
        print(vault.sync())
    elif act == "search":
        for r in vault.search(" ".join(arg), a.n, a.tier, a.status, ranked=a.ranked, doi=a.doi):
            print(f"{r['quality'] or 0:.2f} | {r['tier'] or '?'} | {r['status']:<9} | {r['path']}\n       {r['title'][:120]}"
                  f" · {r['year'] or ''}\n       {r['snippet']}")
    elif act == "claims":
        for c in vault.claims(" ".join(arg), a.n):
            print(f"{c['path']} [{c['cid']}] {c['claim'][:160]} · {c['location']} · {c['status']} {c['level']}")
    elif act == "show":
        print(vault.show(arg[0]))
    elif act == "copy":
        print(f"copied → {vault.copy(arg[0], arg[1], a.id)}")
    elif act == "status":
        print(vault.set_status(arg[0], arg[1]))
    elif act == "enrich":
        print(vault.enrich())
    elif act == "hubs":
        for n, p, t in vault.hubs(a.n):
            print(f"{n:>4} ← {p} · {t[:80]}")
    elif act == "backlinks":
        for p, k in vault.backlinks(arg[0]):
            print(f"{k:<13} {p}")
    elif act == "similar":
        for s, p, t in vault.similar(arg[0], a.n):
            print(f"{s:.3f} {p} · {t[:80]}")
    elif act == "dedup":
        rows = vault.dedup()
        for kind, x, y in rows:
            print(f"{kind}: {x} ⇄ {y}")
        print(f"--- {len(rows)} pair(s)")
    elif act == "lint":
        rows = vault.lint()
        for kind, p, d in rows:
            print(f"{kind}: {p} · {d}")
        print(f"--- {len(rows)} finding(s)")
        sys.exit(1 if rows else 0)
    elif act == "stats":
        print(json.dumps(vault.stats(), ensure_ascii=False, indent=1))
    elif act == "export":
        print(f"{vault.export_json(arg[0])} notes → {arg[0]}")
    elif act == "import":
        print(f"{vault.import_dir(arg[0])} file(s) imported")


def cmd_mcp(a):
    import mcp_server
    mcp_server.main()


def cmd_serve(a):
    sys.argv = ["serve.py", "--port", str(a.port)] + (["--open"] if a.open else [])
    import serve
    serve.main()


def cmd_report(a):
    """Per-step wall time, corpus shape and findings, from the run's own files."""
    p = run_dir(a.tag)
    d = load_run(p)
    print(f"run {d['tag']} · profile {d.get('profile')} · level {d['level']} · state {d['state']}")
    prev = datetime.datetime.fromisoformat(d["created"])
    for s in SEQ[d["level"]]:
        st = d["steps"].get(s, {})
        if st.get("at"):
            t = datetime.datetime.fromisoformat(st["at"])
            print(f"  step {s:>2} {STEPS[s][0][:34]:<34} {st['status']:<8} +{(t - prev).total_seconds() / 60:6.1f} min")
            prev = t
    src = load_sources(p / "sources")
    cnt = lambda k: {v: sum(1 for x in src.values() if str(x["fm"].get(k, "?")).split()[0:1] == [v]) for v in
                     sorted({str(x["fm"].get(k, "?")).split()[0] if str(x["fm"].get(k, "?")).split() else "?" for x in src.values()})}
    print(f"  sources {len(src)} · tier {cnt('tier')} · access {cnt('access')} · language {cnt('language')}")
    for f in sorted((p / "temp").glob("*.json")):
        try:
            j = json.loads(read(f))
            print(f"  {f.name}: {len(j) if isinstance(j, list) else len(j.get('checks', j)) if isinstance(j, dict) else '?'} item(s)")
        except Exception:
            pass


def crossref(doi):
    d, _ = http_json(f"https://api.crossref.org/works/{doi}")
    return (d or {}).get("message")


def editorial_state(w):
    """Notices Crossref links to the record (updated-by): correction, erratum, retraction,
    expression of concern. Catches the correction that never circulated."""
    out = []
    for u in (w or {}).get("updated-by", []) or []:
        dp = ((u.get("updated") or {}).get("date-parts") or [[None]])[0]
        out.append((u.get("type", "?"), u.get("DOI", "?"), "-".join(str(x) for x in dp if x)))
    return out


def all_notices(doi, w):
    """Crossref's notices plus the ones MEDLINE indexes (through Europe PMC), which include errata the
    publisher never linked. Returns (notices, problem): a service that is down is said, not read as clean."""
    import biomed
    out = editorial_state(w)
    have = {d.lower() for _, d, _ in out}
    try:
        extra = biomed.editorial(doi)
    except (biomed.Unavailable, net.Refused) as e:
        return out, f"second source for notices not checked ({e})"
    kinds = {k for k, _, _ in out}
    return out + [x for x in extra if x[1].lower() not in have and not (x[1].startswith("indexed as") and any("retract" in k for k in kinds))], ""


def fold(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).lower()


def isbn_ok(s):
    d = re.sub(r"[^0-9Xx]", "", s or "")
    if len(d) == 10:
        return sum((10 - i) * (10 if c in "Xx" else int(c)) for i, c in enumerate(d)) % 11 == 0
    if len(d) == 13 and d.isdigit():
        return sum((1 if i % 2 == 0 else 3) * int(c) for i, c in enumerate(d)) % 10 == 0
    return False


def cmd_meta(a):
    """Level 2 of verification (existence → METADATA → support): for every note with a DOI,
    compare title, first author, year and venue with Crossref; flag preprints (and their
    published version when linked); list corrections, errata and retractions, and require the
    note to record them in `editorial-state:`; validate ISBN check digits. Catches a real
    reference with a displaced label and a reference conflated from several works, which an
    existence check alone lets through."""
    src = load_sources(a.folder)
    findings, n = [], 0
    for sid, s in sorted(src.items()):
        fm, probs = s["fm"], []
        if fm.get("isbn") and not isbn_ok(fm["isbn"]):
            probs.append(("MISMATCH", f"ISBN {fm['isbn']} fails its check digit"))
        doi = clean_doi(str(fm.get("doi", ""))) if fm.get("doi") else ""
        if doi and not doi.startswith("10."):
            probs.append(("WARN", f"`doi:` holds text («{str(fm.get('doi'))[:30]}»), not a DOI: leave the field empty"))
            doi = ""
        if doi:
            n += 1
            w = crossref(doi)
            if not w:
                probs.append(("MISMATCH", "DOI not found in Crossref (check DataCite and the publisher)"))
            else:
                title = " ".join((w.get("title") or []) + (w.get("subtitle") or []))
                A, B = shingles(title, 1), shingles(fm.get("title", ""), 1)
                if A and B and len(A & B) / max(1, min(len(A), len(B))) < 0.5:
                    probs.append(("MISMATCH", f"title: note says «{fm.get('title', '')[:70]}», the DOI is «{title[:70]}»"))
                first = (w.get("author") or [{}])[0]
                fam = fold(first.get("family", "") or first.get("name", ""))
                au = fm.get("author") or ""
                au = au[0] if isinstance(au, list) else au
                squash = lambda s: re.sub(r"[\s\-'’]", "", fold(s))  # "Ou-Yang" = "Ouyang"
                if fam and au and squash(fam.split()[-1]) not in squash(au):
                    probs.append(("MISMATCH", f"first author: note says «{au[:40]}», record says «{fam}»"))
                years = {((w.get(k) or {}).get("date-parts") or [[None]])[0][0] for k in ("issued", "published-print", "published-online")}
                years.discard(None)
                y = str(fm.get("year", ""))[:4]
                if y.isdigit() and years and min(abs(int(y) - x) for x in years) > 1:
                    probs.append(("MISMATCH", f"year: note says {y}, record says {sorted(years)}"))
                cont = fold(" ".join(w.get("container-title") or []))
                if cont and fm.get("venue") and not any(t in fold(fm["venue"]) for t in cont.split()[:3]):
                    probs.append(("WARN", f"venue: note says «{fm['venue'][:50]}», record says «{cont[:50]}»"))
                if w.get("type") == "posted-content":
                    pub = [r.get("id") for r in (w.get("relation") or {}).get("is-preprint-of", [])]
                    probs.append(("WARN", "preprint" + (f", published as {pub[0]}: cite the published version" if pub else
                                                         ": check whether it was published; never cite it as peer-reviewed")))
                rec = fold(str(fm.get("editorial-state", "")))
                found, problem = all_notices(doi, w)
                if problem:
                    probs.append(("WARN", problem))
                for kind, ndoi, date in found:
                    lvl = "MISMATCH" if not rec or ("retract" in kind and "retract" not in rec) else "ok"
                    probs.append((lvl, f"{kind} published {date} ({ndoi})" + ("" if lvl == "ok" else
                                 ": the note does not record it in editorial-state: (read the notice; figures may be superseded)")))
                time.sleep(0.1)
        findings += [{"source": sid, "level": l, "msg": m} for l, m in probs if l != "ok"]
        mark = "MISMAT" if any(l == "MISMATCH" for l, _ in probs) else "warn  " if any(l == "WARN" for l, _ in probs) else "ok    "
        print(f"{mark} {sid} {s['file'][:50]}")
        for l, m in probs:
            print(f"        {l}: {m}")
    bad = sum(f["level"] == "MISMATCH" for f in findings)
    out = Path(a.folder).parent / "temp" / "metadata.json"
    write(out, json.dumps(findings, ensure_ascii=False, indent=2))
    print(f"--- {len(src)} notes · {n} with DOI · {bad} MISMATCH · {len(findings) - bad} warning(s) · written: {out}")
    sys.exit(1 if bad else 0)


def cmd_doi(a):
    dois = []
    for x in a.inputs:
        dois += net.find_dois(read(x) if os.path.exists(x) else x)
    dois = list(dict.fromkeys(dois))
    retracted = 0
    for doi in dois:
        d, st = http_json(f"https://api.openalex.org/works/https://doi.org/{doi}",
                          {"select": "display_name,publication_year,cited_by_count,is_retracted,type,open_access"})
        if not d:
            c, cst = http_json(f"https://api.crossref.org/works/{doi}")
            print(f"{'exists' if c else 'NOT FOUND':<11} {doi} · not in OpenAlex ({st}); Crossref: {'found' if c else cst}")
            continue
        ee, problem = all_notices(doi, crossref(doi))
        ret = d.get("is_retracted") or any("retract" in k for k, _, _ in ee)
        retracted += bool(ret)
        oa = (d.get("open_access") or {}).get("oa_url") or ""
        print(f"{'‼ RETRACTED' if ret else '‼ CORRECTED' if ee else 'ok':<11} {doi} · {d.get('publication_year')} · cit {d.get('cited_by_count')} · "
              f"{d.get('type')} · {(d.get('display_name') or '')[:90]}{' · OA: ' + oa if oa else ''}")
        for kind, ndoi, date in ee:
            print(f"            {kind} {date}: {ndoi} (read the notice: figures and conclusions may have changed)")
        if problem:
            print(f"            {problem}")
        time.sleep(0.12)
    print(f"--- {len(dois)} DOIs · {retracted} retracted")
    sys.exit(1 if retracted else 0)


# ─────────────── sources ───────────────
def load_sources(folder, include_gaps=False):
    out = {}
    for f in sorted(Path(folder).glob("*.md")):
        fm, body = front_matter(read(f))
        m = re.match(r"^(s\d+)", f.stem, re.I)
        sid = fm.get("id") or (m.group(1) if m else None)
        if not sid or (fm.get("type") == "gaps" and not include_gaps):
            continue
        out[sid.lower()] = {"file": f.name, "fm": fm, "body": body}
    return out


def canon_url(u):
    from urllib.parse import urlparse, parse_qsl, urlencode
    if not u:
        return ""
    p = urlparse(u.strip().lower())
    q = urlencode(sorted((k, v) for k, v in parse_qsl(p.query) if not re.match(r"^(utm_|fbclid|gclid|ref$|source$)", k)))
    return f"{p.netloc.removeprefix('www.')}{p.path.rstrip('/')}{'?' + q if q else ''}"


def section(body, name):
    m = re.search(rf"^##\s+{name}.*?$(.*?)(?=^##\s|\Z)", body, re.M | re.S | re.I)
    return m.group(1) if m else ""


def norm(t):
    t = t.lower().replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip()


def shingles(t, n=6):
    w = norm(t).split()
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def cmd_independence(a):
    src = load_sources(a.folder)
    ids = list(src)
    parent = {i: i for i in ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x

    why = {}

    def union(x, y, reason):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx
        why.setdefault(find(x), set()).add(reason)

    seen = {}
    for i in ids:
        fm = src[i]["fm"]
        for key, val in (("url", canon_url(fm.get("url", ""))), ("doi", clean_doi(fm.get("doi", "")) if fm.get("doi") else "")):
            if val:
                if (key, val) in seen:
                    union(seen[(key, val)], i, key)
                else:
                    seen[(key, val)] = i
        der = fm.get("derived-from")
        for d in (der if isinstance(der, list) else [der] if der else []):
            if d.lower() in src:
                union(d.lower(), i, "derived-from")
    sh = {i: shingles(section(src[i]["body"], "Quot")) for i in ids}
    for x in range(len(ids)):
        for y in range(x + 1, len(ids)):
            A, B = sh[ids[x]], sh[ids[y]]
            if len(A) >= 4 and len(B) >= 4 and find(ids[x]) != find(ids[y]) and len(A & B) / min(len(A), len(B)) >= 0.5:
                union(ids[x], ids[y], "shared-verbatim-quote")
    groups = {}
    for i in ids:
        groups.setdefault(find(i), []).append(i)
    multi = [g for g in groups.values() if len(g) > 1]
    print(f"{len(ids)} sources · {len(groups)} independent voices · {len(multi)} group(s) of one voice")
    for g in multi:
        print(f"  one voice ({'+'.join(sorted(why.get(find(g[0]), {'?'})))}): {', '.join(sorted(g))}")
    out = Path(a.folder).parent / "temp" / "independence.json"
    write(out, json.dumps({"sources": len(ids), "voices": len(groups), "groups": [sorted(g) for g in multi]}, indent=2))
    print(f"written: {out}")


# ─────────────── citations ───────────────
MARK = re.compile(r"\[(s\d+(?:\s*[,;]\s*s\d+)*)\]", re.I)
QUOTE = re.compile(r"[“\"]([^”\"\n]{12,}?)[”\"]")
# scope anchor for a negative claim ("I found no study of X"): points to the front's gaps note; the checker
# confirms the sentence states the search scope the note records, and `number` drops the anchor from the final text
SCOPE = re.compile(r"\[scope:\s*(s\d+)\]", re.I)


def sentences_with_marks(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [s] if s.startswith("|") else re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÀÇ“\"(\[])", s)
        out += [p for p in parts if p.strip()]
    return out


def numbers(t):
    return {re.sub(r"\D", "", x) for x in re.findall(r"\d[\d.,]*\d", t) if len(re.sub(r"\D", "", x)) >= 2}


def check_cites(draft, folder, everything=False):
    src = load_sources(folder)
    pairs, dangling, pending, bad_quotes, cited = [], [], [], [], set()
    allnotes = load_sources(folder, include_gaps=True)
    for sent in sentences_with_marks(read(draft)):
        for gid in (x.lower() for x in SCOPE.findall(sent)):
            c = SCOPE.sub("", MARK.sub("", sent)).strip()
            if gid not in allnotes:
                dangling.append({"sentence": c[:300], "source": gid})
            else:
                pending.append({"i": len(pending) + 1, "sentence": c[:400], "source": gid, "file": allnotes[gid]["file"],
                                "why": "scope: does the sentence state the search scope the note records?"})
        sent = SCOPE.sub("", sent)
        ids =[x.strip().lower() for m in MARK.findall(sent) for x in re.split(r"[,;]", m)]
        if not ids:
            continue
        clean = MARK.sub("", sent).strip()
        nums, has_q = numbers(clean), bool(QUOTE.search(clean))
        for sid in ids:
            cited.add(sid)
            if sid not in src:
                dangling.append({"sentence": clean[:300], "source": sid}); continue
            if nums and nums <= numbers(src[sid]["body"]) and not has_q:
                state = "auto-passed"
            else:
                h = int(hashlib.md5((clean + sid).encode()).hexdigest(), 16)
                picked = everything or bool(nums) or has_q or (len(ids) == 1 and h % 2 == 0) or h % 3 == 0
                state = "checker" if picked else "not-sampled"
                if picked:
                    pending.append({"i": len(pending) + 1, "sentence": clean[:400], "source": sid, "file": src[sid]["file"],
                                    "why": "number" if nums else "quote" if has_q else "sample"})
            pairs.append(state)
        for q in QUOTE.findall(clean):
            if len(q.split()) >= 5:
                pool = [src[s]["body"] for s in ids if s in src] or [v["body"] for v in src.values()]
                if not any(norm(q) in norm(b) for b in pool):
                    bad_quotes.append({"quote": q[:200], "sources": ids})
    return {"pairs": len(pairs), "auto_passed": pairs.count("auto-passed"), "for_checker": len(pending),
            "not_sampled": pairs.count("not-sampled"), "dangling": dangling, "quotes_without_source": bad_quotes,
            "uncited_sources": sorted(set(src) - cited), "checker_queue": pending}


def cmd_cites(a):
    r = check_cites(a.draft, a.folder, a.all)
    out = Path(a.folder).parent / "temp" / "citecheck.json"
    write(out, json.dumps(r, ensure_ascii=False, indent=2))
    print(f"pairs {r['pairs']} · auto-passed {r['auto_passed']} · for the checker {r['for_checker']} · not sampled {r['not_sampled']}")
    print(f"DANGLING (critical): {len(r['dangling'])} · QUOTES WITHOUT SOURCE: {len(r['quotes_without_source'])} · "
          f"uncited sources: {len(r['uncited_sources'])}")
    for d in r["dangling"]:
        print(f"  ✗ [{d['source']}] {d['sentence'][:120]}")
    for q in r["quotes_without_source"]:
        print(f"  ✗ quote not found in {q['sources']}: “{q['quote'][:110]}”")
    print(f"written: {out}")
    sys.exit(1 if r["dangling"] or r["quotes_without_source"] else 0)


# a bibliography entry carrying a note field that is not bibliographic data (placeholder, tool name, reading log)
DIRTY_REF = re.compile(r"(?i)\bweb ?search\b|\bweb ?fetch\b|research\.py|\bread up to\b|\bcharacters\b|\bto (check|verify|confirm)\b|"
                       r"\bnot (shown|identified|given)\b|\?\?|\bunknown\b|\bTBD\b|"
                       r"\blido at[ée]\b|\ba conferir\b|n[ãa]o (exibido|identificado|informado)")


def reference(fm):
    au = fm.get("author") or fm.get("authors") or ""
    au = "; ".join(au) if isinstance(au, list) else au
    title = fm.get("title") or "?"
    loc = f"https://doi.org/{fm['doi']}" if fm.get("doi") else fm.get("url", "")
    parts = [f"{au} ({fm.get('year') or 'n.d.'})." if au else f"({fm.get('year') or 'n.d.'}).",
             f"*{title}*" + ("" if title[-1:] in "?!." else ".")]
    if fm.get("venue"):
        parts.append(f"{fm['venue']}.")
    if loc:
        parts.append(loc)
    if fm.get("tier"):
        parts.append(f"[{fm['tier'].upper()}]")
    return " ".join(parts)


def cmd_number(a):
    src = load_sources(a.folder)
    text = read(a.draft)
    order = []
    for m in MARK.finditer(text):
        for x in re.split(r"[,;]", m.group(1)):
            x = x.strip().lower()
            if x not in order:
                order.append(x)
    missing = [x for x in order if x not in src]
    if missing:
        sys.exit(f"ERROR: citation without a source note: {', '.join(missing)}. Run `cites` first.")
    # two notes for the same work (same DOI, same URL, or same author + year + title) become one entry
    def key(fm):
        d = str(fm.get("doi") or "").strip().lower().removeprefix("https://doi.org/")
        if d.startswith("10."):
            return "doi:" + d
        u = re.sub(r"^https?://(www\.)?", "", str(fm.get("url") or "").strip().lower()).rstrip("/")
        if u:
            return "url:" + u
        au = fm.get("author") or fm.get("authors") or ""
        au = au[0] if isinstance(au, list) and au else au
        return "work:" + " ".join(norm(str(au)).split()[:1] + [str(fm.get("year") or "")] + norm(str(fm.get("title") or "")).split()[:6])
    canon, first = {}, {}
    for s in order:
        canon[s] = first.setdefault(key(src[s]["fm"]), s)
    merged = [f"{s}={c}" for s, c in canon.items() if s != c]
    unique = [s for s in order if canon[s] == s]
    num1 = {s: i + 1 for i, s in enumerate(unique)}
    num = {s: num1[canon[s]] for s in order}
    order = unique
    body = MARK.sub(lambda m: "[" + ", ".join(map(str, sorted({num[x.strip().lower()] for x in re.split(r"[,;]", m.group(1))}))) + "]",
                    re.sub(r"[ \t]*\[scope:\s*s\d+\]", "", text, flags=re.I)).rstrip()
    # an empty references heading the draft already ends with is dropped, so it is not duplicated
    body = re.sub(r"\n#{1,3}\s*" + re.escape(a.refs_title) + r"\s*$", "", body, flags=re.I).rstrip()
    refs ="\n".join(f"{num[s]}. {reference(src[s]['fm'])}" for s in order)
    write(a.out, f"{body}\n\n## {a.refs_title}\n\n{refs}\n")
    print(f"{len(order)} cited sources → numbered bibliography · written: {a.out}")
    if merged:
        print(f"notes for the same work merged into one entry: {', '.join(merged)} (the duplicate note can leave sources/)")
    dirty = [f"{num[s]} ({s})" for s in order if DIRTY_REF.search(reference(src[s]["fm"]))]
    if dirty:
        print(f"WARNING: entry with a placeholder or process trace (fix the note and renumber): {', '.join(dirty)}")


# ─────────────── formulas ───────────────
UNI_MATH = set("≤≥≠≈×·−±∞→∑∏∫∂αβγδεζηθλμνξπρστφχψωΓΔΘΛΣΦΨΩ√∈∉⊂⊆∪∩∀∃′″")
INLINE = r"(?<![\\$\w])\$(?!\s)([^$\n]+?)(?<!\s)\$(?![\w$])"


def find_formulas(text):
    t = re.sub(r"```.*?```", lambda m: " " * len(m.group(0)), text, flags=re.S)
    t = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), t)
    out = [("block", m.group(1), text.count("\n", 0, m.start()) + 1) for m in re.finditer(r"\$\$(.+?)\$\$", t, re.S)]
    rest = re.sub(r"\$\$.+?\$\$", lambda m: " " * len(m.group(0)), t, flags=re.S)
    out += [("inline", m.group(1), text.count("\n", 0, m.start()) + 1) for m in re.finditer(INLINE, rest)
            if not re.fullmatch(r"[\d.,\s]+", m.group(1))]
    loose = len(re.findall(r"(?<!\\)\$", re.sub(INLINE, " ", rest)))
    return sorted(out, key=lambda x: x[2]), loose


def cmd_formulas(a):
    text = read(a.file)
    forms, loose = find_formulas(text)
    try:
        import latex_omml as lo
    except Exception:
        lo = None
    try:
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.mathtext import MathTextParser, math_to_image
        mt = MathTextParser("path")
    except Exception:
        mt = None
        print("note: matplotlib not installed; no drawing check")
    if a.png:
        Path(a.png).mkdir(parents=True, exist_ok=True)
    errors = warns = 0
    lines = text.splitlines()
    for n, (kind, tex, ln) in enumerate(forms, 1):
        probs = []
        if tex.count("{") - tex.count("\\{") != tex.count("}") - tex.count("\\}"):
            probs.append(("ERROR", "unbalanced braces"))
        if len(re.findall(r"\\left\b", tex)) != len(re.findall(r"\\right\b", tex)):
            probs.append(("ERROR", "\\left without \\right"))
        bare = re.sub(r"\\[{}()]|\\(left|right)\s*[()\[\]]", "", tex)
        if bare.count("(") != bare.count(")"):
            probs.append(("WARN", "unbalanced parentheses (an interval such as [0,1) is fine; otherwise a term is cut)"))
        uni = sorted({c for c in tex if c in UNI_MATH})
        if uni:
            probs.append(("WARN", f"Unicode instead of a LaTeX command: {''.join(uni)}"))
        if re.search(r"\\begin\{", tex):
            probs.append(("WARN", "environment (align, cases, matrix): fine for pandoc, not for the built-in Word converter"))
        if lo:
            try:
                lo.latex_to_mathml(tex)
            except Exception as e:
                probs.append(("WARN", f"built-in Word converter cannot take it ({e}); export with pandoc"))
        if mt:
            try:
                mt.parse(f"${tex.strip()}$")
                if a.png:
                    math_to_image(f"${tex.strip()}$", str(Path(a.png) / f"formula-{n:02d}-L{ln}.png"), dpi=170)
            except Exception as e:
                msg = str(e).strip().splitlines()
                probs.append(("WARN", f"matplotlib cannot draw it: {msg[-1][:90] if msg else e}"))
        if kind == "block":
            near = "\n".join(lines[max(0, ln - 3): ln + tex.count("\n") + 4]).lower()
            if not re.search(r"\b(where|onde|em que|with|sendo)\b", near):
                probs.append(("WARN", "display formula with no 'where' defining its symbols nearby"))
            # the location may sit before a pair of formulas: look up to 12 lines back, never past a heading
            start = max(0, ln - 13)
            for k in range(ln - 2, start - 1, -1):
                if 0 <= k < len(lines) and lines[k].lstrip().startswith("#"):
                    start = k + 1
                    break
            near_loc = "\n".join(lines[start: ln + tex.count("\n") + 4]).lower()
            if not re.search(r"eq\.|equation\s*\(?\d|equa[çc][ãa]o\s*\(?\d|\(\d+\.?\d*\)|\b(1[5-9]|20)\d\d\b|our model|modelagem nossa", near_loc):
                probs.append(("WARN", "display formula with no source location (author, year, eq. no.) nor 'our model'"))
        errors += sum(p[0] == "ERROR" for p in probs)
        warns += sum(p[0] == "WARN" for p in probs)
        print(f"{'ERROR' if any(p[0] == 'ERROR' for p in probs) else 'warn ' if probs else 'ok   '} #{n:02d} L{ln:<5} {kind:<6} {tex.strip()[:80]}")
        for lvl, msg in probs:
            print(f"        {lvl}: {msg}")
    if loose:
        errors += 1
        print(f"ERROR {loose} unpaired $ delimiter(s)")
    outside = re.sub(r"\$\$.+?\$\$|\$[^$\n]+\$|```.*?```|`[^`\n]*`", " ", text, flags=re.S)
    for ln, line in enumerate(outside.splitlines(), 1):
        hits = re.findall(r"\S*[ᵢⱼₖₙₓ₀-₉⁰-⁹⁻]\S*|[A-Za-z]\s*\([^)]{1,15}\)\s*=\s*[−\-]?\s*\S+", line)
        hits = [h for h in hits if re.search(r"[ᵢⱼₖₙₓ₀-₉⁰-⁹⁻−=]", h)]
        if hits and not line.lstrip().startswith(("|", "#")):
            warns += 1
            print(f"warn  L{ln:<5} formula outside LaTeX (Unicode or plain text): {', '.join(dict.fromkeys(hits))[:110]}")
    print(f"--- {len(forms)} formulas · {errors} ERROR · {warns} warning(s)" + (f" · PNGs in {a.png} (open and compare with the source)" if a.png and forms else ""))
    sys.exit(1 if errors else 0)


# ─────────────── figures ───────────────
def _sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def _inside(p, name):
    """A path as recorded in the trace: relative to the run when inside it, absolute otherwise."""
    f = Path(name)
    f = (f if f.is_absolute() else p / f if (p / f).exists() or not f.exists() else f).resolve()
    return f, (f.relative_to(p.resolve()).as_posix() if f.is_relative_to(p.resolve()) else f.as_posix())


def cmd_trace(a):
    """Run the script that makes a figure or a table and record, by hash, the script, the data it read and
    the files it wrote. The gate then knows whether a figure still comes from that code and that data."""
    p = run_dir(a.tag)
    script, sname = _inside(p, a.script)
    if not script.is_file():
        sys.exit(f"ERROR: script not found: {script}")
    data = [_inside(p, x) for x in a.data or []]
    lost = [n for f, n in data if not f.is_file()]
    if lost:
        sys.exit("ERROR: data file(s) not found: " + ", ".join(lost))
    before = {n: _sha(f) for f, n in data}
    started = time.time()
    try:
        r = subprocess.run([sys.executable, str(script), *(a.args or [])], cwd=p, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=a.timeout, env={**os.environ, "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"})
    except subprocess.TimeoutExpired:
        sys.exit(f"ERROR: the script ran past {a.timeout} s; nothing recorded")
    if r.returncode:
        sys.exit(f"ERROR: the script failed, nothing recorded\n{r.stderr[-1500:]}")
    outs = [_inside(p, x) for x in a.out]
    stale = [n for f, n in outs if not f.is_file() or f.stat().st_mtime < started - 2]
    if stale:
        sys.exit("ERROR: not written by this run of the script: " + ", ".join(stale))
    if any(_sha(f) != before[n] for f, n in data):
        sys.exit("ERROR: the script changed its own input data; keep the data as received and write to another file")
    tf = p / "temp" / "trace.json"
    log = json.loads(read(tf)) if tf.exists() else {}
    for f, n in outs:
        log[n] = {"sha256": _sha(f), "script": sname, "script_sha256": _sha(script), "data": before, "args": a.args or [],
                  "at": now(), "python": sys.version.split()[0]}
    write(tf, json.dumps(log, ensure_ascii=False, indent=1))
    if r.stdout.strip():
        cf = p / "temp" / "calculations.md"
        write(cf, (read(cf).rstrip() + "\n\n" if cf.exists() else "# Calculations\n\n")
              + f"## {sname} · {now()}\n```\n{r.stdout.strip()[:6000]}\n```\n")
    print(f"traced: {', '.join(n for _, n in outs)} ← {sname}" + (f" + {', '.join(before)}" if before else " (no data file declared)"))


IMG = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?[^)]*\)|<img\b[^>]*?\bsrc=[\"']([^\"']+)[\"'][^>]*>", re.I)


def check_figures(text, rep, p):
    """Every image in the report is either traced to code and data that have not changed since, or carries
    a citation in its caption (the alt text, its own line or the next paragraph line)."""
    from urllib.parse import unquote
    tf = p / "temp" / "trace.json"
    log, bad, n = json.loads(read(tf)) if tf.exists() else {}, [], 0
    lines = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S).splitlines()
    for i, line in enumerate(lines):
        for m in IMG.finditer(line):
            n += 1
            src = unquote(m.group(2) or m.group(3))
            after = next((x for x in lines[i + 1:i + 3] if x.strip()), "")
            cited = bool(re.search(r"(?<![\w\]!])\[(?:s?\d+)(?:\s*,\s*s?\d+)*\](?!\()", (m.group(1) or "") + " " + IMG.sub(" ", line) + " " + after))
            if re.match(r"(?i)https?:|data:", src):
                if not cited:
                    bad.append(f"{src[:60]}: no source in the caption")
                continue
            f = next((c for c in ((rep.parent / src).resolve(), (p / src).resolve()) if c.is_file()), None)
            if f is None:
                bad.append(f"{src}: file not found")
                continue
            t = log.get(_inside(p, str(f))[1])
            if t is None:
                if not cited:
                    bad.append(f"{src}: neither traced to a script (`trace`) nor credited to a source")
                continue
            if _sha(f) != t["sha256"]:
                bad.append(f"{src}: changed after it was traced")
            for name, h in [(t["script"], t["script_sha256"]), *t["data"].items()]:
                g = _inside(p, name)[0]
                if not g.is_file() or _sha(g) != h:
                    bad.append(f"{src}: {name} {'changed' if g.is_file() else 'is gone'} since the figure was made")
    return n, bad


# ─────────────── gate ───────────────
# TODO/TBD only in capitals: case-insensitive, the Portuguese word "todo" ("all") was flagged as a leak
LEAK = re.compile(r"\[s\d+|\[scope:|\bTODO\b|\bTBD\b|(?i:draft\.md|findings\.json|decomposition\.json|self-critique|prolixity control|"
                  # chatbot traces (Wikipedia's guide, 2026): internal citation markup and tracking parameters
                  r"contentReference\[oaicite|oaicite:\d+|oai_citation|\bciteturn\d|\bturn\d+(?:search|view|news)\d+|【\d+[†:]|"
                  r"utm_source=(?:chatgpt\.com|openai|copilot\.com)|referrer=grok\.com)")


def cmd_gate(a):
    p = run_dir(a.tag)
    d = load_run(p)
    rep = Path(a.file) if a.file else p / "report.md"
    checks = []

    def ok(name, passed, detail=""):
        checks.append({"check": name, "passed": passed, "detail": detail})

    if not rep.exists():
        ok("report-exists", False, str(rep))
        return close_gate(p, d, checks)
    text = read(rep)
    ok("report-exists", True, str(rep))
    dec = json.loads(read(p / "decomposition.json")) if (p / "decomposition.json").exists() else {}
    def secn(s):  # case, dashes and "&" / "and" / "e" do not count: "Lore & Narrative" = "lore and narrative"
        return " ".join(w for w in norm(re.sub(r"^#+\s*", "", s)).split() if w not in ("and", "e", "y", "et"))
    heads = [secn(x) for x in re.findall(r"^#{1,3}\s+(.+)$", text, re.M)]
    missing = [s for s in dec.get("required_sections", []) if not any(secn(s) in h for h in heads)]
    ok("required-sections", not missing, "missing: " + "; ".join(missing) if missing else f"{len(dec.get('required_sections', []))} present")
    body = re.split(r"^##\s+.*(?:refer|bibliograph|sources|works cited).*$", text, flags=re.M | re.I)[0]
    words = len(re.findall(r"\w+", re.sub(r"\$\$.*?\$\$", " ", body, flags=re.S)))
    rng = dec.get("words")
    ok("length", (rng[0] * 0.8 <= words <= rng[1] * 1.2) if rng else True,
       f"{words} words" + (f" (range {rng[0]}-{rng[1]}, ±20%)" if rng else ""))
    draft = p / "draft.md"
    if draft.exists():
        r = check_cites(draft, p / "sources")
        ok("no-dangling-citations", not r["dangling"], f"{len(r['dangling'])} dangling")
        ok("quotes-have-sources", not r["quotes_without_source"], f"{len(r['quotes_without_source'])} without source")
        need = r["for_checker"] > 0 and d.get("level") != "light"
        ok("checker-ran", (not need) or (p / "temp" / "citecheck-verdict.json").exists(),
           f"{r['for_checker']} sampled pair(s)")
    else:
        ok("no-dangling-citations", False, "draft.md missing: the check runs on the draft with [sNN]")
    # a bracket glued to a letter or digit is not a citation: "Nachlass 5[71]"
    used = {int(x) for m in re.findall(r"(?<![\w\]])\[(\d+(?:\s*,\s*\d+)*)\]", body) for x in m.split(",")}
    refblock = text[len(body):]
    defined = {int(x) for x in re.findall(r"^(\d+)\.\s", refblock, re.M)}
    ok("bibliography", used == defined, f"cited without entry: {sorted(used - defined)} · entries never cited: {sorted(defined - used)}")
    entries = re.findall(r"^\d+\..*$", refblock, re.M)
    dirty = [e.split(".")[0] for e in entries if DIRTY_REF.search(e)]
    ok("clean-bibliography", not dirty, f"entries with a placeholder or process trace: {', '.join(dirty)}" if dirty else "clean")
    dois = {}
    for e in entries:
        m = re.search(r"10\.\d{4,9}/\S+", e)
        if m:
            dois.setdefault(m.group(0).rstrip(".").lower(), []).append(e.split(".")[0])
    dup = [" = ".join(v) for v in dois.values() if len(v) > 1]
    ok("no-duplicate-entries", not dup, "same DOI in: " + "; ".join(dup) if dup else "no repeated DOI")
    leaks = sorted(set(m.group(0) for m in LEAK.finditer(text)))
    ok("no-process-leaks", not leaks, ", ".join(leaks))
    if (p / "sources").exists():
        bad = untraceable_numbers(body, p / "sources", p / "temp" / "calculations.md")
        ok("numbers-traceable", not bad, (f"{len(bad)} number(s) in no source note and not in temp/calculations.md: "
                                          + ", ".join(bad[:12])) if bad else "every number has an origin")
    if (p / "sources").exists():
        # multilingual by rule: the topic's language of origin among the sources, and a minimum number of
        # languages by level (lens 5 of sweep.md)
        langs = {}
        for s in load_sources(p / "sources").values():
            lg = str(s["fm"].get("language") or s["fm"].get("idioma") or "").strip().lower()[:2]
            if lg:
                langs[lg] = langs.get(lg, 0) + 1
        need = {"light": 1, "standard": 2, "deep": 3}.get(d.get("level"), 2)
        origin = str(dec.get("origin_language") or "").lower()[:2]
        missing = bool(origin) and origin not in langs
        ok("source-languages", len(langs) >= need and not missing,
           f"{len(langs)} language(s) {dict(sorted(langs.items(), key=lambda x: -x[1]))} (minimum {need} at {d.get('level')})"
           + (f" · MISSING the topic's language of origin ({origin})" if missing else
              (f" · origin {origin} present" if origin else " · declare origin_language in decomposition.json")))
    n_fig, bad = check_figures(text, rep, p)
    ok("figures-traceable", not bad, "; ".join(bad[:6]) if bad else f"{n_fig} figure(s)")
    blk = p / "temp" / "blocked.json"
    if blk.exists():
        n_blk = len(json.loads(read(blk)))
        ok("blocked-listed", True, f"{n_blk} blocked URL(s): list them in the report for the user (research.py blocked)")
    r = subprocess.run([sys.executable, str(Path(__file__)), "formulas", str(rep)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    ok("formulas", r.returncode == 0, (r.stdout.strip().splitlines() or ["?"])[-1])
    r = subprocess.run([sys.executable, str(Path(__file__)), "doi", str(rep)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=900)
    retr = [l for l in r.stdout.splitlines() if "RETRACTED" in l]
    missing_dois = [l for l in r.stdout.splitlines() if l.startswith("NOT FOUND")]
    ok("retractions", bool(not retr or re.search(r"retract", body, re.I)), f"{len(retr)} retracted source(s) cited")
    ok("dois-exist", not missing_dois, f"{len(missing_dois)} DOI(s) found nowhere")
    if (p / "sources").exists():
        r = subprocess.run([sys.executable, str(Path(__file__)), "meta", str(p / "sources")], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=900)
        ok("metadata-and-corrections", r.returncode == 0, (r.stdout.strip().splitlines() or ["?"])[-1][:150])
    close_gate(p, d, checks)


NUM = re.compile(r"(?<![\w\[\]/.,])(\d{1,3}(?:[.,  ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(?![\w\]])")


def _num_forms(s):
    """Every reading of a written number, so 7.597 (pt thousands), 7,597 (en thousands), 7597 and
    1,5 / 1.5 all meet their twins in the sources."""
    s = s.replace(" ", "").replace(" ", "")
    out = {s, s.replace(",", "."), re.sub(r"[.,]", "", s)}
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        out.add(re.sub(r"[.,]", "", s))
    return {x.lstrip("0") or "0" for x in out}


def untraceable_numbers(body, sources_dir, calc_file):
    import unicodedata
    # Full-width １９９７ folds under NFKC; Arabic-Indic ١٩٩٧, Persian ۱۹۹۷ and Devanagari १९९७ do not, so every
    # decimal digit of any script is mapped to ASCII by its Unicode value.
    nf = lambda s: "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.category(c) == "Nd"
                           else c for c in unicodedata.normalize("NFKC", s))
    body = nf(body)
    text = re.sub(r"\$\$.*?\$\$|\$[^$\n]+\$", " ", body, flags=re.S)
    text = re.sub(r"^#{1,6}\s.*$", " ", text, flags=re.M)             # headings carry section numbers
    text = re.sub(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]", " ", text)          # citation markers
    text = re.sub(r"https?://\S+|\b10\.\d{4,9}/\S+", " ", text)        # URLs and DOIs
    corpus = " ".join(read(f) for f in Path(sources_dir).glob("*.md"))
    if Path(calc_file).exists():
        corpus += " " + read(calc_file)
    corpus = nf(corpus)
    have = set()
    for m in NUM.finditer(corpus):
        have |= _num_forms(m.group(1))
    for m in re.finditer(r"(?<![\w.,])[.,](\d+)(?!\w)", corpus):  # ".87" (English, no leading zero) = 0,87
        have |= _num_forms("0." + m.group(1))
    bad = []
    for m in NUM.finditer(text):
        raw = m.group(1)
        forms = _num_forms(raw)
        try:
            small = float(raw.replace(",", ".")) <= 12 and "." not in raw and "," not in raw
        except ValueError:
            small = False
        if small or forms & have:
            continue
        bad.append(raw)
    return list(dict.fromkeys(bad))


def close_gate(p, d, checks):
    passed = all(c["passed"] for c in checks)
    for c in checks:
        print(f"{'OK  ' if c['passed'] else 'FAIL'} {c['check']:<24} {c['detail']}")
    print(f"=== GATE: {'PASSED' if passed else 'FAILED'}")
    write(p / "temp" / "gate.json", json.dumps({"at": now(), "passed": passed, "checks": checks}, indent=2))
    d["state"] = "gate-passed" if passed else "blocked-at-gate"
    save_run(p, d)
    sys.exit(0 if passed else 1)


# ─────────────── export ───────────────
PS_PDF = r"""
$ErrorActionPreference = 'Stop'
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try { $d = $w.Documents.Open($env:EXP_DOCX, $false, $true); $d.SaveAs2([ref]$env:EXP_PDF, [ref]17); $d.Close([ref]0) }
finally { $w.Quit() }
"""


def compile_tex(tex_p, engine):
    """Compile a .tex to PDF next to it. Returns (ok, log tail)."""
    name = Path(engine).stem.lower()
    cwd = str(Path(tex_p).parent)
    unicode_only = "% requires: xelatex" in read(tex_p)
    if name == "pdflatex" and unicode_only:
        alt = shutil.which("xelatex") or shutil.which("lualatex")
        if not alt:
            return False, "this document has non-Latin script: install XeLaTeX or LuaLaTeX (pdfLaTeX cannot set it)"
        engine, name = alt, Path(alt).stem.lower()
    if name == "latexmk":
        cmds = [[engine, "-xelatex" if shutil.which("xelatex") else "-lualatex" if shutil.which("lualatex") else "-pdf",
                 "-interaction=nonstopmode", "-halt-on-error", Path(tex_p).name]]
    elif name == "tectonic":
        cmds = [[engine, Path(tex_p).name]]
    else:
        cmds = [[engine, "-interaction=nonstopmode", "-halt-on-error", Path(tex_p).name]] * 2  # twice: references settle
    log = ""
    for c in cmds:
        r = subprocess.run(c, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        log = r.stdout + r.stderr
        if r.returncode:
            return False, log
    return Path(tex_p).with_suffix(".pdf").exists(), log


def cmd_export(a):
    md = Path(a.file).resolve()
    fmts = {f.strip().lower() for f in a.formats.split(",")}
    base = md.with_suffix("")
    text = read(md)
    forms, _ = find_formulas(text)
    fails = []
    r = subprocess.run([sys.executable, str(Path(__file__)), "formulas", str(md)] + (["--png", a.png] if a.png else []),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("[md]   " + (r.stdout.strip().splitlines() or ["?"])[-1])
    if r.returncode:
        print(r.stdout)
        sys.exit("ERROR: a formula has an ERROR in the .md; fix it before exporting.")
    docx_p, pdf_p, tex_p = base.with_suffix(".docx"), base.with_suffix(".pdf"), base.with_suffix(".tex")
    pandoc = shutil.which("pandoc")
    engine = next((shutil.which(e) for e in ("latexmk", "xelatex", "lualatex", "pdflatex", "tectonic") if shutil.which(e)), None)
    if "pdf" in fmts and a.pdf_from == "latex":
        fmts.add("tex")
    if "tex" in fmts:
        import md_tex
        if pandoc and not a.builtin_tex:
            r = subprocess.run([pandoc, str(md), "-s", "-o", str(tex_p), "--from", "markdown+tex_math_dollars+pipe_tables"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            how = "pandoc" if r.returncode == 0 else None
        else:
            how = None
        if not how:
            with open(tex_p, "w", encoding="utf-8", newline="\n") as f:
                f.write(md_tex.convert(text, a.lang or md_tex.guess_lang(text)))
            how = "built-in converter"
        tex = read(tex_p)
        probs = md_tex.check(tex)
        n_math = len(re.findall(r"\\\[", tex)) + len(re.findall(r"\\begin\{(equation|align|gather|multline)\*?\}", tex)) \
            + len(re.findall(r"(?<![\\$])\$(?!\$)[^$\n]+?(?<!\\)\$", tex))
        if probs:
            fails.append("tex: " + "; ".join(probs))
        if n_math < len(forms):
            fails.append(f"tex: {n_math} math block(s) for {len(forms)} formula(s) in the .md")
        print(f"[tex]  {tex_p} · {how} · {n_math} math block(s) for {len(forms)} formula(s) · structure "
              + ("OK" if not probs else "PROBLEMS"))
        if engine and not probs and a.compile_tex:
            ok, log = compile_tex(tex_p, engine)
            print(f"[tex]  compiled with {Path(engine).stem}: {'OK' if ok else 'FAILED'}")
            if not ok:
                fails.append("tex: compile failed: " + log[-300:])
    if "pdf" in fmts and a.pdf_from == "latex":
        if not engine:
            sys.exit("ERROR: --pdf-from latex needs a TeX engine (latexmk, xelatex, lualatex, pdflatex or tectonic)")
        ok, log = compile_tex(tex_p, engine)
        if not ok:
            sys.exit("ERROR: LaTeX compile failed:\n" + log[-800:])
        fmts.discard("pdf")
        print(f"[pdf]  {pdf_p} · from LaTeX ({Path(engine).stem})")
    if fmts & {"docx", "pdf"}:
        if docx_p.exists() and docx_p.stat().st_mtime > md.stat().st_mtime and not a.force:
            sys.exit(f"ERROR: {docx_p.name} is newer than the .md (edited in Word?). Move the edits to the .md, or use --force.")
        if pandoc:
            cmd = [pandoc, str(md), "-o", str(docx_p), "--from", "markdown+tex_math_dollars+pipe_tables"]
            if a.template:
                cmd += ["--reference-doc", a.template]
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode:
                sys.exit(f"ERROR in pandoc: {r.stderr[-500:]}")
            how = "pandoc"
        else:
            import md_docx, latex_omml
            md_docx.render(str(md), str(docx_p), a.template)
            try:
                latex_omml.convert(str(docx_p))
            except FileNotFoundError as e:
                fails.append(f"docx: {e}")
            how = "built-in renderer"
        import docx as _docx
        from docx.oxml.ns import qn
        d = _docx.Document(str(docx_p))
        n_eq = sum(1 for _ in d.element.body.iter(qn("m:oMath")))
        texts = [p.text for p in d.paragraphs] + [p.text for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]
        raw = [t for t in texts if re.search(r"(?<!\\)\$[^$\s][^$]*\$", t)]
        if n_eq < len(forms):
            fails.append(f"docx: {n_eq} native equations for {len(forms)} formulas in the .md")
        if raw:
            fails.append(f"docx: {len(raw)} paragraph(s) with raw LaTeX: {raw[0][:80]}")
        print(f"[docx] {docx_p} · {how} · {n_eq} native Word equation(s) for {len(forms)} formula(s)")
    if "pdf" in fmts:
        made = False
        if os.name == "nt":
            env = dict(os.environ, EXP_DOCX=str(docx_p), EXP_PDF=str(pdf_p))
            r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_PDF], env=env,
                               capture_output=True, text=True, timeout=300)
            made = r.returncode == 0 and pdf_p.exists()
        if not made and shutil.which("soffice"):
            r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(pdf_p.parent), str(docx_p)],
                               capture_output=True, text=True, timeout=300)
            made = pdf_p.exists()
        if not made and pandoc and (shutil.which("xelatex") or shutil.which("lualatex")):
            eng = "xelatex" if shutil.which("xelatex") else "lualatex"
            r = subprocess.run([pandoc, str(md), "-o", str(pdf_p), f"--pdf-engine={eng}"], capture_output=True, text=True)
            made = pdf_p.exists()
        if not made:
            fails.append("pdf: no converter found (Word on Windows, LibreOffice, or pandoc with a LaTeX engine); "
                         "open the .docx and save as PDF")
        else:
            info = ""
            try:
                import pdfplumber
                with pdfplumber.open(str(pdf_p)) as pdf:
                    txt = "\n".join((pg.extract_text() or "") for pg in pdf.pages)
                    info = f" · {len(pdf.pages)} page(s)"
                if re.search(r"\$\$|\\(frac|sum|mathrm|log)\b", txt):
                    fails.append("pdf: raw LaTeX left in the PDF text")
            except ImportError:
                pass
            print(f"[pdf]  {pdf_p}{info}")
            if a.png:
                try:
                    import pypdfium2 as pdfium
                    doc = pdfium.PdfDocument(str(pdf_p))
                    Path(a.png).mkdir(parents=True, exist_ok=True)
                    for i in range(len(doc)):
                        doc[i].render(scale=1.4).to_pil().save(str(Path(a.png) / f"page-{i + 1:02d}.png"))
                    print(f"[pdf]  pages drawn in {a.png}: open the ones with formulas and tables")
                except ImportError:
                    print("[pdf]  install pypdfium2 to draw pages for the visual check")
    for f in fails:
        print(f"FAIL {f}")
    print("=== EXPORT: " + ("FAILED" if fails else "OK"))
    sys.exit(1 if fails else 0)


def main():
    global ARGS_DIR
    ap = argparse.ArgumentParser(description="local engine of the rigorous-research skill")
    ap.add_argument("--dir", help="workspace folder (default ./research or RESEARCH_DIR)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("init", aliases=["iniciar"]); x.add_argument("slug"); x.add_argument("--profile", default="report")
    x.add_argument("--level", choices=list(SEQ), default="standard")
    x.add_argument("--extends", metavar="TAG", help="continue an earlier run: writes temp/earlier.md with its question, open points and notes")
    x.add_argument("--max-sources", type=int, help="ceiling on source notes, checked at step boundaries")
    x.add_argument("--max-notes", type=int, help="ceiling on all notes (sources, temp, leads)"); x.set_defaults(f=cmd_init)
    x = sp.add_parser("step", aliases=["passo"]); x.add_argument("tag"); x.add_argument("id")
    x.add_argument("--status", required=True, choices=["running", "done", "skipped"]); x.add_argument("--note")
    x.add_argument("--force", action="store_true", help="go past a count ceiling (with the user's agreement)"); x.set_defaults(f=cmd_step)
    x = sp.add_parser("stop-gate"); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_stop_gate)
    x = sp.add_parser("pause", aliases=["pausar"]); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_pause)
    x = sp.add_parser("leads", aliases=["pistas"]); x.add_argument("channel", choices=["youtube", "github", "reddit", "hn"])
    x.add_argument("action"); x.add_argument("target", nargs="+"); x.add_argument("--n", type=int, default=5)
    x.add_argument("--lang"); x.add_argument("--tag"); x.add_argument("--max-chars", type=int, default=40000)
    x.set_defaults(f=cmd_leads)
    x = sp.add_parser("gscholar", aliases=["google-academico"]); x.add_argument("query", nargs="+")
    x.add_argument("--since", type=int); x.add_argument("--until", type=int); x.add_argument("--hl", default="pt-BR")
    x.add_argument("--domain", default="com.br"); x.add_argument("--review", action="store_true"); x.set_defaults(f=cmd_gscholar)
    x = sp.add_parser("resolve", aliases=["resolver"]); x.add_argument("titles", nargs="*"); x.add_argument("--file")
    x.set_defaults(f=cmd_resolve)
    x = sp.add_parser("resume", aliases=["retomar"]); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_resume)
    x = sp.add_parser("scholar", aliases=["academico"]); x.add_argument("query"); x.add_argument("--n", type=int, default=8)
    x.add_argument("--since", type=int); x.add_argument("--lang"); x.add_argument("--type")
    x.add_argument("--sources", "-s", default="literature",
                   help="comma list of sources or scopes: literature (default), books, trials, filings, data, all")
    x.add_argument("--json", action="store_true")
    x.add_argument("--order", choices=["relevance", "citations"], default="relevance"); x.set_defaults(f=cmd_scholar)
    x = sp.add_parser("sources", aliases=["fontes"]); x.set_defaults(f=cmd_sources)
    x = sp.add_parser("fulltext", aliases=["texto-integral"]); x.add_argument("inputs", nargs="+", help="DOIs, notes or a sources/ folder")
    x.add_argument("--min-chars", type=int, default=6000); x.add_argument("--update-notes", action="store_true")
    x.set_defaults(f=cmd_fulltext)
    x = sp.add_parser("fetch", aliases=["ler"]); x.add_argument("url"); x.add_argument("--tag")
    x.add_argument("--max-chars", type=int, default=40000); x.add_argument("--quiet", action="store_true")
    x.add_argument("--js", action="store_true", help="render a public JavaScript page in a headless browser (needs playwright)")
    x.set_defaults(f=cmd_fetch)
    x = sp.add_parser("crawl", aliases=["rastrear"], help="optional, off by default: many pages of one public site through Firecrawl")
    x.add_argument("url"); x.add_argument("--tag"); x.add_argument("--limit", type=int, default=25, help="pages to read (default 25)")
    x.add_argument("--depth", type=int, help="link depth from the first page")
    x.add_argument("--include", action="append", help="regex on the URL path; repeatable")
    x.add_argument("--exclude", action="append", help="regex on the URL path; repeatable")
    x.add_argument("--map", action="store_true", help="only list the site's addresses"); x.add_argument("--search", help="with --map: order by relevance to this")
    x.add_argument("--max-wait", type=int, default=900, help="seconds before the crawl is cancelled")
    x.add_argument("--dry-run", action="store_true", help="show the request and send nothing"); x.set_defaults(f=cmd_crawl)
    x = sp.add_parser("bio", aliases=["biomed"], help="trials, notices, preprints, drugs, cancer variants, disease genes")
    x.add_argument("what", choices=["trial", "paper", "preprint", "cite", "drug", "variant", "disease", "related"])
    x.add_argument("target", nargs="+", help='NCT number, DOI, PMID or name; for cite, a title or "journal|year|volume|page|author"')
    x.add_argument("--n", type=int, default=20); x.add_argument("--tag", help="also save the answer in the run"); x.set_defaults(f=cmd_bio)
    x = sp.add_parser("trace", aliases=["rastro"], help="run a script and tie its figures to the code and data behind them")
    x.add_argument("tag"); x.add_argument("script"); x.add_argument("--data", nargs="*"); x.add_argument("--out", nargs="+", required=True)
    x.add_argument("--args", nargs="*"); x.add_argument("--timeout", type=int, default=600); x.set_defaults(f=cmd_trace)
    x = sp.add_parser("read", aliases=["ler-arquivo"]); x.add_argument("files", nargs="+"); x.set_defaults(f=cmd_read)
    x = sp.add_parser("blocked", aliases=["bloqueios"]); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_blocked)
    x = sp.add_parser("vault", aliases=["acervo"])
    x.add_argument("action", choices=["sync", "search", "claims", "show", "copy", "status", "enrich", "hubs", "backlinks",
                                      "similar", "dedup", "lint", "stats", "export", "import"])
    x.add_argument("args", nargs="*"); x.add_argument("--n", type=int, default=15); x.add_argument("--tier"); x.add_argument("--status")
    x.add_argument("--doi"); x.add_argument("--ranked", action="store_true"); x.add_argument("--id", help="new note id for copy, e.g. s31")
    x.set_defaults(f=cmd_vault)
    x = sp.add_parser("mcp"); x.set_defaults(f=cmd_mcp)
    x = sp.add_parser("serve"); x.add_argument("--port", type=int, default=8080); x.add_argument("--open", action="store_true")
    x.set_defaults(f=cmd_serve)
    x = sp.add_parser("report", aliases=["relatorio"]); x.add_argument("tag", nargs="?"); x.set_defaults(f=cmd_report)
    x = sp.add_parser("doi"); x.add_argument("inputs", nargs="+"); x.set_defaults(f=cmd_doi)
    x = sp.add_parser("independence", aliases=["independencia"]); x.add_argument("folder"); x.set_defaults(f=cmd_independence)
    x = sp.add_parser("meta", aliases=["metadados"]); x.add_argument("folder"); x.set_defaults(f=cmd_meta)
    x = sp.add_parser("cites", aliases=["citacoes"]); x.add_argument("draft"); x.add_argument("folder")
    x.add_argument("--all", action="store_true"); x.set_defaults(f=cmd_cites)
    x = sp.add_parser("number", aliases=["numerar"]); x.add_argument("draft"); x.add_argument("folder"); x.add_argument("--out", required=True)
    x.add_argument("--refs-title", default="References"); x.set_defaults(f=cmd_number)
    x = sp.add_parser("formulas"); x.add_argument("file"); x.add_argument("--png"); x.set_defaults(f=cmd_formulas)
    x = sp.add_parser("gate", aliases=["portao"]); x.add_argument("tag"); x.add_argument("--file"); x.set_defaults(f=cmd_gate)
    x = sp.add_parser("export", aliases=["exportar"]); x.add_argument("file")
    x.add_argument("--formats", default="md,docx,pdf,tex", help="any of md, docx, pdf, tex")
    x.add_argument("--pdf-from", choices=["auto", "latex"], default="auto",
                   help="auto: Word, then LibreOffice, then pandoc; latex: compile the .tex with your TeX engine")
    x.add_argument("--compile-tex", action="store_true", help="also compile the .tex when a TeX engine exists (a check)")
    x.add_argument("--builtin-tex", action="store_true", help="use the built-in Markdown→LaTeX converter even with pandoc")
    x.add_argument("--lang", help="document language for LaTeX: pt, en, en-GB (default: guessed)")
    x.add_argument("--template"); x.add_argument("--png")
    x.add_argument("--force", action="store_true"); x.set_defaults(f=cmd_export)
    a = ap.parse_args()
    ARGS_DIR = a.dir
    a.f(a)


if __name__ == "__main__":
    main()
