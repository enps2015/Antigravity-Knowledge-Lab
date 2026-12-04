# Mapa de Problemas, Oportunidades, Riscos e Hipóteses — IARA Data Hub

> **Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este documento separa explicitamente **Fatos documentados** nas missões **KW-01 a KW-08.7**, **Inferências** derivadas da análise técnica e **Hipóteses** sobre necessidades e comportamentos de usuários que dependem de validação empírica ([user-validation-plan.md](user-validation-plan.md)).

---

## 1. Separação Epistêmica: Fatos Documentados vs. Inferências vs. Hipóteses

| Categoria | Declaração | Base / Proveniência |
| :--- | :--- | :--- |
| **Fato documentado** | As bases oficiais da RMB (`IBGE`, `SNIS`, `SINISA`, `DATASUS SIH/TABNET`, `INMET`, `ANS`) encontram-se dispersas em formatos heterogêneos (`.dbc`, `.csv.gz`, `.xls`, `.xlsx`, `.pdf`, HTML TabNet, JSON), com códigos `6` vs `7` dígitos IBGE e mudança legal de `7` para `8` municípios na RMB em `2023`. | [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md) e [rmb_territorio_reconciliacao.csv](../../data/kw-04/derived/rmb_territorio_reconciliacao.csv) |
| **Fato documentado** | A série populacional `IBGE 2023` inexiste no FTP oficial; `SNIS (2017–2022)` e `SINISA (2023–2024)` usam fórmulas distintas (`IN056 != IES0001`); `3/8` municípios (`Benevides`, `Santa Bárbara`, `Santa Izabel`) não possuem `IES0001` por declaração negativa em `GM 2024`; `2026*` possui apenas `9` competências SIH (`RDPA2601..2609`). | [kw08-1-missing-data-report.md](../../knowledge/kw-08/kw08-1-missing-data-report.md) e [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv) |
| **Fato documentado** | Apenas `2/8` municípios (`Belém A201`, `Castanhal A202`, `63,12%` da população) possuem estação INMET local; a sonda `ANA/SNIRH HydroWeb` retornou `HTTP 401/404/500` sem dados utilizáveis (`Exercitado`). | [kw08-2-statistical-robustness-report.md](../../knowledge/kw-08/kw08-2-statistical-robustness-report.md) e [ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json) |
| **Fato documentado** | Nos `72` ajustes `NB2` em Belém, `70/72` têm `p >= 0,05`, persiste autocorrelação sazonal (`Ljung-Box lag 12 p = 0,0168`) e alta influência pontual (`2023-01` com `Cook D = 0,9326`); nos `4` cenários territoriais, as posições dos municípios oscilam fortemente (`Belém` varia `7` posições entre A e C). | [kw08-4-model-stability-report.md](../../knowledge/kw-08/kw08-4-model-stability-report.md) |
| **Fato documentado** | Microdados individuais `SIH-RD` e células `< 5` não suprimidas possuem risco de reidentificação indireta quando cruzados com denominadores conhecidos, exigindo `Option C` (`34` arquivos locais) e supressão primária/complementar `SDC k >= 5` para divulgação pública. | [kw08-5-privacy-hardening-report.md](../../knowledge/kw-08/kw08-5-privacy-hardening-report.md) e [kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md) |
| **Inferência** | Um painel ou produto que exponha essas séries sem travas visuais, separação de regimes, glossário semântico e controle `SDC k >= 5` levará usuários não especialistas (e mesmo analistas apressados) a erros graves de interpretação ou exposição indevida de dados. | Derivada dos achados `KW-04..KW-08.6` |
| **Inferência** | Como o `iara-hub` atual (`KW-07`) opera apenas via CLI Python local e HTML estático técnico, públicos como gestores municipais, educadores e sociedade civil enfrentam alta barreira operacional até que haja uma camada Web acessível acoplada ao laboratório local. | Derivada de [projects/kw-07/README.md](../../projects/kw-07/README.md) vs públicos PD-01 |
| **Hipótese** | Gestores públicos (`ARQ-02`) e jornalistas/sociedade (`ARQ-04`) aceitarão explorar `4` cenários territoriais sem um ranking único consolidado, desde que a interface explique o critério de cada cenário e ofereça resumos exportáveis claros. | **`HIP-01`** — pendente validação empírica |
| **Hipótese** | Expor todos os `11` campos de transparência metodológica via divulgação progressiva ("como este resultado foi produzido") aumenta a confiança de pesquisadores e gestores sem gerar paralisia ou sobrecarga em leitores gerais. | **`HIP-02`** — pendente validação empírica |
| **Hipótese** | Estudantes, educadores e comunicadores compreenderão a diferença entre `AIH` vs pessoa única, `zero real` vs `dado ausente`, e resultado `inconclusivo` vs `prova de ausência de efeito` quando apresentados em linguagem editorial ligada às tabelas públicas. | **`HIP-03` / `HIP-04`** — pendente validação empírica |

---

## 2. Problem Statements e Necessidades dos Usuários (`PROB-01` a `PROB-10`)

| ID | Problem Statement (Declaração Estruturada) | Arquétipos Afetados | Necessidade do Usuário Associada |
| :--- | :--- | :--- | :--- |
| **`PROB-01`** | **Fragmentação e incompatibilidade cadastral das fontes oficiais** torna custoso e propenso a erros cruzar demografia, saneamento, clima e internações na RMB. | `ARQ-01`, `ARQ-02`, `ARQ-05` | Acessar painel territorial e séries já reconciliadas por `cod_ibge_7`/`cod_ibge_6` e período com proveniência rastreável. |
| **`PROB-02`** | **Opacidade metodológica em painéis convencionais** impede o usuário de saber qual denominador, fórmula, filtro ou transformação gerou um indicador exibido. | `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` | Consultar, junto a qualquer número ou gráfico, a ficha completa de transparência metodológica (`11` campos). |
| **`PROB-03`** | **Ilusão de causalidade e pressão por ranking único** induzem decisões políticas ou manchetes com base em correlações sazonais espúrias (`lag 0/1` antes do ajuste) ou ordenamentos frágeis com `n = 8`. | `ARQ-02`, `ARQ-04`, `ARQ-01` | Comparar cenários alternativos explícitos (`A–D`) e enxergar testes de robustez, intervalos de confiança e status `inconclusivo`. |
| **`PROB-04`** | **Ambiguidade epidemiológica dos registros SIH-RD/TabNet** leva usuários a confundir `AIH aprovada` com paciente único/incidência, `MUNIC_MOV` com `MUNIC_RES`, `MORTE` hospitalar com letalidade populacional e `A09` com transmissão exclusivamente hídrica. | `ARQ-02`, `ARQ-03`, `ARQ-04`, `ARQ-01` | Ver rótulos semânticos inequívocos, fluxos `residência x atendimento` separados e alertas editoriais em cada gráfico de saúde. |
| **`PROB-05`** | **Descontinuidades silenciosas e tipos distintos de ausência** (`IBGE 2023`, `SNIS -> SINISA`, `3` sem `IES0001`, `2026*` parcial) distorcem tendências quando plotadas sem quebra visual ou tratadas como `0`. | `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` | Distinguir visual e numericamente ausência estrutural, declaração negativa, ano incompleto e zero observado real. |
| **`PROB-06`** | **Cegueira climática e lacuna hidrológica** (`6/8` municípios sem estação INMET; `ANA/SNIRH` indisponível) deixam lacunas ambientais que podem ser ocultadas por interpolação espacial indevida. | `ARQ-01`, `ARQ-02`, `ARQ-05` | Visualizar exatamente a cobertura das estações (`A201`/`A202`), distância às vizinhas e o status `não avaliável` onde não há dado. |
| **`PROB-07`** | **Barreira técnica do ambiente local atual (`CLI` Python)** restringe o acesso prático dos dados já validados no `iara-hub` a operadores programadores. | `ARQ-02`, `ARQ-03`, `ARQ-04` | Explorar resultados em camada Web navegável sem instalar ambientes Python, mantendo a reprodução técnica no lab local. |
| **`PROB-08`** | **Risco de divulgação e reidentificação em microdados hospitalares** impede publicar integralmente os derivados locais do `SIH-RD` sem filtragem e controle `SDC k >= 5`. | `ARQ-05`, `ARQ-01`, `ARQ-02` | Separar por arquitetura de produto o que vive no lab local (`Option C`) do que vai para a camada Web (`*_public.*` com `k >= 5`). |
| **`PROB-09`** | **Distância entre evidência científica e ação pública** dificulta transformar tabelas técnicas (`NB2`, `LOO`, `Cook D`) em subsídios claros para planejamento, audiência pública ou reportagem. | `ARQ-02`, `ARQ-04` | Gerar sínteses interpretativas defensáveis, com "o que os dados permitem concluir" e "o que exigiria novos dados". |
| **`PROB-10`** | **Escassez de material didático contextualizado à Amazônia** dificulta ensinar engenharia de dados, epidemiologia e pensamento crítico com bases reais sem "maquiar" imperfeições. | `ARQ-03` | Disponibilizar trilhas de leitura de qualidade, taxonomia de ausências e casos reais documentados (`Belém`, `Ananindeua`, `Benevides`, `Barcarena`). |

---

## 3. Oportunidades de Produto (`OPP-01` a `OPP-14`)

| ID | Oportunidade de Produto | Resolve (`PROB`) | Atende (`JTBD`) | Camada |
| :--- | :--- | :--- | :--- | :--- |
| **`OPP-01`** | **Ficha Universal "Como Este Resultado Foi Produzido" (`11` campos)** integrada a todo indicador, gráfico e tabela exportável. | `PROB-02`, `PROB-04`, `PROB-09` | `JTBD-05`, `JTBD-11`, `JTBD-13` | Web + Local |
| **`OPP-02`** | **Explorador Territorial Multicenário (Cenários A–D)** com alternância interativa de critérios/pesos e matriz de sensibilidade, eliminando ranking único. | `PROB-03`, `PROB-09` | `JTBD-01`, `JTBD-02` | Web |
| **`OPP-03`** | **Separador Visual de Regimes e Travas Temporais** (`SNIS` vs `SINISA`, marcador `IBGE 2023`, badge e bloqueio de comparação direta em `2026*` parcial). | `PROB-05`, `PROB-01` | `JTBD-07`, `JTBD-08` | Web + Local |
| **`OPP-04`** | **Painel Epidemiológico SIH-RD com Guardrails Semânticos** (toggle `MUNIC_RES` vs `MUNIC_MOV`, ponte `2.425 = 2.248 + 177`, estratos `A09`/`A08`/`A04`/`<5` anos em SDC `k >= 5`). | `PROB-04`, `PROB-08` | `JTBD-07`, `JTBD-15` | Web |
| **`OPP-05`** | **Explorador de Saneamento 3-Camadas** (`Censo 2022` `8/8` base estrutural + `SNIS 2017–2022` + `SINISA 2023–2024` com destaque explícito aos `3` municípios `GM 2024 = Não`). | `PROB-05`, `PROB-03` | `JTBD-02`, `JTBD-08` | Web |
| **`OPP-06`** | **Atlas Climático e Mapa de Cobertura Real (`INMET` + Status `ANA`)** restrito a `A201`/`A202`, exibindo distância às vizinhas (`A213`, `A227`, `A236`), anomalia `A201/2020` e bloqueio de extrapolação. | `PROB-06` | `JTBD-10` | Web |
| **`OPP-07`** | **Bancada de Robustez do Laboratório Científico** expondo `58m` vs `64m`, os `4` lags (`0..3`), `Holm-Bonferroni`, `72` especificações `NB2`, `Cook D` (`2023-01`) e sensibilidade `LOO` lado a lado. | `PROB-03`, `PROB-02` | `JTBD-03`, `JTBD-04` | Web + Local |
| **`OPP-08`** | **Raio-X de Qualidade e Taxonomia de Dados Ausentes** diferenciando visualmente `zero real` vs `ausência estrutural` vs `declaração negativa` vs `falha de coleta` vs `supressão SDC`. | `PROB-05`, `PROB-08` | `JTBD-06`, `JTBD-16` | Web + Local |
| **`OPP-09`** | **Matriz de Evidências & Métodos com Selo Epistêmico de 4 Níveis** e separação explícita entre **integridade de dados** e **evidência epidemiológica**. | `PROB-02`, `PROB-03`, `PROB-10` | `JTBD-09` | Web |
| **`OPP-10`** | **Camada Editorial Dual (Leitura Guiada + Detalhe Técnico)** traduzindo achados complexos em "O que os dados mostram" e "O que não é possível afirmar". | `PROB-09`, `PROB-10`, `PROB-04` | `JTBD-12`, `JTBD-13` | Web |
| **`OPP-11`** | **Gerador de Pacotes Auditáveis (Nota Técnica / Didático / Imprensa)** exportando tabelas públicas com carimbo de versão, corte temporal, limitações e citação. | `PROB-09`, `PROB-10`, `PROB-02` | `JTBD-11`, `JTBD-12`, `JTBD-13` | Web |
| **`OPP-12`** | **Publicador Híbrido Local → Web com Portão Automático SDC & `SHA-256`** acoplado ao `iara-hub` para impedir publicação de arquivos `Option C` ou células `< 5`. | `PROB-08`, `PROB-07` | `JTBD-14`, `JTBD-15` | Local → Web |
| **`OPP-13`** | **Monitor de Lacunas e Prontidão de Novas Safras** sinalizando impacto de futuras atualizações (`SIH 2026` fechado, `SINISA 2025+`, possível `ANA/SNIRH`). | `PROB-06`, `PROB-05` | `JTBD-16` | Local + Web |
| **`OPP-14`** | **Trilha Didática PBL "Dados Imperfeitos da Amazônia"** usando casos reais da RMB para ensino universitário e técnico. | `PROB-10` | `JTBD-12` | Web |

---

## 4. Riscos de Interpretação e Uso Indevido (`RUI-01` a `RUI-08`)

| ID | Risco de Interpretação / Uso Indevido | Consequência Potencial | Mecanismo de Mitigação no Produto |
| :--- | :--- | :--- | :--- |
| **`RUI-01`** | **Ler `AIH` como número de pessoas doentes ou incidência populacional.** | Superestimação de casos (reinternações) ou subestimação da morbidade leve/ambulatorial que não gera internação SUS. | Rótulo obrigatório "AIH aprovada (evento hospitalar SUS)" na unidade + aviso contextual em `M3` e exportações. |
| **`RUI-02`** | **Usar apenas o `Cenário C` ou `Cenário A` como "ranking oficial da RMB".** | Distorção orçamentária (favorecer só Belém por escala ou excluir municípios pequenos com lacunas). | Bloqueio de visualização de um único cenário isolado sem seletor visível dos `4` cenários + coluna de sensibilidade `M2`. |
| **`RUI-03`** | **Afirmar que "a chuva não causa diarreia" ou que "a chuva causou o surto".** | Falso negativo por erro Tipo II em série curta (`n = 58..64`) ou falso positivo por viés ecológico/sazonal. | Distinção editorial explícita entre **"inconclusivo / não resistiu aos ajustes"** e **"comprovação de ausência ou presença causal"** em `M6` e `M8`. |
| **`RUI-04`** | **Atribuir `0%` de esgoto a Benevides, Santa Bárbara e Santa Izabel por ausência no `SINISA 2024`.** | Diagnóstico falso que ignora fossas/soluções medidas pelo `Censo 2022`. | Badge `Declaração negativa de prestador (GM 2024)` bloqueando plotagem como `0%` + ligação direta à barra do `Censo 2022`. |
| **`RUI-05`** | **Comparar volume de AIHs de `2026*` (`9` meses) com `2025` (`12` meses) e anunciar "queda nas internações".** | Alarme ou otimismo falso causado por ano calendário incompleto e defasagem de processamento `SIH`. | Selo `2026* parcial (Jan–Set)` + desabilitação de comparação percentual direta sem normalização mensal. |
| **`RUI-06`** | **Usar `INMET A201` (Belém) como se representasse o clima dos outros `6` municípios sem estação.** | Atribuição climática inválida para `36,88%` da população da RMB (incluindo áreas insulares/industriais). | Mapa/tabela climática em `M5` mantém os `6` municípios explicitamente marcados como `Sem estação INMET local`. |
| **`RUI-07`** | **Tentar reconstruir células `< 5` suprimidas cruzando percentuais e subtotais.** | Violação do controle estatístico de divulgação (`SDC`) sobre registros hospitalares. | Camada Web ingere exclusivamente artefatos `kw08_5_*_public.*` já submetidos à auditoria cruzada `KW-08.6`. |
| **`RUI-08`** | **Interpretar `MORTE == 1` como letalidade da doença ou `VAL_TOT` como custo total.** | Erros em notas técnicas de saúde e avaliações econômicas. | Definições canônicas fixas nos campos `Unidade` e `Limitações` da Ficha de Transparência em todas as visualizações financeiras/óbito. |

---

## 5. Lacunas que Dependem de Validação com Usuários Reais

Os itens abaixo **não podem ser resolvidos apenas por análise documental** e alimentam diretamente [user-validation-plan.md](user-validation-plan.md):

1. **Carga cognitiva da transparência (`HIP-02`):** qual nível de informação dos `11` campos deve aparecer visível de imediato vs sob expansão, por arquétipo (`ARQ-01` vs `ARQ-02` vs `ARQ-04`)?
2. **Aceitação do multicenário sem ranking único (`HIP-01`):** gestores públicos compreendem e conseguem defender decisões com os `4` cenários `A–D` em vez de uma nota única `0..10`?
3. **Compreensão real das ressalvas semânticas (`HIP-03`, `HIP-04`):** rótulos de `AIH`, `2026* parcial`, `IES0001 ausente` e `inconclusivo` evitam de fato os erros descritos em `RUI-01..06` durante leitura prática?
4. **Formato de saída acionável (`HIP-05`):** qual formato (CSV com metadados, PDF/nota técnica pronta, resumo copiável com citação ou gráfico estático) resolve melhor o fluxo real de trabalho de gestores, pesquisadores e educadores?
5. **Fronteira local vs Web (`HIP-06`):** pesquisadores avançados preferem reproduzir análises via `iara-hub` local ou baixar pacotes diretamente da interface Web?
