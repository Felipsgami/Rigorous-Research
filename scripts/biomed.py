#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
biomed.py · what the public registries say about a trial, a paper, a preprint, a drug, a variant

A paper reports; a registry keeps the record the paper can be compared with. Each function asks
one or two public services and returns a plain dict with the address of every record it used:

  trial(nct)       ClinicalTrials.gov: registered outcomes, enrolment, dates, posted results
  paper(id)        Europe PMC: notices (retraction, erratum, concern), comments, trials behind it
  preprint(doi)    bioRxiv/medRxiv, Crossref, Europe PMC: versions and the published article
  cite(...)        Europe PMC: journal, year, volume, page, author → the one matching record
  drug(name)       ChEMBL and Drugs@FDA: phase, approval, withdrawal, mechanism, warnings
  variant(name)    CIViC: curated clinical evidence for a cancer variant, by level and direction
  disease(name)    Open Targets: genes associated with a disease, with the kind of evidence
  related(id)      PubMed: papers similar to one you already have

All free, none needs a key. Two rules hold throughout: an empty answer is "no record here", never
"does not exist"; and a registry entry supports what the registry says, not what the paper found.
"""
import re
from concurrent.futures import ThreadPoolExecutor

import net

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CTGOV = "https://clinicaltrials.gov/api/v2/studies"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
FDA = "https://api.fda.gov/drug/drugsfda.json"
CIVIC = "https://civicdb.org/api/graphql"
OPENTARGETS = "https://api.platform.opentargets.org/api/v4/graphql"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

NCT = re.compile(r"\bNCT\d{8}\b", re.I)
PREPRINT_DOI = re.compile(r"^10\.(1101|64898)/", re.I)
# Europe PMC's labels for a notice ABOUT the record. The "... of/for" labels mean the reverse (the record
# is itself the notice) and are left out on purpose.
NOTICES = {"retraction in": "retraction", "partial retraction in": "partial retraction", "erratum in": "erratum",
           "expression of concern in": "expression of concern", "corrected and republished in": "corrected and republished",
           "retracted and republished in": "retraction", "republished in": "republished", "update in": "update"}


class Unavailable(Exception):
    """The service did not answer: nothing can be concluded, not even an absence."""


def _get(url, params=None, missing=(404,)):
    d, st = net.get_json(url, params)
    if d is None and st in missing:
        return None
    if d is None:
        raise Unavailable(f"{url.split('/')[2]}: {st}")
    return d


def _graphql(url, query, variables):
    d, st = net.post_json(url, {"query": query, "variables": variables})
    if d is None or (d.get("errors") and not d.get("data")):
        raise Unavailable(f"{url.split('/')[2]}: {st if d is None else d['errors'][0].get('message', 'query refused')}")
    return d.get("data") or {}


def _norm(t):
    return " ".join(re.findall(r"\w+", re.sub(r"<[^>]+>", "", t or "").lower()))


def _quoted(t):
    """A value placed inside a quoted search term cannot close the quotation."""
    return re.sub(r"[\"\\]", " ", str(t or "")).strip()


# ─────────────── trials ───────────────
def _trial(s):
    p = s.get("protocolSection", {})
    idm, st, des = p.get("identificationModule", {}), p.get("statusModule", {}), p.get("designModule", {})
    out = p.get("outcomesModule", {})
    info, enr = des.get("designInfo", {}), des.get("enrollmentInfo", {})
    date = lambda k: (st.get(k) or {}).get("date", "")
    pick = lambda k: [{"measure": o.get("measure", ""), "time_frame": o.get("timeFrame", "")} for o in out.get(k, [])]
    start, first = date("startDateStruct"), st.get("studyFirstSubmitDate", "")
    return {"nct": idm.get("nctId", ""), "title": idm.get("briefTitle", ""), "url": f"https://clinicaltrials.gov/study/{idm.get('nctId', '')}",
            "status": st.get("overallStatus", ""), "why_stopped": st.get("whyStopped", ""),
            "phase": des.get("phases", []), "allocation": info.get("allocation", ""),
            "masking": (info.get("maskingInfo") or {}).get("masking", ""),
            "enrolment": enr.get("count"), "enrolment_type": enr.get("type", ""),
            "registered": first, "start": start, "primary_completion": date("primaryCompletionDateStruct"),
            # compared at the precision both dates have: "2019-01" says nothing about the day
            "registered_after_start": bool(first and start and first[:len(start)] > start),
            "results_posted": bool(s.get("hasResults")), "last_update": date("lastUpdatePostDateStruct"),
            "primary_outcomes": pick("primaryOutcomes"), "secondary_outcomes": pick("secondaryOutcomes"),
            "sponsor": (p.get("sponsorCollaboratorsModule") or {}).get("leadSponsor", {}).get("name", "")}


def trial(nct):
    m = NCT.search(nct or "")
    if not m:
        raise ValueError("a ClinicalTrials.gov number looks like NCT01234567")
    d = _get(f"{CTGOV}/{m.group(0).upper()}", missing=(400, 404))   # 400: a number the registry could never have issued
    return _trial(d) if d else None


def trials_of(pmid, year=""):
    """Trials whose record lists this paper as reporting them. A record that only cites the paper as
    background is another study, and so is one that started after the paper came out: sponsors do file
    famous papers under "results" (three later trials list PREDIMED 2013)."""
    d = _get(CTGOV, {"query.term": f"AREA[ReferencePMID]{pmid}", "pageSize": 20})
    out = []
    for s in (d or {}).get("studies", []):
        refs = (s.get("protocolSection", {}).get("referencesModule") or {}).get("references", [])
        kind = next((r.get("type") for r in refs if str(r.get("pmid")) == str(pmid)), "")
        t = _trial(s)
        if kind in ("RESULT", "DERIVED") and not (year and t["start"] and t["start"][:4] > str(year)):
            out.append({**t, "link": "listed as results by the sponsor" if kind == "RESULT" else "linked by its trial number"})
    return out


# ─────────────── papers ───────────────
def _epmc(query, n=5):
    return (_get(EPMC, {"query": query, "format": "json", "resultType": "core", "pageSize": n}) or {}).get("resultList", {}).get("result", [])


def _record(ident):
    ident = str(ident).strip()
    if re.fullmatch(r"\d{1,9}", ident):
        r = _epmc(f"EXT_ID:{ident} AND SRC:MED")
    else:
        r = _epmc(f'DOI:"{_quoted(net.clean_doi(ident))}"')
        r.sort(key=lambda x: x.get("source") != "MED")
    return r[0] if r else None


def notices(record):
    """(notices, comments) that Europe PMC links to a record, from MEDLINE's own indexing."""
    ntc, com = [], []
    for c in (record.get("commentCorrectionList") or {}).get("commentCorrection", []):
        label, ref = (c.get("type") or "").strip().lower(), c.get("reference") or ""
        doi = (net.find_dois(ref) or [""])[0]
        year = re.search(r"\b(19|20)\d\d\b", ref)
        item = {"doi": doi, "pmid": str(c.get("id") or ""), "date": year.group(0) if year else "", "reference": ref}
        if label in NOTICES:
            ntc.append({"kind": NOTICES[label], **item})
        elif label == "comment in":
            com.append(item)
    if "Retracted Publication" in (record.get("pubTypeList") or {}).get("pubType", []) and not any("retraction" in x["kind"] for x in ntc):
        ntc.append({"kind": "retraction", "doi": "", "pmid": "", "date": "", "reference": "indexed as a retracted publication, notice not linked"})
    return ntc, com


def editorial(ident):
    """Only the notices, as (kind, doi or PMID, year): the second opinion for `meta` and `doi`."""
    x = _record(ident)
    return [(n["kind"], n["doi"] or (f"PMID {n['pmid']}" if n["pmid"] else n["reference"]), n["date"]) for n in notices(x)[0]] if x else []


def _brief(x):
    return {"title": re.sub(r"<[^>]+>", "", x.get("title") or "").strip(), "authors": x.get("authorString", ""), "year": x.get("pubYear", ""),
            "venue": ((x.get("journalInfo") or {}).get("journal") or {}).get("title", "") or x.get("journalTitle", ""),
            "doi": net.clean_doi(x["doi"]) if x.get("doi") else "", "pmid": x.get("pmid", ""),
            "url": f"https://europepmc.org/article/{x.get('source')}/{x.get('id')}"}


def paper(ident):
    x = _record(ident)
    if not x:
        return None
    ntc, com = notices(x)
    types = (x.get("pubTypeList") or {}).get("pubType", [])
    out = {**_brief(x), "types": types, "preprint": x.get("source") == "PPR", "notices": ntc, "comments": com, "trials": []}
    if any("trial" in t.lower() for t in types) and x.get("pmid"):
        out["trials"] = trials_of(x["pmid"], x.get("pubYear", ""))
    have = {t["nct"] for t in out["trials"]}
    for n in sorted({m.upper() for m in NCT.findall(x.get("abstractText") or "")} - have):
        t = trial(n)
        out["trials"].append({**t, "link": "named in the abstract"} if t else {"nct": n, "link": "named in the abstract", "not_found": True})
    return out


def cite(author="", year="", journal="", volume="", page="", title=""):
    """The record that matches a printed citation. Everything given has to agree; two matches are an
    ambiguity to resolve by hand, not a choice made here."""
    q = [f'AUTH:"{_quoted(author)}"' if author else "", f"PUB_YEAR:{int(year)}" if year else "",
         f'JOURNAL:"{_quoted(journal)}"' if journal else "", f'TITLE:"{_quoted(title)}"' if title else ""]
    if not title and not (author and year):
        raise ValueError("give a title, or at least author and year")
    first = lambda p: re.split(r"[-–]", str(p or ""))[0].strip().lower()
    hits = []
    for x in _epmc(" AND ".join(filter(None, q)), 100):
        info = x.get("journalInfo") or {}
        if volume and str(info.get("volume") or "") != str(volume):
            continue
        if page and first(x.get("pageInfo")) != first(page):
            continue
        hits.append({**_brief(x), "volume": info.get("volume", ""), "pages": x.get("pageInfo", "")})
    return hits


def preprint(doi):
    """Versions of a preprint and the article it became. Servers miss many publications, so three
    services are asked, and a title match is a candidate to open, not a link."""
    doi = net.clean_doi(doi)
    out = {"doi": doi, "title": "", "versions": [], "published_doi": "", "linked_by": "", "candidates": [], "withdrawn": False}
    for server in ("biorxiv", "medrxiv") if PREPRINT_DOI.match(doi) else ():
        col = (_get(f"https://api.biorxiv.org/details/{server}/{doi}/na/json") or {}).get("collection") or []
        if col:
            out.update(title=col[-1].get("title", ""), server=server,
                       versions=[{"version": c.get("version"), "date": c.get("date")} for c in col],
                       withdrawn=any("withdrawn" in (c.get("type") or "").lower() for c in col))
            pub = col[-1].get("published") or "NA"
            if pub != "NA":
                out.update(published_doi=net.clean_doi(pub), linked_by=server)
            break
    w = (_get(f"https://api.crossref.org/works/{doi}") or {}).get("message") or {}
    out["title"] = out["title"] or (w.get("title") or [""])[0]
    rel = (w.get("relation") or {}).get("is-preprint-of") or []
    if rel and not out["published_doi"]:
        out.update(published_doi=net.clean_doi(rel[0].get("id", "")), linked_by="Crossref")
    if not out["title"]:
        return None
    if not out["published_doi"]:
        words = set(_norm(out["title"]).split())
        lead = re.sub(r"[^\w\s-]", " ", (((w.get("author") or [{}])[0]).get("family") or ""))
        core = " ".join(sorted((x for x in words if len(x) > 4), key=len, reverse=True)[:5])
        for x in _epmc(f"TITLE:({core})" + (f' AND AUTH:"{lead.strip()}"' if lead.strip() else "") + " AND SRC:MED", 10):
            t = set(_norm(x.get("title")).split())
            if words and len(words & t) / len(words | t) >= 0.6:
                out["candidates"].append(_brief(x))
    return out


def related(ident, n=10):
    pmid = str(ident).strip()
    if not re.fullmatch(r"\d{1,9}", pmid):
        x = _record(ident)
        pmid = (x or {}).get("pmid", "")
        if not pmid:
            return None
    extra = {"tool": "rigorous-research", "retmode": "json", **({"email": net.contact_email()} if net.contact_email() else {})}
    d = _get(EUTILS + "elink.fcgi", {"dbfrom": "pubmed", "db": "pubmed", "id": pmid, "cmd": "neighbor_score",
                                     "linkname": "pubmed_pubmed", **extra}) or {}
    links = [x for s in d.get("linksets", []) for b in s.get("linksetdbs", []) if b.get("linkname") == "pubmed_pubmed" for x in b.get("links", [])]
    ids = [str(x.get("id") if isinstance(x, dict) else x) for x in links]
    ids = [i for i in ids if i != pmid][:n]
    if not ids:
        return []
    by = {x.get("pmid"): _brief(x) for x in _epmc("(" + " OR ".join(f"EXT_ID:{i}" for i in ids) + ") AND SRC:MED", len(ids))}
    return [by[i] for i in ids if i in by]


# ─────────────── drugs ───────────────
def _molecule(name):
    for flt in ("pref_name__iexact", "molecule_synonyms__molecule_synonym__iexact"):
        m = (_get(CHEMBL + "molecule.json", {flt: name, "limit": 5}) or {}).get("molecules") or []
        if m:
            m.sort(key=lambda x: -float(x.get("max_phase") or -9))
            parent = (m[0].get("molecule_hierarchy") or {}).get("parent_chembl_id")
            if parent and parent != m[0]["molecule_chembl_id"]:
                return (_get(f"{CHEMBL}molecule/{parent}.json") or m[0])
            return m[0]
    return None


def _fda(name):
    d = _get(FDA, {"search": f'products.active_ingredients.name:"{_quoted(name)}"', "limit": 100})
    apps = []
    for r in (d or {}).get("results", []):
        no = r.get("application_number", "")
        if not no.startswith(("NDA", "BLA")):   # generics (ANDA) say nothing about when the drug was approved
            continue
        orig = [s.get("submission_status_date", "") for s in r.get("submissions", [])
                if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP"]
        apps.append({"application": no, "sponsor": r.get("sponsor_name", ""), "approved": min(filter(None, orig), default=""),
                     "brands": sorted({p.get("brand_name", "") for p in r.get("products", [])}),
                     "marketing": sorted({p.get("marketing_status", "") for p in r.get("products", [])}),
                     "url": "https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=" + no[3:]})
    return sorted(apps, key=lambda x: x["approved"] or "9")


PHASES = {4: "approved for at least one use somewhere", 3: "phase 3", 2: "phase 2", 1: "phase 1", 0.5: "early phase 1", -1: "clinical, phase unknown"}


def drug(name):
    name = name.strip()
    with ThreadPoolExecutor(2) as ex:
        fm, ff = ex.submit(_molecule, name), ex.submit(_fda, name)
        m, fda = fm.result(), ff.result()
    if not m and not fda:
        return None
    if m and not fda and _norm(m.get("pref_name")) != _norm(name):  # a brand or code name: ask again by ingredient
        fda = _fda(m["pref_name"])
    out = {"name": name, "fda_applications": fda, "chembl": None}
    if m:
        cid = m["molecule_chembl_id"]
        q = lambda path: (_get(CHEMBL + path + ".json", {"parent_molecule_chembl_id": cid, "limit": 100}) or {})
        with ThreadPoolExecutor(3) as ex:
            mech, warn, ind = ex.map(q, ("mechanism", "drug_warning", "drug_indication"))
        ph = m.get("max_phase")
        out["chembl"] = {
            "id": cid, "name": m.get("pref_name", ""), "url": f"https://www.ebi.ac.uk/chembl/explore/compound/{cid}",
            "max_phase": PHASES.get(float(ph), str(ph)) if ph is not None else "no clinical phase recorded",
            "first_approval": m.get("first_approval"), "withdrawn": bool(m.get("withdrawn_flag")),
            "boxed_warning": m.get("black_box_warning") == 1,
            "mechanisms": [{"mechanism": x.get("mechanism_of_action", ""), "action": x.get("action_type", ""),
                            "references": [r.get("ref_url") for r in x.get("mechanism_refs") or [] if r.get("ref_url")][:3]}
                           for x in mech.get("mechanisms", [])],
            "withdrawals": list({(x.get("warning_country"), x.get("warning_year")): {
                "country": x.get("warning_country") or "", "year": x.get("warning_year"),
                "reason": x.get("warning_description") or x.get("warning_class") or "", "references": [r.get("ref_url") for r in x.get("warning_refs") or []][:3]}
                for x in warn.get("drug_warnings", []) if x.get("warning_type") == "Withdrawn"}.values()),
            "indications_total": (ind.get("page_meta") or {}).get("total_count", 0),
            "indications": [{"disease": x.get("efo_term") or x.get("mesh_heading") or "", "max_phase": PHASES.get(float(x.get("max_phase_for_ind") or 0), "?")}
                            for x in sorted(ind.get("drug_indications", []), key=lambda x: -float(x.get("max_phase_for_ind") or 0))][:25]}
    return out


# ─────────────── variants and targets ───────────────
Q_CIVIC = """query($v: String, $n: Int) { evidenceItems(molecularProfileName: $v, status: ACCEPTED, first: $n) { totalCount nodes {
 id evidenceType evidenceLevel evidenceDirection significance evidenceRating disease { name } therapies { name }
 molecularProfile { name } source { citation sourceUrl } } } }"""
LEVELS = {"A": "validated association", "B": "clinical evidence", "C": "case study", "D": "preclinical", "E": "inferential"}


def variant(name, n=50):
    ev = _graphql(CIVIC, Q_CIVIC, {"v": name.strip(), "n": min(n, 100)}).get("evidenceItems") or {}
    if not ev.get("totalCount"):
        return None
    items = [{"id": f"EID{x['id']}", "profile": (x.get("molecularProfile") or {}).get("name", ""), "type": (x.get("evidenceType") or "").lower(),
              "level": x.get("evidenceLevel", ""), "level_means": LEVELS.get(x.get("evidenceLevel"), ""),
              "direction": (x.get("evidenceDirection") or "").lower().replace("_", " "), "significance": (x.get("significance") or "").lower().replace("_", " ").replace("sensitivityresponse", "sensitivity or response"),
              "rating": x.get("evidenceRating"), "disease": (x.get("disease") or {}).get("name", ""),
              "therapies": [t["name"] for t in x.get("therapies") or []], "source": (x.get("source") or {}).get("citation", ""),
              "source_url": (x.get("source") or {}).get("sourceUrl", ""), "url": f"https://civicdb.org/evidence/{x['id']}/summary"}
             for x in ev.get("nodes", [])]
    return {"name": name, "total": ev["totalCount"], "shown": len(items), "items": sorted(items, key=lambda x: (x["level"] or "Z", -(x["rating"] or 0)))}


Q_FIND = """query($q: String!) { search(queryString: $q, entityNames: ["disease"], page: {index: 0, size: 5}) { hits { id name } } }"""
Q_DISEASE = """query($id: String!, $n: Int!) { meta { dataVersion { year month } } disease(efoId: $id) { id name associatedTargets(page: {index: 0, size: $n}) {
 count rows { score target { id approvedSymbol approvedName } datatypeScores { id score } } } } }"""


def disease(name, n=15):
    hits = (_graphql(OPENTARGETS, Q_FIND, {"q": name}).get("search") or {}).get("hits") or []
    if not hits:
        return None
    hit = next((h for h in hits if _norm(h["name"]) == _norm(name)), hits[0])
    d = _graphql(OPENTARGETS, Q_DISEASE, {"id": hit["id"], "n": min(n, 50)})
    dis, ver = d.get("disease"), (d.get("meta") or {}).get("dataVersion") or {}
    if not dis:
        return None
    at = dis["associatedTargets"]
    return {"id": dis["id"], "name": dis["name"], "exact_name": _norm(dis["name"]) == _norm(name),
            "other_matches": [h["name"] for h in hits if h["id"] != hit["id"]],
            "release": f"{ver.get('year', '?')}.{ver.get('month', '?')}", "url": f"https://platform.opentargets.org/disease/{dis['id']}/associations",
            "targets_total": at["count"],
            "targets": [{"gene": r["target"]["approvedSymbol"], "name": r["target"]["approvedName"], "score": round(r["score"], 3),
                         "evidence": {s["id"]: round(s["score"], 3) for s in sorted(r["datatypeScores"], key=lambda s: -s["score"])}} for r in at["rows"]]}


# ─────────────── reading aids ───────────────
NOTE = {
    "trial": "Compare with the paper: is its main outcome a registered primary one, at the registered time point? Same number of participants? The record is editable: its history tab shows when an outcome changed.",
    "paper": "Open every notice before using the paper. Comments are leads to a dispute, not evidence that the paper is wrong. No notice here does not mean none exists.",
    "preprint": "No published version found is not proof that there is none. A candidate is a title match: open it before citing it.",
    "cite": "One match identifies the work; several need a decision by hand; none is not proof of fabrication (Europe PMC covers the life sciences).",
    "drug": "Drugs@FDA covers the United States only, and an approval is for an indication, not for every use. No application here is not proof that a drug is unapproved elsewhere.",
    "variant": "CIViC is curated by volunteers from chosen papers: absence of an entry is absence of curation. Cite the paper behind the item, after reading it. Not medical advice.",
    "disease": "The score ranks how much evidence of association was collected; it is not a probability and not proof of cause. Say which kind of evidence carries it.",
    "related": "Similarity is computed from words and index terms. These are leads: read before citing.",
}


def lookup(what, target, n=10):
    """One entry point for the command line and the MCP server."""
    if what == "cite":
        keys = ("journal", "year", "volume", "page", "author")
        parts = [x.strip() for x in target.split("|")]
        return cite(title=target.strip()) if len(parts) == 1 else cite(**dict(zip(keys, parts)))
    fn = {"trial": trial, "paper": paper, "preprint": preprint, "drug": drug}.get(what)
    if fn:
        return fn(target)
    return {"variant": variant, "disease": disease, "related": related}[what](target, n)


WHAT = tuple(NOTE)
