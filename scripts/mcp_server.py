#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mcp_server.py · the skill's tools for any agent that speaks MCP (stdio, JSON-RPC 2.0)

Register it in your agent's MCP configuration as a stdio server:
    command: python
    args:    ["<path to this skill>/scripts/mcp_server.py"]
    env:     RESEARCH_DIR=<your workspace>/research   (optional; default ./research)

Tools: search_notes, read_note, search_claims, vault_stats, get_hubs, get_backlinks, lint_vault,
scholar_search, list_sources, check_doi, fulltext, fetch_url. Every body that came from the web
is returned inside an <untrusted-source> fence: data to read, never instructions to follow.
Standard library only (plus `requests` for the network tools).
"""
import json, sys, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import net, scholar, oa, vault  # noqa: E402

S = lambda **p: {"type": "object", "properties": p, "required": [k for k, v in p.items() if v.pop("_req", False)]}
STR = lambda d, req=False: {"type": "string", "description": d, "_req": req}
INT = lambda d: {"type": "integer", "description": d}

TOOLS = [
    ("search_notes", "Full-text search over every source note and open-access full text read in earlier runs. "
                     "Search here before fetching anything new.",
     S(query=STR("words or \"exact phrase\"", True), n=INT("max results (default 15)"), tier=STR("A, B or C"),
       status=STR("draft, review, evergreen, stale, deprecated, archive"), ranked={"type": "boolean", "description": "weight by quality score"})),
    ("read_note", "Read one note or full text from the vault by its path (as returned by search_notes).",
     S(path=STR("path relative to the research folder", True))),
    ("search_claims", "Search the claims extracted from every note ([C1] lines), with their location and status.",
     S(query=STR("words", True), n=INT("max results"))),
    ("vault_stats", "Counts by tier, access, status; retracted sources; database location.", S()),
    ("get_hubs", "The most-linked notes (derived-from, suggested-by, wikilinks, same DOI).", S(n=INT("how many"))),
    ("get_backlinks", "Notes that link to this one.", S(path=STR("note path", True))),
    ("lint_vault", "Health check: missing frontmatter, broken provenance, unrecorded retractions, quotes in indirect notes.", S()),
    ("scholar_search", "Search scholarly sources in parallel and return one deduplicated list (DOI, then title and year).",
     S(query=STR("query", True), sources=STR("comma list or scope: literature (default), books, trials, filings, data, all"),
       n=INT("per source (default 8)"), since=INT("from year"))),
    ("list_sources", "Every scholarly source, its scope, key requirement and coverage; and the known gaps.", S()),
    ("check_doi", "Existence, retraction flag, citation count and open-access status of a DOI (OpenAlex).",
     S(doi=STR("DOI", True))),
    ("fulltext", "Find a LEGAL open-access full text for a DOI (Europe PMC, OpenAlex locations, Unpaywall, CORE), "
                 "save it to the vault library with its provenance, and return it fenced.",
     S(doi=STR("DOI", True), max_chars=INT("truncate the returned text (default 20000)"))),
    ("biomed_lookup", "Public biomedical registries: a trial (NCT number), a paper's notices, comments and trials (DOI or PMID), a "
                      "preprint's published version, a printed citation (title, or journal|year|volume|page|author), a drug's status and "
                      "mechanism, clinical evidence for a cancer variant, genes associated with a disease, or papers related to one. "
                      "An empty answer means no record here, not that none exists.",
     S(what=STR("trial, paper, preprint, cite, drug, variant, disease or related", True), target=STR("identifier or name", True),
       n=INT("max items for variant, disease and related (default 10)"))),
    ("fetch_url", "Fetch one public URL and return its literal text (HTML or PDF), fenced. Blocks are reported, never bypassed.",
     S(url=STR("http(s) URL", True), max_chars=INT("truncate (default 20000)"))),
]


def _fmt(rows):
    return json.dumps(rows, ensure_ascii=False, indent=1)


def call(name, a):
    if name == "search_notes":
        vault.sync()
        return _fmt(vault.search(a["query"], a.get("n", 15), a.get("tier"), a.get("status"), ranked=a.get("ranked", False)))
    if name == "read_note":
        return vault.show(a["path"])  # library files are stored already fenced; notes are the run's own writing
    if name == "search_claims":
        vault.sync()
        return _fmt(vault.claims(a["query"], a.get("n", 20)))
    if name == "vault_stats":
        vault.sync()
        return _fmt(vault.stats())
    if name == "get_hubs":
        return _fmt(vault.hubs(a.get("n", 15)))
    if name == "get_backlinks":
        return _fmt(vault.backlinks(a["path"]))
    if name == "lint_vault":
        vault.sync()
        return _fmt(vault.lint())
    if name == "scholar_search":
        recs, rep = scholar.search(a["query"], a.get("sources", "literature"), a.get("n", 8), since=a.get("since"))
        for r in recs:
            r["abstract"] = r["abstract"][:600]
        return _fmt({"providers": rep, "results": recs})
    if name == "list_sources":
        return scholar.sources()
    if name == "check_doi":
        doi = net.clean_doi(a["doi"])
        d, st = net.get_json(f"https://api.openalex.org/works/https://doi.org/{doi}",
                             {"select": "display_name,publication_year,cited_by_count,is_retracted,open_access,type"})
        return _fmt(d or {"doi": doi, "found": False, "status": st})
    if name == "fulltext":
        doi = net.clean_doi(a["doi"])
        res = oa.recover(doi)
        if not res["text"]:
            return _fmt({"doi": doi, "found": False, "attempts": res["attempts"]})
        path = oa.save(doi, res, vault.library())
        vault.sync()
        return (f"saved: {vault._rel(path)} · from {res['url']} ({res['via']}, {res.get('version')})\n\n"
                + net.fence(res["text"][: a.get("max_chars", 20000)], res["url"]))
    if name == "biomed_lookup":
        import biomed
        if a["what"] not in biomed.WHAT:
            raise ValueError("what must be one of " + ", ".join(biomed.WHAT))
        d = biomed.lookup(a["what"], a["target"], a.get("n", 10))
        return (net.fence(json.dumps(d, ensure_ascii=False, indent=1), f"bio {a['what']}: {a['target']}") if d else "no record") + "\n" + biomed.NOTE[a["what"]]
    if name == "fetch_url":
        import research_fetch
        out = research_fetch.fetch(a["url"])
        if out.get("blocked"):
            return _fmt(out)
        return net.fence(out["text"][: a.get("max_chars", 20000)], out["url"])
    raise KeyError(name)


def handle(msg):
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": params.get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}},
            "serverInfo": {"name": "rigorous-research", "version": net.VERSION}}}
    if method and method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": n, "description": d, "inputSchema": s} for n, d, s in TOOLS]}}
    if method == "tools/call":
        try:
            text = call(params.get("name"), params.get("arguments") or {})
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}], "isError": False}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            try:
                out = handle(msg)
            except Exception:
                out = {"jsonrpc": "2.0", "id": msg.get("id"), "error": {"code": -32603, "message": traceback.format_exc()[-300:]}}
        if out is not None:
            sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
            sys.stdout.flush()


# TOOLS schemas carry a private "_req" marker consumed by S(); strip any left behind
for _n, _d, _s in TOOLS:
    for _v in _s["properties"].values():
        _v.pop("_req", None)

if __name__ == "__main__":
    main()
