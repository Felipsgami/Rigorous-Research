#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vault.py · the persistent, searchable memory of every source a run has read

Markdown is truth, SQLite is cache. Source notes stay where the runs wrote them
(research/<tag>/sources/*.md) and full texts in research/_library/*.md; the index at
research/vault.db is rebuilt from them by `sync` and can be deleted at any time.

What it gives the next run: full-text search over every note, claim and full text read
before (search the vault before fetching anything new), reuse of a note in a new run,
a lifecycle (draft → review → evergreen, stale → deprecated → archive) kept in the note's own
frontmatter, a link graph (derived-from, suggested-by, [[wikilinks]], same DOI), hubs and
backlinks, a composite quality score with retractions floored to near zero, near-duplicate
detection, a lint pass, and JSON export / markdown import.
"""
import json, math, os, re, sqlite3, shutil, time
from pathlib import Path

import net

STATUSES = ["draft", "review", "evergreen", "stale", "deprecated", "archive"]
TIER_W = {"A": 1.0, "B": 0.6, "C": 0.25}
ACCESS_W = {"full-text": 1.0, "full-text-oa": 1.0, "abstract": 0.5, "indirect": 0.2, "extract": 0.2}


def root():
    return Path(os.environ.get("RESEARCH_DIR") or "research").resolve()


def db_path():
    return Path(os.environ.get("RESEARCH_VAULT") or root() / "vault.db")


def library():
    """Where full texts, pages and documents are saved (RESEARCH_LIBRARY, default <root>/_library)."""
    return Path(os.environ.get("RESEARCH_LIBRARY") or root() / "_library")


# Source notes may be written with Portuguese keys and values; the index reads both.
KEY_ALIAS = {"titulo": "title", "autor": "author", "ano": "year", "veiculo": "venue", "acesso": "access",
             "idioma": "language", "estado-editorial": "editorial-state", "derivado-de": "derived-from",
             "sugerido-por": "suggested-by", "reaproveitado-de": "reused-from", "ciclo": "status", "tipo": "kind"}
VALUE_ALIAS = {"access": {"texto-integral": "full-text", "texto-integral-oa": "full-text-oa", "resumo": "abstract",
                          "indireto": "indirect"},
               "status": {"rascunho": "draft", "revisao": "review", "revisão": "review", "permanente": "evergreen",
                          "velha": "stale", "obsoleta": "deprecated", "arquivo": "archive"}}


def normalise(fm):
    out = {}
    for k, v in fm.items():
        kk = KEY_ALIAS.get(k, k)
        if kk not in out or k == kk:
            out[kk] = v
    for k, table in VALUE_ALIAS.items():
        if out.get(k) in table:
            out[k] = table[out[k]]
    out["_pt"] = any(k in fm for k in ("titulo", "acesso", "autor"))
    return out


def front(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    d = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line)
        if mm:
            d[mm.group(1).strip()] = mm.group(2).strip().strip("\"'")
    return normalise(d), text[m.end():]


def set_front(path, key, value):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        text = f"---\n{key}: {value}\n---\n" + text
    else:
        block = m.group(1)
        if re.search(rf"^{re.escape(key)}:", block, re.M):
            block = re.sub(rf"^{re.escape(key)}:.*$", f"{key}: {value}", block, flags=re.M)
        else:
            block += f"\n{key}: {value}"
        text = f"---\n{block}\n---\n" + text[m.end():]
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


SCHEMA = """
create table if not exists notes(path text primary key, run text, nid text, kind text, title text, author text,
  year int, doi text, url text, tier text, access text, lang text, estate text, status text, mtime real,
  cites int, retracted int, quality real, body text);
create virtual table if not exists notes_fts using fts5(path unindexed, title, author, body, tokenize='unicode61 remove_diacritics 2');
create table if not exists claims(path text, cid text, claim text, location text, status text, level text);
create virtual table if not exists claims_fts using fts5(path unindexed, cid unindexed, claim, tokenize='unicode61 remove_diacritics 2');
create table if not exists links(src text, dst text, kind text);
create table if not exists enrich(doi text primary key, cites int, retracted int, at real);
"""


def connect():
    db_path().parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path())
    con.executescript(SCHEMA)
    return con


def _rel(p):
    try:
        return str(Path(p).resolve().relative_to(root())).replace("\\", "/")
    except ValueError:
        return str(Path(p).resolve()).replace("\\", "/")


def _files():
    base = root()
    for pat in ("*/sources/*.md", "*/fontes/*.md"):
        for p in sorted(base.glob(pat)):
            yield p, "note"
    for lib in dict.fromkeys([library(), base / "_library"]):
        for p in sorted(Path(lib).glob("*.md")):
            yield p, "fulltext"


CLAIM = re.compile(r"^-\s*\[([CA]\d+)\]\s*(.+?)(?:\s*·\s*(p\.[^·]+|§[^·]+|table[^·]+|eq\.[^·]+|[^·]*\d[^·]*))?"
                   r"(?:\s*·\s*status:\s*([\w\- ]+))?(?:\s*·\s*level\s*([^·]+))?\s*$", re.M)


def sync(verbose=False):
    con = connect()
    seen, changed = set(), 0
    known = dict(con.execute("select path, mtime from notes"))
    for p, kind in _files():
        rp = _rel(p)
        seen.add(rp)
        mt = p.stat().st_mtime
        if known.get(rp) == mt:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        fm, body = front(text)
        run = rp.split("/")[0] if kind == "note" else "_library"
        if kind == "note" and (fm.get("type") in ("gaps", "lacunas") or fm.get("kind") in ("gaps", "lacunas")):
            kind = "gaps"
        doi = net.clean_doi(fm.get("doi", "")) if str(fm.get("doi", "")).startswith("10.") else ""
        yr = re.match(r"\d{4}", str(fm.get("year", "")))
        con.execute("delete from notes where path=?", (rp,))
        con.execute("delete from notes_fts where path=?", (rp,))
        con.execute("delete from claims where path=?", (rp,))
        con.execute("delete from claims_fts where path=?", (rp,))
        con.execute("delete from links where src=?", (rp,))
        con.execute("insert into notes(path,run,nid,kind,title,author,year,doi,url,tier,access,lang,estate,status,mtime,body)"
                    " values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (rp, run, fm.get("id", ""), kind, fm.get("title", "") or fm.get("doi", ""), fm.get("author", ""),
                     int(yr.group(0)) if yr else None, doi, fm.get("url", "") or fm.get("oa_url", ""), fm.get("tier", ""),
                     fm.get("access", "full-text-oa" if kind == "fulltext" else ""), fm.get("language", ""),
                     fm.get("editorial-state", ""), fm.get("status", "draft"), mt, body))
        con.execute("insert into notes_fts(path,title,author,body) values(?,?,?,?)",
                    (rp, fm.get("title", ""), fm.get("author", ""), body))
        for m in CLAIM.finditer(body):
            con.execute("insert into claims values(?,?,?,?,?,?)", (rp, m.group(1), m.group(2).strip(), (m.group(3) or "").strip(),
                                                                (m.group(4) or "").strip(), (m.group(5) or "").strip()))
            con.execute("insert into claims_fts(path,cid,claim) values(?,?,?)", (rp, m.group(1), m.group(2).strip()))
        for key in ("derived-from", "suggested-by", "reused-from"):
            for t in re.split(r"[,\s]+", fm.get(key, "")):
                if t:
                    con.execute("insert into links values(?,?,?)", (rp, t, key))
        for t in re.findall(r"\[\[([^\]|#]+)", body):
            con.execute("insert into links values(?,?,?)", (rp, t.strip(), "wikilink"))
        changed += 1
    gone = [p for p in known if p not in seen]
    for p in gone:
        for t in ("notes", "notes_fts", "claims", "claims_fts"):
            con.execute(f"delete from {t} where path=?", (p,))
        con.execute("delete from links where src=?", (p,))
    _score(con)
    con.commit()
    n = con.execute("select count(*) from notes").fetchone()[0]
    return {"indexed": n, "changed": changed, "removed": len(gone), "db": str(db_path())}


def _resolve_targets(con):
    """Map link targets (sNN within the same run, a path, a title) to note paths."""
    rows = con.execute("select path, run, nid, title, doi from notes").fetchall()
    by_run_id = {(r[1], r[2].lower()): r[0] for r in rows if r[2]}
    by_title = {r[3].lower(): r[0] for r in rows if r[3]}
    by_path = {r[0]: r[0] for r in rows}
    out = []
    for src, dst, kind in con.execute("select src,dst,kind from links").fetchall():
        run = src.split("/")[0]
        tgt = by_run_id.get((run, dst.lower())) or by_path.get(dst) or by_title.get(dst.lower())
        out.append((src, tgt, kind, dst))
    by_doi = {}
    for r in rows:
        if r[4]:
            by_doi.setdefault(r[4], []).append(r[0])
    for paths in by_doi.values():
        for a in paths:
            for b in paths:
                if a != b:
                    out.append((a, b, "same-doi", ""))
    return out


def _pagerank(nodes, edges, d=0.85, it=30):
    if not nodes:
        return {}
    pr = {n: 1 / len(nodes) for n in nodes}
    outd = {}
    for a, b in edges:
        outd.setdefault(a, []).append(b)
    for _ in range(it):
        nxt = {n: (1 - d) / len(nodes) for n in nodes}
        for a in nodes:
            tg = outd.get(a)
            if tg:
                for b in tg:
                    nxt[b] += d * pr[a] / len(tg)
            else:
                for b in nodes:
                    nxt[b] += d * pr[a] / len(nodes)
        pr = nxt
    return pr


def _score(con):
    nodes = [r[0] for r in con.execute("select path from notes")]
    edges = [(a, b) for a, b, k, _ in _resolve_targets(con) if b]
    pr = _pagerank(nodes, edges)
    mx = max(pr.values()) if pr else 1
    enr = {r[0]: (r[1], r[2]) for r in con.execute("select doi, cites, retracted from enrich")}
    for path, tier, access, doi, estate in con.execute("select path,tier,access,doi,estate from notes").fetchall():
        cites, retr = enr.get(doi, (None, 0))
        retr = retr or bool(re.search(r"retract|retrat", (estate or "").lower()))
        c = min(1.0, math.log10(1 + cites) / 3) if cites else 0.0
        q = 0.5 * TIER_W.get((tier or "").upper()[:1], 0.4) + 0.15 * ACCESS_W.get(access or "", 0.4) \
            + 0.2 * c + 0.15 * (pr.get(path, 0) / mx if mx else 0)
        q = 0.02 if retr else round(q, 3)
        con.execute("update notes set cites=?, retracted=?, quality=? where path=?", (cites, 1 if retr else 0, q, path))


def enrich(limit=200):
    """Fetch citation counts and retraction flags from OpenAlex for every DOI in the vault."""
    con = connect()
    dois = [r[0] for r in con.execute("select distinct doi from notes where doi!='' and doi not in "
                                      "(select doi from enrich where at > ?)", (time.time() - 7 * 86400,))][:limit]
    n = 0
    for doi in dois:
        d, _ = net.get_json(f"https://api.openalex.org/works/https://doi.org/{doi}", {"select": "cited_by_count,is_retracted"})
        if d:
            con.execute("insert or replace into enrich values(?,?,?,?)",
                        (doi, d.get("cited_by_count"), 1 if d.get("is_retracted") else 0, time.time()))
            n += 1
    _score(con)
    con.commit()
    retracted = [r[0] for r in con.execute("select path from notes where retracted=1")]
    return {"enriched": n, "retracted": retracted}


def _fts_query(q):
    terms = re.findall(r'"[^"]+"|[\w\-]+', q, re.U)
    return " ".join(t if t.startswith('"') else f'"{t}"' for t in terms) or '""'


def search(q, n=20, tier=None, status=None, kind=None, ranked=False, doi=None):
    con = connect()
    sql = ("select n.path, n.title, n.author, n.year, n.tier, n.access, n.status, n.quality, n.doi, n.kind, "
           "snippet(notes_fts, 3, '«', '»', '…', 18), bm25(notes_fts) from notes_fts join notes n on n.path = notes_fts.path "
           "where notes_fts match ?")
    args = [_fts_query(q)]
    for col, val in (("tier", tier), ("status", status), ("kind", kind)):
        if val:
            sql += f" and n.{col} = ?"
            args.append(val)
    if doi:
        sql += " and n.doi = ?"
        args.append(net.clean_doi(doi))
    sql += " order by " + ("(bm25(notes_fts) * (1.5 - coalesce(n.quality,0.4)))" if ranked else "bm25(notes_fts)") + " limit ?"
    args.append(n)
    rows = con.execute(sql, args).fetchall()
    return [dict(zip(["path", "title", "author", "year", "tier", "access", "status", "quality", "doi", "kind", "snippet", "score"], r))
            for r in rows]


def claims(q, n=20):
    con = connect()
    rows = con.execute("select c.path, c.cid, c.claim, c.location, c.status, c.level from claims_fts f join claims c "
                       "on c.path = f.path and c.cid = f.cid where claims_fts match ? order by bm25(claims_fts) limit ?",
                       (_fts_query(q), n)).fetchall()
    return [dict(zip(["path", "cid", "claim", "location", "status", "level"], r)) for r in rows]


def show(path):
    p = (root() / path).resolve()
    if root() not in p.parents or not p.exists():
        raise FileNotFoundError(path)
    text = p.read_text(encoding="utf-8", errors="replace")
    return text


def hubs(n=15):
    con = connect()
    deg = {}
    for a, b, k, _ in _resolve_targets(con):
        if b:
            deg[b] = deg.get(b, 0) + 1
    titles = dict(con.execute("select path, title from notes"))
    return sorted(((v, k, titles.get(k, "")) for k, v in deg.items()), reverse=True)[:n]


def backlinks(path):
    con = connect()
    return sorted({(a, k) for a, b, k, _ in _resolve_targets(con) if b == path})


def copy(path, tag, new_id):
    src = (root() / path).resolve()
    dst_dir = next((root() / tag / d for d in ("sources", "fontes") if (root() / tag / d).exists()), None)
    if not src.exists():
        raise FileNotFoundError(path)
    if dst_dir is None:
        raise FileNotFoundError(f"run {tag} has no sources/ (or fontes/) folder")
    slug = re.sub(r"^[sf]\d+-", "", src.stem)
    dst = dst_dir / f"{new_id}-{slug}.md"
    if dst.exists():
        raise FileExistsError(dst)
    shutil.copyfile(src, dst)
    pt = front(src.read_text(encoding="utf-8", errors="replace"))[0].get("_pt")
    set_front(dst, "id", new_id)
    set_front(dst, "reaproveitado-de" if pt else "reused-from", _rel(src))
    set_front(dst, "ciclo" if pt else "status", "revisao" if pt else "review")
    return dst


def set_status(path, status):
    pt_names = {v: k for k, v in VALUE_ALIAS["status"].items() if k != "revisão"}
    status = VALUE_ALIAS["status"].get(status, status)
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    p = root() / path
    pt = front(p.read_text(encoding="utf-8", errors="replace"))[0].get("_pt")
    set_front(p, "ciclo" if pt else "status", pt_names[status] if pt else status)
    return sync()


def shingles(t, k=5):
    w = re.findall(r"\w+", (t or "").lower())
    return {" ".join(w[i:i + k]) for i in range(max(0, len(w) - k + 1))}


def dedup(threshold=0.7):
    con = connect()
    rows = con.execute("select path, title, doi, year, author, body from notes where kind='note'").fetchall()
    sh = {r[0]: shingles(r[5]) for r in rows}
    out = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a[2] and a[2] == b[2]:
                if (a[3] and b[3] and a[3] != b[3]) or (a[1] and b[1] and a[1].lower()[:40] != b[1].lower()[:40]):
                    out.append(("same DOI, different metadata", a[0], b[0]))
                continue
            A, B = sh[a[0]], sh[b[0]]
            if A and B:
                j = len(A & B) / len(A | B)
                if j >= threshold:
                    out.append((f"near-duplicate text ({j:.2f})", a[0], b[0]))
    return out


def similar(path, n=10):
    """Notes most similar to one note, by TF-IDF cosine over their words. Local, no keys, no
    vector store: enough to find the earlier note on the same study under another title."""
    con = connect()
    rows = con.execute("select path, title, body from notes").fetchall()
    docs = {p: re.findall(r"[^\W\d_]{3,}", f"{t} {b}".lower()) for p, t, b in rows}
    if path not in docs:
        raise FileNotFoundError(path)
    df = {}
    for toks in docs.values():
        for w in set(toks):
            df[w] = df.get(w, 0) + 1
    N = len(docs)

    def vec(toks):
        tf = {}
        for w in toks:
            tf[w] = tf.get(w, 0) + 1
        v = {w: (c / len(toks)) * math.log((1 + N) / (1 + df[w])) for w, c in tf.items()} if toks else {}
        nrm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / nrm for w, x in v.items()}

    q = vec(docs[path])
    titles = {p: t for p, t, _ in rows}
    out = []
    for p, toks in docs.items():
        if p == path:
            continue
        v = vec(toks)
        s = sum(x * v.get(w, 0) for w, x in q.items())
        out.append((round(s, 3), p, titles.get(p, "")))
    return sorted(out, reverse=True)[:n]


REQUIRED = ("id", "title", "tier", "access")


def lint():
    con = connect()
    out = []
    for path, kind, body in con.execute("select path, kind, body from notes").fetchall():
        if kind != "note":
            continue
        fm, _ = front(show(path))
        miss = [k for k in REQUIRED if not fm.get(k)]
        if miss:
            out.append(("missing frontmatter", path, ", ".join(miss)))
        if fm.get("doi") and not str(fm["doi"]).startswith("10."):
            out.append(("doi field holds text", path, fm["doi"][:40]))
        if fm.get("tier") and fm["tier"].upper()[:1] not in "ABC":
            out.append(("unknown tier", path, fm["tier"]))
        if fm.get("status") and fm["status"] not in STATUSES:
            out.append(("unknown status", path, fm["status"]))
        if fm.get("access") == "indirect" and re.search(r"^>\s*\"", body, re.M):
            out.append(("quotation in an indirect note", path, "an indirect reading supports no quotation"))
    for src, tgt, kind, raw in _resolve_targets(con):
        if kind in ("derived-from", "suggested-by") and not tgt:
            out.append((f"broken {kind}", src, raw))
    for path, estate in con.execute("select path, estate from notes where retracted=1").fetchall():
        if not re.search(r"retract|retrat", (estate or "").lower()):
            out.append(("retracted in OpenAlex, not recorded", path, "set editorial-state: retracted"))
    return out


def stats():
    con = connect()
    q = lambda s: con.execute(s).fetchall()
    return {"notes": q("select count(*) from notes where kind='note'")[0][0],
            "fulltexts": q("select count(*) from notes where kind='fulltext'")[0][0],
            "runs": q("select count(distinct run) from notes where kind='note'")[0][0],
            "claims": q("select count(*) from claims")[0][0],
            "by_tier": dict(q("select tier, count(*) from notes where kind='note' group by tier")),
            "by_access": dict(q("select access, count(*) from notes where kind='note' group by access")),
            "by_status": dict(q("select status, count(*) from notes group by status")),
            "retracted": q("select count(*) from notes where retracted=1")[0][0], "db": str(db_path())}


def export_json(out):
    con = connect()
    cols = ["path", "run", "nid", "kind", "title", "author", "year", "doi", "url", "tier", "access", "lang", "estate",
            "status", "cites", "retracted", "quality", "body"]
    rows = [dict(zip(cols, r)) for r in con.execute("select " + ",".join(cols) + " from notes")]
    Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return len(rows)


def import_dir(folder, tag="_imported"):
    """Bring an existing folder of markdown notes into the vault as a pseudo-run."""
    dst = root() / tag / "sources"
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in sorted(Path(folder).rglob("*.md")):
        t = dst / p.name
        if not t.exists():
            shutil.copyfile(p, t)
            n += 1
    sync()
    return n
