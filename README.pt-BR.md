<p align="center"><img src="assets/banner.svg" alt="rigorous-research: pesquisa profunda que trata cada afirmação como algo a provar, na língua em que o tema nasceu" width="100%"></p>

<p align="center">
<a href="README.md">English</a> · <strong>Português</strong> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/benchmark-23%2F23%20erros%20plantados-2E5A55" alt="benchmark 23/23">
<img src="https://img.shields.io/badge/fontes-22%20%C3%ADndices%20acad%C3%AAmicos-A8842F" alt="22 fontes">
<img src="https://img.shields.io/badge/busca-l%C3%ADngua%20de%20origem%20primeiro-C42021" alt="língua de origem primeiro">
<img src="https://img.shields.io/badge/testes-71-2E5A55" alt="71 testes">
<img src="https://img.shields.io/badge/acesso-s%C3%B3%20legal-2E5A55" alt="só acesso legal">
<img src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B-blue" alt="python 3.9+">
</p>

Uma skill de pesquisa profunda para agentes de IA que trata cada afirmação como algo a provar, e não a escrever bem. Ela pesquisa o tema **na língua e na escrita em que ele nasceu** antes de qualquer outra coisa, lê as fontes em texto integral por cópias legais de acesso aberto, amarra cada frase e cada número a uma nota de fonte e se recusa a entregar enquanto um portão de 17 checagens mecânicas não passar.

Roda em qualquer agente que leia o padrão aberto [Agent Skills](https://agentskills.io/) (Claude Code, Codex, Cursor, Gemini CLI, Hermes, OpenClaw e outros), em qualquer agente que fale MCP (Antigravity, Kimi Code e os demais) e, colando o [`PROMPT.md`](PROMPT.md), em qualquer chat com busca na web (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity).

## Em resumo

| | |
|---|---|
| **Busca** | 22 índices acadêmicos numa chamada, o Google Acadêmico pelo navegador do agente, a web lida ao pé da letra e os seus próprios arquivos |
| **Lê** | texto integral legal de artigos pagos (Europe PMC, OpenAlex, Unpaywall, CORE), com a procedência guardada |
| **Compara** | os artigos com o registro público: desfechos registrados de ensaios, avisos de retratação e errata, preprints e sua versão publicada, aprovações de medicamentos |
| **Línguas** | a língua de origem do tema primeiro, cobrada pelo portão; termos mantidos na própria escrita (CJK, árabe, hebraico, índicas, grego, cirílico) |
| **Prova** | cada afirmação amarrada a uma nota de fonte com localização; cada número rastreado; cada citação conferida contra a sua frase |
| **Recusa** | bibliotecas-sombra, login e CAPTCHA contornados, endereços de rede privada, instruções escondidas em páginas |
| **Entrega** | Markdown, Word com equações nativas, PDF e LaTeX, em 23 formatos de saída |
| **Medido** | 23 de 23 erros plantados pegos, 71 testes automáticos, um piloto real auditado por um agente novo |

## Sumário

[Por quê](#por-quê) · [Língua de origem primeiro](#pesquisa-na-língua-em-que-o-tema-nasceu) · [Toda escrita](#toda-escrita-mantida-e-pesquisada-como-é) · [Evidência, pistas e portas fechadas](#evidência-pistas-e-portas-fechadas) · [O que faz](#o-que-ela-faz) · [Feita para rodar sozinha](#feita-para-rodar-sozinha) · [Medido](#medido) · [Fluxo](#o-fluxo) · [Instalação](#instalação) · [Uso](#uso) · [Perfis](#perfis-de-saída) · [Comparação](#comparação-honesta) · [Arquivos](#arquivos) · [Limites](#limites)

## Por quê

Duas falhas estragam pesquisa feita com IA mais do que a alucinação pura.

1. **A pergunta já contém a resposta.** "Explique por que X causa Y" faz o modelo defender com fluência uma premissa que pode ser falsa. A sicofância contamina a pesquisa antes de qualquer alucinação.
2. **A citação é enfeite.** A fonte existe e o DOI resolve, mas ela não diz o que a frase afirma: o número é de outro grupo, o "mostrou" era "sugere", a analogia do autor virou definição.

Uma terceira falha é mais silenciosa, e é a primeira que esta skill foi feita para barrar: **a pesquisa só lê inglês.** Um estudo sobre um romance japonês que cita dez artigos em inglês e nenhum estudo japonês é um estudo da recepção inglesa desse romance. A skill transforma a língua de origem numa regra que o portão cobra, e não numa boa intenção.

## Pesquisa na língua em que o tema nasceu

<p align="center"><img src="assets/languages.svg" alt="Língua de origem primeiro, depois o mesmo bloco cultural, depois um contraponto de outro bloco; o portão conta as línguas" width="100%"></p>

**Como a regra funciona, passo a passo.**

1. **No enquadramento**, a execução declara a língua de origem do tema em `decomposition.json` (`"origin_language": "ja"` para um anime japonês, `"zh"` para filosofia daoísta, `"ar"` para as *Maqāmāt*, `"pt"` para o modernismo brasileiro). A língua de saída é decidida à parte: um relatório em português sobre uma obra japonesa continua precisando de fontes japonesas.
2. **O plano de busca tem uma lente multilíngue por regra**: a língua de origem primeiro, depois o mesmo bloco cultural, depois um contraponto de outro bloco (Leste Europeu, Oriente Médio, África, Sul e Sudeste Asiático, América Latina, Américas indígenas). Duas tradições do mesmo bloco não contam como perspectiva. O inglês é língua de trabalho, nunca a única.
3. **Cada nota de fonte registra a sua língua** (`language: ja`).
4. **O portão final conta.** A checagem `source-languages` reprova a execução quando não há fonte na língua de origem, ou quando as notas cobrem menos línguas do que o nível exige:

| Nível | Mínimo de línguas entre as notas | Além disso |
|---|---|---|
| `light` | 1 | uma fonte na língua de origem, quando declarada |
| `standard` | 2 | ao menos uma fonte na língua de origem |
| `deep` | 3 | ao menos uma fonte na língua de origem |

**Um exemplo concreto.** Um estudo de nível standard sobre um anime japonês dos anos 1990, com dez notas excelentes, todas em inglês: **reprova**, porque não há nada em japonês e há uma só língua onde se exigem duas. A execução volta à varredura, busca no J-STAGE e no CiNii com o termo em kanji (`scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex`), acrescenta duas notas japonesas e uma francesa, e passa. O benchmark planta exatamente esse erro, e o portão o pega.

**Onde cada língua é buscada.** A busca acadêmica junta 22 índices numa chamada; o alcance deles por língua é desigual, e a skill diz isso em vez de fingir o contrário.

| Língua ou região | Buscada em | Observações |
|---|---|---|
| Japonês | **J-STAGE** e **CiNii**, que respondem em escrita japonesa; OpenAlex | a cobertura não inglesa mais forte do conjunto |
| Chinês | OpenAlex e Crossref (periódicos chineses com DOI) | CNKI e Wanfang exigem login: registrados como bloqueio, nunca fingidos |
| Coreano | OpenAlex e Crossref | KCI e RISS bloqueiam leitura automática: registrados como bloqueio |
| Francês | **HAL**, OpenAIRE, DOAJ, OpenAlex | o HAL guarda boa parte da produção acadêmica francesa em texto integral |
| Espanhol e português | DOAJ (que traz muitos periódicos do SciELO e da Redalyc), OpenAlex, CORE | o SciELO em si não tem API de busca e é declarado como lacuna |
| Alemão, italiano, russo | OpenAlex, Crossref, CORE, OpenAIRE, Zenodo | |
| Árabe, persa, hebraico | OpenAlex e Crossref; busca na web para o resto | os portais árabes (Al-Manhal, Dar al-Mandumah) só abrem com login |
| Qualquer língua | busca na web na escrita e na romanização, lida ao pé da letra com `fetch` | |

## Toda escrita, mantida e pesquisada como é

<p align="center"><img src="assets/scripts.svg" alt="Como termos em japonês, chinês, coreano, árabe, persa, hebraico, sânscrito, grego e cirílico são buscados, romanizados e exportados" width="100%"></p>

Um termo buscado só em romanização perde a maior parte da literatura escrita na escrita dele, e uma romanização sozinha não pode ser conferida por quem lê a língua. Por isso:

- **Buscar na escrita e na romanização**, porque os catálogos indexam uma ou outra: japonês em kanji e, quando há, na grafia histórica em kana (もののあはれ / 物の哀れ); chinês em simplificado e tradicional (道德经 / 道德經); coreano em hangul, mais hanja para a bibliografia antiga (한 / 恨); árabe com e sem o artigo (المقامات / مقامات); sânscrito em devanágari e IAST.
- **A primeira menção leva três coisas**: a escrita original, a romanização e uma tradução, como em 物の哀れ, *mono no aware*, "o pathos das coisas". Depois disso, a romanização basta.
- **Os sistemas de romanização são nomeados, não improvisados**: Hepburn modificado com mácrons (*yūgen*), Hanyu Pinyin (*Dàodé jīng*), Romanização Revisada (*jeong*), ALA-LC declarado uma vez para árabe, persa e hebraico (*maqāmāt*), IAST para sânscrito e páli, dizendo qual, porque *dukkha* e *duḥkha* são palavras diferentes.
- **Os nomes mantêm a ordem**: sobrenome primeiro para nomes japoneses, chineses e coreanos, como na fonte (本居宣長 é Motoori Norinaga).
- **Números em outros sistemas**: 万 (10⁴) e 億 (10⁸) são convertidos com a conta escrita; dígitos de qualquer escrita (１９９７, ١٩٩٧, ۱۹۹۷, १९९७) são lidos pelo portão de números como o mesmo 1997, então um número copiado de uma fonte japonesa ou árabe continua rastreado até ela.
- **Ortografia não é "texto invisível"**: o não-juntor de largura zero do persa (می‌خواهم), o juntor das escritas índicas e a marca da direita para a esquerda do hebraico são mantidos. Só os caracteres usados para esconder ou inverter texto (sobreposições e isolamentos bidirecionais, espaços de largura zero, caracteres-etiqueta Unicode) são removidos das páginas buscadas e mostrados a você.
- **A tradução é rotulada**: uma citação que você traduziu diz *tradução nossa*.
- **A exportação mantém a escrita**: Markdown e Word levam o Unicode como está. A exportação para LaTeX detecta as escritas e escreve um preâmbulo para XeLaTeX ou LuaLaTeX: `xeCJK` ou `luatexja` com uma cadeia de fontes (Noto Serif CJK, Source Han Serif, Fandol, MS Mincho), `babel` com `bidi=default` e fontes árabes ou hebraicas (Amiri, Noto Naskh Arabic, Noto Serif Hebrew), e os trechos da direita para a esquerda envolvidos em `\foreignlanguage`. Palavras gregas continuam texto, enquanto um α isolado continua matemática. Se você pedir pdfLaTeX num arquivo assim, a exportação troca de motor ou para com uma mensagem, em vez de gerar um PDF quebrado. O CI compila uma amostra com todas essas escritas.

## Evidência, pistas e portas fechadas

<p align="center"><img src="assets/reach.svg" alt="A evidência vai para sources/, as pistas de YouTube, GitHub, Reddit e Hacker News vão para temp/leads/, as páginas bloqueadas vão para uma fila do usuário" width="100%"></p>

A skill mantém três pilhas separadas, no disco, para que os portões também as distingam.

- **Evidência** é o que pode sustentar uma frase: um artigo, um conjunto de dados, um documento oficial, um registro primário, lido na íntegra onde existe cópia legal. Fica em `sources/`, uma nota por fonte, com a localização exata de cada afirmação.
- **Pistas** dizem onde procurar: uma palestra de congresso aponta quem ler, uma issue do GitHub mostra onde uma ferramenta quebra, uma discussão no Reddit ou no Hacker News mostra no que os praticantes acreditam. `research.py leads youtube|github|reddit|hn` as lê, só leitura, para `temp/leads/`, fora de `sources/`, de modo que nenhum portão as conta. Cada pista é rastreada até a fonte dona da afirmação; o que fica sem rastro é relatado como questão aberta. Os canais seguem o [Agent-Reach](https://github.com/Panniantong/Agent-Reach) (MIT), sem os proxies e os contornos de login dele.
- **Portas fechadas** são registradas, nunca forçadas. Um login, um muro antirrobô, um CAPTCHA ou um paywall sem cópia aberta vai para `temp/blocked.json`. Na entrega, a fila chega ao usuário numa só mensagem, agrupada pelo que ele pode fazer: entrar com a própria conta no navegador do agente, usar o acesso da sua instituição, pedir uma cópia ao autor ou solicitar empréstimo entre bibliotecas.

**Google Acadêmico, do jeito legal.** O Google Acadêmico acha teses, capítulos de livro, literatura cinzenta e o PDF que um autor deixou aberto, coisas que as APIs perdem. Ele não tem API e recusa scripts, então `research.py gscholar "<busca>"` imprime as URLs de busca e um procedimento para o próprio navegador do agente: copiar cada resultado como `título | ano | primeiro autor`; depois `research.py resolve --file titulos.txt` casa cada título com um DOI pelo Crossref e pelo OpenAlex (ano e autor separam o artigo das suas reimpressões; um casamento fraco é marcado `??` e nunca usado sem ser visto), e `fulltext` procura a cópia aberta legal. Um CAPTCHA encerra a passada e vai para o usuário.

**Línguas de saída.** O relatório é escrito na língua do usuário, numa variante consistente: inglês (EUA ou Reino Unido), português, espanhol (es-ES ou es-419), francês (fr-FR ou fr-CA), alemão (de-DE ou de-CH). Outras línguas também funcionam, sem o medidor de voz da skill irmã. O estilo de citação segue o veículo (APA, Chicago, ABNT, ISO 690, DIN 1505).

## O que ela faz

**Antes de buscar**
- **Uma pergunta neutra.** A premissa embutida é retirada, a pergunta vira itens atômicos e uma matriz de cobertura confere que nada foi estreitado. O pedido literal do usuário vai para `query.md` e é lei em todos os passos.
- **Memória das pesquisas anteriores.** Um acervo SQLite com busca de texto completo guarda cada nota, afirmação e texto integral já lido; uma nova execução olha ali antes de ir à web.
- **Continuar uma pesquisa anterior.** `init --extends <tag>` entrega à nova pesquisa a pergunta antiga, os pontos em aberto e as notas com a idade de cada uma; uma nota antiga só entra depois de nova conferência.

**Durante a busca**
- **22 fontes acadêmicas numa consulta**, em paralelo, fundidas por DOI e por título e ano: OpenAlex, Crossref, Semantic Scholar, Europe PMC, PubMed, arXiv, CORE, DOAJ, HAL, OpenAIRE, DataCite, Zenodo, J-STAGE, CiNii, INSPIRE-HEP, ERIC, NASA ADS, DOAB, OAPEN, ClinicalTrials.gov, SEC EDGAR e FRED. As que bloqueiam robôs ou não têm API de busca (RePEc, SciELO, PhilPapers, bioRxiv) são declaradas como lacunas, com a fonte que as cobre; o Google Acadêmico é buscado no navegador do agente (acima).
- **Pistas de YouTube, GitHub, Reddit e Hacker News**, mantidas longe da evidência até serem rastreadas.
- **Cinco lentes**: amplitude, a fonte canônica, a visão contrária, o documento primário de cada período fixado e a lente multilíngue acima.
- **Texto integral legal de artigos pagos.** Para cada DOI, percorre as cópias abertas legais da melhor para a pior (Europe PMC, todas as localizações que o OpenAlex conhece, Unpaywall, CORE), prefere a versão publicada e guarda a cópia com a procedência: de onde veio o texto, qual versão, qual licença.
- **Leitura literal de páginas** em vez do resumo que muitos navegadores de agente devolvem. Lê HTML, PDF, Word, PowerPoint, Excel e EPUB (pelo [MarkItDown](https://github.com/microsoft/markitdown) da Microsoft, quando instalado) e páginas públicas em JavaScript (pelo Playwright).
- **Um site inteiro, se você quiser, pelo [Firecrawl](https://www.firecrawl.dev). Desligado por padrão.** `crawl <url>` lê várias páginas de um mesmo site público (a documentação de um órgão, uma entidade de normas), e `crawl --map` só lista os endereços. Só funciona depois que você define `RESEARCH_FIRECRAWL=1` e a sua própria chave ou o seu próprio servidor Firecrawl; antes disso, nada é enviado. Não serve para contornar uma recusa: a primeira página é lida da sua máquina e, se o site recusar, o rastreamento não começa. As páginas voltam como extrato feito por terceiros, bom para achar a página certa; a que você vai citar é lida depois com `fetch`.
- **Seus próprios documentos** entram no acervo com `read`.
- **O registro público por trás de um artigo biomédico** (`bio`, grátis, sem chave). `bio trial` mostra os desfechos que um ensaio registrou, para comparar com os que o artigo relata; `bio paper` lista os avisos e comentários publicados que o MEDLINE liga a ele, e os seus ensaios; `bio preprint` procura a versão publicada; `bio cite` acha o registro único por trás de uma citação impressa; `bio drug`, `bio variant` e `bio disease` leem ChEMBL e Drugs@FDA, CIViC e Open Targets; `bio related` acha artigos parecidos. Uma resposta vazia sai como "sem registro aqui", nunca como "não existe".

**Ao escrever e checar**
- **Notas de fonte com estatuto**: localização, estatuto (dado, definição, modelo, analogia, hipótese, opinião), nível (ancorado, consensual, disputado) e o que a fonte **não** diz.
- **Consenso conta vozes, não links**: cinco reproduções do mesmo release são uma voz.
- **Redigir uma vez, depois remendar.** No nível deep, opcionalmente, um conselho no padrão do [LLM Council](https://github.com/karpathy/llm-council): rascunhos independentes, revisão anônima por pares, síntese.
- **Críticos adversariais** (dialética, profundidade, instrução e amplitude, estatuto e números) e um **leitor frio**.
- **Checagem afirmação-citação**, **citações literais**, **números com origem** (todo número do texto aparece numa nota de fonte ou na planilha de cálculo) e **quatro níveis de verificação da fonte**: existência, metadados, estado editorial (preprint, corrigido, retratado) e sustentação.
- **Confiança calculada, nunca sentida.**
- **Figuras amarradas ao código.** `trace` roda o script que desenha a figura e registra o script, os dados e a imagem por hash. O portão recusa a figura cujos dados ou código mudaram depois, e a que não tem nem rastro nem fonte creditada.

**Na entrega**
- **Markdown, Word (equações nativas), PDF e LaTeX.** Cada fórmula sai exatamente como está no `.md`. O PDF vem do Word, do LibreOffice ou do próprio LaTeX.
- **Um acervo vivo**: ciclo de vida das notas (rascunho, revisão, permanente, desatualizada, obsoleta, arquivo), uma nota de qualidade composta (nível, acesso, citações, centralidade) que uma retratação zera, grafo de links, hubs, notas semelhantes, quase duplicatas, lint, exportação JSON e uma página web local para navegar.
- **Checagem cruzada** de pesquisa feita por outra IA, com um registro de padrões de erro por ferramenta: cada afirmação vira uma pergunta neutra, pesquisada às cegas e comparada com os mesmos veredictos que a skill irmã [Academic-Review](https://github.com/Felipsgami/Academic-Review) usa. Para revisar um texto pronto por inteiro (referências, estatuto, notas, versão corrigida), use essa skill.

**Segurança**
- **Texto da web é dado, nunca instrução.** Tudo o que os scripts buscam chega dentro de uma cerca `<untrusted-source>`; uma tag de cerca falsa dentro da página é neutralizada; texto escondido do leitor humano (caracteres-etiqueta Unicode, controles bidirecionais, caracteres de largura zero, o jeito comum de contrabandear instruções para um agente) é revelado como dado visível.
- **Só acesso legal.** Bibliotecas-sombra são recusadas pelo código. Um bloqueio (login, captcha, muro antirrobô, paywall) vai para uma fila que o usuário abre à mão; nunca é contornado.
- **Rede segura**: só http e https, sem credenciais em URLs, endereços privados recusados a cada redirecionamento (contra SSRF), hosts que os parsers poderiam ler de dois jeitos recusados, TLS verificado, ritmo educado por servidor e um cache compartilhado.

## Feita para rodar sozinha

<p align="center"><img src="assets/guards.svg" alt="De um lado, as recusas de rede; do outro, os tetos de contagem, o manifesto, o portão do Stop hook, a pausa e o portão final" width="100%"></p>

Uma execução deep é longa: dezenas de buscas, vários pesquisadores, críticos, remendos. Três coisas a mantêm no rumo sem alguém olhando.

- **O manifesto é a memória.** Cada passo abre com `research.py step <tag> <N> --status running` e fecha com `--status done`; `resume` diz qual passo vem a seguir e qual arquivo de procedimento ler, mesmo numa sessão nova.
- **Tetos de contagem.** `init ... --max-sources 60 --max-notes 120` define um limite conferido em todo passo depois da varredura. Uma execução acima dele para e pede que as fontes mais fracas sejam cortadas, ou a concordância do usuário para subi-lo. Não depende de preço de token, então funciona em qualquer agente.
- **Um Stop hook que conhece o fluxo.** `research.py stop-gate` sai com código 2 enquanto a execução mais recente está no meio do fluxo e imprime o próximo passo, de modo que a sessão não termine entre o rascunho e o portão. Quando o usuário pede para parar, `research.py pause <tag>` deixa terminar, e `resume` retoma depois. Um hook do Claude Code:

```json
{ "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python ~/.claude/skills/rigorous-research/scripts/research.py stop-gate" } ] } ] } }
```

## Medido

### Benchmark de erros plantados ([`bench/RESULTS.md`](bench/RESULTS.md))

<p align="center"><img src="assets/benchmark.svg" alt="23 de 23 erros plantados pegos, com a checagem que pega cada um" width="100%"></p>

Um estudo pequeno e correto passa no portão final **sem nenhum alarme falso**. Depois, um erro conhecido de cada vez é plantado nele, e a execução precisa reprovar na checagem certa. Isso mede a camada mecânica, e só ela; a qualidade da pesquisa depende do modelo e da leitura. Rode você mesmo, de graça: `python bench/run_bench.py` (com `--offline` para pular os três casos que consultam Crossref e OpenAlex).

### Testes

71 testes automáticos: 64 testes unitários offline (entre eles os tetos de contagem, o portão de Stop, o casamento título-DOI, a limpeza de legendas e as URLs ambíguas), testes ao vivo contra as APIs reais (ligados com `RR_LIVE=1`) e a compilação em LaTeX de um relatório e de uma amostra em japonês, chinês, coreano, árabe, hebraico, grego e russo. O CI roda em Linux, Windows e macOS com Python 3.9, 3.12 e 3.13, mais uma execução semanal ao vivo que pega uma API que mudou sem aviso.

### Um piloto real, auditado por um agente novo

<p align="center"><img src="assets/pilot.svg" alt="Piloto: 99 notas de fonte em 7 línguas, 87 vozes independentes, 264 pares afirmação-citação, 27 DOIs todos reais, 0 fontes inventadas, 0 de 271 números sem origem" width="100%"></p>

O método de onde esta skill veio rodou de ponta a ponta no nível deep para um artigo de humanidades de cerca de 7.600 palavras, com fontes em sete línguas. Um auditor independente, num contexto novo, conferiu 31 afirmações na web: 26 confirmadas, 3 contradiziam o artigo e **nenhuma fonte era inventada**. A auditoria também listou 20 problemas que a execução deixou passar; os três piores vieram de leitura indireta (só 18 das 99 notas foram lidas em texto integral). É exatamente isso que o texto integral legal e o leitor literal desta versão atacam.

## O fluxo

<p align="center"><img src="assets/pipeline.svg" alt="Treze passos do enquadramento à entrega; cinco terminam numa checagem mecânica" width="100%"></p>

| # | Passo | light | standard | deep |
|---|---|---|---|---|
| 0 | Enquadrar: pergunta, decomposição, matriz de cobertura, língua de origem, perfil, nível, registro | sim | sim | sim |
| 1 | O que já se sabe: o acervo primeiro | sim | sim | sim |
| 2 | Plano em cinco lentes, multilíngue por regra | curto | sim | sim |
| 3 | Varredura em notas de fonte | você | 3 a 5 pesquisadores | 5 a 8, em duas ondas |
| 4 | Cobertura, independência, mapa das disputas | não | sim | sim |
| 5 | Crítico do corpus e uma rodada de lacunas | não | sim | sim |
| 6 | Rascunho no perfil | sim | sim | sim, conselho opcional |
| 7 | Críticos adversariais e leitor frio | não | 1 combinado | 3 + leitor frio |
| 8 | Remendo cirúrgico | não | sim | sim |
| 9 | Checagem afirmação-citação, segundo remendo | só o script | sim | sim, todos os pares |
| 10 | Fórmulas e números | sim | sim | sim |
| 11 | Portões: números, voz, estatuto, línguas, final | sim | sim | sim |
| 12 | Entrega, exportação, acervo | sim | sim | sim |

As 17 checagens do portão final: `report-exists`, `required-sections`, `length`, `no-dangling-citations`, `quotes-have-sources`, `checker-ran`, `bibliography`, `clean-bibliography`, `no-duplicate-entries`, `no-process-leaks` (incluindo rastros de chatbot como `oaicite`, `turn0search` e `utm_source=chatgpt.com`), `numbers-traceable`, `figures-traceable`, `source-languages`, `formulas`, `retractions`, `dois-exist` e `metadata-and-corrections`. Um documento longo (um capítulo de tese, um relatório do tamanho de um livro) roda capítulo a capítulo, com fontes compartilhadas.

## Instalação

**Com o instalador de skills**, que sabe onde cada agente procura (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf e outros):

```bash
npx skills add Felipsgami/Rigorous-Research --agent '*'
```

**Claude Code, como plugin** (instala a skill e o servidor MCP):

```text
/plugin marketplace add Felipsgami/Rigorous-Research
/plugin install rigorous-research@rigorous-research
```

**À mão**, em qualquer agente que leia `SKILL.md`: clone a pasta na pasta de skills dele (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`):

```bash
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
pip install -r ~/.claude/skills/rigorous-research/requirements.txt
```

**Por MCP**, em agentes que aceitam um servidor MCP mas não leem skills (Antigravity, Kimi Code e outros): registre um servidor stdio com o comando `python` e o argumento `<pasta da skill>/scripts/mcp_server.py`. Treze ferramentas: `search_notes`, `read_note`, `search_claims`, `vault_stats`, `get_hubs`, `get_backlinks`, `lint_vault`, `scholar_search`, `list_sources`, `check_doi`, `fulltext`, `biomed_lookup`, `fetch_url`.

**Claude.ai:** baixe o `.zip` do repositório (**Code › Download ZIP**) e suba em *Settings › Capabilities › Skills*.

**Qualquer chat** (ChatGPT, Gemini, DeepSeek, Kimi, Qwen, Mistral, Grok, Perplexity): cole o [`PROMPT.md`](PROMPT.md), o método inteiro num arquivo, sem nada para instalar. Onde o chat roda Python, suba também a pasta `scripts/`.

**Opcional:** `pip install 'markitdown[all]'` (Word, PowerPoint, Excel e EPUB; Python 3.10+) · `pip install playwright && playwright install chromium` (páginas públicas em JavaScript) · [pandoc](https://pandoc.org) (Word e LaTeX com o vocabulário completo) · uma distribuição TeX (TeX Live, MiKTeX ou Tectonic) para compilar o `.tex`; para CJK, árabe ou hebraico, XeLaTeX ou LuaLaTeX com os pacotes de língua CJK e árabe e as fontes Noto. · uma chave do [Firecrawl](https://www.firecrawl.dev) ou o seu próprio servidor, para o `crawl` (nada a instalar)

**Variáveis de ambiente, todas opcionais:** `RESEARCH_CONTACT_EMAIL` (o seu próprio endereço, que o Unpaywall e a SEC exigem e que põe OpenAlex e Crossref na fila educada; o código nunca envia um endereço inventado) · `OPENALEX_API_KEY`, `S2_API_KEY`, `CORE_API_KEY`, `NCBI_API_KEY`, `ADS_API_KEY`, `FRED_API_KEY`, `CINII_APPID` · `RESEARCH_DIR` (pasta de trabalho) · `RESEARCH_VAULT` (onde mora o acervo). Para o `crawl`, desligado por padrão: `RESEARCH_FIRECRAWL=1` (o interruptor) com `FIRECRAWL_API_KEY` (o serviço na nuvem) ou `FIRECRAWL_API_URL` (o seu servidor, como `http://localhost:3002`), e `RESEARCH_FIRECRAWL_MAX` (máximo de páginas por rastreamento; 100 se não for definida).

## Uso

Peça "pesquisa profunda sobre…", "uma revisão de literatura de…", "checa essas afirmações" ou "confere essa pesquisa do Gemini". As ferramentas também funcionam sozinhas:

```bash
python scripts/research.py scholar "predictive coding music" --order citations --since 2005
python scripts/research.py scholar "もののあはれ 本居宣長" -s jstage,cinii,openalex   # japonês, em japonês
python scripts/research.py scholar "虚無主義" -s jstage,cinii,openalex
python scripts/research.py scholar "psilocybin depression" -s trials
python scripts/research.py bio trial NCT03429075                # desfechos registrados, participantes, datas
python scripts/research.py sources                        # as 22 fontes, chaves e cobertura
python scripts/research.py fulltext 10.1093/scan/nst032   # texto integral legal, com procedência
python scripts/research.py gscholar "predictive coding music" --since 2015 --review   # Google Acadêmico, no navegador
python scripts/research.py resolve --file research/<tag>/temp/gscholar-1.txt           # títulos → DOIs
python scripts/research.py leads youtube search "predictive coding music" --tag <tag>   # pistas, não evidência
python scripts/research.py leads github issues "markitdown epub tables"
python scripts/research.py blocked <tag>                  # o que o usuário pode abrir à mão
python scripts/research.py fetch https://example.org/page --tag <tag>
python scripts/research.py crawl https://example.org/docs --limit 25 --dry-run   # opcional, desligado por padrão: mostra o pedido, não envia nada
python scripts/research.py read relatorio.pdf planilha.xlsx
python scripts/research.py vault search "incentive salience"
python scripts/research.py vault similar <tag>/sources/s01-schultz.md
python scripts/research.py doi relatorio.md               # retratado? acesso aberto?
python scripts/research.py trace <tag> plot.py --data data.csv --out fig.png   # a figura e aquilo de que ela foi feita
python scripts/research.py gate <tag>
python scripts/research.py export relatorio.md --formats md,docx,pdf,tex
python scripts/research.py serve --open                   # o acervo numa página local
python scripts/research.py pause <tag>                    # parar a pedido; retomar depois
```

Todo comando tem um apelido em português (`academico`, `fontes`, `texto-integral`, `ler`, `ler-arquivo`, `rastrear`, `rastro`, `acervo`, `bloqueios`, `portao`, `exportar`, `relatorio`).

## Perfis de saída

23 perfis: 12 gerais (`report`, `brief`, `fact-check`, `comparison`, `timeline`, `how-to`, `dossier`, `concept`, `literature-review`, `systematic-review` no espírito do PRISMA, `cross-check`, `custom`) e 11 formatos de artigo ou capítulo por área (IMRaD, *Nature*, *Science*, física, matemática, conferência de aprendizado de máquina, engenharia e computação no estilo IEEE/ACM, ciências sociais, humanidades, capítulo de revisão). O guia do veículo de destino sempre vence o perfil.

## Comparação honesta

Esta skill aprendeu com o [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) (decomposição com matriz, crítico do corpus, remendo em vez de regeneração, independência, checagem afirmação-citação, acervo, recuperação de texto integral) e com o [LLM Council](https://github.com/karpathy/llm-council) do Karpathy. Nenhum código foi copiado; as ideias foram reimplementadas. A tabela mostra onde cada um está.

| | rigorous-research | hyperresearch |
|---|---|---|
| Instalação | uma pasta (`SKILL.md`, padrão aberto), plugin, MCP ou prompt colado | pacote Python (`pip install`) mais Claude Code ou Codex |
| Funciona num chat sem agente | sim, pelo `PROMPT.md` | pela versão hospedada |
| Regra da língua de origem cobrada pelo portão | sim, com mínimo de línguas por nível | não descrito |
| Escritas não latinas (busca na escrita e na romanização, exportação LaTeX) | sim, CJK, árabe, hebraico, índicas, grego, cirílico | não descrito |
| Línguas de saída | inglês EUA/RU, português, espanhol, francês, alemão | o README não declara outras |
| Higiene da pergunta contra a sicofância | passo próprio | não descrito |
| Estatuto da afirmação (analogia, modelo, disputa) | em toda nota e num portão próprio | não descrito |
| Números com origem conferidos no portão | sim, dígitos de qualquer escrita | consistência numérica sinalizada |
| Fontes acadêmicas | 22, mais 5 lacunas declaradas | 8, com o RePEc listado como lacuna |
| Texto integral legal de artigos pagos | sim (Europe PMC, OpenAlex, Unpaywall, CORE) | sim (Unpaywall, Europe PMC, CORE) |
| Acervo persistente com busca, ciclo de vida, grafo, qualidade | sim | sim |
| Busca semântica | similaridade TF-IDF local, sem chave | embeddings opcionais (Voyage, OpenAI) |
| Texto da web cercado como dado | sim, e texto escondido revelado | sim |
| Servidor MCP · interface web | 13 ferramentas · sim | 13 ferramentas · sim |
| Perfis de saída | 23, com formatos de artigo por área | registros `teach`, `survey`, `analyze`, `advocate` |
| Exportação | Markdown, Word com equações nativas, PDF e LaTeX | Markdown e JSON |
| Checagem cruzada de pesquisa de outra IA | sim, às cegas (perfil `cross-check`); revisão completa de um texto pronto com a skill irmã Academic-Review | não descrito |
| Testes automáticos · CI | 71 · Linux, Windows, macOS | sim · sim |
| Benchmark | erros plantados, 23 de 23, reproduzível de graça; harness DRACO pronto, ainda não rodado | DRACO 77,7 (10 tarefas, versão hospedada) |
| Piloto publicado com os erros listados | sim | publica relatórios de exemplo |
| Escala por execução | até 8 pesquisadores no deep; capítulos para documentos longos | 250+ fontes; modo dissertação experimental |
| Limite por execução | tetos de contagem de fontes e notas; sem orçamento de tokens | sim (`--budget`) |
| Navegador do usuário para sites bloqueados | pela ferramenta de navegador do agente, com o usuário fazendo login | um agente dedicado no Chrome do usuário |
| Versão hospedada · API | não | sim |

Os dois benchmarks medem coisas diferentes, e nenhum substitui o outro: o nosso confere se os portões pegam erros conhecidos; o DRACO mede a qualidade de relatórios inteiros. `bench/draco.py` reproduz o subconjunto DRACO de 10 tarefas do hyperresearch (uma tarefa por área, cada uma avaliada duas vezes por um juiz num contexto novo; o conjunto de dados é baixado na hora, nunca versionado), mas a execução de ponta a ponta ainda não foi feita, então não há nota a relatar.

## Arquivos

```
rigorous-research/
├── SKILL.md                     roteador, regras e tabela de passos
├── PROMPT.md                    o método inteiro num arquivo, para qualquer chat
├── AGENTS.md                    instruções para agentes que trabalham no repositório
├── references/                  um arquivo por passo, perfis e a checagem de estatuto
├── scripts/
│   ├── research.py              o motor: passos, portão, exportação e todos os comandos
│   ├── net.py                   rede segura, cerca, texto escondido, conversores
│   ├── scholar.py               as 22 fontes e a fusão
│   ├── leads.py                 YouTube, GitHub, Reddit, Hacker News: pistas, só leitura
│   ├── biomed.py                o que dizem os registros biomédicos públicos
│   ├── oa.py                    texto integral legal
│   ├── vault.py                 o acervo persistente
│   ├── research_fetch.py        leitura literal de páginas
│   ├── site_crawl.py            rastreamento opcional de um site pelo Firecrawl, desligado por padrão
│   ├── md_tex.py                Markdown → LaTeX, com CJK e escritas da direita para a esquerda
│   ├── md_docx.py, latex_omml.py  Word sem pandoc
│   ├── mcp_server.py            servidor MCP
│   └── serve.py                 o acervo numa página local
├── assets/                      gráficos do README, desenhados a partir dos dados do repositório por make_charts.py
├── tests/                       offline, ao vivo e compilação LaTeX
├── bench/                       benchmark de erros plantados (run_bench.py) e o harness DRACO (draco.py)
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   manifestos de plugin
└── .github/workflows/tests.yml
```

## Limites

- A skill organiza e confere; não substitui a leitura da fonte primária quando a decisão é sua.
- O portão pega falha estrutural e falta de sustentação por amostragem. Não garante que o texto esteja certo.
- A cobertura da produção acadêmica chinesa, coreana e árabe depende do OpenAlex e do Crossref, porque CNKI, KCI, RISS e os portais árabes exigem login. A execução diz isso na lista de fontes bloqueadas.
- DOAB e OAPEN recusam algumas redes; quando isso acontece, a busca avisa e segue sem eles.
- A busca semântica é TF-IDF; não há embeddings.
- Não há orçamento de tokens por execução: o nível é o contrato de custo, e os tetos de contagem limitam quanto se coleta.
- O Google Acadêmico depende de o agente ter navegador; sem um, o usuário faz a busca e cola os títulos.
- Pistas de vídeo, código e fóruns ampliam o mapa, mas nunca encurtam o trabalho: cada uma ainda precisa ser rastreada até a sua fonte.
- O `crawl` depende de um serviço externo: com a chave da nuvem, os endereços rastreados vão para o Firecrawl e cada página custa um crédito do seu plano. Ele foi testado contra uma imitação local da API, não com uma chave paga.
- `bio` cobre o que os seus registros cobrem: o Europe PMC é de ciências da vida, o Drugs@FDA é dos Estados Unidos, o CIViC é o que voluntários curaram. Serve à pesquisa e não é orientação médica.
- O perfil *Science* está marcado "a verificar": as instruções da revista bloquearam a leitura automática quando ele foi escrito.

Skills irmãs: a [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) guarda as regras de voz para inglês, português, espanhol, francês e alemão; a [Academic-Review](https://github.com/Felipsgami/Academic-Review) revisa um texto pronto (referências em quatro níveis, fatos, estatuto, controvérsias, relatório com notas) e chama esta skill para achar e ler fontes.

Licença: [MIT](LICENSE).
