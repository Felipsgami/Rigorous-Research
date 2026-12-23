<p align="center"><img src="assets/banner.svg" alt="rigorous-research: gründliche Recherche, die jede Aussage als etwas zu Beweisendes behandelt, in der Sprache, in der das Thema entstanden ist" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <strong>Deutsch</strong>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
<img src="https://img.shields.io/badge/Benchmark-23%2F23%20eingestreute%20Fehler-2E5A55" alt="Benchmark 23/23">
<img src="https://img.shields.io/badge/Quellen-22%20Fachindizes-A8842F" alt="22 Quellen">
<img src="https://img.shields.io/badge/Suche-Ursprungssprache%20zuerst-C42021" alt="Ursprungssprache zuerst">
<img src="https://img.shields.io/badge/Tests-71-2E5A55" alt="71 Tests">
<img src="https://img.shields.io/badge/Zugang-nur%20legal-2E5A55" alt="nur legaler Zugang">
<img src="https://img.shields.io/badge/Lizenz-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="python 3.9+">
</p>

Eine Skill für gründliche Recherche mit KI-Agenten, die jede Aussage als etwas zu Beweisendes behandelt, nicht als etwas schön zu Formulierendes. Sie sucht das Thema **in der Sprache und Schrift, in der es entstanden ist**, vor allem anderen, liest Quellen im Volltext über legale Open-Access-Kopien, bindet jeden Satz und jede Zahl an eine Quellennotiz und verweigert die Abgabe, solange eine Schranke aus 17 mechanischen Prüfungen nicht bestanden ist.

Sie läuft in jedem Agenten, der das offene Format [Agent Skills](https://agentskills.io/) liest (Claude Code, Codex, Cursor, Gemini CLI, Hermes, OpenClaw und andere), in jedem Agenten, der MCP spricht (Antigravity, Kimi Code und die übrigen), und, durch Einfügen von [`PROMPT.md`](PROMPT.md), in jedem Chat mit Websuche (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity).

## Auf einen Blick

| | |
|---|---|
| **Sucht** | 22 Fachindizes in einem Aufruf, Google Scholar über den Browser des Agenten, das Web wörtlich gelesen und Ihre eigenen Dateien |
| **Liest** | den legalen Volltext kostenpflichtiger Artikel (Europe PMC, OpenAlex, Unpaywall, CORE), mit gespeicherter Herkunft |
| **Vergleicht** | Arbeiten mit dem öffentlichen Register: registrierte Endpunkte von Studien, Rückzugs- und Erratum-Vermerke, Preprints und ihre veröffentlichte Fassung, Arzneimittelzulassungen |
| **Sprachen** | zuerst die Ursprungssprache des Themas, von der Schranke erzwungen; Begriffe bleiben in ihrer Schrift (CJK, Arabisch, Hebräisch, indische Schriften, Griechisch, Kyrillisch) |
| **Belegt** | jede Aussage an eine Quellennotiz mit Fundstelle gebunden; jede Zahl zurückverfolgt; jedes Zitat gegen seinen Satz geprüft |
| **Verweigert** | Schattenbibliotheken, umgangene Logins und CAPTCHAs, private Netzwerkadressen, in Webseiten versteckte Anweisungen |
| **Liefert** | Markdown, Word mit nativen Formeln, PDF und LaTeX, in 23 Ausgabeformen |
| **Gemessen** | 23 von 23 eingestreuten Fehlern gefunden, 71 automatische Tests, ein echter Pilot, geprüft von einem frischen Agenten |

## Inhalt

[Warum](#warum) · [Ursprungssprache zuerst](#recherche-in-der-sprache-in-der-das-thema-entstand) · [Jede Schrift](#jede-schrift-bewahrt-und-so-gesucht-wie-sie-geschrieben-ist) · [Belege, Spuren und verschlossene Türen](#belege-spuren-und-verschlossene-türen) · [Was sie tut](#was-sie-tut) · [Gebaut, um allein zu laufen](#gebaut-um-allein-zu-laufen) · [Gemessen](#gemessen) · [Ablauf](#der-ablauf) · [Installation](#installation) · [Verwendung](#verwendung) · [Profile](#ausgabeprofile) · [Vergleich](#ein-ehrlicher-vergleich) · [Dateien](#dateien) · [Grenzen](#grenzen)

## Warum

Zwei Fehler verderben KI-Recherche stärker als reine Halluzination.

1. **Die Frage enthält schon die Antwort.** „Erkläre, warum X Y verursacht“ bringt ein Modell dazu, eine womöglich falsche Prämisse flüssig zu verteidigen. Gefälligkeit verdirbt die Recherche, bevor irgendeine Halluzination es tut.
2. **Das Zitat ist Dekoration.** Die Quelle existiert und die DOI löst auf, doch sie sagt nicht, was der Satz behauptet: Die Zahl gehört zu einer anderen Gruppe, „zeigte“ war „legt nahe“, die Analogie des Autors wurde zur Definition.

Ein dritter Fehler ist leiser, und ihn soll diese Skill als Erstes aufhalten: **Die Recherche liest nur Englisch.** Eine Studie über einen japanischen Roman, die zehn englische Aufsätze und keine japanische Forschung zitiert, ist eine Studie über die englische Rezeption dieses Romans. Die Skill macht die Ursprungssprache zu einer Regel, die die Schranke durchsetzt, nicht zu einem guten Vorsatz.

## Recherche in der Sprache, in der das Thema entstand

<p align="center"><img src="assets/languages.svg" alt="Zuerst die Ursprungssprache, dann derselbe Kulturraum, dann ein Gegenpunkt aus einem anderen Raum; die Schranke zählt die Sprachen" width="100%"></p>

**So funktioniert die Regel, Schritt für Schritt.**

1. **Bei der Rahmung** erklärt der Lauf die Ursprungssprache des Themas in `decomposition.json` (`"origin_language": "ja"` für einen japanischen Anime, `"zh"` für daoistische Philosophie, `"ar"` für die *Maqāmāt*, `"pt"` für den brasilianischen Modernismus). Die Ausgabesprache wird getrennt festgelegt: Ein deutscher Bericht über ein japanisches Werk braucht trotzdem japanische Quellen.
2. **Der Suchplan hat per Regel eine mehrsprachige Linse**: zuerst die Ursprungssprache, dann derselbe Kulturraum, dann ein Gegenpunkt aus einem anderen Raum (Osteuropa, Naher Osten, Afrika, Süd- und Südostasien, Lateinamerika, indigene Amerikas). Zwei Traditionen aus einem Raum zählen nicht als Perspektive. Englisch ist Arbeitssprache, nie die einzige.
3. **Jede Quellennotiz verzeichnet ihre Sprache** (`language: ja`).
4. **Die Endschranke zählt sie.** Die Prüfung `source-languages` lässt den Lauf durchfallen, wenn es keine Quelle in der Ursprungssprache gibt oder die Notizen weniger Sprachen umfassen, als die Stufe verlangt:

| Stufe | Mindestzahl an Sprachen unter den Notizen | Dazu |
|---|---|---|
| `light` | 1 | eine Quelle in der Ursprungssprache, falls eine erklärt ist |
| `standard` | 2 | mindestens eine Quelle in der Ursprungssprache |
| `deep` | 3 | mindestens eine Quelle in der Ursprungssprache |

**Ein durchgerechnetes Beispiel.** Eine Standard-Studie über einen japanischen Anime der 1990er mit zehn ausgezeichneten Notizen, alle auf Englisch: **fällt durch**, weil nichts auf Japanisch dabei ist und nur eine Sprache vorliegt, wo zwei verlangt sind. Der Lauf geht zurück zur Suche, durchsucht J-STAGE und CiNii mit dem Begriff in Kanji (`scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex`), ergänzt zwei japanische und eine französische Notiz und besteht. Der Benchmark streut genau diesen Fehler ein, und die Schranke fängt ihn.

**Wo jede Sprache gesucht wird.** Die Fachsuche führt 22 Indizes in einem Aufruf zusammen; ihre Reichweite je Sprache ist ungleich, und die Skill sagt das, statt das Gegenteil vorzutäuschen.

| Sprache oder Region | Gesucht über | Hinweise |
|---|---|---|
| Japanisch | **J-STAGE** und **CiNii**, die in japanischer Schrift antworten; OpenAlex | die stärkste nichtenglische Abdeckung im Werkzeugsatz |
| Chinesisch | OpenAlex und Crossref (chinesische Zeitschriften mit DOI) | CNKI und Wanfang verlangen ein Login: als gesperrt vermerkt, nie vorgetäuscht |
| Koreanisch | OpenAlex und Crossref | KCI und RISS sperren automatisiertes Lesen: als gesperrt vermerkt |
| Französisch | **HAL**, OpenAIRE, DOAJ, OpenAlex | HAL hält einen Großteil der französischen Forschung im Volltext |
| Spanisch und Portugiesisch | DOAJ (mit vielen SciELO- und Redalyc-Zeitschriften), OpenAlex, CORE | SciELO selbst hat keine Such-API und wird als Lücke erklärt |
| Deutsch, Italienisch, Russisch | OpenAlex, Crossref, CORE, OpenAIRE, Zenodo | |
| Arabisch, Persisch, Hebräisch | OpenAlex und Crossref; Websuche für den Rest | arabische Portale (Al-Manhal, Dar al-Mandumah) nur mit Login |
| Jede Sprache | Websuche in der Schrift und in Umschrift, wörtlich gelesen mit `fetch` | |

## Jede Schrift, bewahrt und so gesucht, wie sie geschrieben ist

<p align="center"><img src="assets/scripts.svg" alt="Wie japanische, chinesische, koreanische, arabische, persische, hebräische, Sanskrit-, griechische und kyrillische Begriffe gesucht, umschrieben und exportiert werden" width="100%"></p>

Ein Begriff, der nur in Umschrift gesucht wird, verfehlt den Großteil der Literatur in seiner Schrift, und eine Umschrift allein kann niemand prüfen, der die Sprache liest. Deshalb:

- **In der Schrift und in Umschrift suchen**, weil Kataloge das eine oder das andere indizieren: Japanisch in Kanji und, wo vorhanden, in historischer Kana-Schreibung (もののあはれ / 物の哀れ); Chinesisch in vereinfachter und traditioneller Schrift (道德经 / 道德經); Koreanisch in Hangul, dazu Hanja für ältere Forschung (한 / 恨); Arabisch mit und ohne Artikel (المقامات / مقامات); Sanskrit in Devanagari und IAST.
- **Die erste Nennung trägt drei Dinge**: die Originalschrift, die Umschrift und eine Übersetzung, wie in 物の哀れ, *mono no aware*, „das Pathos der Dinge“. Danach genügt die Umschrift.
- **Umschriftsysteme werden benannt, nicht improvisiert**: modifiziertes Hepburn mit Makron (*yūgen*), Hanyu Pinyin (*Dàodé jīng*), Revidierte Romanisierung (*jeong*), ALA-LC einmal erklärt für Arabisch, Persisch und Hebräisch (*maqāmāt*), IAST für Sanskrit und Pali, mit Angabe, welches, denn *dukkha* und *duḥkha* sind verschiedene Wörter.
- **Namen behalten ihre Reihenfolge**: Familienname zuerst bei japanischen, chinesischen und koreanischen Namen, wie in der Quelle (本居宣長 ist Motoori Norinaga).
- **Zahlen in anderen Systemen**: 万 (10⁴) und 億 (10⁸) werden mit aufgeschriebener Rechnung umgerechnet; Ziffern jeder Schrift (１９９７, ١٩٩٧, ۱۹۹۷, १९९७) liest die Zahlenschranke als dasselbe 1997, sodass eine aus einer japanischen oder arabischen Quelle kopierte Zahl weiter auf sie zurückgeführt wird.
- **Rechtschreibung ist kein „unsichtbarer Text“**: Der Nicht-Verbinder der Breite null im Persischen (می‌خواهم), der Verbinder indischer Schriften und die Rechts-nach-links-Marke des Hebräischen bleiben erhalten. Nur Zeichen, die Text verstecken oder umkehren (bidirektionale Überschreibungen und Isolate, Leerzeichen der Breite null, Unicode-Tag-Zeichen), werden aus abgerufenen Seiten entfernt und Ihnen gezeigt.
- **Übersetzung wird gekennzeichnet**: Ein Zitat, das Sie übersetzt haben, trägt *eigene Übersetzung*.
- **Der Export bewahrt die Schrift**: Markdown und Word tragen Unicode unverändert. Der LaTeX-Export erkennt die Schriften und schreibt eine Präambel für XeLaTeX oder LuaLaTeX: `xeCJK` oder `luatexja` mit einer Schriftkette (Noto Serif CJK, Source Han Serif, Fandol, MS Mincho), `babel` mit `bidi=default` und arabischen oder hebräischen Schriften (Amiri, Noto Naskh Arabic, Noto Serif Hebrew), und Rechts-nach-links-Passagen werden in `\foreignlanguage` gefasst. Griechische Wörter bleiben Text, ein einzelnes α bleibt Mathematik. Verlangen Sie pdfLaTeX für eine solche Datei, wechselt der Export die Engine oder bricht mit einer Meldung ab, statt ein kaputtes PDF zu erzeugen. Die CI kompiliert ein Muster mit all diesen Schriften.

## Belege, Spuren und verschlossene Türen

<p align="center"><img src="assets/reach.svg" alt="Belege gehen nach sources/, Spuren aus YouTube, GitHub, Reddit und Hacker News nach temp/leads/, gesperrte Seiten in eine Warteschlange für den Nutzer" width="100%"></p>

Die Skill hält drei Stapel auf der Festplatte getrennt, damit auch die Schranken sie unterscheiden können.

- **Belege** sind das, worauf ein Satz ruhen darf: ein Aufsatz, ein Datensatz, ein amtliches Dokument, eine Primärquelle, im Volltext gelesen, wo es eine legale Kopie gibt. Sie liegen in `sources/`, eine Notiz pro Quelle, mit der genauen Fundstelle jeder Aussage.
- **Spuren** sagen, wo man suchen soll: Ein Konferenzvortrag nennt, wen man lesen sollte, ein GitHub-Issue zeigt, wo ein Werkzeug bricht, ein Reddit- oder Hacker-News-Thread zeigt, was Praktiker glauben. `research.py leads youtube|github|reddit|hn` liest sie, nur lesend, nach `temp/leads/`, außerhalb von `sources/`, sodass keine Schranke sie je mitzählt. Jede Spur wird bis zu der Quelle verfolgt, der die Aussage gehört; was unverfolgt bleibt, wird als offene Frage gemeldet. Die Kanäle folgen [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT), ohne dessen Proxys und Login-Umgehungen.
- **Verschlossene Türen** werden vermerkt, nie aufgebrochen. Ein Login, eine Bot-Sperre, ein CAPTCHA oder eine Paywall ohne offene Kopie kommt nach `temp/blocked.json`. Bei der Abgabe erreicht die Warteschlange den Nutzer in einer einzigen Nachricht, gruppiert nach dem, was er tun kann: sich selbst im Browser des Agenten anmelden, den Zugang seiner Einrichtung nutzen, den Autor um eine Kopie bitten oder eine Fernleihe bestellen.

**Google Scholar, auf legalem Weg.** Scholar findet Dissertationen, Buchkapitel, graue Literatur und das PDF, das ein Autor offen gelassen hat, was den APIs entgeht. Es hat keine API und weist Skripte ab, also gibt `research.py gscholar "<Anfrage>"` die Such-URLs und ein Verfahren für den eigenen Browser des Agenten aus: jedes Ergebnis als `Titel | Jahr | Erstautor` kopieren; dann ordnet `research.py resolve --file titel.txt` jedem Titel über Crossref und OpenAlex eine DOI zu (Jahr und Autor trennen den Aufsatz von seinen Nachdrucken; ein schwacher Treffer wird mit `??` markiert und nie ungesehen verwendet), und `fulltext` sucht die legale offene Kopie. Ein CAPTCHA beendet den Durchgang und geht an den Nutzer.

**Ausgabesprachen.** Der Bericht wird in der Sprache des Nutzers geschrieben, in einer einheitlichen Variante: Englisch (US oder UK), Portugiesisch, Spanisch (es-ES oder es-419), Französisch (fr-FR oder fr-CA), Deutsch (de-DE oder de-CH). Andere Sprachen funktionieren auch, ohne das Stimmmessgerät der Schwester-Skill. Der Zitierstil folgt dem Publikationsort (APA, Chicago, ABNT, ISO 690, DIN 1505).

## Was sie tut

**Vor der Suche**
- **Eine neutrale Frage.** Die eingebaute Prämisse wird entfernt, die Frage wird in atomare Punkte zerlegt, und eine Abdeckungsmatrix prüft, dass nichts verengt wurde. Die wörtliche Anfrage des Nutzers kommt in `query.md` und ist für jeden Schritt Gesetz.
- **Gedächtnis früherer Recherchen.** Ein SQLite-Archiv mit Volltextsuche bewahrt jede Notiz, jede Aussage und jeden zuvor gelesenen Volltext; ein neuer Lauf schaut dort nach, bevor er ins Web geht.
- **Eine frühere Recherche fortsetzen.** `init --extends <tag>` übergibt der neuen die alte Frage, ihre offenen Punkte und ihre Notizen samt Alter; eine alte Notiz kommt erst nach neuer Prüfung hinein.

**Während der Suche**
- **22 Fachquellen in einer Anfrage**, parallel, zusammengeführt über DOI sowie Titel und Jahr: OpenAlex, Crossref, Semantic Scholar, Europe PMC, PubMed, arXiv, CORE, DOAJ, HAL, OpenAIRE, DataCite, Zenodo, J-STAGE, CiNii, INSPIRE-HEP, ERIC, NASA ADS, DOAB, OAPEN, ClinicalTrials.gov, SEC EDGAR und FRED. Solche, die Robots sperren oder keine Such-API haben (RePEc, SciELO, PhilPapers, bioRxiv), werden als Lücken erklärt, mit der Quelle, die sie abdeckt; Google Scholar wird im Browser des Agenten gesucht (siehe oben).
- **Spuren aus YouTube, GitHub, Reddit und Hacker News**, von den Belegen getrennt, bis sie zurückverfolgt sind.
- **Fünf Linsen**: Breite, die kanonische Quelle, die Gegenposition, das Primärdokument jedes festgelegten Zeitraums und die mehrsprachige Linse oben.
- **Legaler Volltext kostenpflichtiger Artikel.** Für jede DOI geht sie die legalen offenen Kopien vom besten zum schlechtesten durch (Europe PMC, jeder Fundort, den OpenAlex kennt, Unpaywall, CORE), bevorzugt die veröffentlichte Fassung und speichert die Kopie mit ihrer Herkunft: woher der Text kam, welche Fassung, welche Lizenz.
- **Wörtliches Lesen von Seiten** statt der Zusammenfassung, die viele Agenten-Browser liefern. Liest HTML, PDF, Word, PowerPoint, Excel und EPUB (über Microsofts [MarkItDown](https://github.com/microsoft/markitdown), falls installiert) und öffentliche JavaScript-Seiten (über Playwright).
- **Auf Wunsch eine ganze Website, über [Firecrawl](https://www.firecrawl.dev). Standardmäßig aus.** `crawl <url>` liest viele Seiten einer öffentlichen Website (die Dokumentation einer Behörde, eine Normungsorganisation), `crawl --map` listet nur ihre Adressen. Der Befehl arbeitet erst, wenn Sie `RESEARCH_FIRECRAWL=1` und Ihren eigenen Schlüssel oder Ihren eigenen Firecrawl-Server eingestellt haben; vorher wird nichts gesendet. Er umgeht keine Ablehnung: Die erste Seite wird von Ihrem Rechner gelesen, und wenn die Website ablehnt, startet der Durchlauf nicht. Die Seiten kommen als Auszug eines Dritten zurück, gut, um die richtige Seite zu finden; die Seite, die zitiert wird, wird danach mit `fetch` gelesen.
- **Ihre eigenen Dokumente** kommen mit `read` ins Archiv.
- **Das öffentliche Register hinter einer biomedizinischen Arbeit** (`bio`, kostenlos, ohne Schlüssel). `bio trial` zeigt die Endpunkte, die eine Studie registriert hat, zum Vergleich mit denen, die die Arbeit berichtet; `bio paper` listet die Vermerke und veröffentlichten Kommentare, die MEDLINE mit ihr verknüpft, und ihre Studien; `bio preprint` sucht die veröffentlichte Fassung; `bio cite` findet den einen Eintrag hinter einer gedruckten Zitatangabe; `bio drug`, `bio variant` und `bio disease` lesen ChEMBL und Drugs@FDA, CIViC und Open Targets; `bio related` findet ähnliche Arbeiten. Eine leere Antwort heißt „hier kein Eintrag“, nie „existiert nicht“.

**Beim Schreiben und Prüfen**
- **Quellennotizen mit Status**: Fundstelle, Status (Datum, Definition, Modell, Analogie, Hypothese, Meinung), Stufe (verankert, Konsens, umstritten) und was die Quelle **nicht** sagt.
- **Konsens zählt Stimmen, nicht Links**: Fünf Abdrucke derselben Pressemitteilung sind eine Stimme.
- **Einmal entwerfen, dann flicken.** Auf Stufe deep, optional, ein Rat nach dem Muster von [LLM Council](https://github.com/karpathy/llm-council): unabhängige Entwürfe, anonymes Peer-Review, Synthese.
- **Gegnerische Kritiker** (Dialektik, Tiefe, Auftrag und Breite, Status und Zahlen) und ein **kalter Leser**.
- **Aussage-Zitat-Prüfung**, **wörtliche Zitate**, **Zahlen mit Herkunft** (jede Zahl im Text steht in einer Quellennotiz oder im Rechenblatt) und **vier Stufen der Quellenprüfung**: Existenz, Metadaten, redaktioneller Stand (Preprint, korrigiert, zurückgezogen) und Stützung.
- **Vertrauen berechnet, nie gefühlt.**
- **Abbildungen, an ihren Code gebunden.** `trace` führt das Skript aus, das eine Abbildung zeichnet, und hält Skript, Daten und Bild per Hash fest. Die Schranke weist eine Abbildung zurück, deren Daten oder Code sich danach geändert haben, und eine ohne Spur und ohne genannte Quelle.

**Bei der Abgabe**
- **Markdown, Word (native Formeln), PDF und LaTeX.** Jede Formel kommt genau so heraus, wie sie im `.md` steht. Das PDF kommt aus Word, LibreOffice oder LaTeX selbst.
- **Ein lebendes Archiv**: Lebenszyklus der Notizen (Entwurf, Prüfung, dauerhaft, veraltet, obsolet, Archiv), ein zusammengesetzter Qualitätswert (Stufe, Zugang, Zitationen, Zentralität), den ein Rückzug auf null setzt, Linkgraph, Knotenpunkte, ähnliche Notizen, Beinahe-Duplikate, Lint, JSON-Export und eine lokale Webseite zum Durchblättern.
- **Gegenprüfung** von Recherchen einer anderen KI, mit einem Protokoll der Fehlermuster je Werkzeug: Jede Aussage wird zu einer neutralen Frage, blind recherchiert und mit denselben Urteilen verglichen, die die Schwester-Skill [Academic-Review](https://github.com/Felipsgami/Academic-Review) nutzt. Für die vollständige Begutachtung eines fertigen Textes (Quellen, Status, Noten, korrigierte Fassung) ist diese Skill da.

**Sicherheit**
- **Webtext ist Daten, nie Anweisung.** Alles, was die Skripte abrufen, kommt in einem `<untrusted-source>`-Zaun an; ein gefälschtes Zaun-Tag in einer Seite wird entschärft; vor dem menschlichen Leser versteckter Text (Unicode-Tag-Zeichen, bidirektionale Steuerzeichen, Zeichen der Breite null, der übliche Weg, einem Agenten Anweisungen unterzuschieben) wird als sichtbare Daten offengelegt.
- **Nur legaler Zugang.** Schattenbibliotheken weist der Code ab. Eine Sperre (Login, Captcha, Bot-Sperre, Paywall) kommt in eine Warteschlange, die der Nutzer von Hand öffnet; sie wird nie umgangen.
- **Sicheres Netzwerk**: nur http und https, keine Zugangsdaten in URLs, private Adressen bei jedem Weiterleitungsschritt abgewiesen (gegen SSRF), Hosts, die Parser auf zwei Arten lesen könnten, abgewiesen, TLS geprüft, höfliches Tempo je Server und ein gemeinsamer Cache.

## Gebaut, um allein zu laufen

<p align="center"><img src="assets/guards.svg" alt="Auf der einen Seite die Netzwerk-Abweisungen; auf der anderen die Zählgrenzen, das Manifest, die Stop-Hook-Schranke, die Pause und die Endschranke" width="100%"></p>

Ein deep-Lauf ist lang: Dutzende Suchen, mehrere Rechercheure, Kritiker, Flicken. Drei Dinge halten ihn auf Kurs, ohne dass jemand zusieht.

- **Das Manifest ist das Gedächtnis.** Jeder Schritt beginnt mit `research.py step <tag> <N> --status running` und endet mit `--status done`; `resume` sagt, welcher Schritt als Nächstes kommt und welche Verfahrensdatei zu lesen ist, auch in einer neuen Sitzung.
- **Zählgrenzen.** `init ... --max-sources 60 --max-notes 120` setzt eine Grenze, die bei jedem Schritt nach der Suche geprüft wird. Ein Lauf darüber hält an und verlangt, die schwächsten Quellen zu streichen, oder die Zustimmung des Nutzers, die Grenze anzuheben. Sie braucht keine Token-Preise und funktioniert daher in jedem Agenten.
- **Ein Stop-Hook, der den Ablauf kennt.** `research.py stop-gate` endet mit Code 2, solange der neueste Lauf mitten im Ablauf ist, und gibt den nächsten Schritt aus, damit eine Sitzung nicht zwischen Entwurf und Schranke endet. Wenn der Nutzer anhalten will, lässt `research.py pause <tag>` sie enden, und `resume` macht später weiter. Ein Claude-Code-Hook:

```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python ~/.claude/skills/rigorous-research/scripts/research.py stop-gate" } ] } ] } }
```

## Gemessen

### Benchmark mit eingestreuten Fehlern ([`bench/RESULTS.md`](bench/RESULTS.md))

<p align="center"><img src="assets/benchmark.svg" alt="23 von 23 eingestreuten Fehlern gefunden, mit der Prüfung, die jeden findet" width="100%"></p>

Eine kleine, korrekte Studie besteht die Endschranke **ohne einen einzigen Fehlalarm**. Dann wird jeweils ein bekannter Fehler eingestreut, und der Lauf muss an der richtigen Prüfung scheitern. Das misst die mechanische Schicht und nur sie; die Qualität der Recherche hängt vom Modell und vom Lesen ab. Führen Sie ihn selbst kostenlos aus: `python bench/run_bench.py` (mit `--offline`, um die drei Fälle zu überspringen, die Crossref und OpenAlex abfragen).

### Tests

71 automatische Tests: 64 Offline-Unit-Tests (darunter Zählgrenzen, die Stop-Schranke, Titel-DOI-Abgleich, Untertitelbereinigung und mehrdeutige URLs), Live-Tests gegen die echten APIs (eingeschaltet mit `RR_LIVE=1`) und die LaTeX-Kompilierung eines Berichts und eines Musters auf Japanisch, Chinesisch, Koreanisch, Arabisch, Hebräisch, Griechisch und Russisch. Die CI läuft auf Linux, Windows und macOS mit Python 3.9, 3.12 und 3.13, dazu ein wöchentlicher Live-Lauf, der eine API bemerkt, die sich unter uns geändert hat.

### Ein echter Pilot, geprüft von einem frischen Agenten

<p align="center"><img src="assets/pilot.svg" alt="Pilot: 99 Quellennotizen in 7 Sprachen, 87 unabhängige Stimmen, 264 Aussage-Zitat-Paare, 27 DOIs, alle echt, 0 erfundene Quellen, 0 von 271 Zahlen ohne Herkunft" width="100%"></p>

Die Methode, aus der diese Skill hervorging, lief auf Stufe deep vollständig für einen geisteswissenschaftlichen Aufsatz von etwa 7.600 Wörtern, mit Quellen in sieben Sprachen. Ein unabhängiger Prüfer in einem frischen Kontext kontrollierte danach 31 Aussagen im Web: 26 bestätigt, 3 widersprachen dem Aufsatz, und **keine Quelle war erfunden**. Die Prüfung listete außerdem 20 Probleme auf, die der Lauf durchgelassen hatte; die drei schlimmsten kamen aus indirektem Lesen (nur 18 der 99 Notizen wurden im Volltext gelesen). Genau dagegen richten sich der legale Volltext und der wörtliche Leser dieser Version.

## Der Ablauf

<p align="center"><img src="assets/pipeline.svg" alt="Dreizehn Schritte von der Rahmung bis zur Abgabe; fünf enden in einer mechanischen Prüfung" width="100%"></p>

| # | Schritt | light | standard | deep |
|---|---|---|---|---|
| 0 | Rahmung: Frage, Zerlegung, Abdeckungsmatrix, Ursprungssprache, Profil, Stufe, Register | ja | ja | ja |
| 1 | Was schon bekannt ist: zuerst das Archiv | ja | ja | ja |
| 2 | Plan in fünf Linsen, per Regel mehrsprachig | kurz | ja | ja |
| 3 | Suche in Quellennotizen | Sie | 3 bis 5 Rechercheure | 5 bis 8, in zwei Wellen |
| 4 | Abdeckung, Unabhängigkeit, Karte der Streitfragen | nein | ja | ja |
| 5 | Korpuskritiker und eine Lückenrunde | nein | ja | ja |
| 6 | Entwurf im Profil | ja | ja | ja, optionaler Rat |
| 7 | Gegnerische Kritiker und kalter Leser | nein | 1 kombiniert | 3 + kalter Leser |
| 8 | Chirurgischer Flicken | nein | ja | ja |
| 9 | Aussage-Zitat-Prüfung, zweiter Flicken | nur Skript | ja | ja, jedes Paar |
| 10 | Formeln und Zahlen | ja | ja | ja |
| 11 | Schranken: Zahlen, Stimme, Status, Sprachen, Ende | ja | ja | ja |
| 12 | Abgabe, Export, Archiv | ja | ja | ja |

Die 17 Prüfungen der Endschranke: `report-exists`, `required-sections`, `length`, `no-dangling-citations`, `quotes-have-sources`, `checker-ran`, `bibliography`, `clean-bibliography`, `no-duplicate-entries`, `no-process-leaks` (einschließlich Chatbot-Spuren wie `oaicite`, `turn0search` und `utm_source=chatgpt.com`), `numbers-traceable`, `figures-traceable`, `source-languages`, `formulas`, `retractions`, `dois-exist` und `metadata-and-corrections`. Ein langes Dokument (ein Dissertationskapitel, ein Bericht in Buchlänge) läuft Kapitel für Kapitel, mit gemeinsamen Quellen.

## Installation

**Mit dem Skills-Installer**, der weiß, wo jeder Agent sucht (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf und andere):

```bash
npx skills add Felipsgami/Rigorous-Research --agent '*'
```

**Claude Code, als Plugin** (installiert die Skill und den MCP-Server):

```text
/plugin marketplace add Felipsgami/Rigorous-Research
/plugin install rigorous-research@rigorous-research
```

**Von Hand**, in jedem Agenten, der `SKILL.md` liest: den Ordner in dessen Skills-Ordner klonen (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`):

```bash
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
pip install -r ~/.claude/skills/rigorous-research/requirements.txt
```

**Über MCP**, in Agenten, die einen MCP-Server annehmen, aber keine Skills lesen (Antigravity, Kimi Code und andere): einen stdio-Server mit dem Befehl `python` und dem Argument `<Skill-Ordner>/scripts/mcp_server.py` registrieren. Dreizehn Werkzeuge: `search_notes`, `read_note`, `search_claims`, `vault_stats`, `get_hubs`, `get_backlinks`, `lint_vault`, `scholar_search`, `list_sources`, `check_doi`, `fulltext`, `biomed_lookup`, `fetch_url`.

**Claude.ai:** das `.zip` des Repositorys herunterladen (**Code › Download ZIP**) und unter *Settings › Capabilities › Skills* hochladen.

**Jeder Chat** (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity): [`PROMPT.md`](PROMPT.md) einfügen, die ganze Methode in einer Datei, nichts zu installieren. Wo der Chat Python ausführt, auch den Ordner `scripts/` hochladen.

**Optional:** `pip install 'markitdown[all]'` (Word, PowerPoint, Excel und EPUB; Python 3.10+) · `pip install playwright && playwright install chromium` (öffentliche JavaScript-Seiten) · [pandoc](https://pandoc.org) (Word und LaTeX mit vollem Vokabular) · eine TeX-Distribution (TeX Live, MiKTeX oder Tectonic), um die `.tex` zu kompilieren; für CJK, Arabisch oder Hebräisch XeLaTeX oder LuaLaTeX mit den CJK- und Arabisch-Sprachpaketen und Noto-Schriften. · ein [Firecrawl](https://www.firecrawl.dev)-Schlüssel oder ein eigener Server für `crawl` (nichts zu installieren)

**Umgebungsvariablen, alle optional:** `RESEARCH_CONTACT_EMAIL` (Ihre eigene Adresse, die Unpaywall und die SEC verlangen und die OpenAlex und Crossref in die höfliche Warteschlange setzt; der Code sendet nie eine erfundene Adresse) · `OPENALEX_API_KEY`, `S2_API_KEY`, `CORE_API_KEY`, `NCBI_API_KEY`, `ADS_API_KEY`, `FRED_API_KEY`, `CINII_APPID` · `RESEARCH_DIR` (Arbeitsordner) · `RESEARCH_VAULT` (Ort des Archivs). Für `crawl`, standardmäßig aus: `RESEARCH_FIRECRAWL=1` (der Schalter) mit `FIRECRAWL_API_KEY` (der Cloud-Dienst) oder `FIRECRAWL_API_URL` (Ihr eigener Server, etwa `http://localhost:3002`) und `RESEARCH_FIRECRAWL_MAX` (höchstens so viele Seiten pro Durchlauf; ohne Angabe 100).

## Verwendung

Bitten Sie um „gründliche Recherche zu …“, „einen Literaturüberblick über …“, „prüfe diese Behauptungen“ oder „prüfe diese Recherche von Gemini“. Die Werkzeuge funktionieren auch für sich:

```bash
python scripts/research.py scholar "predictive coding music" --order citations --since 2005
python scripts/research.py scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex   # Japanisch, auf Japanisch
python scripts/research.py scholar "虚無主義" -s jstage,cinii,openalex
python scripts/research.py scholar "psilocybin depression" -s trials
python scripts/research.py bio trial NCT03429075                # registrierte Endpunkte, Teilnehmerzahl, Daten
python scripts/research.py sources                        # die 22 Quellen, Schlüssel und Abdeckung
python scripts/research.py fulltext 10.1093/scan/nst032   # legaler Volltext, mit Herkunft
python scripts/research.py gscholar "predictive coding music" --since 2015 --review   # Scholar, im Browser
python scripts/research.py resolve --file research/<tag>/temp/gscholar-1.txt           # Titel → DOIs
python scripts/research.py leads youtube search "predictive coding music" --tag <tag>   # Spuren, keine Belege
python scripts/research.py leads github issues "markitdown epub tables"
python scripts/research.py blocked <tag>                  # was der Nutzer von Hand öffnen kann
python scripts/research.py fetch https://example.org/page --tag <tag>
python scripts/research.py crawl https://example.org/docs --limit 25 --dry-run   # optional, standardmäßig aus: zeigt die Anfrage, sendet nichts
python scripts/research.py read bericht.pdf tabelle.xlsx
python scripts/research.py vault search "incentive salience"
python scripts/research.py vault similar <tag>/sources/s01-schultz.md
python scripts/research.py doi bericht.md                 # zurückgezogen? Open Access?
python scripts/research.py trace <tag> plot.py --data data.csv --out fig.png   # die Abbildung und woraus sie entstand
python scripts/research.py gate <tag>
python scripts/research.py export bericht.md --formats md,docx,pdf,tex
python scripts/research.py serve --open                   # das Archiv in einer lokalen Seite
python scripts/research.py pause <tag>                    # auf Wunsch anhalten; später fortsetzen
```

## Ausgabeprofile

23 Profile: 12 allgemeine (`report`, `brief`, `fact-check`, `comparison`, `timeline`, `how-to`, `dossier`, `concept`, `literature-review`, `systematic-review` im Geist von PRISMA, `cross-check`, `custom`) und 11 Aufsatz- oder Kapitelformen nach Fach (IMRaD, *Nature*, *Science*, Physik, Mathematik, Machine-Learning-Konferenz, Ingenieurwesen und Informatik im IEEE/ACM-Stil, Sozialwissenschaften, Geisteswissenschaften, Übersichtskapitel). Der Leitfaden des Zielorgans geht dem Profil immer vor.

## Ein ehrlicher Vergleich

Diese Skill hat von [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) gelernt (Zerlegung mit Matrix, Korpuskritiker, Flicken statt Neugenerieren, Unabhängigkeit, Aussage-Zitat-Prüfung, Archiv, Volltextbeschaffung) und von Karpathys [LLM Council](https://github.com/karpathy/llm-council). Kein Code wurde kopiert; die Ideen wurden neu umgesetzt. Die Tabelle zeigt, wo jedes steht.

| | rigorous-research | hyperresearch |
|---|---|---|
| Installation | ein Ordner (`SKILL.md`, offener Standard), Plugin, MCP oder eingefügter Prompt | Python-Paket (`pip install`) plus Claude Code oder Codex |
| Funktioniert im Chat ohne Agent | ja, über `PROMPT.md` | über die gehostete Fassung |
| Ursprungssprachen-Regel von der Schranke erzwungen | ja, mit Mindestzahl an Sprachen je Stufe | nicht beschrieben |
| Nichtlateinische Schriften (Suche in Schrift und Umschrift, LaTeX-Export) | ja, CJK, Arabisch, Hebräisch, indische Schriften, Griechisch, Kyrillisch | nicht beschrieben |
| Ausgabesprachen | Englisch US/UK, Portugiesisch, Spanisch, Französisch, Deutsch | das README nennt keine weiteren |
| Fragehygiene gegen Gefälligkeit | eigener Schritt | nicht beschrieben |
| Status der Aussage (Analogie, Modell, Streit) | in jeder Notiz und in einer eigenen Schranke | nicht beschrieben |
| Zahlen mit Herkunft an der Schranke geprüft | ja, Ziffern jeder Schrift | numerische Konsistenz markiert |
| Fachquellen | 22, dazu 5 erklärte Lücken | 8, RePEc als Lücke aufgeführt |
| Legaler Volltext kostenpflichtiger Artikel | ja (Europe PMC, OpenAlex, Unpaywall, CORE) | ja (Unpaywall, Europe PMC, CORE) |
| Dauerhaftes Archiv mit Suche, Lebenszyklus, Graph, Qualität | ja | ja |
| Semantische Suche | lokale TF-IDF-Ähnlichkeit, ohne Schlüssel | optionale Embeddings (Voyage, OpenAI) |
| Webtext als Daten eingezäunt | ja, und versteckter Text offengelegt | ja |
| MCP-Server · Weboberfläche | 13 Werkzeuge · ja | 13 Werkzeuge · ja |
| Ausgabeprofile | 23, mit Aufsatzformen nach Fach | Register `teach`, `survey`, `analyze`, `advocate` |
| Export | Markdown, Word mit nativen Formeln, PDF und LaTeX | Markdown und JSON |
| Gegenprüfung der Recherche einer anderen KI | ja, blind (Profil `cross-check`); vollständige Begutachtung eines fertigen Textes mit der Schwester-Skill Academic-Review | nicht beschrieben |
| Automatische Tests · CI | 71 · Linux, Windows, macOS | ja · ja |
| Benchmark | eingestreute Fehler, 23 von 23, kostenlos reproduzierbar; DRACO-Aufbau bereit, noch nicht ausgeführt | DRACO 77,7 (10 Aufgaben, gehostete Fassung) |
| Veröffentlichter Pilot mit aufgelisteten Fehlern | ja | veröffentlicht Beispielberichte |
| Umfang je Lauf | bis zu 8 Rechercheure auf deep; Kapitel für lange Dokumente | 250+ Quellen; experimenteller Dissertationsmodus |
| Grenze je Lauf | Zählgrenzen für Quellen und Notizen; kein Token-Budget | ja (`--budget`) |
| Browser des Nutzers für gesperrte Seiten | über das Browser-Werkzeug des Agenten, der Nutzer meldet sich selbst an | ein eigener Agent im Chrome des Nutzers |
| Gehostete Fassung · API | nein | ja |

Die beiden Benchmarks messen Verschiedenes, und keiner ersetzt den anderen: unserer prüft, ob die Schranken bekannte Fehler fangen; DRACO misst die Qualität ganzer Berichte. `bench/draco.py` bildet die 10-Aufgaben-Teilmenge von DRACO aus hyperresearch nach (eine Aufgabe je Fachgebiet, jede zweimal von einem Juror in frischem Kontext bewertet; der Datensatz wird zur Laufzeit geladen, nie eingecheckt), doch der vollständige Lauf steht noch aus, also gibt es keine Punktzahl zu melden.

## Dateien

```
rigorous-research/
├── SKILL.md                     Router, Regeln und Schritttabelle
├── PROMPT.md                    die ganze Methode in einer Datei, für jeden Chat
├── AGENTS.md                    Anweisungen für Agenten, die am Repository arbeiten
├── references/                  eine Datei pro Schritt, Profile und die Statusprüfung
├── scripts/
│   ├── research.py              der Motor: Schritte, Schranke, Export und alle Befehle
│   ├── net.py                   sicheres Netzwerk, Zaun, versteckter Text, Konverter
│   ├── scholar.py               die 22 Quellen und die Zusammenführung
│   ├── leads.py                 YouTube, GitHub, Reddit, Hacker News: Spuren, nur lesend
│   ├── biomed.py                was die öffentlichen biomedizinischen Register sagen
│   ├── oa.py                    legaler Volltext
│   ├── vault.py                 das dauerhafte Archiv
│   ├── research_fetch.py        wörtliches Lesen von Seiten
│   ├── site_crawl.py            optionaler Durchlauf einer Website über Firecrawl, standardmäßig aus
│   ├── md_tex.py                Markdown → LaTeX, mit CJK und Rechts-nach-links-Schriften
│   ├── md_docx.py, latex_omml.py  Word ohne pandoc
│   ├── mcp_server.py            MCP-Server
│   └── serve.py                 das Archiv in einer lokalen Seite
├── assets/                      README-Grafiken, von make_charts.py aus den Daten des Repositorys gezeichnet
├── tests/                       offline, live und LaTeX-Kompilierung
├── bench/                       Benchmark mit eingestreuten Fehlern (run_bench.py) und der DRACO-Aufbau (draco.py)
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   Plugin-Manifeste
└── .github/workflows/tests.yml
```

## Grenzen

- Die Skill ordnet und prüft; sie ersetzt nicht das Lesen der Primärquelle, wenn die Entscheidung bei Ihnen liegt.
- Die Schranke fängt strukturelle Fehler und stichprobenweise fehlende Stützung. Sie garantiert nicht, dass der Text stimmt.
- Die Abdeckung chinesischer, koreanischer und arabischer Forschung hängt von OpenAlex und Crossref ab, weil CNKI, KCI, RISS und die arabischen Portale ein Login verlangen. Der Lauf sagt das in der Liste der gesperrten Quellen.
- DOAB und OAPEN weisen manche Netze ab; dann meldet die Suche das und läuft ohne sie weiter.
- Die semantische Suche ist TF-IDF; es gibt keine Embeddings.
- Es gibt kein Token-Budget je Lauf: Die Stufe ist der Kostenvertrag, und die Zählgrenzen deckeln, wie viel gesammelt wird.
- Google Scholar setzt voraus, dass der Agent einen Browser hat; ohne ihn sucht der Nutzer und fügt die Titel ein.
- Spuren aus Video, Code und Foren erweitern die Karte, verkürzen aber nie die Arbeit: Jede muss weiterhin bis zu ihrer Quelle verfolgt werden.
- `crawl` hängt von einem fremden Dienst ab: Mit dem Cloud-Schlüssel gehen die durchlaufenen Adressen an Firecrawl, und jede Seite kostet ein Guthaben Ihres Tarifs. Getestet wurde gegen eine lokale Nachbildung der API, nicht mit einem bezahlten Schlüssel.
- `bio` deckt ab, was seine Register abdecken: Europe PMC die Lebenswissenschaften, Drugs@FDA die USA, CIViC das von Freiwilligen Kuratierte. Es dient der Forschung und ist kein medizinischer Rat.
- Das Profil *Science* ist als „zu prüfen“ markiert: Die Autorenhinweise der Zeitschrift sperrten beim Schreiben das automatische Lesen.

Schwester-Skills: [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) enthält die Stimmregeln für Englisch, Portugiesisch, Spanisch, Französisch und Deutsch; [Academic-Review](https://github.com/Felipsgami/Academic-Review) begutachtet einen fertigen Text (Quellen auf vier Ebenen, Fakten, Status, Kontroversen, benoteter Bericht) und ruft diese Skill auf, um Quellen zu finden und zu lesen.

Lizenz: [MIT](LICENSE).
