<p align="center"><img src="assets/banner.svg" alt="rigorous-research: investigación profunda que trata cada afirmación como algo que hay que probar, en la lengua en que nació el tema" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <strong>Español</strong> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<a href="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml"><img src="https://github.com/Felipsgami/Rigorous-Research/actions/workflows/tests.yml/badge.svg" alt="pruebas"></a>
<img src="https://img.shields.io/badge/benchmark-23%2F23%20errores%20sembrados-2E5A55" alt="benchmark 23/23">
<img src="https://img.shields.io/badge/fuentes-22%20%C3%ADndices-A8842F" alt="22 fuentes">
<img src="https://img.shields.io/badge/b%C3%BAsqueda-lengua%20de%20origen%20primero-C42021" alt="lengua de origen primero">
<img src="https://img.shields.io/badge/pruebas-71-2E5A55" alt="71 pruebas">
<img src="https://img.shields.io/badge/acceso-solo%20legal-2E5A55" alt="solo acceso legal">
<img src="https://img.shields.io/badge/licencia-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="python 3.9+">
</p>

Una skill de investigación profunda para agentes de IA que trata cada afirmación como algo que hay que probar, no como algo que hay que redactar bien. Busca el tema **en la lengua y en la escritura en que nació** antes que nada, lee las fuentes completas a través de copias legales de acceso abierto, ata cada frase y cada número a una ficha de fuente y se niega a entregar mientras no pase una puerta de 17 comprobaciones mecánicas.

Funciona en cualquier agente que lea el formato abierto [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI, Hermes, OpenClaw y otros), en cualquier agente que hable MCP (Antigravity, Kimi Code y los demás) y, pegando [`PROMPT.md`](PROMPT.md), en cualquier chat con búsqueda web (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity).

## En resumen

| | |
|---|---|
| **Busca** | 22 índices académicos en una llamada, Google Académico desde el navegador del agente, la web leída al pie de la letra y sus propios archivos |
| **Lee** | texto completo legal de artículos de pago (Europe PMC, OpenAlex, Unpaywall, CORE), con su procedencia guardada |
| **Compara** | los artículos con el registro público: resultados registrados de ensayos, avisos de retractación y erratas, preprints y su versión publicada, aprobaciones de medicamentos |
| **Lenguas** | primero la lengua de origen del tema, exigida por la puerta; términos en su propia escritura (CJK, árabe, hebreo, índicas, griego, cirílico) |
| **Prueba** | cada afirmación atada a una ficha de fuente con su ubicación; cada número rastreado; cada cita contrastada con su frase |
| **Rechaza** | bibliotecas en la sombra, inicios de sesión y CAPTCHA esquivados, direcciones de red privada, instrucciones ocultas en páginas web |
| **Entrega** | Markdown, Word con ecuaciones nativas, PDF y LaTeX, en 23 formatos de salida |
| **Medido** | 23 de 23 errores sembrados detectados, 71 pruebas automáticas, un piloto real auditado por un agente nuevo |

## Contenido

[Por qué](#por-qué) · [Lengua de origen primero](#investigar-en-la-lengua-en-que-nació-el-tema) · [Toda escritura](#toda-escritura-conservada-y-buscada-tal-cual) · [Evidencia, pistas y puertas cerradas](#evidencia-pistas-y-puertas-cerradas) · [Qué hace](#qué-hace) · [Hecha para trabajar sola](#hecha-para-trabajar-sola) · [Medido](#medido) · [Flujo](#el-flujo) · [Instalación](#instalación) · [Uso](#uso) · [Perfiles](#perfiles-de-salida) · [Comparación](#una-comparación-honesta) · [Archivos](#archivos) · [Límites](#límites)

## Por qué

Dos fallos estropean la investigación hecha con IA más que la alucinación pura.

1. **La pregunta ya contiene la respuesta.** "Explica por qué X causa Y" hace que el modelo defienda con fluidez una premisa que puede ser falsa. La complacencia contamina la investigación antes que cualquier alucinación.
2. **La cita es adorno.** La fuente existe y el DOI resuelve, pero no dice lo que afirma la frase: la cifra es de otro grupo, el "demostró" era "sugiere", la analogía del autor se volvió definición.

Un tercer fallo es más silencioso, y es el primero que esta skill está hecha para frenar: **la investigación solo lee inglés.** Un estudio sobre una novela japonesa que cita diez artículos en inglés y ningún estudio japonés es un estudio de la recepción inglesa de esa novela. La skill convierte la lengua de origen en una regla que la puerta exige, no en una buena intención.

## Investigar en la lengua en que nació el tema

<p align="center"><img src="assets/languages.svg" alt="Primero la lengua de origen, luego el mismo bloque cultural, luego un contrapunto de otro bloque; la puerta cuenta las lenguas" width="100%"></p>

**Cómo funciona la regla, paso a paso.**

1. **En el encuadre**, la ejecución declara la lengua de origen del tema en `decomposition.json` (`"origin_language": "ja"` para un anime japonés, `"zh"` para la filosofía daoísta, `"ar"` para las *Maqāmāt*, `"pt"` para el modernismo brasileño). La lengua de salida se decide aparte: un informe en español sobre una obra japonesa sigue necesitando fuentes japonesas.
2. **El plan de búsqueda tiene una lente multilingüe por regla**: primero la lengua de origen, luego el mismo bloque cultural, luego un contrapunto de otro bloque (Europa del Este, Oriente Medio, África, Asia meridional y sudoriental, América Latina, Américas indígenas). Dos tradiciones del mismo bloque no cuentan como perspectiva. El inglés es lengua de trabajo, nunca la única.
3. **Cada ficha de fuente registra su lengua** (`language: ja`).
4. **La puerta final las cuenta.** La comprobación `source-languages` suspende la ejecución cuando no hay ninguna fuente en la lengua de origen, o cuando las fichas abarcan menos lenguas de las que exige el nivel:

| Nivel | Mínimo de lenguas entre las fichas | Además |
|---|---|---|
| `light` | 1 | una fuente en la lengua de origen, si se declaró |
| `standard` | 2 | al menos una fuente en la lengua de origen |
| `deep` | 3 | al menos una fuente en la lengua de origen |

**Un ejemplo concreto.** Un estudio de nivel standard sobre un anime japonés de los años noventa, con diez fichas excelentes, todas en inglés: **suspende**, porque no hay nada en japonés y hay una sola lengua donde se exigen dos. La ejecución vuelve al barrido, busca en J-STAGE y CiNii con el término en kanji (`scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex`), añade dos fichas japonesas y una francesa, y aprueba. El benchmark siembra exactamente este error y la puerta lo detecta.

**Dónde se busca cada lengua.** La búsqueda académica reúne 22 índices en una llamada; su alcance por lengua es desigual, y la skill lo dice en lugar de fingir lo contrario.

| Lengua o región | Se busca en | Notas |
|---|---|---|
| Japonés | **J-STAGE** y **CiNii**, que responden en escritura japonesa; OpenAlex | la cobertura no inglesa más fuerte del conjunto |
| Chino | OpenAlex y Crossref (revistas chinas con DOI) | CNKI y Wanfang exigen inicio de sesión: se registran como bloqueo, nunca se fingen |
| Coreano | OpenAlex y Crossref | KCI y RISS bloquean la lectura automática: se registran como bloqueo |
| Francés | **HAL**, OpenAIRE, DOAJ, OpenAlex | HAL guarda buena parte de la producción académica francesa en texto completo |
| Español y portugués | DOAJ (que recoge muchas revistas de SciELO y Redalyc), OpenAlex, CORE | SciELO en sí no tiene API de búsqueda y se declara como laguna |
| Alemán, italiano, ruso | OpenAlex, Crossref, CORE, OpenAIRE, Zenodo | |
| Árabe, persa, hebreo | OpenAlex y Crossref; búsqueda web para el resto | los portales árabes (Al-Manhal, Dar al-Mandumah) solo abren con inicio de sesión |
| Cualquier lengua | búsqueda web en la escritura y en la romanización, leída al pie de la letra con `fetch` | |

## Toda escritura, conservada y buscada tal cual

<p align="center"><img src="assets/scripts.svg" alt="Cómo se buscan, romanizan y exportan términos en japonés, chino, coreano, árabe, persa, hebreo, sánscrito, griego y cirílico" width="100%"></p>

Un término buscado solo en romanización pierde la mayor parte de la literatura escrita en su escritura, y una romanización sola no la puede comprobar quien lee la lengua. Por eso:

- **Buscar en la escritura y en la romanización**, porque los catálogos indexan una u otra: japonés en kanji y, cuando la hay, en la grafía histórica en kana (もののあはれ / 物の哀れ); chino en simplificado y tradicional (道德经 / 道德經); coreano en hangul, más hanja para la bibliografía antigua (한 / 恨); árabe con y sin artículo (المقامات / مقامات); sánscrito en devanagari e IAST.
- **La primera mención lleva tres cosas**: la escritura original, la romanización y una traducción, como en 物の哀れ, *mono no aware*, "el pathos de las cosas". Después basta la romanización.
- **Los sistemas de romanización se nombran, no se improvisan**: Hepburn modificado con macrones (*yūgen*), Hanyu Pinyin (*Dàodé jīng*), Romanización Revisada (*jeong*), ALA-LC declarado una vez para árabe, persa y hebreo (*maqāmāt*), IAST para sánscrito y pali, diciendo cuál, porque *dukkha* y *duḥkha* son palabras distintas.
- **Los nombres conservan su orden**: apellido primero en los nombres japoneses, chinos y coreanos, como en la fuente (本居宣長 es Motoori Norinaga).
- **Números en otros sistemas**: 万 (10⁴) y 億 (10⁸) se convierten con el cálculo escrito; los dígitos de cualquier escritura (１９９７, ١٩٩٧, ۱۹۹۷, १९९७) los lee la puerta de números como el mismo 1997, así que una cifra copiada de una fuente japonesa o árabe sigue rastreada hasta ella.
- **La ortografía no es "texto invisible"**: el no-unidor de ancho cero del persa (می‌خواهم), el unidor de las escrituras índicas y la marca de derecha a izquierda del hebreo se conservan. Solo los caracteres que sirven para ocultar o invertir texto (sobrescrituras y aislamientos bidireccionales, espacios de ancho cero, caracteres-etiqueta Unicode) se quitan de las páginas descargadas y se le muestran a usted.
- **La traducción se etiqueta**: una cita que usted tradujo dice *traducción nuestra*.
- **La exportación conserva la escritura**: Markdown y Word llevan el Unicode tal cual. La exportación a LaTeX detecta las escrituras y escribe un preámbulo para XeLaTeX o LuaLaTeX: `xeCJK` o `luatexja` con una cadena de fuentes (Noto Serif CJK, Source Han Serif, Fandol, MS Mincho), `babel` con `bidi=default` y fuentes árabes o hebreas (Amiri, Noto Naskh Arabic, Noto Serif Hebrew), y los tramos de derecha a izquierda envueltos en `\foreignlanguage`. Las palabras griegas siguen siendo texto, mientras que una α suelta sigue siendo matemática. Si pide pdfLaTeX para un archivo así, la exportación cambia de motor o se detiene con un mensaje, en lugar de producir un PDF roto. La CI compila una muestra con todas estas escrituras.

## Evidencia, pistas y puertas cerradas

<p align="center"><img src="assets/reach.svg" alt="La evidencia va a sources/, las pistas de YouTube, GitHub, Reddit y Hacker News van a temp/leads/, las páginas bloqueadas van a una cola para el usuario" width="100%"></p>

La skill mantiene tres montones separados, en disco, para que las puertas también puedan distinguirlos.

- **Evidencia** es aquello en lo que puede apoyarse una frase: un artículo, un conjunto de datos, un documento oficial, un registro primario, leído completo donde existe copia legal. Vive en `sources/`, una ficha por fuente, con la ubicación exacta de cada afirmación.
- **Pistas** son lo que indica dónde buscar: una charla de congreso nombra a quién leer, una issue de GitHub muestra dónde falla una herramienta, un hilo de Reddit o Hacker News muestra lo que creen los profesionales. `research.py leads youtube|github|reddit|hn` las lee, en solo lectura, a `temp/leads/`, fuera de `sources/`, para que ninguna puerta las cuente. Cada pista se rastrea hasta la fuente dueña de la afirmación; lo que queda sin rastrear se informa como pregunta abierta. Los canales siguen a [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT), sin sus proxies ni sus atajos de inicio de sesión.
- **Las puertas cerradas** se registran, nunca se fuerzan. Un inicio de sesión, un muro antirrobot, un CAPTCHA o un muro de pago sin copia abierta van a `temp/blocked.json`. En la entrega, la cola llega al usuario en un solo mensaje, agrupada por lo que puede hacer: iniciar sesión él mismo en el navegador del agente, usar el acceso de su institución, pedir una copia al autor o solicitar un préstamo interbibliotecario.

**Google Académico, por la vía legal.** Google Académico encuentra tesis, capítulos de libro, literatura gris y el PDF que un autor dejó abierto, cosas que las API pierden. No tiene API y rechaza scripts, así que `research.py gscholar "<consulta>"` imprime las URL de búsqueda y un procedimiento para el propio navegador del agente: copiar cada resultado como `título | año | primer autor`; luego `research.py resolve --file titulos.txt` empareja cada título con un DOI mediante Crossref y OpenAlex (año y autor separan el artículo de sus reimpresiones; una coincidencia débil se marca `??` y nunca se usa sin verla), y `fulltext` busca la copia abierta legal. Un CAPTCHA termina la pasada y va al usuario.

**Lenguas de salida.** El informe se escribe en la lengua del usuario, en una variante coherente: inglés (EE. UU. o Reino Unido), portugués, español (es-ES o es-419), francés (fr-FR o fr-CA), alemán (de-DE o de-CH). Otras lenguas también funcionan, sin el medidor de voz de la skill hermana. El estilo de cita sigue al medio (APA, Chicago, ABNT, ISO 690, DIN 1505).

## Qué hace

**Antes de buscar**
- **Una pregunta neutra.** Se retira la premisa incrustada, la pregunta se divide en elementos atómicos y una matriz de cobertura comprueba que nada se estrechó. La petición literal del usuario va a `query.md` y es ley en cada paso.
- **Memoria de las investigaciones anteriores.** Un archivo SQLite con búsqueda de texto completo guarda cada ficha, afirmación y texto completo leído antes; una ejecución nueva mira ahí antes de ir a la web.
- **Continuar una investigación anterior.** `init --extends <tag>` entrega a la nueva la pregunta antigua, sus puntos abiertos y sus fichas con la antigüedad de cada una; una ficha antigua solo entra tras una nueva comprobación.

**Durante la búsqueda**
- **22 fuentes académicas en una consulta**, en paralelo, fusionadas por DOI y por título y año: OpenAlex, Crossref, Semantic Scholar, Europe PMC, PubMed, arXiv, CORE, DOAJ, HAL, OpenAIRE, DataCite, Zenodo, J-STAGE, CiNii, INSPIRE-HEP, ERIC, NASA ADS, DOAB, OAPEN, ClinicalTrials.gov, SEC EDGAR y FRED. Las que bloquean robots o no tienen API de búsqueda (RePEc, SciELO, PhilPapers, bioRxiv) se declaran como lagunas, con la fuente que las cubre; Google Académico se busca en el navegador del agente (arriba).
- **Pistas de YouTube, GitHub, Reddit y Hacker News**, separadas de la evidencia hasta que se rastrean.
- **Cinco lentes**: amplitud, la fuente canónica, la visión contraria, el documento primario de cada periodo fijado y la lente multilingüe de arriba.
- **Texto completo legal de artículos de pago.** Para cada DOI recorre las copias abiertas legales de la mejor a la peor (Europe PMC, todas las ubicaciones que conoce OpenAlex, Unpaywall, CORE), prefiere la versión publicada y guarda la copia con su procedencia: de dónde vino el texto, qué versión, qué licencia.
- **Lectura literal de páginas** en lugar del resumen que devuelven muchos navegadores de agente. Lee HTML, PDF, Word, PowerPoint, Excel y EPUB (con [MarkItDown](https://github.com/microsoft/markitdown) de Microsoft, si está instalado) y páginas públicas en JavaScript (con Playwright).
- **Un sitio entero, si lo desea, con [Firecrawl](https://www.firecrawl.dev). Desactivado por defecto.** `crawl <url>` lee muchas páginas de un mismo sitio público (la documentación de un organismo, una entidad de normas) y `crawl --map` solo lista sus direcciones. Funciona únicamente después de definir `RESEARCH_FIRECRAWL=1` y su propia clave o su propio servidor Firecrawl; hasta entonces no se envía nada. No sirve para sortear un rechazo: la primera página se lee desde su máquina y, si el sitio la niega, el rastreo no empieza. Las páginas vuelven como extracto hecho por un tercero, útil para encontrar la página correcta; la que se va a citar se lee después con `fetch`.
- **Sus propios documentos** entran en el archivo con `read`.
- **El registro público detrás de un artículo biomédico** (`bio`, gratis, sin clave). `bio trial` muestra los resultados que un ensayo registró, para compararlos con los que el artículo comunica; `bio paper` lista los avisos y comentarios publicados que MEDLINE vincula con él, y sus ensayos; `bio preprint` busca la versión publicada; `bio cite` halla el registro único detrás de una cita impresa; `bio drug`, `bio variant` y `bio disease` leen ChEMBL y Drugs@FDA, CIViC y Open Targets; `bio related` halla artículos parecidos. Una respuesta vacía se comunica como «sin registro aquí», nunca como «no existe».

**Al escribir y comprobar**
- **Fichas de fuente con estatuto**: ubicación, estatuto (dato, definición, modelo, analogía, hipótesis, opinión), nivel (anclado, consensuado, disputado) y lo que la fuente **no** dice.
- **El consenso cuenta voces, no enlaces**: cinco reproducciones de un mismo comunicado son una voz.
- **Redactar una vez y luego parchear.** En el nivel deep, opcionalmente, un consejo al estilo de [LLM Council](https://github.com/karpathy/llm-council): borradores independientes, revisión anónima por pares, síntesis.
- **Críticos adversariales** (dialéctica, profundidad, instrucción y amplitud, estatuto y cifras) y un **lector en frío**.
- **Comprobación afirmación-cita**, **citas literales**, **cifras con origen** (toda cifra del texto aparece en una ficha de fuente o en la hoja de cálculo) y **cuatro niveles de verificación de la fuente**: existencia, metadatos, estado editorial (preprint, corregido, retractado) y respaldo.
- **Confianza calculada, nunca sentida.**
- **Figuras atadas a su código.** `trace` ejecuta el script que dibuja una figura y registra el script, los datos y la imagen por hash. La puerta rechaza la figura cuyos datos o código cambiaron después, y la que no tiene ni rastro ni fuente acreditada.

**En la entrega**
- **Markdown, Word (ecuaciones nativas), PDF y LaTeX.** Cada fórmula sale exactamente como está en el `.md`. El PDF sale de Word, de LibreOffice o del propio LaTeX.
- **Un archivo vivo**: ciclo de vida de las fichas (borrador, revisión, permanente, desactualizada, obsoleta, archivo), una nota de calidad compuesta (nivel, acceso, citas, centralidad) que una retractación pone a cero, grafo de enlaces, nodos centrales, fichas similares, casi duplicados, lint, exportación JSON y una página web local para recorrerlo.
- **Contraste** de investigaciones hechas por otra IA, con un registro de patrones de error por herramienta: cada afirmación se convierte en una pregunta neutra, investigada a ciegas y comparada con los mismos veredictos que usa la skill hermana [Academic-Review](https://github.com/Felipsgami/Academic-Review). Para revisar por completo un texto terminado (referencias, estatus, calificaciones, versión corregida), usa esa skill.

**Seguridad**
- **El texto de la web es dato, nunca instrucción.** Todo lo que descargan los scripts llega dentro de una valla `<untrusted-source>`; una etiqueta de valla falsa dentro de una página se neutraliza; el texto oculto al lector humano (caracteres-etiqueta Unicode, controles bidireccionales, caracteres de ancho cero, la vía habitual para colar instrucciones a un agente) se revela como dato visible.
- **Solo acceso legal.** El código rechaza las bibliotecas en la sombra. Un bloqueo (inicio de sesión, captcha, muro antirrobot, muro de pago) va a una cola que el usuario abre a mano; nunca se esquiva.
- **Red segura**: solo http y https, sin credenciales en las URL, direcciones privadas rechazadas en cada redirección (contra SSRF), hosts que los analizadores podrían leer de dos maneras rechazados, TLS verificado, ritmo cortés por servidor y una caché compartida.

## Hecha para trabajar sola

<p align="center"><img src="assets/guards.svg" alt="A un lado, los rechazos de red; al otro, los topes de recuento, el manifiesto, la puerta del Stop hook, la pausa y la puerta final" width="100%"></p>

Una ejecución deep es larga: decenas de búsquedas, varios investigadores, críticos, parches. Tres cosas la mantienen en rumbo sin que nadie mire.

- **El manifiesto es la memoria.** Cada paso empieza con `research.py step <tag> <N> --status running` y termina con `--status done`; `resume` dice qué paso viene después y qué archivo de procedimiento leer, incluso en una sesión nueva.
- **Topes de recuento.** `init ... --max-sources 60 --max-notes 120` fija un límite que se comprueba en cada paso posterior al barrido. Una ejecución que lo supera se detiene y pide recortar las fuentes más débiles, o el acuerdo del usuario para subirlo. No depende del precio de los tokens, así que funciona en cualquier agente.
- **Un Stop hook que conoce el flujo.** `research.py stop-gate` sale con código 2 mientras la ejecución más reciente está a mitad del flujo e imprime el paso siguiente, para que la sesión no termine entre el borrador y la puerta. Cuando el usuario pide parar, `research.py pause <tag>` deja terminar, y `resume` lo retoma más tarde. Un hook de Claude Code:

```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python ~/.claude/skills/rigorous-research/scripts/research.py stop-gate" } ] } ] } }
```

## Medido

### Benchmark de errores sembrados ([`bench/RESULTS.md`](bench/RESULTS.md))

<p align="center"><img src="assets/benchmark.svg" alt="23 de 23 errores sembrados detectados, con la comprobación que detecta cada uno" width="100%"></p>

Un estudio pequeño y correcto pasa la puerta final **sin ninguna falsa alarma**. Después se le siembra un error conocido cada vez, y la ejecución tiene que suspender en la comprobación correcta. Mide la capa mecánica, y solo esa capa; la calidad de la investigación depende del modelo y de la lectura. Ejecútelo usted mismo, gratis: `python bench/run_bench.py` (con `--offline` para saltar los tres casos que consultan Crossref y OpenAlex).

### Pruebas

71 pruebas automáticas: 64 pruebas unitarias sin conexión (entre ellas los topes de recuento, la puerta de Stop, el emparejamiento título-DOI, la limpieza de subtítulos y las URL ambiguas), pruebas en vivo contra las API reales (activadas con `RR_LIVE=1`) y la compilación en LaTeX de un informe y de una muestra en japonés, chino, coreano, árabe, hebreo, griego y ruso. La CI corre en Linux, Windows y macOS con Python 3.9, 3.12 y 3.13, más una ejecución semanal en vivo que detecta una API que cambió sin avisar.

### Un piloto real, auditado por un agente nuevo

<p align="center"><img src="assets/pilot.svg" alt="Piloto: 99 fichas de fuente en 7 lenguas, 87 voces independientes, 264 pares afirmación-cita, 27 DOI todos reales, 0 fuentes inventadas, 0 de 271 cifras sin origen" width="100%"></p>

El método del que sale esta skill se ejecutó de principio a fin en nivel deep para un artículo de humanidades de unas 7.600 palabras, con fuentes en siete lenguas. Un auditor independiente, en un contexto nuevo, comprobó luego 31 afirmaciones en la web: 26 confirmadas, 3 contradecían el artículo y **ninguna fuente era inventada**. La auditoría también enumeró 20 problemas que la ejecución dejó pasar; los tres peores venían de la lectura indirecta (solo 18 de las 99 fichas se leyeron en texto completo). Es justo lo que atacan el texto completo legal y el lector literal de esta versión.

## El flujo

<p align="center"><img src="assets/pipeline.svg" alt="Trece pasos del encuadre a la entrega; cinco terminan en una comprobación mecánica" width="100%"></p>

| # | Paso | light | standard | deep |
|---|---|---|---|---|
| 0 | Encuadre: pregunta, descomposición, matriz de cobertura, lengua de origen, perfil, nivel, registro | sí | sí | sí |
| 1 | Lo que ya se sabe: primero el archivo | sí | sí | sí |
| 2 | Plan en cinco lentes, multilingüe por regla | breve | sí | sí |
| 3 | Barrido en fichas de fuente | usted | 3 a 5 investigadores | 5 a 8, en dos oleadas |
| 4 | Cobertura, independencia, mapa de disputas | no | sí | sí |
| 5 | Crítico del corpus y una ronda de lagunas | no | sí | sí |
| 6 | Borrador en el perfil | sí | sí | sí, consejo opcional |
| 7 | Críticos adversariales y lector en frío | no | 1 combinado | 3 + lector en frío |
| 8 | Parche quirúrgico | no | sí | sí |
| 9 | Comprobación afirmación-cita, segundo parche | solo el script | sí | sí, cada par |
| 10 | Fórmulas y cifras | sí | sí | sí |
| 11 | Puertas: cifras, voz, estatuto, lenguas, final | sí | sí | sí |
| 12 | Entrega, exportación, archivo | sí | sí | sí |

Las 17 comprobaciones de la puerta final: `report-exists`, `required-sections`, `length`, `no-dangling-citations`, `quotes-have-sources`, `checker-ran`, `bibliography`, `clean-bibliography`, `no-duplicate-entries`, `no-process-leaks` (incluidos rastros de chatbot como `oaicite`, `turn0search` y `utm_source=chatgpt.com`), `numbers-traceable`, `figures-traceable`, `source-languages`, `formulas`, `retractions`, `dois-exist` y `metadata-and-corrections`. Un documento largo (un capítulo de tesis, un informe del tamaño de un libro) se hace capítulo a capítulo, con fuentes compartidas.

## Instalación

**Con el instalador de skills**, que sabe dónde busca cada agente (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf y otros):

```bash
npx skills add Felipsgami/Rigorous-Research --agent '*'
```

**Claude Code, como plugin** (instala la skill y el servidor MCP):

```text
/plugin marketplace add Felipsgami/Rigorous-Research
/plugin install rigorous-research@rigorous-research
```

**A mano**, en cualquier agente que lea `SKILL.md`: clone la carpeta en su carpeta de skills (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`):

```bash
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
pip install -r ~/.claude/skills/rigorous-research/requirements.txt
```

**Por MCP**, en agentes que aceptan un servidor MCP pero no leen skills (Antigravity, Kimi Code y otros): registre un servidor stdio con el comando `python` y el argumento `<carpeta de la skill>/scripts/mcp_server.py`. Trece herramientas: `search_notes`, `read_note`, `search_claims`, `vault_stats`, `get_hubs`, `get_backlinks`, `lint_vault`, `scholar_search`, `list_sources`, `check_doi`, `fulltext`, `biomed_lookup`, `fetch_url`.

**Claude.ai:** descargue el `.zip` del repositorio (**Code › Download ZIP**) y súbalo en *Settings › Capabilities › Skills*.

**Cualquier chat** (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity): pegue [`PROMPT.md`](PROMPT.md), el método entero en un archivo, sin nada que instalar. Donde el chat ejecuta Python, suba también la carpeta `scripts/`.

**Opcional:** `pip install 'markitdown[all]'` (Word, PowerPoint, Excel y EPUB; Python 3.10+) · `pip install playwright && playwright install chromium` (páginas públicas en JavaScript) · [pandoc](https://pandoc.org) (Word y LaTeX con el vocabulario completo) · una distribución TeX (TeX Live, MiKTeX o Tectonic) para compilar el `.tex`; para CJK, árabe o hebreo, XeLaTeX o LuaLaTeX con los paquetes de idioma CJK y árabe y las fuentes Noto. · una clave de [Firecrawl](https://www.firecrawl.dev) o su propio servidor, para `crawl` (nada que instalar)

**Variables de entorno, todas opcionales:** `RESEARCH_CONTACT_EMAIL` (su propia dirección, que Unpaywall y la SEC exigen y que pone a OpenAlex y Crossref en la cola cortés; el código nunca envía una dirección inventada) · `OPENALEX_API_KEY`, `S2_API_KEY`, `CORE_API_KEY`, `NCBI_API_KEY`, `ADS_API_KEY`, `FRED_API_KEY`, `CINII_APPID` · `RESEARCH_DIR` (carpeta de trabajo) · `RESEARCH_VAULT` (dónde vive el archivo). Para `crawl`, desactivado por defecto: `RESEARCH_FIRECRAWL=1` (el interruptor) con `FIRECRAWL_API_KEY` (el servicio en la nube) o `FIRECRAWL_API_URL` (su propio servidor, como `http://localhost:3002`), y `RESEARCH_FIRECRAWL_MAX` (máximo de páginas por rastreo; 100 si no se define).

## Uso

Pida "investigación profunda sobre…", "una revisión de la literatura de…", "verifica estas afirmaciones" o "revisa esta investigación de Gemini". Las herramientas también funcionan por separado:

```bash
python scripts/research.py scholar "predictive coding music" --order citations --since 2005
python scripts/research.py scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex   # japonés, en japonés
python scripts/research.py scholar "虚無主義" -s jstage,cinii,openalex
python scripts/research.py scholar "psilocybin depression" -s trials
python scripts/research.py bio trial NCT03429075                # resultados registrados, participantes, fechas
python scripts/research.py sources                        # las 22 fuentes, claves y cobertura
python scripts/research.py fulltext 10.1093/scan/nst032   # texto completo legal, con procedencia
python scripts/research.py gscholar "predictive coding music" --since 2015 --review   # Google Académico, en el navegador
python scripts/research.py resolve --file research/<tag>/temp/gscholar-1.txt           # títulos → DOI
python scripts/research.py leads youtube search "predictive coding music" --tag <tag>   # pistas, no evidencia
python scripts/research.py leads github issues "markitdown epub tables"
python scripts/research.py blocked <tag>                  # lo que el usuario puede abrir a mano
python scripts/research.py fetch https://example.org/page --tag <tag>
python scripts/research.py crawl https://example.org/docs --limit 25 --dry-run   # opcional, desactivado por defecto: muestra la petición, no envía nada
python scripts/research.py read informe.pdf hoja.xlsx
python scripts/research.py vault search "incentive salience"
python scripts/research.py vault similar <tag>/sources/s01-schultz.md
python scripts/research.py doi informe.md                 # ¿retractado? ¿acceso abierto?
python scripts/research.py trace <tag> plot.py --data data.csv --out fig.png   # la figura y aquello de lo que se hizo
python scripts/research.py gate <tag>
python scripts/research.py export informe.md --formats md,docx,pdf,tex
python scripts/research.py serve --open                   # el archivo en una página local
python scripts/research.py pause <tag>                    # parar a petición; retomar después
```

## Perfiles de salida

23 perfiles: 12 generales (`report`, `brief`, `fact-check`, `comparison`, `timeline`, `how-to`, `dossier`, `concept`, `literature-review`, `systematic-review` en el espíritu de PRISMA, `cross-check`, `custom`) y 11 formatos de artículo o capítulo por campo (IMRaD, *Nature*, *Science*, física, matemáticas, congreso de aprendizaje automático, ingeniería y computación al estilo IEEE/ACM, ciencias sociales, humanidades, capítulo de revisión). La guía de la revista de destino siempre manda sobre el perfil.

## Una comparación honesta

Esta skill aprendió de [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) (descomposición con matriz, crítico del corpus, parchear en vez de regenerar, independencia, comprobación afirmación-cita, archivo, recuperación de texto completo) y del [LLM Council](https://github.com/karpathy/llm-council) de Karpathy. No se copió código; las ideas se reimplementaron. La tabla dice dónde está cada uno.

| | rigorous-research | hyperresearch |
|---|---|---|
| Instalación | una carpeta (`SKILL.md`, estándar abierto), plugin, MCP o prompt pegado | paquete Python (`pip install`) más Claude Code o Codex |
| Funciona en un chat sin agente | sí, con `PROMPT.md` | con la versión alojada |
| Regla de la lengua de origen exigida por la puerta | sí, con mínimo de lenguas por nivel | no descrito |
| Escrituras no latinas (búsqueda en escritura y romanización, exportación LaTeX) | sí, CJK, árabe, hebreo, índicas, griego, cirílico | no descrito |
| Lenguas de salida | inglés EE. UU./RU, portugués, español, francés, alemán | el README no declara otras |
| Higiene de la pregunta contra la complacencia | paso propio | no descrito |
| Estatuto de la afirmación (analogía, modelo, disputa) | en cada ficha y en una puerta propia | no descrito |
| Cifras con origen comprobadas en la puerta | sí, dígitos de cualquier escritura | coherencia numérica señalada |
| Fuentes académicas | 22, más 5 lagunas declaradas | 8, con RePEc listado como laguna |
| Texto completo legal de artículos de pago | sí (Europe PMC, OpenAlex, Unpaywall, CORE) | sí (Unpaywall, Europe PMC, CORE) |
| Archivo persistente con búsqueda, ciclo de vida, grafo, calidad | sí | sí |
| Búsqueda semántica | similitud TF-IDF local, sin clave | embeddings opcionales (Voyage, OpenAI) |
| Texto web vallado como dato | sí, y texto oculto revelado | sí |
| Servidor MCP · interfaz web | 13 herramientas · sí | 13 herramientas · sí |
| Perfiles de salida | 23, con formatos de artículo por campo | registros `teach`, `survey`, `analyze`, `advocate` |
| Exportación | Markdown, Word con ecuaciones nativas, PDF y LaTeX | Markdown y JSON |
| Contraste de investigación de otra IA | sí, a ciegas (perfil `cross-check`); revisión completa de un texto terminado con la skill hermana Academic-Review | no descrito |
| Pruebas automáticas · CI | 71 · Linux, Windows, macOS | sí · sí |
| Benchmark | errores sembrados, 23 de 23, reproducible gratis; arnés DRACO listo, aún sin ejecutar | DRACO 77,7 (10 tareas, versión alojada) |
| Piloto publicado con sus errores enumerados | sí | publica informes de ejemplo |
| Escala por ejecución | hasta 8 investigadores en deep; capítulos para documentos largos | más de 250 fuentes; modo tesis experimental |
| Límite por ejecución | topes de recuento de fuentes y fichas; sin presupuesto de tokens | sí (`--budget`) |
| Navegador del usuario para sitios bloqueados | con la herramienta de navegador del agente, con el usuario iniciando sesión | un agente dedicado en el Chrome del usuario |
| Versión alojada · API | no | sí |

Los dos benchmarks miden cosas distintas y ninguno sustituye al otro: el nuestro comprueba si las puertas detectan errores conocidos; DRACO mide la calidad de informes enteros. `bench/draco.py` reproduce el subconjunto DRACO de 10 tareas de hyperresearch (una tarea por campo, cada una calificada dos veces por un juez en un contexto nuevo; el conjunto de datos se descarga al ejecutar, nunca se versiona), pero la ejecución completa aún no se ha hecho, así que no hay puntuación que informar.

## Archivos

```
rigorous-research/
├── SKILL.md                     enrutador, reglas y tabla de pasos
├── PROMPT.md                    el método entero en un archivo, para cualquier chat
├── AGENTS.md                    instrucciones para agentes que trabajan en el repositorio
├── references/                  un archivo por paso, perfiles y la comprobación de estatuto
├── scripts/
│   ├── research.py              el motor: pasos, puerta, exportación y todos los comandos
│   ├── net.py                   red segura, valla, texto oculto, conversores
│   ├── scholar.py               las 22 fuentes y la fusión
│   ├── leads.py                 YouTube, GitHub, Reddit, Hacker News: pistas, solo lectura
│   ├── biomed.py                lo que dicen los registros biomédicos públicos
│   ├── oa.py                    texto completo legal
│   ├── vault.py                 el archivo persistente
│   ├── research_fetch.py        lectura literal de páginas
│   ├── site_crawl.py            rastreo opcional de un sitio con Firecrawl, desactivado por defecto
│   ├── md_tex.py                Markdown → LaTeX, con CJK y escrituras de derecha a izquierda
│   ├── md_docx.py, latex_omml.py  Word sin pandoc
│   ├── mcp_server.py            servidor MCP
│   └── serve.py                 el archivo en una página local
├── assets/                      gráficos del README, dibujados con los datos del repositorio por make_charts.py
├── tests/                       sin conexión, en vivo y compilación LaTeX
├── bench/                       benchmark de errores sembrados (run_bench.py) y el arnés DRACO (draco.py)
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifiestos de plugin
└── .github/workflows/tests.yml
```

## Límites

- La skill organiza y comprueba; no sustituye la lectura de la fuente primaria cuando la decisión es suya.
- La puerta detecta fallos estructurales y falta de respaldo por muestreo. No garantiza que el texto sea correcto.
- La cobertura de la producción académica china, coreana y árabe depende de OpenAlex y Crossref, porque CNKI, KCI, RISS y los portales árabes exigen inicio de sesión. La ejecución lo dice en la lista de fuentes bloqueadas.
- DOAB y OAPEN rechazan algunas redes; cuando lo hacen, la búsqueda lo avisa y sigue sin ellos.
- La búsqueda semántica es TF-IDF; no hay embeddings.
- No hay presupuesto de tokens por ejecución: el nivel es el contrato de coste, y los topes de recuento limitan cuánto se recoge.
- Google Académico depende de que el agente tenga navegador; sin él, el usuario hace la búsqueda y pega los títulos.
- Las pistas de vídeo, código y foros amplían el mapa pero nunca acortan el trabajo: cada una sigue teniendo que rastrearse hasta su fuente.
- `crawl` depende de un servicio externo: con la clave de la nube, las direcciones rastreadas van a Firecrawl y cada página cuesta un crédito de su plan. Se probó contra una imitación local de la API, no con una clave de pago.
- `bio` cubre lo que cubren sus registros: Europe PMC es de ciencias de la vida, Drugs@FDA es de Estados Unidos, CIViC es lo que han curado voluntarios. Sirve a la investigación y no es consejo médico.
- El perfil *Science* está marcado "por verificar": las instrucciones de la revista bloquearon la lectura automática cuando se escribió.

Skills hermanas: [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) guarda las reglas de voz para inglés, portugués, español, francés y alemán; [Academic-Review](https://github.com/Felipsgami/Academic-Review) revisa un texto terminado (referencias en cuatro niveles, hechos, estatus, controversias, informe calificado) y llama a esta skill para buscar y leer fuentes.

Licencia: [MIT](LICENSE).
