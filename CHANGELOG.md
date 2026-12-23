# Changelog

## 1.5.0 · 2026-12-23

### Added
- **The public record behind a biomedical paper** (`bio`, `scripts/biomed.py`; MCP tool `biomed_lookup`), free and without a key: `trial` (ClinicalTrials.gov: registered outcomes, enrolment, registration against start date, posted results), `paper` (Europe PMC: notices, published comments, the trials behind it), `preprint` (bioRxiv and medRxiv, Crossref and a title search: versions and the published article), `cite` (journal, year, volume, page and author → the one record), `drug` (ChEMBL and Drugs@FDA), `variant` (CIViC), `disease` (Open Targets) and `related` (PubMed). A service that does not answer is reported as not checked, never as an absence.
- **A second source for notices** in `meta` and `doi`: what MEDLINE indexes, next to Crossref's `updated-by`. It carries errata the publisher never linked (the 2014 erratum of PREDIMED 2013, for one).
- **Figures tied to their code** (`trace`): runs the script, records script, data and output by hash, copies what it printed to `temp/calculations.md`. New gate check `figures-traceable`: an image is traced and unchanged, or credited to a source.
- **Continuing an earlier run** (`init --extends <tag>`): `temp/earlier.md` with the old question, its open points and its notes with their age.

### Notes
- A trial that started after a paper was published is not taken for that paper's registration, even when its sponsor files the paper under results.
- The code talks to the public services directly and was written for this repository; it needs no connector.

### Tests
- Offline tests: 64. Live tests: 5 (the new one asks every registry `bio` uses). Seeded-error benchmark: 23 of 23, with two new cases for figures.

## 1.4.0 · 2026-12-12

### Added
- **Optional site crawl through Firecrawl, off by default** (`crawl`, alias `rastrear`; `scripts/site_crawl.py`): reads up to `--limit` pages of one public site into the vault library, or lists its addresses with `--map`; `--dry-run` shows the request and sends nothing. It needs `RESEARCH_FIRECRAWL=1` **and** the user's own `FIRECRAWL_API_KEY` or `FIRECRAWL_API_URL` (own server); a key alone does not turn it on. No SDK and no new dependency.
- **The crawl keeps the rules of `fetch`**: the first page is read from the user's machine and a refusal there stops the crawl; a site already in the blocked queue is refused; only the `basic` proxy is asked for, robots.txt is never overridden, pages are fresh and kept out of Firecrawl's shared cache; private addresses, shadow libraries and URLs carrying a key are refused; the key goes only to the configured API; a crawl that runs out of time is cancelled so that it stops spending credits.
- Crawled pages are saved as `access: extract` and serve to find a page; the page a note cites is read again with `fetch`. The command is not exposed over MCP.

### Tests
- Offline tests: 51 (ten for the crawl, against a local stand-in for the API). Not yet run with a valid Firecrawl key: against the real service only the refusal of an invalid key was checked.

## 1.3.0 · 2026-12-06

### Added
- **Google Scholar through the agent's browser** (`gscholar`): Scholar has no API and refuses scripts, so the command prints the result URLs and a fixed procedure (titles copied as `title | year | first author`, [PDF] links read with `fetch`, a CAPTCHA ends the session and goes to the user). **`resolve`** turns those titles into DOIs through Crossref, then OpenAlex, using year and first author to tell a paper from its reprints; a match under 0.75 title similarity is marked `??` and never used unseen.
- **Leads from YouTube, GitHub, Reddit and Hacker News** (`leads`, `scripts/leads.py`), read-only by construction, after Panniantong/Agent-Reach (MIT; its WebVTT cleaner and yt-dlp flags adapted). Leads are saved to `temp/leads/`, outside `sources/`, and never support a sentence: each is traced to the source that owns the claim. Reddit refusals go to the blocked queue.
- **Run control for long sessions**: count ceilings `init --max-sources N --max-notes N`, checked at every step after 3 (`--force` with the user's agreement), after hyperresearch; `stop-gate` for a Stop hook (exit 2 while the newest run is mid-pipeline, naming the next step); `pause` to let a session end when the user asks.
- **Blocked queue drained in one message**, grouped by what the user can do (sign in themselves in the agent's browser; institutional access, the author's copy or interlibrary loan for a paywall). Untraced leads are reported as open questions.
- **Council peer reviews under fixed headings** ending in a FINAL RANKING, so the synthesis can line them up (LLM Council pattern).
- **DRACO harness** (`bench/draco.py`): fetches a 10-task subset of Perplexity and Harvard's DRACO at run time (never committed: the dataset card states no license), prepares task folders, writes the grader prompt twice for a judge in a fresh context, tallies.

### Fixed
- `safe_url` refuses URLs whose host part parsers read differently (backslash, space or percent-encoding in the authority, control characters anywhere), which could send the check and the client to different hosts.

### Tests
- Offline tests: 41 (ceilings, Stop gate and pause, resolve matching, VTT cleaning, ambiguous URLs). Seeded-error benchmark: 21 of 21.

### Docs
- The README named an `import-external` command that never existed; cross-checking another AI's research is the `cross-check` profile, and the README now says so in all five languages. The profile's verdicts now match the sister skill Academic-Review's (`disputed`, `outdated` and `false` added), and `SKILL.md` says when to hand a finished text to it.
- README rewritten in English with two new charts (`reach.svg`: evidence, leads and closed doors; `guards.svg`: what keeps a long run on course), and translated in full into Portuguese, Spanish, French and German.

## 1.2.0 · 2026-11-29

### Added
- **Origin-language rule enforced by the gate** (`source-languages`): `origin_language` is declared at framing; the run fails without a source in that language or with fewer languages than the level requires (light 1, standard 2, deep 3). Benchmark case added.
- **Terms in their own script**: search in the script and in romanization, first mention with script, romanization and translation, named romanization systems (Hepburn, Pinyin, Revised Romanization, ALA-LC, IAST), family-name-first order, 万 and 億 conversions (`references/sweep.md`, `PROMPT.md`).
- **LaTeX for non-Latin scripts**: the converter detects CJK, Arabic, Hebrew, Greek, Cyrillic, Devanagari and Thai, writes a XeLaTeX/LuaLaTeX preamble (`xeCJK` or `luatexja` with a font chain, `babel` with `bidi=default` and Arabic or Hebrew fonts), wraps right-to-left runs in `\foreignlanguage`, keeps Greek words as text; `--compile-tex` switches engine or stops with a message instead of running pdfLaTeX on them. CI compiles a sample.
- **Output languages**: Spanish, French and German alongside English and Portuguese, with babel and language detection for each.
- **Chatbot traces** (`oaicite`, `turn0search`, `【4†…】`, `utm_source=chatgpt.com`, `referrer=grok.com`) fail `no-process-leaks`. Benchmark case added.
- **README** in English first, with charts drawn from the repository's data (`assets/make_charts.py`), and translations in Portuguese, Spanish, French and German.

### Fixed
- Numbers written with Arabic-Indic, Persian or Devanagari digits were not matched to the same number in the source notes (NFKC folds only full-width digits).
- The fetch sanitiser removed ZWNJ, ZWJ, LRM, RLM and ALM, which are spelling in Persian, Indic scripts and Hebrew; only overrides, isolates, zero-width spaces, BOM and tag characters are removed now.

## 1.1.0 · 2026-11-28

### Added
- **22 scholarly sources behind one query** (`scholar`, `sources`), run in parallel and merged by DOI, then by normalised title and year (±1). Scopes: `literature`, `books`, `trials`, `filings`, `data`, `all`. Sources with no usable API are listed as gaps instead of failing silently.
- **Legal open-access full text** (`fulltext`): Europe PMC JATS, OpenAlex locations, Unpaywall (only with the user's own `RESEARCH_CONTACT_EMAIL`), CORE; version of record preferred; every substitution disclosed in the saved file and, with `--update-notes`, in the note.
- **Persistent vault** (`vault`): SQLite FTS5 over notes, claims and full texts; reuse across runs; lifecycle in the note's own frontmatter; link graph, hubs, backlinks, TF-IDF similar notes, near-duplicates, lint, quality score with retractions floored, OpenAlex enrichment, JSON export, markdown import. Markdown stays the source; the index is rebuildable.
- **Literal page reader** (`fetch`, `read`): HTML, PDF, Office and EPUB (MarkItDown when installed), public JavaScript pages (`--js`, Playwright), saved to the vault library; blocks queued in `temp/blocked.json` (`blocked`).
- **Safe network layer** (`net.py`): http/https only, no credentials in URLs, private addresses refused at every redirect hop, shadow libraries refused, TLS verified, per-host rate limit, shared cache.
- **Prompt-injection defence**: every fetched body wrapped in `<untrusted-source>`, forged fence tags neutralised, hidden text (Unicode tag characters, bidi controls, zero-width) revealed as data.
- **Numbers gate** (`numbers-traceable`): every number in the body must appear in a source note, in any written form, or in `temp/calculations.md`. Calibrated on a real 271-number report: 0 false positives after handling `.87` = `0,87` and ranges like `0,75-0,91`.
- **LaTeX export** (`export --formats tex`): built-in Markdown→LaTeX converter (pdfLaTeX, XeLaTeX, LuaLaTeX) with a structural check, pandoc when installed, `--compile-tex`, and `--pdf-from latex`.
- **MCP server** (12 tools) and a **local web page** for the vault (`serve`), localhost only, HTML-escaped, path traversal refused.
- **Run report** (`report`): time per step and corpus shape.
- **Council drafting** at the deep level (opt-in): independent drafts, anonymous peer review, synthesis. **Chaptered mode** for long documents.
- **Tests** (offline, live, LaTeX compile), **CI** on Linux, Windows and macOS, and the **seeded-error benchmark** (`bench/run_bench.py`).
- **Plugin manifests** for Claude Code, Codex and Cursor, Codex metadata, `AGENTS.md`, `package.json` for pi.
- Warning for unbalanced parentheses in formulas.

### Fixed
- DOIs with parentheses (Elsevier SICI, `10.1016/S0140-6736(97)11096-0`) were truncated at the first `)`.
- Metadata calls bypassed the cache, the rate limit and the URL safety checks.
- Crossref rejected the scholarly query (`language` is not a selectable field).
- HTML entities in titles (`&apos;`) blocked the merge of the same work from two sources.

### Benchmark history
- First run: 16 of 19. The dangling-citation case was caught one step earlier (`number` refuses to build the report) and the benchmark did not count it; the "invalid LaTeX" case removed a parenthesis, which is not a LaTeX error (the case now removes a brace, and parentheses got their own warning); the "conflated metadata" case used a fake title that shared most words with the real one (it now uses the title of another real paper by the same authors). Second run: 19 of 19, control passed.

### Known gaps
- No embeddings (similarity is TF-IDF), no spending cap per run, no hosted version.
- `.tex` compilation is verified in CI, not on every machine; the built-in converter covers the report Markdown, pandoc the rest.
- DOAB and OAPEN refuse some networks.
- No end-to-end benchmark of whole reports yet.

## 1.0.0 · 2026-11-21

First public version: twelve-step method, 23 output profiles, five-lens sweep, source notes with status, independence, critics, surgical patch, citation-sentence check, formulas, final gate, Markdown/Word/PDF export, cross-check mode, portable prompt.
