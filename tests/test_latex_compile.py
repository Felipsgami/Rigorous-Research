# -*- coding: utf-8 -*-
"""Compiles the exported .tex for real. Skipped where no TeX engine is installed; CI installs TeX Live."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(HERE))
import fixtures as fx  # noqa: E402

ENGINE = next((e for e in ("latexmk", "xelatex", "lualatex", "pdflatex", "tectonic") if shutil.which(e)), None)


@unittest.skipUnless(ENGINE, "no TeX engine installed")
class TestLatexCompile(unittest.TestCase):
    def test_report_compiles_to_pdf(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            run = fx.build(tmp, "tex-run")
            out = run / "report.md"
            subprocess.run([sys.executable, str(SCRIPTS / "research.py"), "number", str(run / "draft.md"), str(run / "sources"),
                            "--out", str(out)], check=True, capture_output=True)
            extra = "\n\n## Extra\n\nAcentuação, “aspas”, 50%, R$ 10, α e β, a → b, ±2, item_1, x^2 em texto.\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
            out.write_text(out.read_text(encoding="utf-8") + extra, encoding="utf-8")
            for builtin in (True, False):
                with self.subTest(builtin=builtin):
                    args = [sys.executable, str(SCRIPTS / "research.py"), "export", str(out), "--formats", "tex",
                            "--compile-tex", "--force"] + (["--builtin-tex"] if builtin else [])
                    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
                    if not builtin and not shutil.which("pandoc"):
                        continue
                    self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-800:])
                    self.assertTrue((run / "report.pdf").exists())
                    (run / "report.pdf").unlink()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    @unittest.skipUnless(shutil.which("xelatex") or shutil.which("lualatex"), "needs XeLaTeX or LuaLaTeX")
    def test_non_latin_scripts_compile(self):
        sys.path.insert(0, str(SCRIPTS))
        import md_tex, research
        tmp = Path(tempfile.mkdtemp())
        try:
            md = ("# Terms in their own script\n\n"
                  "Motoori Norinaga wrote of *mono no aware* (物の哀れ); Laozi of 道; the Korean *han* is 한. "
                  "Al-Hariri's مقامات (Maqamat) and the Hebrew תורה sit next to Ἀλήθεια and дух, and a lone α stays math.\n\n"
                  "$$\\delta = r - V$$\n")
            tex_p = tmp / "scripts.tex"
            tex_p.write_text(md_tex.convert(md, "en"), encoding="utf-8")
            self.assertEqual(md_tex.check(tex_p.read_text(encoding="utf-8")), [])
            engine = shutil.which("latexmk") or shutil.which("xelatex") or shutil.which("lualatex")
            ok, log = research.compile_tex(tex_p, engine)
            self.assertTrue(ok, log[-1500:])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
