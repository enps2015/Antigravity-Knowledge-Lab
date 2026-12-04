# Charter de Product Discovery — IARA Data Hub (PD-01)

> **Governança e Rigor Epistêmico:** Documento elaborado em estrita conformidade com [AGENTS.md](../../AGENTS.md). Este artefato possui classificação epistêmica **`Documentado`** para decisões pré-aprovadas, inventário técnico e restrições científicas herdadas de **KW-01 a KW-08.7**. Premissas sobre adoção, comportamento ou preferências de usuários reais permanecem explicitamente classificadas como **`Hipótese — pendente validação empírica`**.

---

## 1. Missão e Princípio Orientador do Produto

- **Produto:** **IARA Data Hub — Água, Saneamento & Saúde na Amazônia**.
- **Propósito da Missão PD-01:** Converter a fundação científica, documental e de engenharia de dados produzida nas missões **KW-01 a KW-08** em uma definição integrada, coerente e rastreável de produto digital híbrido, preparando o terreno para a próxima etapa de **UX/UI Engineering** sem antecipar escolhas tecnológicas ou implementação frontend.
- **Princípio Orientador Inviolável:**
  > *"O IARA deve permitir explorar os dados e também compreender como cada resultado foi produzido."*
- **Identidade de Produto:** Científica, tecnológica e editorial — combina rigor estatístico e rastreabilidade de fonte com comunicação clara, contextualização amazônica e honestidade metodológica diante de lacunas e resultados inconclusivos.
- **Modelo de Implantação:** **Híbrida (Laboratório Local + Web)**:
  - **Laboratório Local (`iara-hub` / ambiente reprodutível):** execução de pipelines completos, auditorias SHA-256, reidratação controlada de artefatos pesados e tratamento interno dos microdados sob política `Option C` ([sources/kw-08/metadata-manifest.json](../../sources/kw-08/metadata-manifest.json)).
  - **Camada Web Pública:** exploração interativa e editorial exclusivamemte sobre agregados validados e sanitizados por Controle Estatístico de Divulgação (`SDC k >= 5`), garantindo transparência pública sem risco de reidentificação individual.

---

## 2. Contexto e Decisões Pré-Aprovadas

| Eixo | Definição pré-aprovada para o PD-01 | Fonte de autorização |
| :--- | :--- | :--- |
| **Públicos-alvo** | Pesquisadores e cientistas; Gestores públicos e tomadores de decisão; Estudantes e educadores; Sociedade e organizações interessadas em saneamento, saúde e território | Escopo aprovado PD-01 (§1) |
| **Oito Módulos Funcionais** | 1. Visão Geral; 2. Inteligência Territorial; 3. Saúde; 4. Saneamento; 5. Clima; 6. Laboratório Científico; 7. Dados & Qualidade; 8. Evidências & Métodos | Escopo aprovado PD-01 (§1 e §4) |
| **Capacidades Transversais** | Administração & Operação; Transparência Metodológica (11 campos obrigatórios quando aplicável) | Escopo aprovado PD-01 (§1 e §4) |
| **Recorte Geográfico Inicial Validado** | Região Metropolitana de Belém (`RMB`, Pará): `8` municípios (`Belém`, `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`, `Castanhal`, `Barcarena`) | [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md) e [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md) |
| **Estrutura Documental PD-01** | `product/discovery/` com `11` documentos interligados + checklist de acompanhamento da PD-01 *(extensão controlada autorizada sobre [adr-0001-lab-architecture.md](../../docs/adr-0001-lab-architecture.md))* | Escopo aprovado PD-01 (§8) |

---

## 3. Inventário de Fontes Inspecionadas e Lacuna Documental Explícita

### 3.1 Fontes inspecionadas no repositório (`Fato documentado`)

| Categoria | Artefatos inspecionados | O que fundamenta no PD-01 |
| :--- | :--- | :--- |
| **Governança e Arquitetura** | [AGENTS.md](../../AGENTS.md), [README.md](../../README.md), [adr-0001-lab-architecture.md](../../docs/adr-0001-lab-architecture.md), [rubric-v1.md](../../docs/rubric-v1.md) | Regras epistêmicas em 4 níveis, sanitização, portão pré-commit, YAGNI |
| **Fundação Técnica Consolidada (KW-06)** | [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md), [architecture-and-pipeline-guide.md](../../docs/kw-06/architecture-and-pipeline-guide.md), [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md), [results-and-limitations-report.md](../../docs/kw-06/results-and-limitations-report.md), [reproducibility-and-evals-guide.md](../../docs/kw-06/reproducibility-and-evals-guide.md) | Pipeline `8x9` / `7x9`, série mensal `66m`, baselines `SIR`/`NB`, metas de curto/médio/longo prazo |
| **Operacionalização Local (KW-07)** | [projects/kw-07/README.md](../../projects/kw-07/README.md), [pipeline.toml](../../projects/kw-07/config/pipeline.toml) | Orquestrador `iara-hub`, CLI (`status`, `verify`, `run`, `query`, `dashboard`), painel HTML offline |
| **Protocolo, Robustez e Auditoria Científica (KW-08..KW-08.4)** | [kw08-1-missing-data-report.md](../../knowledge/kw-08/kw08-1-missing-data-report.md), [kw08-2-statistical-robustness-report.md](../../knowledge/kw-08/kw08-2-statistical-robustness-report.md), [kw08-3-analytical-strategy-and-modeling-report.md](../../knowledge/kw-08/kw08-3-analytical-strategy-and-modeling-report.md), [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md), [kw08-4-model-stability-report.md](../../knowledge/kw-08/kw08-4-model-stability-report.md), [kw08-final-closure-report.md](../../knowledge/kw-08/kw08-final-closure-report.md) | Painel `v2` (`8x10`), reconciliação `2.425 = 2.248 + 177`, `72` modelos NB2 inconclusivos, `4` cenários territoriais, bloqueio ANA `HTTP 401/404/500`, limites `IBGE 2023` e `SNIS/SINISA` |
| **Privacidade, SDC e Prontidão (KW-08.5..KW-08.7)** | [kw08-5-privacy-hardening-report.md](../../knowledge/kw-08/kw08-5-privacy-hardening-report.md), [kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md), [test_kw08_integrity.py](../../projects/kw-08/tests/test_kw08_integrity.py), [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) | Política `Option C` para `34` arquivos locais/pesados, `73` artefatos versionáveis no manifesto, supressão primária/complementar `k >= 5` e auditoria cruzada |

### 3.2 Lacuna documental objetivamente verificada (`Não fabricada`)

Em busca integral realizada no workspace durante a abertura do **PD-01**:
- O documento **`Product Brief v1.0`** **não existe** no repositório (`Antigravity-Knowledge-Lab`).
- O documento **`Plano Diretor UX/UI Engineering`** **não existe** no repositório (`Antigravity-Knowledge-Lab`).

> **Regra de Rigor (`AGENTS.md`):** Nenhum conteúdo atribuído a esses dois documentos externos foi suposto ou fabricado neste Product Discovery. Caso existam fora do repositório sob posse do proprietário do produto, sua incorporação futura deverá ser reconciliada contra as decisões abertas `OPEN-01` registradas em [product-discovery-decisions.md](product-discovery-decisions.md).

---

## 4. Restrições Científicas, Epistêmicas e de Privacidade (Guardrails do Produto)

Todo o desenho funcional e de experiência do IARA Data Hub herda sete restrições invioláveis das fases **KW-04 a KW-08.6**:

1. **Proibição de inferência causal e preditiva no estado atual:** os `72` ajustes `NB2-HAC` mensais de Belém apresentaram `70/72` com `p >= 0,05`, autocorrelação residual sazonal em `Ljung-Box lag 12` (`p = 0,0168` em `64m lag 0`) e alta alavancagem pontual (`2023-01`, `Cook D = 0,9326`). O produto não pode exibir alertas preditivos de surto nem afirmar causalidade chuva → internação ([kw08-4-model-stability-report.md](../../knowledge/kw-08/kw08-4-model-stability-report.md)).
2. **Proibição de ranking único universal de vulnerabilidade:** com `n = 8` municípios (`n = 5` em `IES0001`), a ordem relativa oscila fortemente conforme critério e normalização (ex.: Belém vai de `8º` nos Cenários A/D a `1º` no Cenário C). O produto deve apresentar cenários comparativos explícitos e nunca um "índice único absoluto" ([kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md)).
3. **Semântica hospitalar estrita (`SIH-RD / TABNET A00–A09`):** `AIH aprovada != pessoa única != incidência populacional`; `MORTE == 1 != letalidade populacional`; `VAL_TOT != custo econômico total`; `A09` (`80,65%` em `2025` e `76,77%` em `2026*`) é diagnóstico sindrômico inespecífico e não prova etiologia hídrica. Residência (`MUNIC_RES`, `2.248`) e local do hospital (`MUNIC_MOV`, `2.425` com `177` não residentes) devem permanecer sempre separados ([kw08-4-epidemiological-audit-report.md](../../knowledge/kw-08/kw08-4-epidemiological-audit-report.md)).
4. **Integridade de lacunas e descontinuidades de regime:**
   - `IBGE 2023` é estruturalmente ausente (`AUSENTE_IBGE_2023`) e jamais deve ser interpolado silenciosamente no painel principal.
   - `SNIS (2017–2022)` e `SINISA (2023–2024)` são regimes metodologicamente distintos (`IN056 != IES0001`) e não podem formar linha contínua sem separação explícita.
   - Os `3` municípios sem `IES0001` no SINISA 2024 (`Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`) possuem declaração negativa formal em `GM 2024` e nunca podem ser imputados como `0%`.
   - `2026*` é ano parcial (`9` competências `RDPA2601..2609`, sinalizado por `ano_incompleto = True`) e não pode ser comparado diretamente em volume absoluto com anos fechados de `12` meses ([kw08-1-missing-data-report.md](../../knowledge/kw-08/kw08-1-missing-data-report.md)).
5. **Cobertura climática e omissão hidrológica:** apenas `2/8` municípios possuem estação `INMET` local (`Belém A201` e `Castanhal A202`, `63,12%` da população), sendo proibida a extrapolação espacial para os `6` municípios sem estação (`36,88%`). Dados hidrológicos da `ANA/SNIRH HydroWeb` permaneceram no nível `Exercitado` por erro externo (`HTTP 401/404/500`) e estão excluídos do MVP ([ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json)).
6. **Proteção contra reidentificação (`SDC k >= 5` e `Option C`):** na camada Web pública são permitidos apenas os agregados públicos sanitizados (`kw08_5_*_public.*`, `iara_panel_v2_rmb_2017_2026.csv`, matrizes territoriais/robustez agregadas e figuras públicas). Microdados individuais `SIH-RD` e tabelas detalhadas com células `< 5` permanecem restritos ao ambiente local (`git_tracked: false`) ([kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md)).
7. **Separação obrigatória entre achado de dado e evidência epidemiológica:** métricas de reconciliação SIH-RD e ruptura SNIS–SINISA provam integridade estrutural de dados, nunca causalidade sanitária ou climática ([kw08-3-analytical-strategy-and-modeling-report.md](../../knowledge/kw-08/kw08-3-analytical-strategy-and-modeling-report.md)).

---

## 5. Escopo e Não-Objetivos do PD-01

### 5.1 O que o PD-01 entrega
- Definição funcional dos usuários (`ARQ-01..05`), seus trabalhos (`JTBD-01..16`), problemas, oportunidades, riscos de uso indevido e jornadas ponta a ponta (`JRN-01..05`).
- Especificação funcional completa dos `8` módulos + capacidades transversais (`Administração & Operação` + contrato de transparência de `11` campos).
- Arquitetura de informação, padrões de navegação, anatomia de páginas (blueprints estruturais), estados de exceção/indisponibilidade, acessibilidade e responsividade.
- Recorte realista de `MVP`, `Roadmap Evolutivo` condicionado a dados e `Plano de Validação com Usuários Reais`.

### 5.2 Não-Objetivos explícitos do PD-01
- **Não** escolher frameworks frontend, bibliotecas visuais, bancos de dados ou provedores de nuvem.
- **Não** produzir wireframes finais de alta fidelidade, design system visual ou iniciar código frontend.
- **Não** alterar scripts, dados, hashes ou resultados científicos das missões `KW-01` a `KW-08`.
- **Não** fabricar entrevistas, personas fictícias ou supor validações empíricas de usuários não executadas.

---

## 6. Critério de Saída para a Próxima Fase (UX/UI Engineering)

A etapa de **UX/UI Engineering** seguinte estará autorizada a iniciar a partir deste Discovery quando o proprietário do produto revisar [product-discovery-decisions.md](product-discovery-decisions.md), endereçar eventuais itens em aberto (`OPEN-01..07`) — em especial o fornecimento ou dispensa formal de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering` — e aprovar o escopo de `MVP` descrito em [mvp-definition.md](mvp-definition.md), mantendo intactos todos os guardrails científicos e de privacidade aqui estabelecidos.
