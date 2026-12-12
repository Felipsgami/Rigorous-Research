#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
oa.py · legal open-access full text for a paper you could otherwise only cite by its abstract

A closed paper usually enters a run as an abstract, and the text then cites it as though it
had been read. Given a DOI, this module walks the legal open copies, best first, and keeps
the first one that clears two bars (more text than you had, and at least `min_chars`):

  1. Europe PMC full text (JATS XML: real sections, no PDF column bleed), when the paper is in
     the open-access subset;
  2. every location OpenAlex knows (publisher OA, PubMed Central, repositories, arXiv), PDF
     before landing page, version of record before accepted manuscript before preprint;
  3. Unpaywall's locations, when RESEARCH_CONTACT_EMAIL is set (their terms require a real
     address; no placeholder is ever sent);
  4. CORE's hosted full text.

Only legally open copies are read. Shadow libraries are refused by net.safe_url, and nothing
here bypasses a paywall, a login or a block.

Every substitution is disclosed: the text is saved with a banner and frontmatter that name the
URL it actually came from, its version and licence, and `body_is_not_from_source: true`.
"""
import datetime, os, re
from pathlib import Path

import net

VERSION_RANK = {"publishedVersion": 0, "acceptedVersion": 1, "submittedVersion": 2, None: 3, "": 3}


def _candidates_openalex(doi):
    d, _ = net.get_json(f"https://api.openalex.org/works/https://doi.org/{doi}",
                        {"select": "doi,display_name,locations,best_oa_location,ids,is_retracted",
                         **({"mailto": net.contact_email()} if net.contact_email() else {})})
    if not d:
        return [], {}
    out = []
    for loc in d.get("locations") or []:
        if not loc.get("is_oa"):
            continue
        src = (loc.get("source") or {}).get("display_name") or "repository"
        for kind, url in (("pdf", loc.get("pdf_url")), ("landing", loc.get("landing_page_url"))):
            if url and "doi.org/" not in url:
                out.append({"url": url, "kind": kind, "version": loc.get("version"), "license": loc.get("license"),
                            "via": f"OpenAlex · {src}"})
    return out, d


def _candidates_unpaywall(doi):
    if not net.contact_email():
        return []
    d, _ = net.get_json(f"https://api.unpaywall.org/v2/{doi}", {"email": net.contact_email()})
    out = []
    for loc in (d or {}).get("oa_locations") or []:
        for kind, url in (("pdf", loc.get("url_for_pdf")), ("landing", loc.get("url_for_landing_page"))):
            if url:
                out.append({"url": url, "kind": kind, "version": loc.get("version"), "license": loc.get("license"),
                            "via": f"Unpaywall · {loc.get('host_type', '')} {loc.get('repository_institution') or ''}".strip()})
    return out


def _europepmc(doi):
    d, _ = net.get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                        {"query": f'DOI:"{doi}"', "format": "json", "resultType": "lite"})
    res = ((d or {}).get("resultList") or {}).get("result") or []
    hit = next((r for r in res if r.get("pmcid") and r.get("isOpenAccess") == "Y"), None)
    if not hit:
        return None
    pmc = hit["pmcid"]
    r = net.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML")
    if not r.ok or "<article" not in r.text:
        return None
    try:
        text = net.jats_to_text(r.text)
    except Exception:
        return None
    return {"text": text, "url": f"https://europepmc.org/article/PMC/{pmc}", "version": "publishedVersion",
            "license": "see Europe PMC record", "via": "Europe PMC · open-access subset (JATS)"}


def _core(doi):
    key = os.environ.get("CORE_API_KEY", "").strip()
    h = {"Authorization": f"Bearer {key}"} if key else None
    d, _ = net.get_json("https://api.core.ac.uk/v3/search/works", {"q": f'doi:"{doi}"', "limit": 3}, headers=h)
    for x in (d or {}).get("results") or []:
        if net.clean_doi(x.get("doi") or "") != doi:
            continue
        if x.get("fullText") and len(x["fullText"]) > 2000:
            return {"text": x["fullText"], "url": f"https://core.ac.uk/works/{x.get('id')}", "version": None,
                    "license": "see CORE record", "via": "CORE · hosted full text"}
        if x.get("downloadUrl"):
            return {"url": x["downloadUrl"], "kind": "pdf", "version": None, "license": None, "via": "CORE · download"}
    return None


def _read_candidate(c, log):
    """Fetch one candidate URL; return plain text or ''."""
    try:
        r = net.get(c["url"], binary=True, timeout=45)
    except net.Refused as e:
        log.append(f"refused {c['url']}: {e}")
        return ""
    if not r.ok:
        log.append(f"{r.status} {c['url']}")
        return ""
    data = r.content
    if data[:5] == b"%PDF-" or "pdf" in (r.ctype or ""):
        t = net.pdf_to_text(data)
        if t is None:
            log.append(f"pdf without a text library {c['url']} (pip install pdfplumber)")
            return ""
        return t or ""
    try:
        h = net.html_to_text(data.decode("utf-8", errors="replace"))
    except Exception:
        return ""
    if h.get("pdf") and c.get("kind") == "landing" and not c.get("_followed"):
        nxt = dict(c, url=h["pdf"], kind="pdf", _followed=True)
        t = _read_candidate(nxt, log)
        if t:
            c["url"] = h["pdf"]
            return t
    return h["text"]


def recover(doi, have_chars=0, min_chars=6000, max_attempts=6, prefer_published=True):
    """Return dict(text, url, via, version, license, attempts) for the best legal open copy, or
    dict(text='', attempts=[...]) when none clears the bars."""
    doi = net.clean_doi(doi)
    log, bar = [], max(min_chars, have_chars + 1)
    epmc = _europepmc(doi)
    if epmc and len(epmc["text"]) >= bar:
        epmc["attempts"] = ["Europe PMC JATS ok"]
        return epmc
    cands, meta = _candidates_openalex(doi)
    cands += _candidates_unpaywall(doi)
    if prefer_published:
        cands.sort(key=lambda c: (VERSION_RANK.get(c.get("version"), 3), 0 if c["kind"] == "pdf" else 1))
    seen, tried = set(), 0
    for c in cands:
        if c["url"] in seen or tried >= max_attempts:
            continue
        seen.add(c["url"])
        tried += 1
        t = _read_candidate(c, log)
        if len(t) >= bar:
            return {"text": t, "url": c["url"], "via": c["via"], "version": c.get("version"),
                    "license": c.get("license"), "attempts": log + [f"ok {c['url']}"]}
        if t:
            log.append(f"too short ({len(t)} chars) {c['url']}")
    core = _core(doi)
    if core:
        t = core.get("text") or _read_candidate(core, log)
        if len(t) >= bar:
            return {"text": t, "url": core["url"], "via": core["via"], "version": core.get("version"),
                    "license": core.get("license"), "attempts": log + ["ok CORE"]}
    if epmc and epmc["text"]:
        log.append(f"Europe PMC text shorter than the bar ({len(epmc['text'])} chars)")
    return {"text": "", "attempts": log or ["no open-access location known"],
            "title": (meta or {}).get("display_name", "")}


def save(doi, res, library, source_url="", rescued=False):
    """Write the recovered text with its disclosure to <library>/<doi-slug>.md and return the path."""
    slug = re.sub(r"[^a-z0-9]+", "-", doi.lower()).strip("-")[:90]
    path = Path(library) / f"{slug}.md"
    version = res.get("version") or "unknown"
    warn = "" if version == "publishedVersion" else (
        "\n> Not the version of record: check every direct quotation and number against the published paper "
        "before it reaches a report.")
    fm = "\n".join([
        "---", f"doi: {doi}", f"source: {source_url or 'https://doi.org/' + doi}", f"oa_url: {res['url']}",
        f"oa_source: {res['via']}", f"oa_version: {version}", f"oa_license: {res.get('license') or 'unknown'}",
        f"oa_recovery_kind: {'rescued' if rescued else 'substituted'}", "body_is_not_from_source: true",
        f"chars: {len(res['text'])}", f"retrieved: {datetime.date.today().isoformat()}", "---", ""])
    banner = (f"> **Open-access copy.** The text below was read from {res['url']} ({res['via']}, {version}), "
              f"not from {source_url or 'the publisher page'}." + (" Nothing was read from the source URL." if rescued else "")
              + warn + "\n\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(fm + banner + net.fence(res["text"], res["url"]) + "\n")
    return path
