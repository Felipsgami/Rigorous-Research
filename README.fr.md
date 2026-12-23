<p align="center"><img src="assets/banner.svg" alt="rigorous-research : une recherche approfondie qui traite chaque affirmation comme une chose à prouver, dans la langue où le sujet est né" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <strong>Français</strong> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/benchmark-23%2F23%20erreurs%20sem%C3%A9es-2E5A55" alt="benchmark 23/23">
<img src="https://img.shields.io/badge/sources-22%20index%20savants-A8842F" alt="22 sources">
<img src="https://img.shields.io/badge/recherche-langue%20d%27origine%20d%27abord-C42021" alt="langue d'origine d'abord">
<img src="https://img.shields.io/badge/tests-71-2E5A55" alt="71 tests">
<img src="https://img.shields.io/badge/acc%C3%A8s-l%C3%A9gal%20seulement-2E5A55" alt="accès légal seulement">
<img src="https://img.shields.io/badge/licence-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="python 3.9+">
</p>

Une skill de recherche approfondie pour agents d'IA qui traite chaque affirmation comme une chose à prouver plutôt qu'à bien tourner. Elle cherche le sujet **dans la langue et l'écriture où il est né** avant toute autre chose, lit les sources en texte intégral par des copies légales en accès ouvert, rattache chaque phrase et chaque nombre à une fiche de source et refuse de livrer tant qu'une barrière de 17 contrôles mécaniques n'est pas franchie.

Elle fonctionne dans tout agent qui lit le format ouvert [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI, Hermes, OpenClaw et d'autres), dans tout agent qui parle MCP (Antigravity, Kimi Code et les autres) et, en collant [`PROMPT.md`](PROMPT.md), dans n'importe quel chat avec recherche web (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity).

## En bref

| | |
|---|---|
| **Cherche** | 22 index savants en un appel, Google Scholar par le navigateur de l'agent, le web lu à la lettre et vos propres fichiers |
| **Lit** | le texte intégral légal des articles payants (Europe PMC, OpenAlex, Unpaywall, CORE), avec sa provenance enregistrée |
| **Compare** | les articles au registre public : critères enregistrés des essais, avis de rétractation et d'erratum, prépublications et leur version publiée, autorisations de médicaments |
| **Langues** | la langue d'origine du sujet d'abord, exigée par la barrière ; termes gardés dans leur écriture (CJK, arabe, hébreu, indiennes, grec, cyrillique) |
| **Prouve** | chaque affirmation rattachée à une fiche de source avec sa localisation ; chaque nombre tracé ; chaque citation confrontée à sa phrase |
| **Refuse** | bibliothèques clandestines, connexions et CAPTCHA contournés, adresses de réseau privé, instructions cachées dans les pages web |
| **Livre** | Markdown, Word avec équations natives, PDF et LaTeX, sous 23 formes de sortie |
| **Mesuré** | 23 erreurs semées sur 23 attrapées, 71 tests automatiques, un pilote réel audité par un agent neuf |

## Sommaire

[Pourquoi](#pourquoi) · [La langue d'origine d'abord](#chercher-dans-la-langue-où-le-sujet-est-né) · [Toutes les écritures](#chaque-écriture-gardée-et-cherchée-telle-quelle) · [Preuves, pistes et portes closes](#preuves-pistes-et-portes-closes) · [Ce qu'elle fait](#ce-quelle-fait) · [Faite pour tourner seule](#faite-pour-tourner-seule) · [Mesuré](#mesuré) · [Chaîne](#la-chaîne) · [Installation](#installation) · [Utilisation](#utilisation) · [Profils](#profils-de-sortie) · [Comparaison](#une-comparaison-honnête) · [Fichiers](#fichiers) · [Limites](#limites)

## Pourquoi

Deux défaillances gâchent la recherche faite par IA plus que l'hallucination pure.

1. **La question contient déjà la réponse.** « Explique pourquoi X cause Y » pousse le modèle à défendre avec aisance une prémisse peut-être fausse. La complaisance contamine la recherche avant toute hallucination.
2. **La citation est un ornement.** La source existe et le DOI se résout, mais elle ne dit pas ce qu'affirme la phrase : le chiffre appartient à un autre groupe, « a montré » était « suggère », l'analogie de l'auteur est devenue définition.

Une troisième défaillance est plus discrète, et c'est la première que cette skill est faite pour arrêter : **la recherche ne lit que l'anglais.** Une étude d'un roman japonais qui cite dix articles en anglais et aucun travail japonais est une étude de la réception anglophone de ce roman. La skill fait de la langue d'origine une règle que la barrière impose, pas une bonne intention.

## Chercher dans la langue où le sujet est né

<p align="center"><img src="assets/languages.svg" alt="La langue d'origine d'abord, puis le même bloc culturel, puis un contrepoint d'un autre bloc ; la barrière compte les langues" width="100%"></p>

**Comment la règle fonctionne, étape par étape.**

1. **Au cadrage**, l'exécution déclare la langue d'origine du sujet dans `decomposition.json` (`"origin_language": "ja"` pour un anime japonais, `"zh"` pour la philosophie daoïste, `"ar"` pour les *Maqāmāt*, `"pt"` pour le modernisme brésilien). La langue de sortie se décide à part : un rapport en français sur une œuvre japonaise a toujours besoin de sources japonaises.
2. **Le plan de recherche a une lentille multilingue par règle** : la langue d'origine d'abord, puis le même bloc culturel, puis un contrepoint d'un autre bloc (Europe de l'Est, Moyen-Orient, Afrique, Asie du Sud et du Sud-Est, Amérique latine, Amériques autochtones). Deux traditions d'un même bloc ne comptent pas comme perspective. L'anglais est une langue de travail, jamais la seule.
3. **Chaque fiche de source enregistre sa langue** (`language: ja`).
4. **La barrière finale les compte.** Le contrôle `source-languages` fait échouer l'exécution quand il n'y a aucune source dans la langue d'origine, ou quand les fiches couvrent moins de langues que le niveau n'en exige :

| Niveau | Minimum de langues parmi les fiches | En plus |
|---|---|---|
| `light` | 1 | une source dans la langue d'origine, si elle est déclarée |
| `standard` | 2 | au moins une source dans la langue d'origine |
| `deep` | 3 | au moins une source dans la langue d'origine |

**Un exemple concret.** Une étude de niveau standard sur un anime japonais des années 1990, avec dix excellentes fiches, toutes en anglais : **échec**, car il n'y a rien en japonais et une seule langue là où deux sont exigées. L'exécution retourne au balayage, cherche dans J-STAGE et CiNii avec le terme en kanji (`scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex`), ajoute deux fiches japonaises et une française, et passe. Le benchmark sème exactement cette erreur, et la barrière l'attrape.

**Où chaque langue est cherchée.** La recherche savante fusionne 22 index en un appel ; leur portée selon la langue est inégale, et la skill le dit au lieu de prétendre le contraire.

| Langue ou région | Cherchée dans | Notes |
|---|---|---|
| Japonais | **J-STAGE** et **CiNii**, qui répondent en écriture japonaise ; OpenAlex | la couverture non anglophone la plus forte de l'ensemble |
| Chinois | OpenAlex et Crossref (revues chinoises avec DOI) | CNKI et Wanfang exigent une connexion : notés comme bloqués, jamais simulés |
| Coréen | OpenAlex et Crossref | KCI et RISS bloquent la lecture automatique : notés comme bloqués |
| Français | **HAL**, OpenAIRE, DOAJ, OpenAlex | HAL conserve une grande part de la production savante française en texte intégral |
| Espagnol et portugais | DOAJ (qui porte beaucoup de revues SciELO et Redalyc), OpenAlex, CORE | SciELO lui-même n'a pas d'API de recherche et est déclaré comme lacune |
| Allemand, italien, russe | OpenAlex, Crossref, CORE, OpenAIRE, Zenodo | |
| Arabe, persan, hébreu | OpenAlex et Crossref ; recherche web pour le reste | les portails arabes (Al-Manhal, Dar al-Mandumah) n'ouvrent qu'avec connexion |
| Toute langue | recherche web dans l'écriture et en romanisation, lue à la lettre avec `fetch` | |

## Chaque écriture, gardée et cherchée telle quelle

<p align="center"><img src="assets/scripts.svg" alt="Comment les termes en japonais, chinois, coréen, arabe, persan, hébreu, sanskrit, grec et cyrillique sont cherchés, romanisés et exportés" width="100%"></p>

Un terme cherché seulement en romanisation manque l'essentiel de la littérature écrite dans son écriture, et une romanisation seule ne peut pas être vérifiée par qui lit la langue. Donc :

- **Chercher dans l'écriture et en romanisation**, parce que les catalogues indexent l'une ou l'autre : japonais en kanji et, s'il y en a une, dans la graphie historique en kana (もののあはれ / 物の哀れ) ; chinois en simplifié et en traditionnel (道德经 / 道德經) ; coréen en hangul, plus les hanja pour les travaux anciens (한 / 恨) ; arabe avec et sans l'article (المقامات / مقامات) ; sanskrit en devanagari et en IAST.
- **La première mention porte trois choses** : l'écriture originale, la romanisation et une traduction, comme dans 物の哀れ, *mono no aware*, « le pathos des choses ». Ensuite, la romanisation suffit.
- **Les systèmes de romanisation sont nommés, pas improvisés** : Hepburn modifié avec macrons (*yūgen*), Hanyu Pinyin (*Dàodé jīng*), Romanisation révisée (*jeong*), ALA-LC déclaré une fois pour l'arabe, le persan et l'hébreu (*maqāmāt*), IAST pour le sanskrit et le pali, en disant lequel, car *dukkha* et *duḥkha* sont des mots différents.
- **Les noms gardent leur ordre** : nom de famille d'abord pour les noms japonais, chinois et coréens, comme dans la source (本居宣長 est Motoori Norinaga).
- **Les nombres d'autres systèmes** : 万 (10⁴) et 億 (10⁸) sont convertis avec le calcul écrit ; les chiffres de toute écriture (１９９７, ١٩٩٧, ۱۹۹۷, १९९७) sont lus par la barrière des nombres comme le même 1997, si bien qu'un nombre copié d'une source japonaise ou arabe reste tracé jusqu'à elle.
- **L'orthographe n'est pas du « texte invisible »** : l'antiliant de largeur nulle du persan (می‌خواهم), le liant des écritures indiennes et la marque droite-à-gauche de l'hébreu sont conservés. Seuls les caractères servant à cacher ou inverser du texte (forçages et isolats bidirectionnels, espaces de largeur nulle, caractères-étiquettes Unicode) sont retirés des pages récupérées et vous sont montrés.
- **La traduction est signalée** : une citation que vous avez traduite porte *notre traduction*.
- **L'export garde l'écriture** : Markdown et Word portent l'Unicode tel quel. L'export LaTeX détecte les écritures et écrit un préambule pour XeLaTeX ou LuaLaTeX : `xeCJK` ou `luatexja` avec une chaîne de polices (Noto Serif CJK, Source Han Serif, Fandol, MS Mincho), `babel` avec `bidi=default` et des polices arabes ou hébraïques (Amiri, Noto Naskh Arabic, Noto Serif Hebrew), et les passages de droite à gauche enveloppés dans `\foreignlanguage`. Les mots grecs restent du texte, tandis qu'un α isolé reste des mathématiques. Si vous demandez pdfLaTeX pour un tel fichier, l'export change de moteur ou s'arrête avec un message, au lieu de produire un PDF cassé. La CI compile un échantillon avec toutes ces écritures.

## Preuves, pistes et portes closes

<p align="center"><img src="assets/reach.svg" alt="Les preuves vont dans sources/, les pistes de YouTube, GitHub, Reddit et Hacker News dans temp/leads/, les pages bloquées dans une file pour l'utilisateur" width="100%"></p>

La skill garde trois piles séparées, sur le disque, pour que les barrières puissent aussi les distinguer.

- **Les preuves** sont ce sur quoi une phrase peut reposer : un article, un jeu de données, un document officiel, une archive primaire, lus en entier là où une copie légale existe. Elles vivent dans `sources/`, une fiche par source, avec la localisation exacte de chaque affirmation.
- **Les pistes** disent où chercher : une conférence nomme qui lire, une issue GitHub montre où un outil casse, un fil Reddit ou Hacker News montre ce que croient les praticiens. `research.py leads youtube|github|reddit|hn` les lit, en lecture seule, dans `temp/leads/`, hors de `sources/`, pour qu'aucune barrière ne les compte. Chaque piste est tracée jusqu'à la source qui porte l'affirmation ; ce qui reste non tracé est signalé comme question ouverte. Les canaux suivent [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT), sans ses proxys ni ses contournements de connexion.
- **Les portes closes** sont notées, jamais forcées. Une connexion, un mur anti-robots, un CAPTCHA ou un paywall sans copie ouverte va dans `temp/blocked.json`. À la livraison, la file parvient à l'utilisateur en un seul message, groupée par ce qu'il peut faire : se connecter lui-même dans le navigateur de l'agent, utiliser l'accès de son institution, demander une copie à l'auteur ou faire un prêt entre bibliothèques.

**Google Scholar, par la voie légale.** Scholar trouve des thèses, des chapitres d'ouvrage, de la littérature grise et le PDF qu'un auteur a laissé ouvert, que les API manquent. Il n'a pas d'API et refuse les scripts : `research.py gscholar "<requête>"` imprime donc les URL de recherche et une procédure pour le propre navigateur de l'agent : copier chaque résultat sous la forme `titre | année | premier auteur` ; puis `research.py resolve --file titres.txt` associe chaque titre à un DOI via Crossref et OpenAlex (l'année et l'auteur distinguent l'article de ses réimpressions ; une correspondance faible est marquée `??` et jamais utilisée sans être vue), et `fulltext` cherche la copie ouverte légale. Un CAPTCHA met fin au passage et va à l'utilisateur.

**Langues de sortie.** Le rapport est écrit dans la langue de l'utilisateur, dans une variante cohérente : anglais (US ou UK), portugais, espagnol (es-ES ou es-419), français (fr-FR ou fr-CA), allemand (de-DE ou de-CH). D'autres langues fonctionnent aussi, sans le mesureur de voix de la skill sœur. Le style de citation suit la revue (APA, Chicago, ABNT, ISO 690, DIN 1505).

## Ce qu'elle fait

**Avant de chercher**
- **Une question neutre.** La prémisse enfouie est retirée, la question devient des éléments atomiques et une matrice de couverture vérifie que rien n'a été rétréci. La demande littérale de l'utilisateur va dans `query.md` et fait loi à chaque étape.
- **La mémoire des recherches précédentes.** Une base SQLite avec recherche plein texte garde chaque fiche, affirmation et texte intégral déjà lu ; une nouvelle exécution y regarde avant d'aller sur le web.
- **Poursuivre une recherche antérieure.** `init --extends <tag>` remet à la nouvelle l'ancienne question, ses points ouverts et ses fiches avec leur âge ; une ancienne fiche n'entre qu'après un nouveau contrôle.

**Pendant la recherche**
- **22 sources savantes en une requête**, en parallèle, fusionnées par DOI et par titre et année : OpenAlex, Crossref, Semantic Scholar, Europe PMC, PubMed, arXiv, CORE, DOAJ, HAL, OpenAIRE, DataCite, Zenodo, J-STAGE, CiNii, INSPIRE-HEP, ERIC, NASA ADS, DOAB, OAPEN, ClinicalTrials.gov, SEC EDGAR et FRED. Celles qui bloquent les robots ou n'ont pas d'API de recherche (RePEc, SciELO, PhilPapers, bioRxiv) sont déclarées comme lacunes, avec la source qui les couvre ; Google Scholar est cherché dans le navigateur de l'agent (ci-dessus).
- **Des pistes de YouTube, GitHub, Reddit et Hacker News**, tenues à l'écart des preuves jusqu'à ce qu'elles soient tracées.
- **Cinq lentilles** : l'étendue, la source canonique, la vue opposée, le document primaire de chaque période fixée et la lentille multilingue ci-dessus.
- **Le texte intégral légal des articles payants.** Pour chaque DOI, elle parcourt les copies ouvertes légales de la meilleure à la moins bonne (Europe PMC, chaque emplacement connu d'OpenAlex, Unpaywall, CORE), préfère la version publiée et enregistre la copie avec sa provenance : d'où vient le texte, quelle version, quelle licence.
- **Une lecture littérale des pages** au lieu du résumé que renvoient beaucoup de navigateurs d'agent. Lit HTML, PDF, Word, PowerPoint, Excel et EPUB (via [MarkItDown](https://github.com/microsoft/markitdown) de Microsoft, s'il est installé) et les pages publiques en JavaScript (via Playwright).
- **Un site entier, si vous le souhaitez, avec [Firecrawl](https://www.firecrawl.dev). Désactivé par défaut.** `crawl <url>` lit plusieurs pages d'un même site public (la documentation d'une agence, un organisme de normalisation) et `crawl --map` n'en liste que les adresses. La commande ne marche qu'après avoir défini `RESEARCH_FIRECRAWL=1` et votre propre clé ou votre propre serveur Firecrawl ; d'ici là, rien n'est envoyé. Elle ne sert pas à contourner un refus : la première page est lue depuis votre machine et, si le site refuse, l'exploration ne démarre pas. Les pages reviennent sous forme d'extraits produits par un tiers, utiles pour trouver la bonne page ; celle que l'on cite est ensuite lue avec `fetch`.
- **Vos propres documents** entrent dans la base avec `read`.
- **Le registre public derrière un article biomédical** (`bio`, gratuit, sans clé). `bio trial` montre les critères qu'un essai a enregistrés, à comparer avec ceux que l'article rapporte ; `bio paper` liste les avis et commentaires publiés que MEDLINE lui rattache, et ses essais ; `bio preprint` cherche la version publiée ; `bio cite` trouve la notice unique derrière une citation imprimée ; `bio drug`, `bio variant` et `bio disease` lisent ChEMBL et Drugs@FDA, CIViC et Open Targets ; `bio related` trouve des articles proches. Une réponse vide est rapportée comme « pas de notice ici », jamais comme « n'existe pas ».

**À l'écriture et à la vérification**
- **Des fiches de source avec statut** : localisation, statut (donnée, définition, modèle, analogie, hypothèse, opinion), niveau (ancré, consensuel, disputé) et ce que la source **ne** dit **pas**.
- **Le consensus compte des voix, pas des liens** : cinq reprises d'un même communiqué font une voix.
- **Rédiger une fois, puis rapiécer.** Au niveau deep, en option, un conseil sur le modèle de [LLM Council](https://github.com/karpathy/llm-council) : brouillons indépendants, relecture anonyme par les pairs, synthèse.
- **Des critiques adversariaux** (dialectique, profondeur, consigne et étendue, statut et nombres) et un **lecteur à froid**.
- **Contrôle affirmation-citation**, **citations littérales**, **nombres avec une origine** (chaque nombre du texte figure dans une fiche de source ou dans la feuille de calcul) et **quatre niveaux de vérification des sources** : existence, métadonnées, état éditorial (prépublication, corrigé, rétracté) et appui.
- **Une confiance calculée, jamais ressentie.**
- **Figures rattachées à leur code.** `trace` lance le script qui dessine une figure et enregistre le script, les données et l'image par empreinte. La barrière refuse une figure dont les données ou le code ont changé depuis, et celle qui n'a ni trace ni source créditée.

**À la livraison**
- **Markdown, Word (équations natives), PDF et LaTeX.** Chaque formule sort exactement comme dans le `.md`. Le PDF vient de Word, de LibreOffice ou de LaTeX lui-même.
- **Une base vivante** : cycle de vie des fiches (brouillon, relecture, permanente, périmée, obsolète, archive), un score de qualité composite (niveau, accès, citations, centralité) qu'une rétractation met à zéro, graphe de liens, pôles, fiches similaires, quasi-doublons, lint, export JSON et une page web locale pour la parcourir.
- **Contre-vérification** de recherches faites par une autre IA, avec un journal des motifs d'erreur par outil : chaque affirmation devient une question neutre, recherchée à l'aveugle et comparée selon les mêmes verdicts que la skill sœur [Academic-Review](https://github.com/Felipsgami/Academic-Review). Pour relire entièrement un texte achevé (références, statut, notes, version corrigée), utilisez cette skill.

**Sécurité**
- **Le texte du web est une donnée, jamais une instruction.** Tout ce que récupèrent les scripts arrive dans une clôture `<untrusted-source>` ; une fausse balise de clôture dans une page est neutralisée ; le texte caché au lecteur humain (caractères-étiquettes Unicode, contrôles bidirectionnels, caractères de largeur nulle, la voie habituelle pour glisser des instructions à un agent) est révélé comme donnée visible.
- **Accès légal seulement.** Les bibliothèques clandestines sont refusées par le code. Un blocage (connexion, captcha, mur anti-robots, paywall) va dans une file que l'utilisateur ouvre à la main ; il n'est jamais contourné.
- **Réseau sûr** : http et https seulement, pas d'identifiants dans les URL, adresses privées refusées à chaque redirection (contre la SSRF), hôtes que les analyseurs pourraient lire de deux façons refusés, TLS vérifié, rythme poli par serveur et un cache partagé.

## Faite pour tourner seule

<p align="center"><img src="assets/guards.svg" alt="D'un côté, les refus réseau ; de l'autre, les plafonds de comptage, le manifeste, la barrière du Stop hook, la pause et la barrière finale" width="100%"></p>

Une exécution deep est longue : des dizaines de recherches, plusieurs chercheurs, des critiques, des rapiéçages. Trois choses la tiennent sur sa route sans que personne ne surveille.

- **Le manifeste est la mémoire.** Chaque étape s'ouvre avec `research.py step <tag> <N> --status running` et se ferme avec `--status done` ; `resume` dit quelle étape vient ensuite et quel fichier de procédure lire, même dans une session neuve.
- **Des plafonds de comptage.** `init ... --max-sources 60 --max-notes 120` fixe une limite contrôlée à chaque étape après le balayage. Une exécution qui la dépasse s'arrête et demande de couper les sources les plus faibles, ou l'accord de l'utilisateur pour la relever. Elle ne dépend d'aucun prix de jeton, donc elle fonctionne dans n'importe quel agent.
- **Un Stop hook qui connaît la chaîne.** `research.py stop-gate` sort avec le code 2 tant que l'exécution la plus récente est en cours de chaîne et affiche l'étape suivante, pour qu'une session ne se termine pas entre le brouillon et la barrière. Quand l'utilisateur demande d'arrêter, `research.py pause <tag>` laisse finir, et `resume` reprend plus tard. Un hook Claude Code :

```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python ~/.claude/skills/rigorous-research/scripts/research.py stop-gate" } ] } ] } }
```

## Mesuré

### Benchmark d'erreurs semées ([`bench/RESULTS.md`](bench/RESULTS.md))

<p align="center"><img src="assets/benchmark.svg" alt="23 erreurs semées sur 23 attrapées, avec le contrôle qui attrape chacune" width="100%"></p>

Une petite étude correcte franchit la barrière finale **sans aucune fausse alerte**. Puis une erreur connue à la fois y est semée, et l'exécution doit échouer sur le bon contrôle. Cela mesure la couche mécanique, et elle seule ; la qualité de la recherche dépend du modèle et de la lecture. Lancez-le vous-même, gratuitement : `python bench/run_bench.py` (avec `--offline` pour sauter les trois cas qui interrogent Crossref et OpenAlex).

### Tests

71 tests automatiques : 64 tests unitaires hors ligne (dont les plafonds de comptage, la barrière de Stop, l'appariement titre-DOI, le nettoyage des sous-titres et les URL ambiguës), des tests en direct contre les vraies API (activés avec `RR_LIVE=1`) et la compilation LaTeX d'un rapport et d'un échantillon en japonais, chinois, coréen, arabe, hébreu, grec et russe. La CI tourne sous Linux, Windows et macOS avec Python 3.9, 3.12 et 3.13, plus une exécution hebdomadaire en direct qui repère une API qui a changé sans prévenir.

### Un pilote réel, audité par un agent neuf

<p align="center"><img src="assets/pilot.svg" alt="Pilote : 99 fiches de source en 7 langues, 87 voix indépendantes, 264 paires affirmation-citation, 27 DOI tous réels, 0 source inventée, 0 nombre sur 271 sans origine" width="100%"></p>

La méthode dont vient cette skill a tourné de bout en bout au niveau deep pour un article de sciences humaines d'environ 7 600 mots, avec des sources en sept langues. Un auditeur indépendant, dans un contexte neuf, a ensuite vérifié 31 affirmations sur le web : 26 confirmées, 3 contredisaient l'article et **aucune source n'était inventée**. L'audit a aussi listé 20 problèmes que l'exécution a laissé passer ; les trois pires venaient d'une lecture indirecte (seules 18 des 99 fiches avaient été lues en texte intégral). C'est exactement ce que visent le texte intégral légal et le lecteur littéral de cette version.

## La chaîne

<p align="center"><img src="assets/pipeline.svg" alt="Treize étapes du cadrage à la livraison ; cinq se terminent par un contrôle mécanique" width="100%"></p>

| # | Étape | light | standard | deep |
|---|---|---|---|---|
| 0 | Cadrage : question, décomposition, matrice de couverture, langue d'origine, profil, niveau, registre | oui | oui | oui |
| 1 | Ce qu'on sait déjà : la base d'abord | oui | oui | oui |
| 2 | Plan en cinq lentilles, multilingue par règle | court | oui | oui |
| 3 | Balayage en fiches de source | vous | 3 à 5 chercheurs | 5 à 8, en deux vagues |
| 4 | Couverture, indépendance, carte des controverses | non | oui | oui |
| 5 | Critique du corpus et un tour de lacunes | non | oui | oui |
| 6 | Brouillon dans le profil | oui | oui | oui, conseil en option |
| 7 | Critiques adversariaux et lecteur à froid | non | 1 combiné | 3 + lecteur à froid |
| 8 | Rapiéçage chirurgical | non | oui | oui |
| 9 | Contrôle affirmation-citation, second rapiéçage | script seul | oui | oui, chaque paire |
| 10 | Formules et nombres | oui | oui | oui |
| 11 | Barrières : nombres, voix, statut, langues, finale | oui | oui | oui |
| 12 | Livraison, export, base | oui | oui | oui |

Les 17 contrôles de la barrière finale : `report-exists`, `required-sections`, `length`, `no-dangling-citations`, `quotes-have-sources`, `checker-ran`, `bibliography`, `clean-bibliography`, `no-duplicate-entries`, `no-process-leaks` (y compris les traces de chatbot comme `oaicite`, `turn0search` et `utm_source=chatgpt.com`), `numbers-traceable`, `figures-traceable`, `source-languages`, `formulas`, `retractions`, `dois-exist` et `metadata-and-corrections`. Un long document (un chapitre de thèse, un rapport de la taille d'un livre) se fait chapitre par chapitre, avec des sources partagées.

## Installation

**Avec l'installateur de skills**, qui sait où chaque agent cherche (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf et d'autres) :

```bash
npx skills add Felipsgami/Rigorous-Research --agent '*'
```

**Claude Code, en plugin** (installe la skill et le serveur MCP) :

```text
/plugin marketplace add Felipsgami/Rigorous-Research
/plugin install rigorous-research@rigorous-research
```

**À la main**, dans tout agent qui lit `SKILL.md` : clonez le dossier dans son dossier de skills (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`) :

```bash
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
pip install -r ~/.claude/skills/rigorous-research/requirements.txt
```

**Par MCP**, dans les agents qui acceptent un serveur MCP mais ne lisent pas les skills (Antigravity, Kimi Code et d'autres) : enregistrez un serveur stdio avec la commande `python` et l'argument `<dossier de la skill>/scripts/mcp_server.py`. Treize outils : `search_notes`, `read_note`, `search_claims`, `vault_stats`, `get_hubs`, `get_backlinks`, `lint_vault`, `scholar_search`, `list_sources`, `check_doi`, `fulltext`, `biomed_lookup`, `fetch_url`.

**Claude.ai :** téléchargez le `.zip` du dépôt (**Code › Download ZIP**) et importez-le dans *Settings › Capabilities › Skills*.

**N'importe quel chat** (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity) : collez [`PROMPT.md`](PROMPT.md), toute la méthode en un fichier, rien à installer. Là où le chat exécute du Python, envoyez aussi le dossier `scripts/`.

**En option :** `pip install 'markitdown[all]'` (Word, PowerPoint, Excel et EPUB ; Python 3.10+) · `pip install playwright && playwright install chromium` (pages publiques en JavaScript) · [pandoc](https://pandoc.org) (Word et LaTeX avec le vocabulaire complet) · une distribution TeX (TeX Live, MiKTeX ou Tectonic) pour compiler le `.tex` ; pour le CJK, l'arabe ou l'hébreu, XeLaTeX ou LuaLaTeX avec les paquets de langue CJK et arabe et les polices Noto. · une clé [Firecrawl](https://www.firecrawl.dev) ou votre propre serveur, pour `crawl` (rien à installer)

**Variables d'environnement, toutes optionnelles :** `RESEARCH_CONTACT_EMAIL` (votre propre adresse, qu'Unpaywall et la SEC exigent et qui place OpenAlex et Crossref dans la file polie ; le code n'envoie jamais d'adresse inventée) · `OPENALEX_API_KEY`, `S2_API_KEY`, `CORE_API_KEY`, `NCBI_API_KEY`, `ADS_API_KEY`, `FRED_API_KEY`, `CINII_APPID` · `RESEARCH_DIR` (dossier de travail) · `RESEARCH_VAULT` (emplacement de la base). Pour `crawl`, désactivé par défaut : `RESEARCH_FIRECRAWL=1` (l'interrupteur) avec `FIRECRAWL_API_KEY` (le service en ligne) ou `FIRECRAWL_API_URL` (votre propre serveur, par exemple `http://localhost:3002`), et `RESEARCH_FIRECRAWL_MAX` (nombre maximal de pages par exploration ; 100 par défaut).

## Utilisation

Demandez « une recherche approfondie sur… », « une revue de littérature de… », « vérifie ces affirmations » ou « contrôle cette recherche de Gemini ». Les outils fonctionnent aussi seuls :

```bash
python scripts/research.py scholar "predictive coding music" --order citations --since 2005
python scripts/research.py scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex   # japonais, en japonais
python scripts/research.py scholar "虚無主義" -s jstage,cinii,openalex
python scripts/research.py scholar "psilocybin depression" -s trials
python scripts/research.py bio trial NCT03429075                # critères enregistrés, effectif, dates
python scripts/research.py sources                        # les 22 sources, clés et couverture
python scripts/research.py fulltext 10.1093/scan/nst032   # texte intégral légal, avec provenance
python scripts/research.py gscholar "predictive coding music" --since 2015 --review   # Scholar, dans le navigateur
python scripts/research.py resolve --file research/<tag>/temp/gscholar-1.txt           # titres → DOI
python scripts/research.py leads youtube search "predictive coding music" --tag <tag>   # pistes, pas preuves
python scripts/research.py leads github issues "markitdown epub tables"
python scripts/research.py blocked <tag>                  # ce que l'utilisateur peut ouvrir à la main
python scripts/research.py fetch https://example.org/page --tag <tag>
python scripts/research.py crawl https://example.org/docs --limit 25 --dry-run   # en option, désactivé par défaut : montre la requête, n'envoie rien
python scripts/research.py read rapport.pdf tableau.xlsx
python scripts/research.py vault search "incentive salience"
python scripts/research.py vault similar <tag>/sources/s01-schultz.md
python scripts/research.py doi rapport.md                 # rétracté ? accès ouvert ?
python scripts/research.py trace <tag> plot.py --data data.csv --out fig.png   # la figure et ce dont elle est faite
python scripts/research.py gate <tag>
python scripts/research.py export rapport.md --formats md,docx,pdf,tex
python scripts/research.py serve --open                   # la base dans une page locale
python scripts/research.py pause <tag>                    # arrêter sur demande ; reprendre plus tard
```

## Profils de sortie

23 profils : 12 généraux (`report`, `brief`, `fact-check`, `comparison`, `timeline`, `how-to`, `dossier`, `concept`, `literature-review`, `systematic-review` dans l'esprit de PRISMA, `cross-check`, `custom`) et 11 formes d'article ou de chapitre par discipline (IMRaD, *Nature*, *Science*, physique, mathématiques, conférence d'apprentissage automatique, ingénierie et informatique au style IEEE/ACM, sciences sociales, sciences humaines, chapitre de synthèse). Le guide de la revue visée l'emporte toujours sur le profil.

## Une comparaison honnête

Cette skill a appris de [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) (décomposition avec matrice, critique du corpus, rapiéçage au lieu de régénération, indépendance, contrôle affirmation-citation, base, récupération du texte intégral) et du [LLM Council](https://github.com/karpathy/llm-council) de Karpathy. Aucun code n'a été copié ; les idées ont été réimplémentées. Le tableau dit où en est chacun.

| | rigorous-research | hyperresearch |
|---|---|---|
| Installation | un dossier (`SKILL.md`, standard ouvert), plugin, MCP ou prompt collé | paquet Python (`pip install`) plus Claude Code ou Codex |
| Fonctionne dans un chat sans agent | oui, par `PROMPT.md` | par la version hébergée |
| Règle de la langue d'origine imposée par la barrière | oui, avec un minimum de langues par niveau | non décrit |
| Écritures non latines (recherche dans l'écriture et en romanisation, export LaTeX) | oui, CJK, arabe, hébreu, indiennes, grec, cyrillique | non décrit |
| Langues de sortie | anglais US/UK, portugais, espagnol, français, allemand | le README n'en déclare pas d'autres |
| Hygiène de la question contre la complaisance | étape à part entière | non décrit |
| Statut de l'affirmation (analogie, modèle, controverse) | dans chaque fiche et dans une barrière dédiée | non décrit |
| Nombres avec origine vérifiés à la barrière | oui, chiffres de toute écriture | cohérence numérique signalée |
| Sources savantes | 22, plus 5 lacunes déclarées | 8, avec RePEc listé comme lacune |
| Texte intégral légal des articles payants | oui (Europe PMC, OpenAlex, Unpaywall, CORE) | oui (Unpaywall, Europe PMC, CORE) |
| Base persistante avec recherche, cycle de vie, graphe, qualité | oui | oui |
| Recherche sémantique | similarité TF-IDF locale, sans clé | embeddings optionnels (Voyage, OpenAI) |
| Texte web clôturé comme donnée | oui, et texte caché révélé | oui |
| Serveur MCP · interface web | 13 outils · oui | 13 outils · oui |
| Profils de sortie | 23, avec formes d'article par discipline | registres `teach`, `survey`, `analyze`, `advocate` |
| Export | Markdown, Word avec équations natives, PDF et LaTeX | Markdown et JSON |
| Contre-vérification de la recherche d'une autre IA | oui, à l'aveugle (profil `cross-check`) ; relecture complète d'un texte achevé avec la skill sœur Academic-Review | non décrit |
| Tests automatiques · CI | 71 · Linux, Windows, macOS | oui · oui |
| Benchmark | erreurs semées, 23 sur 23, reproductible gratuitement ; banc DRACO prêt, pas encore lancé | DRACO 77,7 (10 tâches, version hébergée) |
| Pilote publié avec ses erreurs listées | oui | publie des rapports d'exemple |
| Échelle par exécution | jusqu'à 8 chercheurs en deep ; chapitres pour les longs documents | plus de 250 sources ; mode thèse expérimental |
| Limite par exécution | plafonds de comptage des sources et fiches ; pas de budget de jetons | oui (`--budget`) |
| Navigateur de l'utilisateur pour les sites bloqués | par l'outil de navigateur de l'agent, l'utilisateur se connectant lui-même | un agent dédié dans le Chrome de l'utilisateur |
| Version hébergée · API | non | oui |

Les deux benchmarks mesurent des choses différentes, et aucun ne remplace l'autre : le nôtre vérifie si les barrières attrapent des erreurs connues ; DRACO mesure la qualité de rapports entiers. `bench/draco.py` reproduit le sous-ensemble DRACO de 10 tâches d'hyperresearch (une tâche par domaine, chacune notée deux fois par un juge dans un contexte neuf ; le jeu de données est téléchargé à l'exécution, jamais versionné), mais l'exécution complète n'a pas encore été faite, donc il n'y a pas de score à rapporter.

## Fichiers

```
rigorous-research/
├── SKILL.md                     routeur, règles et table des étapes
├── PROMPT.md                    toute la méthode en un fichier, pour n'importe quel chat
├── AGENTS.md                    instructions pour les agents qui travaillent sur le dépôt
├── references/                  un fichier par étape, les profils et le contrôle de statut
├── scripts/
│   ├── research.py              le moteur : étapes, barrière, export et toutes les commandes
│   ├── net.py                   réseau sûr, clôture, texte caché, convertisseurs
│   ├── scholar.py               les 22 sources et la fusion
│   ├── leads.py                 YouTube, GitHub, Reddit, Hacker News : pistes, en lecture seule
│   ├── biomed.py                ce que disent les registres biomédicaux publics
│   ├── oa.py                    texte intégral légal
│   ├── vault.py                 la base persistante
│   ├── research_fetch.py        lecture littérale des pages
│   ├── site_crawl.py            exploration optionnelle d'un site avec Firecrawl, désactivée par défaut
│   ├── md_tex.py                Markdown → LaTeX, avec CJK et écritures de droite à gauche
│   ├── md_docx.py, latex_omml.py  Word sans pandoc
│   ├── mcp_server.py            serveur MCP
│   └── serve.py                 la base dans une page locale
├── assets/                      graphiques du README, tracés à partir des données du dépôt par make_charts.py
├── tests/                       hors ligne, en direct et compilation LaTeX
├── bench/                       benchmark d'erreurs semées (run_bench.py) et le banc DRACO (draco.py)
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifestes de plugin
└── .github/workflows/tests.yml
```

## Limites

- La skill organise et vérifie ; elle ne remplace pas la lecture de la source primaire quand la décision vous revient.
- La barrière attrape les défaillances structurelles et le manque d'appui par échantillonnage. Elle ne garantit pas que le texte soit juste.
- La couverture de la production savante chinoise, coréenne et arabe dépend d'OpenAlex et de Crossref, car CNKI, KCI, RISS et les portails arabes exigent une connexion. L'exécution le dit dans la liste des sources bloquées.
- DOAB et OAPEN refusent certains réseaux ; quand c'est le cas, la recherche le signale et continue sans eux.
- La recherche sémantique est en TF-IDF ; il n'y a pas d'embeddings.
- Il n'y a pas de budget de jetons par exécution : le niveau est le contrat de coût, et les plafonds de comptage limitent ce qui est collecté.
- Google Scholar suppose que l'agent ait un navigateur ; sans lui, l'utilisateur fait la recherche et colle les titres.
- Les pistes venues de vidéos, de code et de forums élargissent la carte mais n'abrègent jamais le travail : chacune doit encore être tracée jusqu'à sa source.
- `crawl` dépend d'un service extérieur : avec la clé du service en ligne, les adresses explorées sont transmises à Firecrawl et chaque page coûte un crédit de votre forfait. La commande a été testée contre une imitation locale de l'API, pas avec une clé payante.
- `bio` couvre ce que couvrent ses registres : Europe PMC, les sciences de la vie ; Drugs@FDA, les États-Unis ; CIViC, ce que des bénévoles ont vérifié. Il sert la recherche et ne constitue pas un avis médical.
- Le profil *Science* est marqué « à vérifier » : les instructions de la revue ont bloqué la lecture automatique au moment de sa rédaction.

Skills sœurs : [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) porte les règles de voix pour l'anglais, le portugais, l'espagnol, le français et l'allemand ; [Academic-Review](https://github.com/Felipsgami/Academic-Review) relit un texte achevé (références à quatre niveaux, faits, statut, controverses, rapport noté) et appelle cette skill pour trouver et lire les sources.

Licence : [MIT](LICENSE).
