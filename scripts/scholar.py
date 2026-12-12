#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scholar.py · every scholarly source behind one query, one shape, one deduplicated list

Each provider returns records of the same shape; `search()` runs the chosen providers in
parallel through net.py (shared cache, per-host rate limit, safety checks), merges records
that are the same work (DOI first, then normalised title + year) and keeps, per merged work,
the highest citation count, the longest abstract and the list of providers that found it.

Keys are optional except where a provider has no anonymous access; a provider without its
key is skipped with a note, never faked. Sources that refuse automated access, or have no
search API, are listed by `sources()` so the gap is visible instead of silent.
"""
import html, re, sys, unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

import net

E = os.environ.get


def rec(**k):
    base = {"title": "", "authors": [], "year": None, "doi": "", "venue": "", "work_type": "paper",
            "cites": None, "oa_url": "", "abstract": "", "url": "", "retracted": False, "lang": "",
            "provider": "", "also_in": []}
    base.update({a: b for a, b in k.items() if b is not None})
    base["doi"] = net.clean_doi(base["doi"]) if base["doi"] else ""
    try:
        base["year"] = int(str(base["year"])[:4]) if base["year"] else None
    except ValueError:
        base["year"] = None
    base["title"] = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(base["title"] or "")))).strip()
    base["abstract"] = re.sub(r"\s+", " ", html.unescape(str(base["abstract"] or ""))).strip()
    base["authors"] = [html.unescape(str(a)).strip() for a in (base["authors"] or []) if a]
    return base


def first(x, default=""):
    if isinstance(x, list):
        return x[0] if x else default
    return x if x is not None else default


def dollar(x):
    """OpenAIRE's XML-as-JSON: {'$': 'text'} or a list of them."""
    if isinstance(x, list):
        x = x[0] if x else ""
    if isinstance(x, dict):
        return x.get("$", "")
    return x or ""


# ─────────────── literature ───────────────
def p_openalex(q, n, o):
    flt = []
    if o.get("since"):
        flt.append(f"from_publication_date:{o['since']}-01-01")
    if o.get("lang"):
        flt.append(f"language:{o['lang']}")
    if o.get("type"):
        flt.append(f"type:{o['type']}")
    prm = {"per_page": n, "select": "doi,display_name,publication_year,cited_by_count,is_retracted,open_access,"
                                    "primary_location,type,authorships,abstract_inverted_index,language,id"}
    if o.get("order") == "citations":
        flt.append("title_and_abstract.search:" + q.replace(",", " "))
        prm["sort"] = "cited_by_count:desc"
    else:
        prm["search"] = q
    if flt:
        prm["filter"] = ",".join(flt)
    if E("OPENALEX_API_KEY"):
        prm["api_key"] = E("OPENALEX_API_KEY")
    elif net.contact_email():
        prm["mailto"] = net.contact_email()
    d, st = net.get_json("https://api.openalex.org/works", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for w in d.get("results", []):
        inv = w.get("abstract_inverted_index") or {}
        ab = " ".join(t for t, _ in sorted(((t, p) for t, ps in inv.items() for p in ps), key=lambda x: x[1]))
        src = ((w.get("primary_location") or {}).get("source") or {})
        out.append(rec(title=w.get("display_name"), year=w.get("publication_year"), doi=w.get("doi") or "",
                       authors=[(a.get("author") or {}).get("display_name", "") for a in w.get("authorships") or []],
                       venue=src.get("display_name", ""), cites=w.get("cited_by_count"),
                       oa_url=(w.get("open_access") or {}).get("oa_url") or "", abstract=ab,
                       url=w.get("id", ""), retracted=bool(w.get("is_retracted")), lang=w.get("language") or "",
                       work_type="book" if w.get("type") in ("book", "book-chapter") else "paper"))
    return out


def p_crossref(q, n, o):
    prm = {"query.bibliographic": q, "rows": n,
           "select": "DOI,title,issued,container-title,author,is-referenced-by-count,type,abstract,URL",
           "filter": "type:journal-article,type:book,type:book-chapter,type:proceedings-article,type:posted-content,type:monograph"
                     + (f",from-pub-date:{o['since']}" if o.get("since") else "")}
    if o.get("order") == "citations":
        prm.update(sort="is-referenced-by-count", order="desc")
    if net.contact_email():
        prm["mailto"] = net.contact_email()
    d, st = net.get_json("https://api.crossref.org/works", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for it in d["message"]["items"]:
        if re.search(r"\.supp|\.s\d+$", it.get("DOI", ""), re.I):
            continue
        y = ((it.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        out.append(rec(title=first(it.get("title")), year=y, doi=it.get("DOI"),
                       authors=[" ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("name", "")
                                for a in it.get("author") or []],
                       venue=first(it.get("container-title")), cites=it.get("is-referenced-by-count"),
                       abstract=re.sub(r"<[^>]+>", " ", it.get("abstract") or ""), url=it.get("URL", ""),
                       lang=it.get("language", ""),
                       work_type="book" if it.get("type") in ("book", "book-chapter", "monograph") else
                       "preprint" if it.get("type") == "posted-content" else "paper"))
    return out


def p_semanticscholar(q, n, o):
    h = {"x-api-key": E("S2_API_KEY")} if E("S2_API_KEY") else None
    prm = {"query": q, "limit": n, "fields": "title,year,authors,venue,externalIds,citationCount,openAccessPdf,abstract,url"}
    if o.get("since"):
        prm["year"] = f"{o['since']}-"
    d, st = net.get_json("https://api.semanticscholar.org/graph/v1/paper/search", prm, headers=h)
    if not d:
        raise RuntimeError(f"{st}{' (anonymous pool is shared and often full: set S2_API_KEY)' if st == 429 else ''}")
    return [rec(title=p.get("title"), year=p.get("year"), doi=(p.get("externalIds") or {}).get("DOI", ""),
                authors=[a.get("name", "") for a in p.get("authors") or []], venue=p.get("venue", ""),
                cites=p.get("citationCount"), oa_url=(p.get("openAccessPdf") or {}).get("url", "") or "",
                abstract=p.get("abstract") or "", url=p.get("url", "")) for p in d.get("data", [])]


def p_europepmc(q, n, o):
    query = q + (f" AND PUB_YEAR:[{o['since']} TO 3000]" if o.get("since") else "")
    d, st = net.get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                         {"query": query, "format": "json", "pageSize": n, "resultType": "core"})
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("resultList", {}).get("result", []):
        pmc = x.get("pmcid")
        out.append(rec(title=x.get("title"), year=x.get("pubYear"), doi=x.get("doi", ""),
                       authors=[a.strip() for a in (x.get("authorString") or "").rstrip(".").split(",") if a.strip()],
                       venue=x.get("journalTitle") or (x.get("bookOrReportDetails") or {}).get("publisher", ""),
                       cites=x.get("citedByCount"), abstract=re.sub(r"<[^>]+>", " ", x.get("abstractText") or ""),
                       oa_url=f"https://europepmc.org/article/PMC/{pmc}" if pmc and x.get("isOpenAccess") == "Y" else "",
                       url=f"https://europepmc.org/article/{x.get('source')}/{x.get('id')}",
                       work_type="preprint" if x.get("source") == "PPR" else "paper"))
    return out


def p_pubmed(q, n, o):
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    extra = {"tool": "rigorous-research"}
    if net.contact_email():
        extra["email"] = net.contact_email()
    if E("NCBI_API_KEY"):
        extra["api_key"] = E("NCBI_API_KEY")
    term = q + (f" AND {o['since']}:3000[dp]" if o.get("since") else "")
    d, st = net.get_json(base + "esearch.fcgi", {"db": "pubmed", "term": term, "retmode": "json", "retmax": n, **extra})
    if not d:
        raise RuntimeError(st)
    ids = d.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []
    s, st = net.get_json(base + "esummary.fcgi", {"db": "pubmed", "id": ",".join(ids), "retmode": "json", **extra})
    if not s:
        raise RuntimeError(st)
    out = []
    for i in ids:
        w = s.get("result", {}).get(i) or {}
        doi = next((x["value"] for x in w.get("articleids", []) if x.get("idtype") == "doi"), "")
        pmc = next((x["value"] for x in w.get("articleids", []) if x.get("idtype") == "pmc"), "")
        out.append(rec(title=w.get("title"), year=(w.get("pubdate") or "")[:4], doi=doi,
                       authors=[a.get("name", "") for a in w.get("authors", [])], venue=w.get("fulljournalname", ""),
                       url=f"https://pubmed.ncbi.nlm.nih.gov/{i}/",
                       oa_url=f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/" if pmc else "",
                       retracted="Retracted Publication" in (w.get("pubtype") or [])))
    return out


ATOM = "{http://www.w3.org/2005/Atom}"


def p_arxiv(q, n, o):
    words = [w for w in re.findall(r"[\w\-]+", q) if len(w) > 1]
    sq = " AND ".join(f"all:{w}" for w in words) or q
    r = net.get("http://export.arxiv.org/api/query", {"search_query": sq, "max_results": n,
                                                     **({"sortBy": "relevance"})})
    if not r.ok:
        raise RuntimeError(r.status)
    root = ET.fromstring(r.text.encode("utf-8"))
    out = []
    for e in root.findall(ATOM + "entry"):
        aid = (e.findtext(ATOM + "id") or "").rsplit("/abs/", 1)[-1]
        doi = e.findtext("{http://arxiv.org/schemas/atom}doi") or ""
        out.append(rec(title=e.findtext(ATOM + "title"), year=(e.findtext(ATOM + "published") or "")[:4], doi=doi,
                       authors=[a.findtext(ATOM + "name") or "" for a in e.findall(ATOM + "author")],
                       venue="arXiv", abstract=(e.findtext(ATOM + "summary") or "").strip(),
                       url=f"https://arxiv.org/abs/{aid}", oa_url=f"https://arxiv.org/pdf/{aid}", work_type="preprint"))
    return out


def p_core(q, n, o):
    h = {"Authorization": f"Bearer {E('CORE_API_KEY')}"} if E("CORE_API_KEY") else None
    query = q + (f" AND yearPublished>={o['since']}" if o.get("since") else "")
    d, st = net.get_json("https://api.core.ac.uk/v3/search/works", {"q": query, "limit": n}, headers=h)
    if not d:
        raise RuntimeError(st)
    return [rec(title=x.get("title"), year=x.get("yearPublished"), doi=x.get("doi") or "",
                authors=[a.get("name", "") for a in x.get("authors") or []], venue=x.get("publisher") or "",
                cites=x.get("citationCount"), abstract=x.get("abstract") or "", oa_url=x.get("downloadUrl") or "",
                url=f"https://core.ac.uk/works/{x.get('id')}") for x in d.get("results", [])]


def p_doaj(q, n, o):
    import urllib.parse
    query = q + (f" AND bibjson.year:>={o['since']}" if o.get("since") else "")
    d, st = net.get_json("https://doaj.org/api/search/articles/" + urllib.parse.quote(query), {"pageSize": n})
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("results", []):
        b = x.get("bibjson", {})
        doi = next((i.get("id") for i in b.get("identifier", []) if i.get("type", "").lower() == "doi"), "")
        ft = next((l.get("url") for l in b.get("link", []) if l.get("type") == "fulltext"), "")
        out.append(rec(title=b.get("title"), year=b.get("year"), doi=doi or "",
                       authors=[a.get("name", "") for a in b.get("author", [])], venue=(b.get("journal") or {}).get("title", ""),
                       abstract=b.get("abstract") or "", oa_url=ft or "", url=ft or "",
                       lang=",".join((b.get("journal") or {}).get("language", []))))
    return out


def p_hal(q, n, o):
    prm = {"q": q, "wt": "json", "rows": n,
           "fl": "title_s,authFullName_s,producedDateY_i,doiId_s,uri_s,docType_s,fileMain_s,journalTitle_s,abstract_s,language_s"}
    if o.get("since"):
        prm["fq"] = f"producedDateY_i:[{o['since']} TO *]"
    d, st = net.get_json("https://api.archives-ouvertes.fr/search/", prm)
    if not d:
        raise RuntimeError(st)
    return [rec(title=first(x.get("title_s")), year=x.get("producedDateY_i"), doi=x.get("doiId_s", ""),
                authors=x.get("authFullName_s", []), venue=x.get("journalTitle_s", ""), abstract=first(x.get("abstract_s")),
                oa_url=x.get("fileMain_s", ""), url=x.get("uri_s", ""), lang=first(x.get("language_s")),
                work_type={"OUV": "book", "COUV": "book", "THESE": "thesis", "THESES": "thesis"}.get(x.get("docType_s"), "paper"))
            for x in d.get("response", {}).get("docs", [])]


def p_openaire(q, n, o):
    prm = {"keywords": q, "format": "json", "size": n}
    if o.get("since"):
        prm["fromDateAccepted"] = f"{o['since']}-01-01"
    d, st = net.get_json("https://api.openaire.eu/search/publications", prm)
    if not d:
        raise RuntimeError(st)
    res = ((d.get("response") or {}).get("results") or {}).get("result") or []
    out = []
    for x in res if isinstance(res, list) else [res]:
        r_ = (((x.get("metadata") or {}).get("oaf:entity") or {}).get("oaf:result") or {})
        pids = r_.get("pid") or []
        pids = pids if isinstance(pids, list) else [pids]
        doi = next((p.get("$") for p in pids if isinstance(p, dict) and p.get("@classid") == "doi"), "")
        cr = r_.get("creator") or []
        cr = cr if isinstance(cr, list) else [cr]
        ttl = r_.get("title")
        ttl = next((t for t in (ttl if isinstance(ttl, list) else [ttl]) if isinstance(t, dict)
                    and t.get("@classid") == "main title"), ttl)
        out.append(rec(title=dollar(ttl), year=dollar(r_.get("dateofacceptance"))[:4], doi=doi or "",
                       authors=[dollar(c) for c in cr], venue=dollar((r_.get("journal") or {})),
                       abstract=dollar(r_.get("description"))[:3000],
                       oa_url="" if "OPEN" not in str((r_.get("bestaccessright") or {}).get("@classid", "")) else "",
                       url=f"https://explore.openaire.eu/search/publication?pid={doi}" if doi else ""))
    return out


def p_datacite(q, n, o):
    prm = {"query": q, "page[size]": n}
    if o.get("since"):
        prm["query"] = f"({q}) AND publicationYear:[{o['since']} TO *]"
    d, st = net.get_json("https://api.datacite.org/dois", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("data", []):
        a = x.get("attributes", {})
        gen = ((a.get("types") or {}).get("resourceTypeGeneral") or "").lower()
        out.append(rec(title=first([t.get("title") for t in a.get("titles", [])]), year=a.get("publicationYear"),
                       doi=a.get("doi", ""), authors=[c.get("name", "") for c in a.get("creators", [])],
                       venue=a.get("publisher") if isinstance(a.get("publisher"), str) else (a.get("publisher") or {}).get("name", ""),
                       abstract=first([dd.get("description") for dd in a.get("descriptions", [])]) or "",
                       url=a.get("url", ""), cites=a.get("citationCount"),
                       work_type="data" if gen in ("dataset", "software") else "thesis" if "dissertation" in gen else
                       "preprint" if gen == "preprint" else "paper"))
    return out


def p_zenodo(q, n, o):
    prm = {"q": q, "size": n}
    if o.get("since"):
        prm["q"] = f"({q}) AND publication_date:[{o['since']}-01-01 TO *]"
    d, st = net.get_json("https://zenodo.org/api/records", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("hits", {}).get("hits", []):
        m = x.get("metadata", {})
        out.append(rec(title=m.get("title"), year=(m.get("publication_date") or "")[:4], doi=x.get("doi", ""),
                       authors=[c.get("name", "") for c in m.get("creators", [])], venue="Zenodo",
                       abstract=re.sub(r"<[^>]+>", " ", m.get("description") or "")[:3000],
                       url=(x.get("links") or {}).get("self_html", ""), oa_url=(x.get("links") or {}).get("self_html", "")
                       if (m.get("access_right") == "open") else "",
                       work_type="data" if (m.get("resource_type") or {}).get("type") in ("dataset", "software") else "paper"))
    return out


def _xml_any(el, *names):
    for nm in names:
        for ch in el.iter():
            if ch.tag.split("}")[-1] == nm:
                t = "".join(ch.itertext()).strip()
                if t:
                    return t
    return ""


def p_jstage(q, n, o):
    prm = {"service": 3, "text": q, "count": n}
    if o.get("since"):
        prm["pubyearfrom"] = o["since"]
    r = net.get("https://api.jstage.jst.go.jp/searchapi/do", prm)
    if not r.ok:
        raise RuntimeError(r.status)
    root = ET.fromstring(r.text.encode("utf-8"))
    out = []
    for e in [c for c in root.iter() if c.tag.split("}")[-1] == "entry"]:
        def sub(nm):
            return next((c for c in e if c.tag.split("}")[-1] == nm), None)
        at = sub("article_title")
        title = (_xml_any(at, "en") or _xml_any(at, "ja")) if at is not None else ""
        au = sub("author")
        names = []
        if au is not None:
            lang = next((c for c in au if c.tag.split("}")[-1] in ("en", "ja")), None)
            names = [("".join(nn.itertext())).strip() for nn in (lang if lang is not None else au).iter()
                     if nn.tag.split("}")[-1] == "name"]
        link = sub("article_link")
        mt = sub("material_title")
        out.append(rec(title=title, year=_xml_any(e, "pubyear"), doi=_xml_any(e, "doi"), authors=names,
                       venue=(_xml_any(mt, "en") or _xml_any(mt, "ja")) if mt is not None else "",
                       url=(_xml_any(link, "en") or _xml_any(link, "ja")) if link is not None else "", lang="ja"))
    return out


def p_cinii(q, n, o):
    prm = {"q": q, "format": "json", "count": n}
    if E("CINII_APPID"):
        prm["appid"] = E("CINII_APPID")
    if o.get("since"):
        prm["from"] = o["since"]
    d, st = net.get_json("https://cir.nii.ac.jp/opensearch/all", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("items", []):
        ids = x.get("dc:identifier") or []
        ids = ids if isinstance(ids, list) else [ids]
        doi = next((i.get("@value") for i in ids if isinstance(i, dict) and "DOI" in str(i.get("@type", ""))), "")
        cr = x.get("dc:creator") or []
        out.append(rec(title=x.get("title"), year=str(x.get("prism:publicationDate") or "")[:4], doi=doi or "",
                       authors=cr if isinstance(cr, list) else [cr], venue=x.get("prism:publicationName", ""),
                       url=(x.get("link") or {}).get("@id", "") if isinstance(x.get("link"), dict) else x.get("@id", ""),
                       lang="ja", work_type="book" if "Book" in str(x.get("dc:type", "")) else "paper"))
    return out


def p_inspire(q, n, o):
    prm = {"q": q + (f" and date>{o['since']}" if o.get("since") else ""), "size": n,
           "fields": "titles,dois,authors.full_name,publication_info,earliest_date,citation_count,abstracts,arxiv_eprints"}
    d, st = net.get_json("https://inspirehep.net/api/literature", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("hits", {}).get("hits", []):
        m = x.get("metadata", {})
        ax = first([a.get("value") for a in m.get("arxiv_eprints", [])])
        out.append(rec(title=first([t.get("title") for t in m.get("titles", [])]), year=(m.get("earliest_date") or "")[:4],
                       doi=first([dd.get("value") for dd in m.get("dois", [])]), cites=m.get("citation_count"),
                       authors=[a.get("full_name", "") for a in m.get("authors", [])],
                       venue=first([p.get("journal_title") for p in m.get("publication_info", []) if p.get("journal_title")]),
                       abstract=first([a.get("value") for a in m.get("abstracts", [])]),
                       oa_url=f"https://arxiv.org/pdf/{ax}" if ax else "", url=f"https://inspirehep.net/literature/{x.get('id')}"))
    return out


def p_eric(q, n, o):
    query = q + (f" publicationdateyear:{o['since']}-2100" if False else "")
    d, st = net.get_json("https://api.ies.ed.gov/eric/", {"search": query, "rows": n, "format": "json",
                         "fields": "id,title,author,publicationdateyear,source,description,peerreviewed,e_fulltextauth,url"})
    if not d:
        raise RuntimeError(st)
    out = []
    for x in d.get("response", {}).get("docs", []):
        if o.get("since") and x.get("publicationdateyear") and int(x["publicationdateyear"]) < int(o["since"]):
            continue
        ft = f"https://files.eric.ed.gov/fulltext/{x['id']}.pdf" if x.get("e_fulltextauth") == "T" else ""
        out.append(rec(title=x.get("title"), year=x.get("publicationdateyear"), authors=x.get("author", []),
                       venue=x.get("source", ""), abstract=x.get("description", ""), oa_url=ft,
                       url=f"https://eric.ed.gov/?id={x.get('id')}"))
    return out


def p_ads(q, n, o):
    if not E("ADS_API_KEY"):
        raise RuntimeError("needs ADS_API_KEY (free at ui.adsabs.harvard.edu)")
    d, st = net.get_json("https://api.adsabs.harvard.edu/v1/search/query",
                         {"q": q + (f" year:{o['since']}-3000" if o.get("since") else ""), "rows": n,
                          "fl": "title,author,year,doi,bibcode,citation_count,pub,abstract"},
                         headers={"Authorization": f"Bearer {E('ADS_API_KEY')}"})
    if not d:
        raise RuntimeError(st)
    return [rec(title=first(x.get("title")), year=x.get("year"), doi=first(x.get("doi")), authors=x.get("author", []),
                venue=x.get("pub", ""), cites=x.get("citation_count"), abstract=x.get("abstract", ""),
                url=f"https://ui.adsabs.harvard.edu/abs/{x.get('bibcode')}") for x in d.get("response", {}).get("docs", [])]


def _dspace(base, label):
    def p(q, n, o):
        d, st = net.get_json(f"{base}/rest/search", {"query": q, "expand": "metadata", "limit": n},
                             headers={"Accept": "application/json"})
        if not d:
            raise RuntimeError(f"{st} ({label} refuses some networks; open {base} in a browser)")
        out = []
        for it in d if isinstance(d, list) else []:
            md = {}
            for m in it.get("metadata", []):
                md.setdefault(m.get("key"), []).append(m.get("value"))
            doi = first([v for v in md.get("oapen.identifier.doi", []) + md.get("dc.identifier", []) if str(v).startswith("10.")])
            out.append(rec(title=first(md.get("dc.title")), year=first(md.get("dc.date.issued"))[:4],
                           doi=doi or "", authors=md.get("dc.contributor.author", []) + md.get("dc.contributor.editor", []),
                           venue=first(md.get("publisher.name") or md.get("oapen.relation.isPublishedBy_publisher.name")),
                           abstract=first(md.get("dc.description.abstract")), lang=first(md.get("dc.language")),
                           url=first(md.get("dc.identifier.uri")) or f"{base}/handle/{it.get('handle')}",
                           oa_url=first(md.get("dc.identifier.uri")), work_type="book"))
        return out
    return p


# ─────────────── specialist records (not literature) ───────────────
def p_clinicaltrials(q, n, o):
    d, st = net.get_json("https://clinicaltrials.gov/api/v2/studies", {"query.term": q, "pageSize": n})
    if not d:
        raise RuntimeError(st)
    out = []
    for s in d.get("studies", []):
        ps = s.get("protocolSection", {})
        idm, stm = ps.get("identificationModule", {}), ps.get("statusModule", {})
        nct = idm.get("nctId", "")
        out.append(rec(title=idm.get("briefTitle"), year=(stm.get("startDateStruct") or {}).get("date", "")[:4],
                       venue=f"ClinicalTrials.gov · {stm.get('overallStatus', '')}",
                       authors=[(ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor", {}).get("name", "")],
                       abstract=(ps.get("descriptionModule") or {}).get("briefSummary", ""),
                       url=f"https://clinicaltrials.gov/study/{nct}", work_type="trial"))
    return out


def p_sec(q, n, o):
    if not net.contact_email():
        raise RuntimeError("SEC asks every client to declare a contact: set RESEARCH_CONTACT_EMAIL")
    prm = {"q": q}
    if o.get("since"):
        prm.update(dateRange="custom", startdt=f"{o['since']}-01-01")
    d, st = net.get_json("https://efts.sec.gov/LATEST/search-index", prm)
    if not d:
        raise RuntimeError(st)
    out = []
    for h in d.get("hits", {}).get("hits", [])[:n]:
        s = h.get("_source", {})
        adsh, _, fname = h.get("_id", "").partition(":")
        cik = first(s.get("ciks"), "").lstrip("0")
        out.append(rec(title=f"{s.get('form', '')} · {first(s.get('display_names'))}", year=(s.get("file_date") or "")[:4],
                       venue="SEC EDGAR", authors=s.get("display_names", []),
                       url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{fname}" if cik else "",
                       work_type="filing"))
    return out


def p_fred(q, n, o):
    if not E("FRED_API_KEY"):
        raise RuntimeError("needs FRED_API_KEY (free at fred.stlouisfed.org)")
    d, st = net.get_json("https://api.stlouisfed.org/fred/series/search",
                         {"search_text": q, "file_type": "json", "limit": n, "api_key": E("FRED_API_KEY")}, cache=True)
    if not d:
        raise RuntimeError(st)
    return [rec(title=x.get("title"), year=(x.get("observation_start") or "")[:4],
                venue=f"FRED · {x.get('frequency', '')} · {x.get('units', '')} · {x.get('observation_start')} to {x.get('observation_end')}",
                url=f"https://fred.stlouisfed.org/series/{x.get('id')}", work_type="data series") for x in d.get("seriess", [])]


# ─────────────── registry ───────────────
# name: (function, scope, covers, key)
PROVIDERS = {
    "openalex": (p_openalex, "literature", "~250M works, every field, books and theses; the default outside STEM", "optional OPENALEX_API_KEY"),
    "crossref": (p_crossref, "literature", "the DOI registry: authoritative metadata, the newest registrations", "none"),
    "semanticscholar": (p_semanticscholar, "literature", "200M+ papers, citation graph, OA PDFs", "optional S2_API_KEY (anonymous pool is often full)"),
    "europepmc": (p_europepmc, "literature", "life sciences, PubMed + PMC + preprints, full text", "none"),
    "pubmed": (p_pubmed, "literature", "biomedicine, retraction flags", "optional NCBI_API_KEY"),
    "arxiv": (p_arxiv, "literature", "physics, mathematics, computing, quantitative fields (preprints)", "none"),
    "core": (p_core, "literature", "largest open-access full-text aggregator", "optional CORE_API_KEY"),
    "doaj": (p_doaj, "literature", "articles in fully open-access journals, every language (includes SciELO journals)", "none"),
    "hal": (p_hal, "literature", "French open archive: papers, theses, books, deposited full text", "none"),
    "openaire": (p_openaire, "literature", "European research graph: repositories, projects", "none"),
    "datacite": (p_datacite, "literature", "DOIs outside Crossref: datasets, theses, repository deposits", "none"),
    "zenodo": (p_zenodo, "literature", "open deposits: papers, data, software", "none"),
    "jstage": (p_jstage, "literature", "Japanese journals (J-STAGE)", "none"),
    "cinii": (p_cinii, "literature", "Japanese papers, books and theses (CiNii Research)", "optional CINII_APPID"),
    "inspire": (p_inspire, "literature", "high-energy physics and astrophysics", "none"),
    "eric": (p_eric, "literature", "education research, with open full text where authorised", "none"),
    "ads": (p_ads, "literature", "astronomy and astrophysics (NASA ADS)", "ADS_API_KEY (free)"),
    "doab": (_dspace("https://directory.doabooks.org", "DOAB"), "books", "peer-reviewed open-access books", "none, but refuses some networks"),
    "oapen": (_dspace("https://library.oapen.org", "OAPEN"), "books", "open-access academic books, full text", "none, but refuses some networks"),
    "clinicaltrials": (p_clinicaltrials, "trials", "registered clinical studies, including unpublished ones", "none"),
    "sec": (p_sec, "filings", "SEC EDGAR full-text search of company filings", "RESEARCH_CONTACT_EMAIL (SEC policy)"),
    "fred": (p_fred, "data", "Federal Reserve economic series", "FRED_API_KEY (free)"),
}

# Listed so the gap is visible: no usable public search API, or automated access refused.
GAPS = {
    "repec": "RePEc / IDEAS has no search API; its DOI-bearing series are found through OpenAlex and Crossref",
    "scielo": "SciELO search blocks automated clients; SciELO journals come through DOAJ and OpenAlex",
    "philpapers": "PhilPapers refuses automated access; philosophy comes through OpenAlex, Crossref and CORE",
    "google-scholar": "no API, and its terms forbid scraping; use OpenAlex and Semantic Scholar",
    "biorxiv/medrxiv": "no keyword search API; their preprints come through Europe PMC and OpenAlex",
}

SCOPES = {"literature": [k for k, v in PROVIDERS.items() if v[1] == "literature"],
          "papers": [k for k, v in PROVIDERS.items() if v[1] == "literature"],
          "books": ["openalex", "crossref", "doab", "oapen", "hal", "cinii"],
          "trials": ["clinicaltrials", "europepmc", "pubmed"],
          "filings": ["sec"], "data": ["fred", "datacite", "zenodo"],
          "all": list(PROVIDERS)}


def norm_title(t):
    t = "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9぀-ヿ一-鿿]+", " ", t).strip()


def merge(records):
    out, by_doi, by_title = [], {}, {}
    for r in records:
        k_doi = r["doi"] or None
        k_t = (norm_title(r["title"])[:90], r["year"]) if r["title"] else None
        hit = (by_doi.get(k_doi) if k_doi else None) or (by_title.get(k_t) if k_t else None)
        if hit is None and k_t:  # a year apart is still the same work (online-first vs print)
            for dy in (-1, 1):
                hit = by_title.get((k_t[0], (k_t[1] or 0) + dy)) if k_t[1] else None
                if hit:
                    break
        if hit is None:
            r = dict(r)
            out.append(r)
            if k_doi:
                by_doi[k_doi] = r
            if k_t:
                by_title[k_t] = r
            continue
        hit["also_in"] = sorted(set(hit["also_in"] + [r["provider"]]) - {hit["provider"]})
        for f in ("doi", "venue", "oa_url", "url", "lang", "year"):
            if not hit.get(f) and r.get(f):
                hit[f] = r[f]
        if (r.get("cites") or 0) > (hit.get("cites") or 0):
            hit["cites"] = r["cites"]
        if len(r.get("abstract") or "") > len(hit.get("abstract") or ""):
            hit["abstract"] = r["abstract"]
        if len(r.get("authors") or []) > len(hit.get("authors") or []):
            hit["authors"] = r["authors"]
        hit["retracted"] = hit["retracted"] or r["retracted"]
        if hit["doi"] and hit["doi"] not in by_doi:
            by_doi[hit["doi"]] = hit
    return out


def search(query, sources="literature", n=10, **opts):
    names = []
    for part in (sources or "literature").split(","):
        part = part.strip().lower()
        names += SCOPES.get(part, [part])
    names = [x for x in dict.fromkeys(names) if x]
    unknown = [x for x in names if x not in PROVIDERS]
    names = [x for x in names if x in PROVIDERS]
    report, allrec = {}, []
    with ThreadPoolExecutor(max_workers=min(10, max(1, len(names)))) as ex:
        futs = {ex.submit(PROVIDERS[nm][0], query, n, opts): nm for nm in names}
        for f in as_completed(futs):
            nm = futs[f]
            try:
                rs = f.result()
                for r in rs:
                    r["provider"] = nm
                allrec += rs
                report[nm] = f"{len(rs)}"
            except Exception as e:
                report[nm] = f"skipped: {str(e)[:110]}"
    for u in unknown:
        report[u] = "unknown source (see `research.py sources`)" if u not in GAPS else "gap: " + GAPS[u]
    order = {nm: i for i, nm in enumerate(names)}
    allrec.sort(key=lambda r: order.get(r["provider"], 99))
    merged = merge(allrec)
    if opts.get("order") == "citations":
        merged.sort(key=lambda r: -(r.get("cites") or 0))
    return merged, report


def sources():
    lines = ["source           scope        key                                   covers"]
    for k, (_, scope, covers, key) in PROVIDERS.items():
        lines.append(f"{k:<16} {scope:<12} {key[:37]:<37} {covers}")
    lines.append("\nlisted as gaps (no usable API or automated access refused):")
    lines += [f"  {k:<16} {v}" for k, v in GAPS.items()]
    lines.append("\nscopes: " + " · ".join(f"{k} ({len(v)})" for k, v in SCOPES.items()))
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(sources())
