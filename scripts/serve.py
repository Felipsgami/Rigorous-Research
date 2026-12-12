#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
serve.py · a local web page for browsing the vault (standard library only)

    python scripts/serve.py [--port 8080] [--open]

Binds to 127.0.0.1 only. Search, notes, claims, hubs. Every value shown is HTML-escaped; a
note path is resolved inside the research folder or refused; web text stays fenced.
"""
import argparse, html, sys, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vault  # noqa: E402

E = html.escape
CSS = """body{font:16px/1.55 Georgia,serif;max-width:920px;margin:2rem auto;padding:0 16px;color:#1d1d1b;background:#faf8f3}
a{color:#7a2e1a}input{font:inherit;padding:.4rem;width:70%}pre{white-space:pre-wrap;background:#f1ede4;padding:1rem;font:14px/1.5 monospace}
.m{color:#666;font-size:.85rem}li{margin:.6rem 0}nav a{margin-right:1rem}
@media (prefers-color-scheme:dark){body{background:#1b1a18;color:#e8e4da}pre{background:#26241f}a{color:#e3a07f}.m{color:#aaa}}"""


def page(title, body):
    nav = '<nav><a href="/">search</a><a href="/claims">claims</a><a href="/hubs">hubs</a><a href="/stats">stats</a></nav>'
    return (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>{E(title)}</title><style>{CSS}</style>{nav}<h1>{E(title)}</h1>{body}").encode("utf-8")


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        try:
            if u.path == "/":
                body = (f"<form><input name=q value='{E(q.get('q', ''), quote=True)}' autofocus> <button>search</button></form>")
                if q.get("q"):
                    rows = vault.search(q["q"], 50, ranked=True)
                    body += "<ol>" + "".join(
                        f"<li><a href='/note?path={urllib.parse.quote(r['path'])}'>{E(r['title'] or r['path'])}</a> "
                        f"<span class=m>{E(str(r['year'] or ''))} · tier {E(r['tier'] or '?')} · {E(r['access'] or '')} · "
                        f"{E(r['status'] or '')} · q {r['quality'] or 0:.2f}</span><br><span class=m>{E(r['snippet'] or '')}</span></li>"
                        for r in rows) + "</ol>"
                self._ok(page("Vault", body))
            elif u.path == "/note":
                text = vault.show(q.get("path", ""))
                bl = vault.backlinks(q.get("path", ""))
                links = "".join(f"<li><a href='/note?path={urllib.parse.quote(a)}'>{E(a)}</a> <span class=m>{E(k)}</span></li>" for a, k in bl)
                self._ok(page(q.get("path", ""), f"<pre>{E(text)}</pre><h2>Backlinks</h2><ul>{links or '<li>none</li>'}</ul>"))
            elif u.path == "/claims":
                body = f"<form><input name=q value='{E(q.get('q', ''), quote=True)}'> <button>search claims</button></form>"
                if q.get("q"):
                    body += "<ul>" + "".join(
                        f"<li>{E(c['claim'])} <span class=m>· {E(c['location'])} · {E(c['status'])} · "
                        f"<a href='/note?path={urllib.parse.quote(c['path'])}'>{E(c['path'])}</a> [{E(c['cid'])}]</span></li>"
                        for c in vault.claims(q["q"], 100)) + "</ul>"
                self._ok(page("Claims", body))
            elif u.path == "/hubs":
                self._ok(page("Hubs", "<ol>" + "".join(
                    f"<li><a href='/note?path={urllib.parse.quote(p)}'>{E(t or p)}</a> <span class=m>{n} links in</span></li>"
                    for n, p, t in vault.hubs(50)) + "</ol>"))
            elif u.path == "/stats":
                self._ok(page("Stats", f"<pre>{E(str(vault.stats()))}</pre>"))
            else:
                self.send_error(404)
        except FileNotFoundError:
            self.send_error(404, "not in the research folder")

    def _ok(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--open", action="store_true")
    a = ap.parse_args()
    print(vault.sync())
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"vault at {url} (Ctrl+C to stop)")
    if a.open:
        webbrowser.open(url)
    srv.serve_forever()


if __name__ == "__main__":
    main()
