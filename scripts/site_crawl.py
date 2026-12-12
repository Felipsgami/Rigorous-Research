#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
site_crawl.py · optional: list or read many pages of ONE public site through Firecrawl

OFF BY DEFAULT. Nothing is sent anywhere until the user sets both
  RESEARCH_FIRECRAWL=1                  the switch
  FIRECRAWL_API_KEY=fc-...              their own key (the cloud service), or
  FIRECRAWL_API_URL=http://localhost:3002   their own Firecrawl server (no key needed)
A key alone does not turn it on: other tools on the machine may be using that variable.

What it is for: a large public site (an agency's documentation, a standards body, a project's
manual) that would take dozens of `fetch` calls. What it is not for: papers (`fulltext`), one
page (`fetch`), or a site that refuses automated reading.

Rules kept in code:
- the first page is read from this machine before Firecrawl hears about the site; if the site
  refuses us (401, 403, 429, bot wall, login) the crawl does not start and the URL is queued in
  temp/blocked.json. A host already in that queue is refused too;
- Firecrawl is asked for its `basic` proxy, never `enhanced` or `auto` (which retries a refusal
  with stronger proxies), and robots.txt is never overridden;
- pages come fresh (maxAge 0) and are not added to Firecrawl's shared cache;
- one site only, a page limit on every call, private addresses and shadow libraries refused;
- the key goes to the configured API only, never to a URL that an answer points to.

Firecrawl's text is an EXTRACT: a third party's conversion of the page's main content. It is
saved as `access: extract` to find the right page; read that page with `fetch` before a note
quotes it or takes a number from it.

API used: Firecrawl v2 (POST /map, POST /crawl, GET and DELETE /crawl/{id}), without its SDK.
"""
import os, re, time
from urllib.parse import parse_qsl, urlsplit

import net
import research_fetch

CLOUD = "https://api.firecrawl.dev"
DEFAULT_LIMIT = 25
LOCAL = ("localhost", "127.0.0.1", "::1")
# Binary files are left out: Firecrawl bills a PDF per page. `--map` lists them, `fetch` reads them.
BINARY = r"(?i)\.(pdf|zip|gz|docx?|xlsx?|pptx?|epub|mp[34]|avi|mov|png|jpe?g|gif|svg|webp)$"
HOW = ("Firecrawl is off, and nothing was sent. It is optional: `fetch <url>` reads one page at a time with no "
       "service involved. To turn it on, the user (not the agent) sets RESEARCH_FIRECRAWL=1 and either "
       "FIRECRAWL_API_KEY (the cloud service: the site's URLs go to Firecrawl and each page costs a credit) or "
       "FIRECRAWL_API_URL (their own server).")


class Off(Exception):
    """The option is not turned on, or is configured in an unsafe way."""


class Failed(Exception):
    """Firecrawl answered with an error."""


def max_pages():
    try:
        return max(1, int(os.environ.get("RESEARCH_FIRECRAWL_MAX", "100")))
    except ValueError:
        return 100


def config():
    """(base URL, key) when the user turned the option on; Off otherwise."""
    if os.environ.get("RESEARCH_FIRECRAWL", "").strip().lower() not in ("1", "true", "yes", "on"):
        raise Off(HOW)
    base = os.environ.get("FIRECRAWL_API_URL", "").strip().rstrip("/") or CLOUD
    base = re.sub(r"/v\d+$", "", base)
    key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    p = urlsplit(base)
    if p.scheme not in ("http", "https") or not p.hostname or p.username or p.password:
        raise Off("FIRECRAWL_API_URL must be a plain http(s) address")
    if base == CLOUD and not key:
        raise Off("RESEARCH_FIRECRAWL is on but FIRECRAWL_API_KEY is empty (or point FIRECRAWL_API_URL at your own "
                  "server). Nothing was sent.")
    if key and p.scheme == "http" and p.hostname not in LOCAL:
        raise Off("refusing to send the key over plain http; use https or a local server")
    return base, key


def _origin(u):
    p = urlsplit(u)
    return p.scheme, p.hostname, p.port or {"http": 80, "https": 443}.get(p.scheme)


def _api(method, url, base, key, body=None, timeout=90):
    """One call to the configured API and nowhere else. The address comes from the user's own
    setting, so a local server is allowed here; every URL of the crawled site still goes through
    net.safe_url."""
    import requests
    if _origin(url) != _origin(base):
        raise Failed(f"the answer points outside the configured API ({urlsplit(url).hostname}); not followed")
    hdr = {**net.UA, **({"Authorization": f"Bearer {key}"} if key else {})}
    try:
        r = requests.request(method, url, json=body, headers=hdr, timeout=timeout, allow_redirects=False)
    except requests.RequestException as e:
        raise Failed(f"no answer from {urlsplit(base).hostname}: {type(e).__name__}")
    try:
        d = r.json()
    except ValueError:
        d = {}
    d = d if isinstance(d, dict) else {}
    if not 200 <= r.status_code < 300 or d.get("success") is False:
        hint = {401: "key refused", 402: "not enough credits for this limit", 429: "rate limit of the plan; wait a minute"}
        raise Failed(f"HTTP {r.status_code}: {hint.get(r.status_code) or str(d.get('error') or 'no detail')[:200]}")
    return d


def _host(u):
    return re.sub(r"^www\.", "", (urlsplit(u).hostname or "").lower())


def _same_site(a, b):
    x, y = _host(a), _host(b)
    return bool(x) and (x == y or x.endswith("." + y))


REFUSALS = (401, 402, 403, 429, 451)


def _refusal(rec):
    """A queued record that means "no robots here", not a mistyped address or a server error."""
    return rec.get("status") in REFUSALS or bool(re.search(r"bot wall|during a crawl", rec.get("reason", "")))


def _check(url, tag, root):
    """None when the crawl may start, else the block record (as `fetch` returns it)."""
    try:
        net.safe_url(url)
    except net.Refused as e:
        return research_fetch._blocked(url, "refused", str(e), tag, root)
    if any(k.lower() in net.SECRET_PARAMS for k, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)):
        return {"blocked": True, "url": url, "status": "refused", "reason": "the URL carries a key, token or e-mail",
                "what_to_do": "give the address without it"}
    if tag and any(_host(r["url"]) == _host(url) and _refusal(r) for r in research_fetch.blocked_queue(tag, root)):
        return {"blocked": True, "url": url, "status": "refused", "reason": "this site already refused a page in this run",
                "what_to_do": "open it yourself in a browser, or find another source; never bypass"}
    first = research_fetch.fetch(url, tag=tag, root=root, save=False)
    return first if first.get("blocked") else None


def plan(url, limit, depth=None, include=None, exclude=None):
    """The exact body sent to POST /v2/crawl (shown by --dry-run)."""
    body = {"url": url, "limit": max(1, min(int(limit), max_pages())), "sitemap": "include",
            "allowExternalLinks": False, "allowSubdomains": False, "excludePaths": [BINARY] + list(exclude or []),
            "scrapeOptions": {"formats": ["markdown"], "onlyMainContent": True, "parsers": [], "proxy": "basic",
                              "maxAge": 0, "storeInCache": False}}
    if depth is not None:
        body["maxDiscoveryDepth"] = int(depth)
    if include:
        body["includePaths"] = list(include)
    return body


def site_map(url, tag=None, root=None, limit=500, search=None):
    """The addresses of one site, without reading the pages (one call, one credit on the cloud)."""
    base, key = config()
    bad = _check(url, tag, root)
    if bad:
        return bad
    body = {"url": url, "limit": max(1, min(int(limit), 5000)), "includeSubdomains": False, **({"search": search} if search else {})}
    d = _api("POST", base + "/v2/map", base, key, body)
    out = []
    for x in d.get("links") or []:
        x = {"url": x} if isinstance(x, str) else x
        try:
            net.safe_url(x.get("url"), resolve=False)
        except net.Refused:
            continue
        if _same_site(x["url"], url):
            out.append({"url": x["url"], "title": str(x.get("title") or "")})
    return {"blocked": False, "url": url, "links": out}


def _collect(base, key, job, pages):
    """Read the pages ready so far into `pages`. `next` is also sent while the crawl runs and after
    a failure, so an empty batch ends the walk too. Returns (first answer, why it stopped early):
    the pages already read were paid for and are kept."""
    url, first = f"{base}/v2/crawl/{job}", None
    for _ in range(1000):
        try:
            d = _api("GET", url, base, key)
        except Failed as e:
            if first is None:
                raise
            return first, str(e)
        first = first or d
        for doc in d.get("data") or []:
            m = doc.get("metadata") or {}
            k = m.get("url") or m.get("sourceURL")
            if k:
                pages[k] = doc
        url = d.get("next")
        if not url or not d.get("data"):
            break
    return first, ""


def crawl(url, tag=None, root=None, limit=DEFAULT_LIMIT, depth=None, include=None, exclude=None, max_wait=900,
          pause=5, log=lambda s: None):
    """Read up to `limit` pages of one site into the vault library, one file per page."""
    base, key = config()
    bad = _check(url, tag, root)
    if bad:
        return bad
    body = plan(url, limit, depth, include, exclude)
    job = str(_api("POST", base + "/v2/crawl", base, key, body).get("id") or "")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,80}", job):
        raise Failed("the API returned no usable crawl id")
    t0, state, st, running = time.monotonic(), "scraping", {}, True
    pages, misses = {}, 0
    try:
        while True:
            try:
                st = _api("GET", f"{base}/v2/crawl/{job}", base, key)
                misses = 0
            except Failed as e:
                misses += 1
                log(f"status not read ({e})")
                if misses == 3:
                    raise
                time.sleep(pause)
                continue
            state = st.get("status") or "unknown"
            log(f"{state}: {st.get('completed', 0)} of {st.get('total', '?')} page(s)")
            if state in ("completed", "failed", "cancelled"):
                running = False
                break
            if time.monotonic() - t0 > max_wait:
                state = "stopped: time limit"
                break
            time.sleep(pause)
    finally:
        if running:  # time limit, Ctrl+C or a failed call: an abandoned crawl would go on spending credits
            try:
                _api("DELETE", f"{base}/v2/crawl/{job}", base, key)
            except Failed as e:
                log(f"could not cancel crawl {job}: {e}")
    st, cut = _collect(base, key, job, pages)
    if cut:
        state += f" · results incomplete: {cut}"
    saved, skipped = [], []
    for u, doc in list(pages.items())[: body["limit"]]:
        m, text = doc.get("metadata") or {}, doc.get("markdown") or ""
        code = m.get("statusCode")
        try:
            net.safe_url(u, resolve=False)
        except net.Refused as e:
            skipped.append((u, str(e)))
            continue
        if not _same_site(u, url):
            skipped.append((u, "redirected to another site"))
        elif code in REFUSALS or (research_fetch.WALL.search(text[:20000]) and len(text) < 3000):
            research_fetch._blocked(u, code or "-", "refused during a crawl", tag, root)
            skipped.append((u, f"blocked ({code or 'bot wall'}): queued for the user"))
        elif isinstance(code, int) and not 200 <= code < 300:
            skipped.append((u, f"HTTP {code}"))
        elif text.lstrip()[:7] == "JVBERi0" or "pdf" in str(m.get("contentType") or ""):
            skipped.append((u, "a PDF: read it with `fetch`"))
        elif not text.strip():
            skipped.append((u, m.get("error") or "empty page"))
        else:
            title = m.get("title") or ""
            title = str(title[0] if isinstance(title, list) and title else title)
            p = research_fetch.save_page(text, u, title, root=root, access="extract", via="firecrawl", prefix="crawl")
            saved.append({"url": u, "title": title, "chars": len(text), "saved": p})
    return {"blocked": False, "url": url, "state": state, "saved": saved, "skipped": skipped,
            "credits": st.get("creditsUsed"), "id": job}
