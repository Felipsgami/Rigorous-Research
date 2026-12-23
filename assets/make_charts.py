# -*- coding: utf-8 -*-
"""Draws the README charts from the repository's own data (bench/RESULTS.md, scripts/scholar.py, the pilot table).

    python assets/make_charts.py

The SVGs follow the viewer's light or dark theme (prefers-color-scheme), so one file serves both.
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

STYLE = """<style>
  :root { --bg:#FAF7F0; --ink:#1A1A1A; --muted:#6B6457; --rule:#D9D1C1; --red:#C42021; --gold:#A8842F; --teal:#2E5A55; --soft:#EFE8DA; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#111113; --ink:#EDE4D3; --muted:#A79F90; --rule:#34312C; --red:#E0473F; --gold:#C8A24A; --teal:#6FA39B; --soft:#1C1B19; }
  }
  .bg { fill: var(--bg); } .ink { fill: var(--ink); } .muted { fill: var(--muted); } .red { fill: var(--red); }
  .gold { fill: var(--gold); } .teal { fill: var(--teal); } .soft { fill: var(--soft); }
  .line { stroke: var(--rule); stroke-width: 1; fill: none; } .arrow { stroke: var(--muted); stroke-width: 1.5; fill: none; }
  .serif { font-family: Georgia, 'Times New Roman', 'Noto Serif', 'Noto Serif CJK JP', serif; }
  .sans { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, 'Noto Sans', 'Noto Sans CJK JP', 'Noto Naskh Arabic', sans-serif; }
</style>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{STYLE}<rect class="bg" width="{w}" height="{h}" rx="14"/>{body}</svg>\n')


def t(x, y, s, cls="ink sans", size=14, anchor="start", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def bench_rows():
    txt = (ROOT / "bench" / "RESULTS.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([^|]+?) \| `([^`]+)` \| (CAUGHT|MISSED[^|]*) \|", txt, re.M)
    control = "passed, no false alarm" in txt
    return rows, control


def n_sources():
    sys.path.insert(0, str(ROOT / "scripts"))
    import scholar
    return len(scholar.PROVIDERS)


def banner():
    rows, _ = bench_rows()
    caught = sum(1 for r in rows if r[2] == "CAUGHT")
    b = [t(48, 92, "rigorous-research", "ink serif", 52, weight="bold"),
         t(50, 128, "Deep research that treats every claim as something to prove,", "muted sans", 18),
         t(50, 152, "in the language the topic was born in.", "muted sans", 18),
         f'<rect class="red" x="50" y="172" width="64" height="3"/>',
         t(50, 214, "日本語 · 中文 · 한국어 · العربية\u200e · עברית\u200e · हिन्दी · Ελληνικά · Русский · Português · Español · Français · Deutsch", "ink serif", 15)]
    stats = [(str(n_sources()), "scholarly sources, one query"), (f"{caught}/{len(rows)}", "seeded errors caught"),
             ("0/271", "untraceable numbers, pilot"), ("4", "export formats")]
    for i, (n, lab) in enumerate(stats):
        cx = 840 + (i % 2) * 180
        cy = 52 + (i // 2) * 92
        b.append(t(cx, cy + 36, n, "red serif", 40, weight="bold"))
        b.append(t(cx, cy + 58, lab, "muted sans", 13))
    return svg(1200, 250, "".join(b), "rigorous-research: languages and key numbers")


def pipeline():
    steps = [("0", "Frame", "neutral question"), ("1", "Vault", "what is known"), ("2", "Plan", "five lenses"),
             ("3", "Sweep", "source notes"), ("4", "Coverage", "voices, disputes"), ("5", "Corpus critic", "one gap round"),
             ("6", "Draft", "once"), ("7", "Critics", "adversarial"), ("8", "Patch", "surgical"),
             ("9", "Cite check", "claim vs note"), ("10", "Formulas", "and numbers"), ("11", "Gate", "17 checks"), ("12", "Deliver", "md docx pdf tex")]
    W, H = 1200, 300
    b = [t(40, 46, "Thirteen steps, and a script checks what a script can count", "ink serif", 24, weight="bold"),
         t(40, 70, "Red steps end in a mechanical check that can fail the run; the rest are written by the model and reviewed by the next step.",
           "muted sans", 13)]
    hard = {"0", "3", "9", "10", "11"}
    per_row = 7
    for i, (n, name, sub) in enumerate(steps):
        r, c = divmod(i, per_row)
        x = 40 + c * 162
        y = 100 + r * 98
        b.append(f'<rect x="{x}" y="{y}" width="146" height="70" rx="10" class="{"red" if n in hard else "soft"}"/>')
        tc = "bg" if n in hard else "ink"
        b.append(t(x + 12, y + 24, n, f"{tc} serif", 18, weight="bold"))
        b.append(t(x + 40, y + 24, name, f"{tc} sans", 14, weight="bold"))
        b.append(t(x + 12, y + 52, sub, f"{tc} sans", 12))
        if c < per_row - 1 and i < len(steps) - 1:
            b.append(f'<path d="M{x + 147} {y + 35} l12 0" class="arrow"/>')
    b.append(t(40, 292, "At level light the sweep is done by one agent; standard sends 3 to 5 researchers; deep sends 5 to 8 in two waves, "
                        "three critics and a cold reader.", "muted sans", 12))
    return svg(W, H + 10, "".join(b), "The research pipeline")


def bench_chart():
    rows, control = bench_rows()
    W = 1200
    H = 110 + 26 * len(rows) + 40
    b = [t(40, 46, f"Seeded-error benchmark: {sum(r[2] == 'CAUGHT' for r in rows)} of {len(rows)} caught", "ink serif", 24, weight="bold"),
         t(40, 70, ("Control run passes with no false alarm. " if control else "") +
           "Then one known error at a time is planted into a small correct study (bench/run_bench.py, reproducible for free).",
           "muted sans", 13)]
    y = 100
    for name, by, res in rows:
        ok = res == "CAUGHT"
        b.append(f'<rect x="40" y="{y - 15}" width="18" height="18" rx="4" class="{"teal" if ok else "red"}"/>')
        b.append(t(70, y, name, "ink sans", 13))
        b.append(t(520, y, by, "muted sans", 13))
        b.append(t(1160, y, "caught" if ok else "missed", ("teal" if ok else "red") + " sans", 13, "end", "bold"))
        b.append(f'<line x1="40" y1="{y + 8}" x2="1160" y2="{y + 8}" class="line"/>')
        y += 26
    b.append(t(40, y + 22, "It measures the mechanical layer only, not the quality of a whole report.", "muted sans", 12))
    return svg(W, H, "".join(b), "Seeded-error benchmark results")


def languages():
    W, H = 1200, 540
    b = [t(40, 46, "Multilingual by rule, not by luck", "ink serif", 24, weight="bold"),
         t(40, 70, "The final gate reads the language field of every source note. Too few languages, or none in the topic's language of origin, fails the run.",
           "muted sans", 13)]
    # left: the three rings
    cx, cy = 230, 270
    for r_, cls, lab in ((170, "soft", "3 · counterpoint from another bloc"), (115, "gold", "2 · same cultural bloc"), (62, "red", "1 · origin")):
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r_}" class="{cls}" fill-opacity="{0.9 if cls == "soft" else 0.35 if cls == "gold" else 0.85}"/>')
    b.append(t(cx, cy - 4, "origin", "bg sans", 15, "middle", "bold"))
    b.append(t(cx, cy + 16, "language first", "bg sans", 12, "middle"))
    b.append(t(cx, cy - 82, "same bloc", "ink sans", 13, "middle", "bold"))
    b.append(t(cx, cy - 138, "counterpoint", "ink sans", 13, "middle", "bold"))
    # right: worked example + minimums
    x = 450
    b.append(t(x, 112, "Example · a Japanese anime, level standard", "ink sans", 15, weight="bold"))
    ex = [("origin_language: ja", "declared before the search, in decomposition.json"),
          ("もののあはれ 本居宣長", "searched in kanji and kana on J-STAGE and CiNii, which answer in Japanese"),
          ("物の哀れ, mono no aware, ‘the pathos of things’", "first mention: script, romanization, translation"),
          ("10 good notes, all in English", "FAIL: no source in ja, and 1 language where 2 are required"),
          ("+ 2 notes in ja, + 1 in fr", "PASS: origin present, 3 languages")]
    y = 142
    for a, why in ex:
        b.append(t(x, y, a, "ink serif", 16))
        b.append(t(x, y + 20, why, ("red" if why.startswith("FAIL") else "teal" if why.startswith("PASS") else "muted") + " sans", 12))
        y += 50
    b.append(t(x, y + 8, "Minimum languages among the source notes", "ink sans", 14, weight="bold"))
    y += 22
    for lvl, n in (("light", 1), ("standard", 2), ("deep", 3)):
        b.append(t(x, y + 16, lvl, "muted sans", 13))
        for k in range(3):
            b.append(f'<rect x="{x + 90 + k * 34}" y="{y + 2}" width="26" height="18" rx="4" class="{"red" if k < n else "soft"}"/>')
        b.append(t(x + 200, y + 16, f"{n} · plus at least one in the origin language", "muted sans", 12))
        y += 26
    return svg(W, H, "".join(b), "Multilingual research rule")


def scripts_chart():
    W, H = 1200, 420
    b = [t(40, 46, "Every script, kept and searched as written", "ink serif", 24, weight="bold"),
         t(40, 70, "Searched in the script and in romanization; reported with all three on first mention; exported to Word and LaTeX intact.",
           "muted sans", 13)]
    rows = [("物の哀れ · もののあはれ", "Japanese", "modified Hepburn", "J-STAGE and CiNii in Japanese; family name first"),
            ("道德经 · 道德經", "Chinese", "Hanyu Pinyin", "simplified and traditional; CNKI is login-only, reached via OpenAlex"),
            ("한 · 恨", "Korean", "Revised Romanization", "Hangul plus Hanja for older work; KCI and RISS logged when blocked"),
            ("المقامات · مقامات", "Arabic, Persian", "ALA-LC, declared", "with and without the article; ZWNJ kept; right-to-left in LaTeX"),
            ("תורה", "Hebrew", "ALA-LC or SBL", "right-to-left in LaTeX via babel bidi"),
            ("धर्म · dharma", "Sanskrit, Pali", "IAST", "Pali and Sanskrit forms differ: dukkha / duḥkha"),
            ("ἀλήθεια · тоска", "Greek, Cyrillic", "field convention", "kept as text, not turned into math symbols"),
            ("１９９７ · ١٩٩٧\u200e · १९९७", "digits", "read as 1997", "the number gate matches them to the source")]
    y = 108
    for sample, lang, system, note in rows:
        b.append(f'<rect x="40" y="{y - 22}" width="1120" height="36" rx="8" class="soft"/>')
        b.append(t(56, y + 2, sample, "ink serif", 17))
        b.append(t(330, y + 1, lang, "ink sans", 14, weight="bold"))
        b.append(t(480, y + 1, system, "teal sans", 13))
        b.append(t(660, y + 1, note, "muted sans", 12))
        y += 40
    return svg(W, H, "".join(b), "Non-Latin scripts in research")


def pilot():
    W, H = 1200, 250
    items = [("99", "source notes", ""), ("7", "languages", "of sources"), ("87", "independent", "voices"),
             ("264", "claim-citation", "pairs checked"), ("27/27", "DOIs exist,", "none retracted"),
             ("0", "invented sources", "(fresh audit)"), ("0/271", "numbers without", "an origin")]
    b = [t(40, 46, "Real pilot, audited by a fresh agent", "ink serif", 24, weight="bold"),
         t(40, 70, "A 7,600-word humanities article at level deep. The audit also found 20 problems the run let through;", "muted sans", 13),
         t(40, 88, "the three worst came from reading summaries instead of full text, which is what fulltext and fetch now fix.", "muted sans", 13)]
    for i, (n, l1, l2) in enumerate(items):
        x = 40 + i * 162
        b.append(f'<rect x="{x}" y="106" width="150" height="120" rx="10" class="soft"/>')
        b.append(t(x + 75, 162, n, "red serif", 34, "middle", "bold"))
        b.append(t(x + 75, 192, l1, "muted sans", 12, "middle"))
        b.append(t(x + 75, 208, l2, "muted sans", 12, "middle"))
    return svg(W, H, "".join(b), "Pilot results")


def reach():
    """Where the material comes from, and which of it may support a sentence."""
    W, H = 1200, 470
    b = [t(40, 46, "Evidence, leads and closed doors", "ink serif", 24, weight="bold"),
         t(40, 70, "Only what lands in sources/ can support a sentence. Leads point to evidence; blocks go to the user. "
                   "Nothing is bypassed and no shadow library is read.", "muted sans", 13)]
    cols = [
        ("Evidence", "teal", "research/<tag>/sources/", [
            (f"scholar · {n_sources()} indexes", "OpenAlex, Crossref, Europe PMC, J-STAGE, CiNii, HAL…"),
            ("fulltext · legal open copy", "Europe PMC, OpenAlex locations, Unpaywall, CORE"),
            ("gscholar + resolve", "Google Scholar in the agent's browser → DOIs"),
            ("fetch · read", "a page or your own file, literally"),
            ("vault search", "what earlier runs already read")]),
        ("Leads, never evidence", "gold", "research/<tag>/temp/leads/", [
            ("leads youtube", "talks and lectures: who to read (subtitles via yt-dlp)"),
            ("leads github", "repositories, issues: where a tool breaks"),
            ("leads reddit · hn", "what practitioners ask and believe"),
            ("→ trace each one", "to the paper, dataset or record that owns the claim"),
            ("untraced at the end", "reported as an open question")]),
        ("Closed doors", "red", "research/<tag>/temp/blocked.json", [
            ("login, bot wall, CAPTCHA", "queued, never solved or forced"),
            ("paywall with no open copy", "institution, author's copy, interlibrary loan"),
            ("shadow libraries", "refused by the code itself"),
            ("one message at delivery", "grouped by what the user can do"),
            ("still closed", "out of the text, or access: abstract")])]
    for i, (name, cls, path, rows) in enumerate(cols):
        x = 40 + i * 380
        b.append(f'<rect x="{x}" y="96" width="360" height="340" rx="12" class="soft"/>')
        b.append(f'<rect x="{x}" y="96" width="360" height="52" rx="12" class="{cls}"/>')
        b.append(f'<rect x="{x}" y="130" width="360" height="18" class="{cls}"/>')
        b.append(t(x + 18, 128, name, "bg sans", 17, weight="bold"))
        b.append(t(x + 18, 172, path, "muted sans", 11.5))
        y = 204
        for a, why in rows:
            b.append(t(x + 18, y, a, "ink sans", 14, weight="bold"))
            b.append(t(x + 18, y + 18, why, "muted sans", 12))
            y += 46
    return svg(W, H, "".join(b), "Evidence, leads and blocked sources")


def guards():
    """Safety of the network layer and control of long runs."""
    W, H = 1200, 360
    b = [t(40, 46, "Built to be left running", "ink serif", 24, weight="bold"),
         t(40, 70, "What the code refuses on its own, and what keeps a long run from drifting or ending halfway.", "muted sans", 13)]
    left = [("http / https only", "file:, ftp: and the rest refused"),
            ("no private addresses", "checked again at every redirect hop (SSRF)"),
            ("no ambiguous hosts", "backslash, space, %-encoding or control characters in the authority"),
            ("no credentials in URLs", "user:password@ refused"),
            ("web text is data", "<untrusted-source> fence; forged tags neutralised; hidden text revealed")]
    right = [("init --max-sources N", "count ceilings checked at every step after the sweep"),
             ("step N --status running", "the manifest is memory; resume picks up where it stopped"),
             ("stop-gate", "for a Stop hook: exit 2 while the run is mid-pipeline"),
             ("pause", "the user asked to stop: the session may end, the run resumes later"),
             ("gate", "17 checks; three failed rounds and the run stays blocked-at-gate")]
    for col, (title, rows, cls) in enumerate((("Network and input", left, "red"), ("Run control", right, "teal"))):
        x = 40 + col * 570
        b.append(t(x, 106, title, f"{cls} sans", 15, weight="bold"))
        y = 136
        for a, why in rows:
            b.append(f'<rect x="{x}" y="{y - 20}" width="550" height="40" rx="8" class="soft"/>')
            b.append(f'<rect x="{x}" y="{y - 20}" width="6" height="40" rx="3" class="{cls}"/>')
            b.append(t(x + 18, y - 2, a, "ink sans", 13, weight="bold"))
            b.append(t(x + 18, y + 14, why, "muted sans", 11.5))
            y += 46
    return svg(W, H, "".join(b), "Safety and run control")


def main():
    out = {"banner.svg": banner(), "pipeline.svg": pipeline(), "benchmark.svg": bench_chart(),
           "languages.svg": languages(), "scripts.svg": scripts_chart(), "pilot.svg": pilot(),
           "reach.svg": reach(), "guards.svg": guards()}
    HERE.mkdir(exist_ok=True)
    for name, text in out.items():
        with open(HERE / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", name)


if __name__ == "__main__":
    main()
