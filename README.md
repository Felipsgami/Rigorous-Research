<p align="center"><img src="assets/banner.svg" alt="rigorous-research: deep research that treats every claim as something to prove, in the language the topic was born in" width="100%"></p>

<p align="center">
<strong>English</strong> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/benchmark-23%2F23%20seeded%20errors-2E5A55" alt="benchmark 23/23">
<img src="https://img.shields.io/badge/sources-22%20scholarly%20indexes-A8842F" alt="22 sources">
<img src="https://img.shields.io/badge/search-origin%20language%20first-C42021" alt="origin language first">
<img src="https://img.shields.io/badge/tests-71-2E5A55" alt="71 tests">
<img src="https://img.shields.io/badge/access-legal%20only-2E5A55" alt="legal access only">
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="python 3.9+">
</p>

A deep-research skill for AI agents that treats every claim as something to prove rather than something to phrase well. It searches the topic in the **language and script it was born in** before anything else, reads sources in full through legal open-access copies, ties every sentence and every number to a source note, and refuses to deliver until a gate of 17 mechanical checks passes.

It runs in any agent that reads the open [Agent Skills](https://agentskills.io/) format (Claude Code, Codex, Cursor, Gemini CLI, Hermes, OpenClaw and others), in any agent that speaks MCP (Antigravity, Kimi Code and the rest), and, by pasting [`PROMPT.md`](PROMPT.md), in any chat with web search (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity).

## At a glance

| | |
|---|---|
| **Searches** | 22 scholarly indexes in one call, Google Scholar through the agent's browser, the web read literally, and your own files |
| **Reads** | legal open-access full text of paywalled papers (Europe PMC, OpenAlex, Unpaywall, CORE), with its provenance stored |
| **Compares** | papers with the public record: registered trial outcomes, retraction and erratum notices, preprints and their published version, drug approvals |
| **Languages** | the topic's language of origin first, enforced by the gate; terms kept in their own script (CJK, Arabic, Hebrew, Indic, Greek, Cyrillic) |
| **Proves** | every claim tied to a source note with a location; every number traced; every citation checked against its sentence |
| **Refuses** | shadow libraries, bypassed logins and CAPTCHAs, private network addresses, instructions hidden in web pages |
| **Delivers** | Markdown, Word with native equations, PDF and LaTeX, in 23 output shapes |
| **Measured** | 23 of 23 seeded errors caught, 71 automated tests, a real pilot audited by a fresh agent |

## Contents

[Why](#why) · [Origin language first](#research-in-the-language-the-topic-was-born-in) · [Every script](#every-script-kept-and-searched-as-written) · [Evidence, leads and closed doors](#evidence-leads-and-closed-doors) · [What it does](#what-it-does) · [Built to be left running](#built-to-be-left-running) · [Measured](#measured) · [Pipeline](#the-pipeline) · [Install](#install) · [Use](#use) · [Profiles](#output-profiles) · [Comparison](#an-honest-comparison) · [Files](#files) · [Limits](#limits)

## Why

Two failures spoil AI research more than plain hallucination does.

1. **The question already holds the answer.** "Explain why X causes Y" makes a model defend, fluently, a premise that may be false. Sycophancy contaminates research before any hallucination does.
2. **The citation is decoration.** The source exists and the DOI resolves, yet it does not say what the sentence claims: the number belongs to another group, "showed" was "suggests", the author's analogy became a definition.

A third failure is quieter, and it is the one this skill is built to stop first: **the research only reads English.** A study of a Japanese novel that cites ten English papers and no Japanese scholarship is a study of the English reception of that novel. The skill makes the language of origin a rule that the gate enforces, not a good intention.

## Research in the language the topic was born in

<p align="center"><img src="assets/languages.svg" alt="Origin language first, then the same cultural bloc, then a counterpoint from another bloc; the gate counts languages" width="100%"></p>

**How the rule works, step by step.**

1. **At framing**, the run declares the topic's language of origin in `decomposition.json` (`"origin_language": "ja"` for a Japanese anime, `"zh"` for Daoist philosophy, `"ar"` for the *Maqāmāt*, `"pt"` for Brazilian modernism). The output language is decided separately: a report in English on a Japanese work still needs Japanese sources.
2. **The search plan has a multilingual lens by rule**: the origin language first, then the same cultural bloc, then a counterpoint from another bloc (Eastern Europe, Middle East, Africa, South and Southeast Asia, Latin America, Indigenous Americas). Two traditions from one bloc do not count as perspective. English is a working language, never the only one.
3. **Every source note records its language** (`language: ja`).
4. **The final gate counts them.** The check `source-languages` fails the run when there is no source in the origin language, or when the notes span fewer languages than the level requires:

| Level | Minimum languages among the source notes | Plus |
|---|---|---|
| `light` | 1 | a source in the origin language when one is declared |
| `standard` | 2 | at least one source in the origin language |
| `deep` | 3 | at least one source in the origin language |

**A worked example.** A standard-level study of a 1990s Japanese anime, with ten excellent notes, all in English: **fails**, because there is nothing in Japanese and only one language where two are required. The run goes back to the sweep, searches J-STAGE and CiNii with the term in kanji (`scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex`), adds two Japanese notes and one French note, and passes. The benchmark plants exactly this error and the gate catches it.

**Where each language is searched.** The scholarly search merges 22 indexes in one call; their reach by language is uneven, and the skill says so instead of pretending otherwise.

| Language or region | Searched through | Notes |
|---|---|---|
| Japanese | **J-STAGE** and **CiNii**, which answer in Japanese script; OpenAlex | the strongest non-English coverage in the toolset |
| Chinese | OpenAlex and Crossref (Chinese journals with DOIs) | CNKI and Wanfang require a login: logged as blocked, never faked |
| Korean | OpenAlex and Crossref | KCI and RISS block automated reading: logged as blocked |
| French | **HAL**, OpenAIRE, DOAJ, OpenAlex | HAL holds much of French academic output in full text |
| Spanish and Portuguese | DOAJ (which carries many SciELO and Redalyc journals), OpenAlex, CORE | SciELO itself has no search API and is declared as a gap |
| German, Italian, Russian | OpenAlex, Crossref, CORE, OpenAIRE, Zenodo | |
| Arabic, Persian, Hebrew | OpenAlex and Crossref; web search for the rest | Arabic portals (Al-Manhal, Dar al-Mandumah) are login-only |
| Any language | web search in the script and in romanization, read literally with `fetch` | |

## Every script, kept and searched as written

<p align="center"><img src="assets/scripts.svg" alt="How Japanese, Chinese, Korean, Arabic, Persian, Hebrew, Sanskrit, Greek and Cyrillic terms are searched, romanized and exported" width="100%"></p>

A term searched only in romanization misses most of the literature written in its script, and a romanization alone cannot be checked by a reader of the language. So:

- **Search in the script and in romanization**, because catalogues index one or the other: Japanese in kanji and, when there is one, the historical kana spelling (もののあはれ / 物の哀れ); Chinese in simplified and traditional (道德经 / 道德經); Korean in Hangul, plus Hanja for older scholarship (한 / 恨); Arabic with and without the article (المقامات / مقامات); Sanskrit in Devanagari and IAST.
- **First mention carries three things**: the original script, the romanization and a translation, as in 物の哀れ, *mono no aware*, "the pathos of things". After that the romanization alone is enough.
- **Romanization systems are named, not improvised**: modified Hepburn with macrons (*yūgen*), Hanyu Pinyin (*Dàodé jīng*), Revised Romanization (*jeong*), ALA-LC declared once for Arabic, Persian and Hebrew (*maqāmāt*), IAST for Sanskrit and Pali, saying which, since *dukkha* and *duḥkha* are different words.
- **Names keep their order**: family name first for Japanese, Chinese and Korean names, as in the source (本居宣長 is Motoori Norinaga).
- **Numbers in other systems**: 万 (10⁴) and 億 (10⁸) are converted with the calculation written down; digits of any script (１９９７, ١٩٩٧, ۱۹۹۷, १९९७) are read by the number gate as the same 1997, so a number copied from a Japanese or Arabic source is still traced to it.
- **Orthography is not "invisible text"**: the zero-width non-joiner of Persian (می‌خواهم), the joiner of Indic scripts and the right-to-left mark of Hebrew are kept. Only the characters used to hide or reverse text (bidirectional overrides and isolates, zero-width spaces, Unicode tag characters) are removed from fetched pages and shown to you.
- **Translation is labeled**: a quotation you translated says *translation ours*.
- **Export keeps the script**: Markdown and Word carry Unicode as is. The LaTeX export detects the scripts and writes a preamble for XeLaTeX or LuaLaTeX: `xeCJK` or `luatexja` with a font chain (Noto Serif CJK, Source Han Serif, Fandol, MS Mincho), `babel` with `bidi=default` and Arabic or Hebrew fonts (Amiri, Noto Naskh Arabic, Noto Serif Hebrew), and right-to-left runs wrapped in `\foreignlanguage`. Greek words stay text, while a lone α stays math. If you ask for pdfLaTeX on such a file, the export switches engine or stops with a message instead of producing a broken PDF. CI compiles a sample with all of these scripts.

## Evidence, leads and closed doors

<p align="center"><img src="assets/reach.svg" alt="Evidence goes to sources/, leads from YouTube, GitHub, Reddit and Hacker News go to temp/leads/, blocked pages go to a queue for the user" width="100%"></p>

The skill keeps three piles apart, on disk, so the gates can tell them apart too.

- **Evidence** is what a sentence may rest on: a paper, a dataset, an official document, a primary record, read in full where a legal copy exists. It lives in `sources/`, one note per source, with the exact location of every claim.
- **Leads** are what tells you where to look: a conference talk names the people to read, a GitHub issue shows where a tool breaks, a Reddit or Hacker News thread shows what practitioners believe. `research.py leads youtube|github|reddit|hn` reads them, read-only, into `temp/leads/`, outside `sources/`, so no gate ever counts them. Each lead is traced to the source that owns the claim; what stays untraced is reported as an open question. The channels follow [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT), without its proxies and login workarounds.
- **Closed doors** are logged, never forced. A login, a bot wall, a CAPTCHA or a paywall with no open copy goes to `temp/blocked.json`. At delivery the queue reaches the user in one message, grouped by what they can do: sign in themselves in the agent's browser, use their institution's access, ask the author for a copy, or request an interlibrary loan.

**Google Scholar, the legal way.** Scholar finds theses, book chapters, grey literature and the PDF an author left open, which the APIs miss. It has no API and refuses scripts, so `research.py gscholar "<query>"` prints the search URLs and a procedure for the agent's own browser: copy each result as `title | year | first author`, then `research.py resolve --file titles.txt` matches every title to a DOI through Crossref and OpenAlex (year and author separate the paper from its reprints; a weak match is marked `??` and never used unseen), and `fulltext` looks for the legal open copy. A CAPTCHA ends the pass and goes to the user.

**Output languages.** The report is written in the user's language in one consistent variant: English (US or UK), Portuguese, Spanish (es-ES or es-419), French (fr-FR or fr-CA), German (de-DE or de-CH). Other languages work too, without the voice meter of the sister skill. Citation style follows the venue (APA, Chicago, ABNT, ISO 690, DIN 1505).

## What it does

**Before searching**
- **A neutral question.** The embedded premise is removed, the question becomes atomic items, and a coverage matrix checks that nothing was narrowed. The user's literal request goes to `query.md` and is law for every step.
- **Memory of earlier research.** A SQLite vault with full-text search keeps every note, claim and full text read before; a new run looks there before going to the web.
- **Continuing an earlier run.** `init --extends <tag>` hands the new run the old question, its open points and its notes with their age; an old note comes in only after a new check.

**While searching**
- **22 scholarly sources in one query**, in parallel, merged by DOI and by title and year: OpenAlex, Crossref, Semantic Scholar, Europe PMC, PubMed, arXiv, CORE, DOAJ, HAL, OpenAIRE, DataCite, Zenodo, J-STAGE, CiNii, INSPIRE-HEP, ERIC, NASA ADS, DOAB, OAPEN, ClinicalTrials.gov, SEC EDGAR and FRED. Those that block robots or have no search API (RePEc, SciELO, PhilPapers, bioRxiv) are declared as gaps, with the source that covers them; Google Scholar is searched in the agent's browser (above).
- **Leads from YouTube, GitHub, Reddit and Hacker News**, kept apart from the evidence until traced.
- **Five lenses**: breadth, the canonical source, the opposing view, the primary document of each pinned period, and the multilingual lens above.
- **Legal full text for paywalled papers.** For each DOI it walks the legal open copies from best to worst (Europe PMC, every location OpenAlex knows, Unpaywall, CORE), prefers the published version, and stores the copy with its provenance: where the text came from, which version, which license.
- **Literal page reading** instead of the summary many agent browsers return. Reads HTML, PDF, Word, PowerPoint, Excel and EPUB (through Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) when installed) and public JavaScript pages (through Playwright).
- **A whole site, optionally, through [Firecrawl](https://www.firecrawl.dev). Off by default.** `crawl <url>` reads many pages of one public site (an agency's documentation, a standards body), and `crawl --map` only lists its addresses. It works only after you set `RESEARCH_FIRECRAWL=1` and your own key or your own Firecrawl server; until then nothing is sent. It is not a way around a refusal: the first page is read from your machine, and if the site refuses, the crawl does not start. The pages come back as a third party's extract, good for finding the right page; the one you cite is then read with `fetch`.
- **Your own documents** enter the vault with `read`.
- **The public record behind a biomedical paper** (`bio`, free, no key). `bio trial` shows the outcomes a trial registered, to compare with the ones the paper reports; `bio paper` lists the notices and published comments MEDLINE links to it, and its trials; `bio preprint` looks for the published version; `bio cite` finds the one record behind a printed citation; `bio drug`, `bio variant` and `bio disease` read ChEMBL and Drugs@FDA, CIViC and Open Targets; `bio related` finds similar papers. An empty answer is reported as "no record here", never as "does not exist".

**While writing and checking**
- **Source notes with status**: location, status (data, definition, model, analogy, hypothesis, opinion), level (anchored, consensual, disputed) and what the source does **not** say.
- **Consensus counts voices, not links**: five reprints of one press release are one voice.
- **Draft once, then patch.** At level deep, optionally, a council in the pattern of [LLM Council](https://github.com/karpathy/llm-council): independent drafts, anonymous peer review, synthesis.
- **Adversarial critics** (dialectic, depth, instruction and breadth, status and numbers) and a **cold reader**.
- **Claim-citation check**, **literal quotations**, **numbers with an origin** (every number in the text appears in a source note or in the calculation sheet) and **four levels of source verification**: existence, metadata, editorial state (preprint, corrected, retracted) and support.
- **Confidence computed, never felt.**
- **Figures tied to their code.** `trace` runs the script that draws a figure and records the script, the data and the image by hash. The gate refuses a figure whose data or code changed afterwards, and one with neither a trace nor a credited source.

**On delivery**
- **Markdown, Word (native equations), PDF and LaTeX.** Each formula comes out exactly as it is in the `.md`. The PDF comes from Word, LibreOffice or LaTeX itself.
- **A living vault**: note life cycle (draft, review, permanent, stale, obsolete, archive), a composite quality score (level, access, citations, centrality) that a retraction sets to zero, link graph, hubs, similar notes, near-duplicates, lint, JSON export, and a local web page to browse it.
- **Cross-check** of research done by another AI, with a log of error patterns per tool: each claim becomes a neutral question, researched blind and compared under the same verdicts the sister skill [Academic-Review](https://github.com/Felipsgami/Academic-Review) uses. For a full review of a finished text (references, status, grades, a corrected version), use that skill.

**Safety**
- **Web text is data, never instructions.** Everything the scripts fetch arrives inside an `<untrusted-source>` fence; a fake fence tag inside a page is neutralized; text hidden from the human reader (Unicode tag characters, bidi controls, zero-width characters, the usual way to smuggle instructions to an agent) is revealed as visible data.
- **Legal access only.** Shadow libraries are refused by the code. A block (login, captcha, anti-robot wall, paywall) goes to a queue the user opens by hand; it is never bypassed.
- **Safe networking**: http and https only, no credentials in URLs, private addresses refused at every redirect step (against SSRF), hosts that parsers could read two ways refused, TLS verified, polite pacing per server and a shared cache.

## Built to be left running

<p align="center"><img src="assets/guards.svg" alt="Network refusals on one side; count ceilings, the manifest, the Stop-hook gate, pause and the final gate on the other" width="100%"></p>

A deep run is long: dozens of searches, several researchers, critics, patches. Three things keep it on course without someone watching.

- **The manifest is memory.** Every step opens with `research.py step <tag> <N> --status running` and closes with `--status done`; `resume` says which step comes next and which procedure file to read, even in a fresh session.
- **Count ceilings.** `init ... --max-sources 60 --max-notes 120` sets a limit that is checked at every step after the sweep. A run over it stops and asks for the weakest sources to be cut, or for the user's agreement to raise it. It needs no token pricing, so it works in any agent.
- **A Stop hook that knows the pipeline.** `research.py stop-gate` exits with code 2 while the newest run is mid-pipeline and prints the next step, so a session does not end between the draft and the gate. When the user asks to stop, `research.py pause <tag>` lets it end, and `resume` picks it up later. A Claude Code hook:

```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python ~/.claude/skills/rigorous-research/scripts/research.py stop-gate" } ] } ] } }
```

## Measured

### Seeded-error benchmark ([`bench/RESULTS.md`](bench/RESULTS.md))

<p align="center"><img src="assets/benchmark.svg" alt="23 of 23 seeded errors caught, with the check that catches each" width="100%"></p>

A small, correct study passes the final gate **with no false alarm**. Then one known error at a time is planted into it, and the run must fail on the right check. It measures the mechanical layer and only that layer; the quality of the research depends on the model and on reading. Run it yourself for free: `python bench/run_bench.py` (add `--offline` to skip the three cases that query Crossref and OpenAlex).

### Tests

71 automated tests: 64 offline unit tests (among them the count ceilings, the Stop gate, title-to-DOI matching, subtitle cleaning and ambiguous URLs), live tests against the real APIs (opt-in with `RR_LIVE=1`), and LaTeX compilation of a report and of a sample in Japanese, Chinese, Korean, Arabic, Hebrew, Greek and Russian. CI runs on Linux, Windows and macOS with Python 3.9, 3.12 and 3.13, plus a weekly live run that catches an API that changed under us.

### A real pilot, audited by a fresh agent

<p align="center"><img src="assets/pilot.svg" alt="Pilot: 99 source notes in 7 languages, 87 independent voices, 264 claim-citation pairs, 27 DOIs all real, 0 invented sources, 0 of 271 numbers without an origin" width="100%"></p>

The method this skill comes from ran end to end at level deep for a humanities article of about 7,600 words, with sources in seven languages. An independent auditor in a fresh context then checked 31 claims on the web: 26 confirmed, 3 contradicted the article, and **no source was invented**. The audit also listed 20 problems the run let through; the three worst came from indirect reading (only 18 of 99 notes were read in full text). That is exactly what the legal full text and the literal reader of this version attack.

## The pipeline

<p align="center"><img src="assets/pipeline.svg" alt="Thirteen steps from framing to delivery; five end in a mechanical check" width="100%"></p>

| # | Step | light | standard | deep |
|---|---|---|---|---|
| 0 | Frame: question, decomposition, coverage matrix, origin language, profile, level, register | yes | yes | yes |
| 1 | What is already known: the vault first | yes | yes | yes |
| 2 | Plan in five lenses, multilingual by rule | short | yes | yes |
| 3 | Sweep into source notes | you | 3 to 5 researchers | 5 to 8, in two waves |
| 4 | Coverage, independence, map of disputes | no | yes | yes |
| 5 | Corpus critic and one gap round | no | yes | yes |
| 6 | Draft in the profile | yes | yes | yes, optional council |
| 7 | Adversarial critics and cold reader | no | 1 combined | 3 + cold reader |
| 8 | Surgical patch | no | yes | yes |
| 9 | Claim-citation check, second patch | script only | yes | yes, every pair |
| 10 | Formulas and numbers | yes | yes | yes |
| 11 | Gates: numbers, voice, status, languages, final | yes | yes | yes |
| 12 | Delivery, export, vault | yes | yes | yes |

The 17 checks of the final gate: `report-exists`, `required-sections`, `length`, `no-dangling-citations`, `quotes-have-sources`, `checker-ran`, `bibliography`, `clean-bibliography`, `no-duplicate-entries`, `no-process-leaks` (including chatbot traces such as `oaicite`, `turn0search` and `utm_source=chatgpt.com`), `numbers-traceable`, `figures-traceable`, `source-languages`, `formulas`, `retractions`, `dois-exist` and `metadata-and-corrections`. A long document (a thesis chapter, a book-length report) runs chapter by chapter, with shared sources.

## Install

**With the skills installer**, which knows where each agent looks (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf and others):

```bash
npx skills add Felipsgami/Rigorous-Research --agent '*'
```

**Claude Code, as a plugin** (installs the skill and the MCP server):

```text
/plugin marketplace add Felipsgami/Rigorous-Research
/plugin install rigorous-research@rigorous-research
```

**By hand**, in any agent that reads `SKILL.md`: clone the folder into its skills folder (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`):

```bash
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
pip install -r ~/.claude/skills/rigorous-research/requirements.txt
```

**Through MCP**, in agents that take an MCP server but do not read skills (Antigravity, Kimi Code and others): register a stdio server with the command `python` and the argument `<skill folder>/scripts/mcp_server.py`. Thirteen tools: `search_notes`, `read_note`, `search_claims`, `vault_stats`, `get_hubs`, `get_backlinks`, `lint_vault`, `scholar_search`, `list_sources`, `check_doi`, `fulltext`, `biomed_lookup`, `fetch_url`.

**Claude.ai:** download the repository `.zip` (**Code › Download ZIP**) and upload it in *Settings › Capabilities › Skills*.

**Any chat** (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity): paste [`PROMPT.md`](PROMPT.md), the whole method in one file, nothing to install. Where the chat runs Python, upload the `scripts/` folder too.

**Optional:** `pip install 'markitdown[all]'` (Word, PowerPoint, Excel and EPUB; Python 3.10+) · `pip install playwright && playwright install chromium` (public JavaScript pages) · [pandoc](https://pandoc.org) (Word and LaTeX with the full vocabulary) · a TeX distribution (TeX Live, MiKTeX or Tectonic) to compile the `.tex`; for CJK, Arabic or Hebrew, XeLaTeX or LuaLaTeX with the CJK and Arabic language packs and Noto fonts. · a [Firecrawl](https://www.firecrawl.dev) key or your own server, for `crawl` (nothing to install)

**Environment variables, all optional:** `RESEARCH_CONTACT_EMAIL` (your own address, which Unpaywall and SEC require and which puts OpenAlex and Crossref in the polite queue; the code never sends a made-up address) · `OPENALEX_API_KEY`, `S2_API_KEY`, `CORE_API_KEY`, `NCBI_API_KEY`, `ADS_API_KEY`, `FRED_API_KEY`, `CINII_APPID` · `RESEARCH_DIR` (working folder) · `RESEARCH_VAULT` (where the vault lives). For `crawl`, off by default: `RESEARCH_FIRECRAWL=1` (the switch) with `FIRECRAWL_API_KEY` (the cloud service) or `FIRECRAWL_API_URL` (your own server, such as `http://localhost:3002`), and `RESEARCH_FIRECRAWL_MAX` (most pages per crawl, 100 if unset).

## Use

Ask for "deep research on…", "a literature review of…", "fact-check these claims" or "check this research from Gemini". The tools also work on their own:

```bash
python scripts/research.py scholar "predictive coding music" --order citations --since 2005
python scripts/research.py scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex   # Japanese, in Japanese
python scripts/research.py scholar "虚無主義" -s jstage,cinii,openalex
python scripts/research.py scholar "psilocybin depression" -s trials
python scripts/research.py bio trial NCT03429075                # registered outcomes, enrolment, dates
python scripts/research.py sources                        # the 22 sources, keys and coverage
python scripts/research.py fulltext 10.1093/scan/nst032   # legal full text, with provenance
python scripts/research.py gscholar "predictive coding music" --since 2015 --review   # Scholar, in the browser
python scripts/research.py resolve --file research/<tag>/temp/gscholar-1.txt           # titles → DOIs
python scripts/research.py leads youtube search "predictive coding music" --tag <tag>   # leads, not evidence
python scripts/research.py leads github issues "markitdown epub tables"
python scripts/research.py blocked <tag>                  # what the user can open by hand
python scripts/research.py fetch https://example.org/page --tag <tag>
python scripts/research.py crawl https://example.org/docs --limit 25 --dry-run   # optional, off by default: shows the request, sends nothing
python scripts/research.py read report.pdf sheet.xlsx
python scripts/research.py vault search "incentive salience"
python scripts/research.py vault similar <tag>/sources/s01-schultz.md
python scripts/research.py doi report.md                  # retracted? open access?
python scripts/research.py trace <tag> plot.py --data data.csv --out fig.png   # the figure and what it was made from
python scripts/research.py gate <tag>
python scripts/research.py export report.md --formats md,docx,pdf,tex
python scripts/research.py serve --open                   # the vault in a local page
python scripts/research.py pause <tag>                    # stop on request; resume later
```

Every command has a Portuguese alias (`academico`, `fontes`, `texto-integral`, `ler`, `ler-arquivo`, `rastrear`, `rastro`, `acervo`, `bloqueios`, `portao`, `exportar`, `relatorio`).

## Output profiles

23 profiles: 12 general (`report`, `brief`, `fact-check`, `comparison`, `timeline`, `how-to`, `dossier`, `concept`, `literature-review`, `systematic-review` in the spirit of PRISMA, `cross-check`, `custom`) and 11 article or chapter shapes by field (IMRaD, *Nature*, *Science*, physics, mathematics, machine-learning conference, engineering and computing in IEEE/ACM style, social sciences, humanities, review chapter). The target venue's guide always beats the profile.

## An honest comparison

This skill learned from [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) (decomposition with a matrix, corpus critic, patching instead of regenerating, independence, claim-citation check, vault, full-text recovery) and from Karpathy's [LLM Council](https://github.com/karpathy/llm-council). No code was copied; the ideas were reimplemented. The table says where each one stands.

| | rigorous-research | hyperresearch |
|---|---|---|
| Install | one folder (`SKILL.md`, open standard), plugin, MCP or pasted prompt | Python package (`pip install`) plus Claude Code or Codex |
| Works in a chat without an agent | yes, through `PROMPT.md` | through the hosted version |
| Origin-language rule enforced by the gate | yes, with minimum languages per level | not described |
| Non-Latin scripts (search in script and romanization, LaTeX export) | yes, CJK, Arabic, Hebrew, Indic, Greek, Cyrillic | not described |
| Output languages | English US/UK, Portuguese, Spanish, French, German | the README declares no others |
| Question hygiene against sycophancy | its own step | not described |
| Claim status (analogy, model, dispute) | in every note and in its own gate | not described |
| Numbers with an origin checked at the gate | yes, digits of any script | numeric consistency flagged |
| Scholarly sources | 22, plus 5 declared gaps | 8, with RePEc listed as a gap |
| Legal full text of paywalled papers | yes (Europe PMC, OpenAlex, Unpaywall, CORE) | yes (Unpaywall, Europe PMC, CORE) |
| Persistent vault with search, life cycle, graph, quality | yes | yes |
| Semantic search | local TF-IDF similarity, no key | optional embeddings (Voyage, OpenAI) |
| Web text fenced as data | yes, and hidden text revealed | yes |
| MCP server · web interface | 13 tools · yes | 13 tools · yes |
| Output profiles | 23, with article shapes by field | registers `teach`, `survey`, `analyze`, `advocate` |
| Export | Markdown, Word with native equations, PDF and LaTeX | Markdown and JSON |
| Cross-check of another AI's research | yes, blind (`cross-check` profile); full review of a finished text with the sister skill Academic-Review | not described |
| Automated tests · CI | 71 · Linux, Windows, macOS | yes · yes |
| Benchmark | seeded errors, 23 of 23, reproducible for free; DRACO harness ready, not yet run | DRACO 77.7 (10 tasks, hosted version) |
| Published pilot with its errors listed | yes | publishes sample reports |
| Scale per run | up to 8 researchers at deep; chapters for long documents | 250+ sources; experimental dissertation mode |
| Limit per run | count ceilings on sources and notes; no token budget | yes (`--budget`) |
| User's browser for blocked sites | through the agent's browser tool, with the user signing in | a dedicated agent in the user's Chrome |
| Hosted version · API | no | yes |

The two benchmarks measure different things, and neither replaces the other: ours checks whether the gates catch known errors; DRACO measures the quality of whole reports. `bench/draco.py` reproduces hyperresearch's 10-task DRACO subset (one task per domain, each graded twice by a judge in a fresh context; the dataset is downloaded at run time, never committed), but the end-to-end run has not been done yet, so there is no score to report.

## Files

```
rigorous-research/
├── SKILL.md                     router, rules and step table
├── PROMPT.md                    the whole method in one file, for any chat
├── AGENTS.md                    instructions for agents working on the repository
├── references/                  one file per step, profiles and the status check
├── scripts/
│   ├── research.py              the engine: steps, gate, export and every command
│   ├── net.py                   safe networking, fence, hidden text, converters
│   ├── scholar.py               the 22 sources and the merge
│   ├── leads.py                 YouTube, GitHub, Reddit, Hacker News: leads, read-only
│   ├── biomed.py                what the public biomedical registries say
│   ├── oa.py                    legal full text
│   ├── vault.py                 the persistent vault
│   ├── research_fetch.py        literal page reading
│   ├── site_crawl.py            optional crawl of one site through Firecrawl, off by default
│   ├── md_tex.py                Markdown → LaTeX, with CJK and right-to-left scripts
│   ├── md_docx.py, latex_omml.py  Word without pandoc
│   ├── mcp_server.py            MCP server
│   └── serve.py                 the vault in a local page
├── assets/                      README charts, drawn from the repository's data by make_charts.py
├── tests/                       offline, live and LaTeX compilation
├── bench/                       seeded-error benchmark (run_bench.py) and the DRACO harness (draco.py)
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   plugin manifests
└── .github/workflows/tests.yml
```

## Limits

- The skill organizes and checks; it does not replace reading the primary source when the decision is yours.
- The gate catches structural failure and sampled lack of support. It does not guarantee the text is right.
- Coverage of Chinese, Korean and Arabic scholarship depends on OpenAlex and Crossref, because CNKI, KCI, RISS and the Arabic portals require a login. The run says so in the list of blocked sources.
- DOAB and OAPEN refuse some networks; when they do, the search says so and goes on without them.
- Semantic search is TF-IDF; there are no embeddings.
- There is no token budget per run: the level is the cost contract, and the count ceilings cap how much is collected.
- Google Scholar depends on the agent having a browser; without one, the user runs the search and pastes the titles.
- Leads from video, code and forums widen the map but never shorten the work: each still has to be traced to its source.
- `crawl` depends on an outside service: with the cloud key, the addresses you crawl go to Firecrawl and each page costs a credit of your plan. It was tested against a local stand-in for the API, not with a paid key.
- `bio` covers what its registries cover: Europe PMC is life sciences, Drugs@FDA is the United States, CIViC is what volunteers have curated. It informs research and is not medical advice.
- The *Science* profile is marked "to verify": the journal's instructions blocked automated reading when it was written.

Sister skills: [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) holds the voice rules for English, Portuguese, Spanish, French and German; [Academic-Review](https://github.com/Felipsgami/Academic-Review) reviews a finished text (references at four levels, facts, status, controversies, a graded report) and calls this skill to find and read sources.

License: [MIT](LICENSE).
