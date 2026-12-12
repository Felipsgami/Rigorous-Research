#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
md_tex.py · Markdown report → a standalone LaTeX document, without pandoc

Covers what the skill's reports use: title, headings, paragraphs, bold, italics, inline code,
links and bare URLs, bullet and numbered lists (one level of nesting), block quotes and
callouts ("> [!question] To verify"), pipe tables (longtable + booktabs), fenced code,
images, horizontal rules, and math: $...$ and $$...$$ pass through untouched, so every
formula stays exactly the LaTeX of the .md.

The preamble compiles with pdfLaTeX, XeLaTeX and LuaLaTeX (iftex picks the font setup);
CJK text needs XeLaTeX (xeCJK is loaded when present). `check()` validates the structure
(environments and braces balanced outside verbatim) before anyone tries to compile.

    python md_tex.py report.md [-o report.tex] [--lang pt|en|en-GB] [--numbered]
"""
import argparse, re, sys
from pathlib import Path

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
# text symbols pdfLaTeX cannot take as raw Unicode
UNI = {"→": r"\textrightarrow{}", "←": r"\textleftarrow{}", "·": r"\textperiodcentered{}", "…": r"\ldots{}",
       "≈": r"$\approx$", "≤": r"$\leq$", "≥": r"$\geq$", "≠": r"$\neq$", "×": r"$\times$", "±": r"$\pm$",
       "−": r"$-$", "°": r"\textdegree{}", "‼": "!!", "⇄": r"$\leftrightarrows$", "⇒": r"$\Rightarrow$",
       "⇔": r"$\Leftrightarrow$", "∈": r"$\in$", "∞": r"$\infty$", "√": r"$\surd$", "✓": r"\checkmark{}",
       "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$", "δ": r"$\delta$", "ε": r"$\varepsilon$", "θ": r"$\theta$",
       "λ": r"$\lambda$", "μ": r"$\mu$", "π": r"$\pi$", "σ": r"$\sigma$", "τ": r"$\tau$", "φ": r"$\varphi$",
       "χ": r"$\chi$", "ψ": r"$\psi$", "ω": r"$\omega$", "Δ": r"$\Delta$", "Σ": r"$\Sigma$", "Ω": r"$\Omega$",
       "\u00a0": "~", "\u202f": r"\,"}
BABEL = {"pt": "brazilian", "en": "american", "en-us": "american", "en-gb": "british", "es": "spanish",
         "fr": "french", "de": "ngerman", "de-ch": "nswissgerman", "it": "italian"}

PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
\usepackage{iftex}
\ifPDFTeX
  \usepackage[utf8]{inputenc}
  \usepackage[T1]{fontenc}
  \usepackage{lmodern}
  \usepackage{textcomp}
\else
  \usepackage{fontspec}
  \ifXeTeX\IfFileExists{xeCJK.sty}{\usepackage{xeCJK}}{}\fi
\fi
\usepackage[%(babel)s]{babel}
\usepackage[a4paper,margin=2.5cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{microtype}
\usepackage{booktabs,longtable,array}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\setlength{\parskip}{0.5em}
\setlength{\parindent}{0pt}
\renewcommand{\arraystretch}{1.25}
\newenvironment{callout}[1]{\begin{quote}\textbf{#1}\par}{\end{quote}}
"""


GREEK_RUN = re.compile(r"([Ͱ-Ͽἀ-῿]{2,})")
RTL_RUN = re.compile(r"([֐-׿؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]"
                     r"[֐-׿؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿‌‍\sً-ٟ]*)")
SCRIPTS = {"cjk": r"[぀-ヿ㐀-䶿一-鿿가-힯豈-﫿]",
           "arabic": r"[؀-ۿݐ-ݿࢠ-ࣿ]", "hebrew": r"[֐-׿]",
           "cyrillic": r"[Ѐ-ӿ]", "greek": r"[Ͱ-Ͽἀ-῿]{2,}",
           "devanagari": r"[ऀ-ॿ]", "thai": r"[฀-๿]"}


def scripts_in(text):
    return {k for k, rx in SCRIPTS.items() if re.search(rx, text)}


def esc(s):
    """Escape for LaTeX. A Greek WORD stays Greek (Ἀλήθεια); a lone Greek letter becomes math (α → $\\alpha$).
    Arabic and Hebrew runs are wrapped so babel sets them right to left."""
    if RTL_RUN.search(s):
        parts = RTL_RUN.split(s)
        return "".join(
            (r"\foreignlanguage{" + ("hebrew" if re.search(r"[֐-׿]", p) else "arabic") + "}{" + p.strip() + "}"
             + (" " if p.endswith(" ") else "")) if i % 2 else _esc(p) for i, p in enumerate(parts))
    return _esc(s)


def _esc(s):
    if GREEK_RUN.search(s):
        return "".join(p if i % 2 else _esc_chars(p) for i, p in enumerate(GREEK_RUN.split(s)))
    return _esc_chars(s)


def _esc_chars(s):
    out = []
    for ch in s:
        if ch in SPECIAL:
            out.append(SPECIAL[ch])
        elif ch in UNI:
            out.append(UNI[ch])
        else:
            out.append(ch)
    return "".join(out)


INLINE = re.compile(r"(\$\$[^$]+\$\$|(?<![\\$\w])\$(?!\s)[^$\n]+?(?<!\s)\$(?![\w$])|`[^`]+`|!\[[^\]]*\]\([^)]+\)|"
                    r"\[[^\]]+\]\([^)]+\)|https?://[^\s)>\]]+|\*\*[^*]+\*\*|__[^_]+__|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*])|"
                    r"(?<![\w_])_[^_\s][^_]*?_(?![\w_])|\"[^\"\n]+\"|“[^”\n]+”)")


def inline(s):
    out, pos = [], 0
    for m in INLINE.finditer(s):
        out.append(esc(s[pos:m.start()]))
        t = m.group(0)
        if t.startswith("$"):
            out.append(t)
        elif t.startswith("`"):
            out.append(r"\texttt{" + esc(t[1:-1]) + "}")
        elif t.startswith("!["):
            mm = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", t)
            out.append(r"\includegraphics[width=0.9\linewidth]{" + mm.group(2) + "}")
        elif t.startswith("["):
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", t)
            out.append(r"\href{" + mm.group(2).replace("%", r"\%").replace("#", r"\#") + "}{" + inline(mm.group(1)) + "}")
        elif t.startswith("http"):
            out.append(r"\url{" + t.replace("%", r"\%").replace("#", r"\#") + "}")
        elif t.startswith(("**", "__")):
            out.append(r"\textbf{" + inline(t[2:-2]) + "}")
        elif t.startswith(("*", "_")):
            out.append(r"\emph{" + inline(t[1:-1]) + "}")
        elif t.startswith(('"', "“")):
            out.append("``" + inline(t[1:-1]) + "''")
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[2:]]
    n = len(head)
    w = f"{0.95 / n:.3f}"
    spec = "".join(rf">{{\raggedright\arraybackslash}}p{{{w}\linewidth}}" for _ in range(n))
    out = [r"\begin{longtable}{" + spec + "}", r"\toprule",
           " & ".join(r"\textbf{" + inline(h) + "}" for h in head) + r" \\", r"\midrule", r"\endhead"]
    for r in body:
        r = (r + [""] * n)[:n]
        out.append(" & ".join(inline(c) for c in r) + r" \\")
    out += [r"\bottomrule", r"\end{longtable}"]
    return "\n".join(out)


SEC = {1: "section", 2: "section", 3: "subsection", 4: "subsubsection", 5: "paragraph", 6: "subparagraph"}


def convert(md, lang="en", numbered=False):
    lines = md.replace("\r\n", "\n").split("\n")
    if lines and lines[0].strip() == "---":  # YAML frontmatter is metadata, not text
        try:
            end = lines.index("---", 1)
            lines = lines[end + 1:]
        except ValueError:
            pass
    title, out, i = None, [], 0
    star = "" if numbered else "*"
    stack = []  # open list environments with their indent

    def close_lists(indent=-1):
        while stack and stack[-1][1] > indent:
            out.append(r"\end{" + stack.pop()[0] + "}")

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            close_lists()
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out += [r"\begin{verbatim}"] + lines[i + 1:j] + [r"\end{verbatim}"]
            i = j + 1
            continue
        if s.startswith("$$"):
            close_lists()
            buf = [s[2:]]
            if s.endswith("$$") and len(s) > 4:
                buf = [s[2:-2]]
                j = i
            else:
                j = i + 1
                while j < len(lines) and "$$" not in lines[j]:
                    buf.append(lines[j])
                    j += 1
                if j < len(lines):
                    buf.append(lines[j].split("$$")[0])
            body = "\n".join(b for b in buf).strip()
            out.append(body if body.startswith(r"\begin{") else r"\[" + "\n" + body + "\n" + r"\]")
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            close_lists()
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1 and title is None:
                title = text
            else:
                out.append("\\" + SEC[level] + star + "{" + inline(text) + "}")
            i += 1
            continue
        if re.match(r"^\|.*\|$", s) and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            close_lists()
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        if s.startswith(">"):
            close_lists()
            j, buf = i, []
            while j < len(lines) and lines[j].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[j]))
                j += 1
            co = re.match(r"^\[!(\w+)\]\s*(.*)$", buf[0].strip())
            if co:
                out.append(r"\begin{callout}{" + inline(co.group(2) or co.group(1).capitalize()) + "}")
                out.append("\n".join(inline(b) for b in buf[1:]))
                out.append(r"\end{callout}")
            else:
                out.append(r"\begin{quote}" + "\n" + "\n\n".join(inline(b) for b in buf if b.strip()) + "\n" + r"\end{quote}")
            i = j
            continue
        lm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", ln)
        if lm:
            indent = len(lm.group(1).replace("\t", "    "))
            env = "enumerate" if lm.group(2)[0].isdigit() else "itemize"
            if not stack or indent > stack[-1][1]:
                out.append(r"\begin{" + env + "}" + ("[label=\\arabic*.]" if env == "enumerate" else ""))
                stack.append((env, indent))
            else:
                close_lists(indent)
                if stack and stack[-1][0] != env and stack[-1][1] == indent:
                    out.append(r"\end{" + stack.pop()[0] + "}")
                if not stack or stack[-1][1] < indent or stack[-1][0] != env:
                    out.append(r"\begin{" + env + "}" + ("[label=\\arabic*.]" if env == "enumerate" else ""))
                    stack.append((env, indent))
            item = lm.group(3)
            if env == "enumerate":
                out.append(r"\item[" + esc(lm.group(2).rstrip(".)")) + ".] " + inline(item))
            else:
                out.append(r"\item " + inline(item))
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
            close_lists()
            out.append(r"\medskip\noindent\rule{\linewidth}{0.4pt}\medskip")
            i += 1
            continue
        if not s:
            if stack and i + 1 < len(lines) and re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i + 1]):
                i += 1
                continue
            close_lists()
            out.append("")
            i += 1
            continue
        close_lists()
        para = [s]
        j = i + 1
        while j < len(lines) and lines[j].strip() and not re.match(r"^(#{1,6}\s|>|```|\$\$|\||\s*([-*+]|\d+[.)])\s)", lines[j].strip()):
            para.append(lines[j].strip())
            j += 1
        out.append(inline(" ".join(para)))
        i = j
    close_lists()
    babel = BABEL.get(lang.lower(), "english")
    doc = PREAMBLE % {"babel": babel}
    sc = scripts_in(md)
    if sc:
        # non-Latin script: needs a Unicode engine (XeLaTeX or LuaLaTeX) and fonts that have the glyphs.
        # Each font is tried in order and skipped if absent, so the file compiles on any TeX Live with the
        # usual CJK and Arabic packages; with none of them, the engine says which glyph is missing.
        extra = ["% requires: xelatex or lualatex (non-Latin script: " + ", ".join(sorted(sc)) + ")",
                 r"\ifPDFTeX\errmessage{This document contains " + ", ".join(sorted(sc)) +
                 r" script: compile it with XeLaTeX or LuaLaTeX}\fi",
                 r"\ifPDFTeX\else",
                 r"  \IfFontExistsTF{Noto Serif}{\setmainfont{Noto Serif}}{\IfFontExistsTF{CMU Serif}{\setmainfont{CMU Serif}}{}}"]
        if "cjk" in sc:
            extra += [r"  \ifXeTeX\usepackage{xeCJK}\else\usepackage{luatexja-fontspec}\fi",
                      r"  \def\cjkfont#1{\IfFontExistsTF{#1}{\ifXeTeX\setCJKmainfont{#1}\else\setmainjfont{#1}\fi}}",
                      r"  \IfFontExistsTF{Noto Serif CJK JP}{\cjkfont{Noto Serif CJK JP}}{\IfFontExistsTF{Source Han Serif}{\cjkfont{Source Han Serif}}"
                      r"{\IfFontExistsTF{FandolSong}{\cjkfont{FandolSong}}{\IfFontExistsTF{MS Mincho}{\cjkfont{MS Mincho}}{}}}}"]
        if "arabic" in sc:
            extra += [r"  \babelprovide[import]{arabic}",
                      r"  \IfFontExistsTF{Amiri}{\babelfont[arabic]{rm}{Amiri}}{\IfFontExistsTF{Noto Naskh Arabic}{\babelfont[arabic]{rm}{Noto Naskh Arabic}}{}}"]
        if "hebrew" in sc:
            extra += [r"  \babelprovide[import]{hebrew}",
                      r"  \IfFontExistsTF{David CLM}{\babelfont[hebrew]{rm}{David CLM}}{\IfFontExistsTF{Noto Serif Hebrew}{\babelfont[hebrew]{rm}{Noto Serif Hebrew}}{}}"]
        extra.append(r"\fi")
        bidi = "bidi=default," if sc & {"arabic", "hebrew"} else ""
        doc = doc.replace(r"\usepackage[" + babel + "]{babel}", r"\usepackage[" + bidi + babel + "]{babel}")
        doc = doc.replace(r"\usepackage[a4paper,margin=2.5cm]{geometry}", "\n".join(extra) + "\n" + r"\usepackage[a4paper,margin=2.5cm]{geometry}")
    if title:
        doc += "\\title{" + inline(title) + "}\n\\date{}\n"
    doc += "\\begin{document}\n" + ("\\maketitle\n" if title else "") + "\n".join(out).strip() + "\n\\end{document}\n"
    return re.sub(r"\n{3,}", "\n\n", doc)


def guess_lang(md):
    w = re.findall(r"\b\w+\b", md.lower())
    stop = {"pt": {"que", "não", "uma", "para", "com", "dos", "das", "pela", "são", "também", "é"},
            "en": {"the", "and", "that", "with", "which", "from", "this", "are", "was"},
            "es": {"que", "los", "las", "una", "para", "con", "del", "por", "también", "está", "es"},
            "fr": {"les", "des", "une", "pour", "avec", "dans", "qui", "est", "pas", "sur", "du"},
            "de": {"der", "die", "das", "und", "nicht", "mit", "eine", "ist", "auch", "für", "von"}}
    score = {k: sum(x in v for x in w) for k, v in stop.items()}
    best = max(score, key=score.get)
    if best == "en" or score[best] == 0:
        return "en-gb" if re.search(r"\b(colour|analyse|centre|behaviour|organisation)\b", md, re.I) else "en"
    return best  # Swiss German (no ß) is chosen with --lang de-ch: "dass" and "muss" are standard German too


def check(tex):
    """Structural validation without a TeX engine: environments and braces balance outside
    verbatim, math delimiters pair up. Returns a list of problems."""
    probs = []
    body = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", tex, flags=re.S)
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", body):
        if m.group(1) == "begin":
            stack.append(m.group(2))
        elif not stack or stack.pop() != m.group(2):
            probs.append(f"\\end{{{m.group(2)}}} without a matching \\begin")
    probs += [f"\\begin{{{e}}} never closed" for e in stack]
    nob = re.sub(r"\\[{}$%&#_]", "", body)
    if nob.count("{") != nob.count("}"):
        probs.append(f"unbalanced braces ({nob.count('{')} open, {nob.count('}')} close)")
    if body.count(r"\[") != body.count(r"\]"):
        probs.append("unbalanced \\[ \\] display math")
    if len(re.findall(r"(?<!\\)\$", body)) % 2:
        probs.append("odd number of $ math delimiters")
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("-o", "--out")
    ap.add_argument("--lang")
    ap.add_argument("--numbered", action="store_true")
    a = ap.parse_args()
    md = Path(a.file).read_text(encoding="utf-8")
    tex = convert(md, a.lang or guess_lang(md), a.numbered)
    out = Path(a.out or Path(a.file).with_suffix(".tex"))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(tex)
    p = check(tex)
    print(f"{out} · {'OK' if not p else 'PROBLEMS: ' + '; '.join(p)}")
    sys.exit(1 if p else 0)


if __name__ == "__main__":
    main()
