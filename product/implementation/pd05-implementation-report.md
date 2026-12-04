# PD-05 — Relatório Técnico de Implementação (Onda 5A: Technical Foundation & First Vertical Slice)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este relatório descreve exclusivamente os artefatos efetivamente criados e verificados na **Onda 5A (PD-05)**. Nenhuma capacidade foi promovida a **`Validado`** sem execução real e verificação programática observada; rotas planejadas para ondas futuras (`M3`, `M4`, `M5`, `M6` e `M8`) permanecem explicitamente em nível **`Documentado`**.

---

## 1. Resumo Executivo

A **PD-05 (Onda 5A)** concluiu o primeiro incremento vertical ponta a ponta do **IARA Data Hub** conforme a arquitetura definida na **PD-04**:

`Dados locais validados (KW-04 / KW-08.6)` → `Contratos JSON Schema` → `Portão SDC (4 barreiras, fail-closed)` → `Public Release Bundle determinístico (< 1 MiB)` → `Shell Web + Design System v1 + M1, M2 e núcleo M7`.

Principais resultados verificados objetivamente:

- **Arquitetura 100% estática (`ADR-001`):** frontend React/TypeScript/Vite sem servidor próprio, banco transacional ou leitura dinâmica de arquivos `Option C`.
- **Contratos formais (`packages/iara-contracts/`):** `5` JSON Schemas publicados para envelope analítico, Ficha de Transparência em `11` campos e payloads `overview`, `territorial` e `quality`, garantindo estados explícitos (`{ value, state }`).
- **Portão SDC automatizado em 4 barreiras (`projects/kw-07/iara_hub/release/sdc_gate.py`):** aprovado no bundle real (`status = "APPROVED"`) e verificado com `10` casos em `pytest` (`1` determinismo completo + `9` testes negativos fail-closed, incluindo reconstrução cruzada `99,57%` de `930`).
- **Public Release Bundle determinístico (`apps/web/public/data/v1/2026-12-kw08-6/`):** `133.872` bytes totais (`~130,7 KiB`, abaixo do limite de `1 MiB`), hashes `SHA-256` bit-a-bit idênticos em duas execuções independentes e zero exposição de arquivos `Option C`.
- **Frontend funcional e acessível (`apps/web/`):** Shell Web com alternância dual (`Editorial Guiada` / `Analítica Completa`), Ficha de Transparência em `11` campos (`COMP-09`), gráficos SVG acessíveis em Apache ECharts com texturas `decal` + tabelas alternativas (`COMP-08`) e módulos `M1`, `M2` e `M7` operacionais com dados reais da `KW-08.6`.
- **Build estático reprodutível:** `npm run typecheck`, `vitest run` (`3/3`) e duas execuções limpas de `npm run build` produziram os mesmos `12` arquivos finais em `apps/web/dist/` com `BUILD_REPRODUCIBLE = True`.

---

## 2. Inventário de Artefatos Criados e Modificados

| Domínio | Arquivos / Diretórios Principais | Papel na Onda 5A | Nível Epistêmico |
| :--- | :--- | :--- | :---: |
| **Contratos JSON** | `packages/iara-contracts/README.md`, `packages/iara-contracts/schemas/{envelope,overview,territorial,quality,transparency-card}.schema.json` | Schema formal do envelope analítico, estados tipados e Ficha de Transparência (`11` campos) | **`Validado`** |
| **Release & Portão SDC** | `projects/kw-07/iara_hub/release/{__init__,contracts,sdc_gate,bundle_builder}.py`, `projects/kw-07/iara_hub/cli.py` | Validador de contratos, Portão SDC `4` barreiras, gerador determinístico do bundle e subcomandos CLI `build-release` / `sdc-gate` | **`Validado`** |
| **Testes SDC / Bundle** | `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` | `1` teste de determinismo + `9` testes negativos fail-closed do Portão SDC | **`Validado`** |
| **Release Bundle Publicado** | `apps/web/public/data/latest-release.json`, `apps/web/public/data/v1/2026-12-kw08-6/{overview.json,territorial.json,quality.json,rmb-8mun.topojson,public-manifest.json,sdc-gate-report.json}` | Agregados públicos derivados dos datasets `KW-08.6` / `KW-04`, prontos para consumo estático | **`Validado`** |
| **Fundação Web & Design System v1** | `apps/web/{package.json,package-lock.json,tsconfig.json,vite.config.ts,vitest.config.ts,index.html,README.md,.gitignore}`, `apps/web/src/styles/{tokens.css,global.css}` | Projeto Vite/React/TS, tokens visuais `WCAG 2.1 AA`, tipografia tabular e layout editorial de alto contraste | **`Validado`** |
| **Shell Web & Componentes** | `apps/web/src/context/AppContext.tsx`, `apps/web/src/services/bundleClient.ts`, `apps/web/src/types/contracts.ts`, `apps/web/src/components/{AccessibleChart,ConsolidatedAlerts,EditorialContrastBox,GlobalHeader,KpiCard,ModulePlaceholder,ReturnBreadcrumb,StateBadge,TerritorialMap,TransparencyDrawer}.tsx` | Estado global (`território`, `modo dual`, `drawer`, `origem`), leitor de bundle, gráficos acessíveis ECharts SVG + `decal` e componentes de UI | **`Validado`** |
| **Módulos Funcionais & Rotas** | `apps/web/src/modules/{M1Overview,M2Territorial,M7DataQuality}.tsx`, `apps/web/src/App.tsx`, `apps/web/src/main.tsx` | `M1` (`/`), `M2` (`/territorio`), `M7` (`/dados-qualidade`) e rotas honestas `Onda 5B/5C` para `M3..M6` e `M8` | **`Validado`** (`M1,M2,M7`) / **`Documentado`** (`M3..M6,M8`) |
| **Teste Integrado Frontend** | `apps/web/src/__tests__/app.test.tsx`, `apps/web/src/test/setup.ts` | Teste real de ponta a ponta consumindo `apps/web/public/data/` no `M1 -> M2 -> M7` + rota planejada `/saude` | **`Validado`** |
| **Compatibilidade Histórica KW-04** | `projects/kw-04/tests/test_kw04_integrity.py` (`+2` linhas) | Exclusão cirúrgica de `node_modules` da varredura recursiva de higiene (mantendo 100% da varredura em `apps/web/src/`, `apps/web/public/data/` e `package-lock.json`) | **`Validado`** |
| **Documentação e Checklist PD-05** | `product/implementation/pd05-implementation-report.md`, `evaluations/pd-05/checklist-pd05.md` | Registro rastreável da implementação, evidências e lacunas | **`Validado`** |

---

## 3. Portão SDC em 4 Barreiras (`fail-closed`) e Testes Negativos

Implementado em [sdc_gate.py](../../projects/kw-07/iara_hub/release/sdc_gate.py) e exercitado via [test_pd05_sdc_gate_and_bundle.py](../../projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py):

1. **`B1_primary_suppression`:** bloqueia qualquer contagem clínica não nula `< k_min` (`k = 5`).
2. **`B2_complementary_suppression`:** bloqueia somas/subtotais que permitam recuperar célula suprimida única por subtração direta (`total - restante < k_min`).
3. **`B3_cross_reconstruction`:** bloqueia reconstrução cruzada percentual × denominador (como `99,57%` de `930` revelando complementar `= 4`), além de detectar textualmente vetores conhecidos da `KW-08.6` (`99.57` / `99,57`, `mov_fora_rmb =`, `Ananindeua (4)`).
4. **`B4_residual_allowlist_schema_privacy`:** verifica estritamente:
   - allowlist de arquivos públicos (`overview.json`, `territorial.json`, `quality.json`, `rmb-8mun.topojson`, `public-manifest.json`, `sdc-gate-report.json`);
   - bloqueio de nomes `Option C` (SIH-RD individualizados e derivados pré-sanitização);
   - ausência de colunas individuais proibidas (`n_aih`, `cpf`, `cns`, `nome_pac`, `dt_nasc`, `dt_inter + dt_saida`);
   - integridade contra os JSON Schemas (`packages/iara-contracts/schemas/`) e presença dos `11` campos da Ficha de Transparência;
   - regra inviolável contra coerção de ausência em `0` (`MISSING_*` não pode carregar `value = 0`);
   - varredura de privacidade (caminhos pessoais, usuário OS, hostname, e-mails, tokens).

O relatório emitido inclui explicitamente o aviso epistêmico obrigatório: `k >= 5` atua como limiar mínimo operacional de divulgação segura, e não como garantia matemática absoluta de anonimização.

---

## 4. Public Release Bundle Determinístico e Proveniência dos Dados

O subcomando `build-release` em [cli.py](../../projects/kw-07/iara_hub/cli.py) orquestra `build_public_release_bundle(...)` em [bundle_builder.py](../../projects/kw-07/iara_hub/release/bundle_builder.py), gerando o artefato completo em diretório temporário, validando-o integralmente pelo Portão SDC antes da publicação atômica em `apps/web/public/data/v1/2026-12-kw08-6/`:

| Arquivo Público | Tamanho (bytes) | `SHA-256` | Fontes Primárias Consumidas (`KW-08` / `KW-04`) |
| :--- | :---: | :--- | :--- |
| `overview.json` | `46.476` | `743b078ad64253489e91fa5a3463b9b944051f1b36d63bf1512329c5bfd39d09` | `iara_panel_v2_rmb_2017_2026.csv`, `kw08_3_territorial_vulnerability_matrix.csv`, `kw08_coverage_matrix.csv`, `kw08_2_robustness_summary.json`, `kw08_5_strategy_summary_public.json` |
| `territorial.json` | `19.300` | `e77de11089f995a8d18f93cb4f837b11fc0d95425e07ffa368c2a16f80d0f481` | `kw08_3_territorial_vulnerability_matrix.csv`, `kw08_3_prioritization_scenarios.csv`, `kw08_4_territorial_sensitivity_matrix.csv`, `sinisa_2024_rmb_consolidado.csv`, `rmb_territorio_reconciliacao.csv` |
| `quality.json` | `57.522` | `dcc60ef7536c2b75f99dba797a3e89baa70690824b46b41b53160747d4749428` | `iara_panel_v2_rmb_2017_2026.csv`, `kw08_2_missing_data_taxonomy.csv`, `kw08_2_municipal_matrix_wide_metadata.json`, `kw08_5_disclosure_control_log.json`, `kw08_coverage_matrix.csv`, manifesto `KW-08` |
| `rmb-8mun.topojson` | `8.250` | `40b6ddb14c652a06f3c69579166fa8402fc414f7eba9177d4459d7e550f46182` | `RMB_SEDES` (`collect_inmet_ana.py`) + `area_km2_2022` (`rmb_territorio_reconciliacao.csv`) |
| `public-manifest.json` | `802` | `6cb5e308edb7d926bba9b07484441a75dd350307ccbcb8398944dd2cb5d1e45c` | Metadados consolidados da release (`total_data_bytes = 131.548`, `under_1mb_limit = true`) |
| `sdc-gate-report.json` | `1.522` | `80d77d13db047f043ab87014c182e23ed688fa47f8da4a3e35f2c20dd7070ca3` | Saída das `4` barreiras (`status = "APPROVED"`) |
| **`latest-release.json`** | `267` | `ea29feb4cb272dd15bc2499c7766d67fd9f902a6401993a8b9ae53ecf1d1e8ac` | Ponteiro de versão estável (`total_bundle_bytes = 133.872`) |

### Nota sobre a Geometria Territorial (`rmb-8mun.topojson`)

Como não existem shapefiles/GeoJSON poligonais oficiais do IBGE armazenados localmente no repositório — e chamadas externas de download são vedadas sem autorização explícita — `bundle_builder.py` gera uma **geometria TopoJSON 1.0 esquemática proporcional**, centrada nas coordenadas oficiais das sedes municipais (`RMB_SEDES`) com área proporcional à área territorial oficial `area_km2_2022` de cada município da RMB (`rmb_territorio_reconciliacao.csv`). Essa condição é explicitada no próprio campo `note` da topologia, nos contratos e no cabeçalho de `M2 — Inteligência Territorial`, permitindo substituição futura por malha poligonal oficial do IBGE sem alterar contratos ou componentes.

---

## 5. Shell Web, Design System v1 e Módulos Implementados (`M1`, `M2`, `M7`)

- **Shell Web e Design System v1:**
  - Tokens CSS semânticos (`apps/web/src/styles/tokens.css`), tipografia com números tabulares (`tabular-nums`), contraste `WCAG 2.1 AA`, `skip-link`, foco visível (`focus-visible`) e navegação por teclado entre as 8 rotas previstas (`M1`..`M8`).
  - Modo dual persistente em `AppContext.tsx`: **Editorial Guiada** (síntese interpretativa e quadros de contraste) e **Analítica Completa** (colunas técnicas completas, códigos SINISA/CNES/IBGE e controles avançados).
  - Filtro territorial global (`RMB — Todos os 8 municípios` ou município individual `cod_ibge_7`) preservado entre módulos, somado ao breadcrumb contextual `ReturnBreadcrumb` (`COMP-18`) para retorno ao contexto de origem (`M2 <-> M7`).
  - `TransparencyDrawer` (`COMP-09`): painel retrátil com exatamente os `11` campos obrigatórios de proveniência metodológica por módulo/dataset.
  - `AccessibleChart` (`COMP-08`): wrapper sobre **Apache ECharts** renderizando em `SVG` com texturas `decal` habilitadas para daltônicos/impressão, atributos `aria` e botão imediato de alternância para tabela acessível.
- **`M1 — Visão Geral` (`/`):**
  - KPIs executivos com badges tipados (`PARTIAL_PERIOD` em `2026*`, `UNAVAILABLE_SOURCE` em ANA/SNIRH), equação explícita de reconciliação (`2.370 = 2.248 RMB + 122 não residentes com AIH A00-A09`), quadro editorial `Água vs Esgoto (Censo 2022)` (`COMP-13`), série anual `2017–2026*` respeitando lacunas estruturais (`pop_ibge = MISSING_STRUCTURAL` em `2023–2026*` sem converter em `0`) e cards de acesso às demais frentes.
- **`M2 — Inteligência Territorial` (`/territorio`):**
  - Os `4` cenários analíticos acoplados (`Cenário A — Déficit Sanitário (Censo 2022)`, `Cenário B — Pressão Epidemiológica (SIH-RD)`, `Cenário C — Vulnerabilidade Combinada (KW-08.3)` e `Cenário D — Lacunas Informacionais`) exibidos lado a lado com proibição explícita de ranking único universal (`Proibido ranking unico`).
  - Mapa `TopoJSON` esquemático proporcional + tabela municipal completa (`Município`, `Censo Água %`, `Censo Esgoto %`, `SIH A00-A09`, `SINISA IES0001`).
  - Subamostra `SINISA 2024` (`n=5` respondentes + `3` declarações negativas em Benevides, Santa Bárbara do Pará e Santa Izabel do Pará exibidas explicitamente como `MISSING_DECLARATION_NEG` / `EXCLUIDO_IES0001_AUSENTE`, nunca como `0%`), acompanhada de link contextual direto para auditoria no `M7`.
- **`M7 — Dados & Qualidade` (`/dados-qualidade`):**
  - **Matriz de Cobertura `8×10` (`80` células):** 8 municípios × 10 famílias de indicadores KW-08, diferenciando cobertura válida, parcial, lacuna declarada e ausência de fonte.
  - **Taxonomia de Ausências vs Zeros Reais:** expõe os `221` eventos ausentes/excluídos classificados por causa metodológica separadamente das `21` células com zero epidemiológico/climático real (`ZERO_REAL`).
  - **Portão SDC & `Option C`:** demonstra o parecer `APPROVED` das `4` barreiras (`0` vazamentos cruzados, `0` células `<5` reconstruíveis) e resume quantitativamente os `34` arquivos locais `Option C` (`72.257.161` bytes) com `public_download_allowed = false` e zero links ou caminhos clicáveis para microdados ou `.dbc`.
- **Rotas Planejadas (`M3`, `M4`, `M5`, `M6`, `M8`):**
  - Implementadas via `ModulePlaceholder.tsx` nas rotas `/saude`, `/saneamento`, `/clima`, `/laboratorio` e `/evidencias-metodos`, apresentando o escopo oficial das Ondas **5B** e **5C** sem fabricar dados ou métricas provisórias.

---

## 6. Ajuste Cirúrgico em `test_kw04_integrity.py`

A instalação das dependências NPM do frontend criou `apps/web/node_modules/` (devidamente ignorado pelo `.gitignore` raiz). O teste histórico [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) varre recursivamente arquivos `.md`, `.py`, `.json`, `.toml`, `.lock` e `.csv` do repositório a partir da raiz para auditoria de privacidade e fim de linha (`EOF`/espaços à direita), já excluindo `.git` e `.venv`. Sem filtrar `node_modules`, essa varredura inspecionava pacotes de terceiros externos ao código autoral.

Em estrito alinhamento com a regra explícita do próprio arquivo (que já prevê atualização da exclusão ao incorporar novos diretórios de dependências não versionadas), foram adicionadas **2 linhas cirúrgicas** (`and "node_modules" not in p.parts` nas linhas `154` e `424`). **Todos os artefatos autorais da PD-05** (`apps/web/src/`, `apps/web/public/data/`, `apps/web/package.json`, `apps/web/package-lock.json`, `packages/`, `projects/kw-07/`, `product/`, `evaluations/`) **continuam integralmente submetidos à varredura de privacidade e integridade da KW-04**.

---

## 7. Verificação, Reprodutibilidade e Lacunas Conhecidas

### Evidências Executadas (após a última edição de código e checklist)

- **`KW-07 + PD-05 SDC Gate & Bundle` (`pytest`):** `20 passed` (`10` testes históricos `KW-07` + `10` testes `PD-05` positivos e negativos).
- **Frontend (`apps/web/`):** `npm run typecheck` (`0` erros), `npm test` (`3/3` testes integrados passando sobre o bundle real gerado), `npm run build` limpo e reprodutível (`12` arquivos em `dist/`, `BUILD_REPRODUCIBLE = True` entre builds consecutivos).
- **Regressão Histórica `KW-04` e `KW-08`:** `test_kw04_integrity.py` (`12 passed`) e `test_kw08_integrity.py` verdes após as alterações finais.
- **Higiene Git:** `git diff --check` sem apontamentos, staging vazio (`git diff --cached` vazio), zero alterações nos resultados históricos `KW-01..KW-08`.

### Limitações e Próximos Passos (Ondas 5B e 5C)

1. **Mapa Esquemático vs Malha Oficial IBGE:** `rmb-8mun.topojson` usa polígonos proporcionais centrados nas sedes municipais em vez de divisas oficiais municipais do IBGE (pendente futura obtenção autorizada da malha poligonal oficial).
2. **Tamanho do Chunk Apache ECharts:** o build de produção gera alerta padrão do Vite para `echarts` (`1.034,94 kB` minificado / `343,43 kB` gzip); otimização via *code-splitting* por módulo pode ser endereçada nas ondas 5B/5C sem impacto funcional atual.
3. **Módulos Futuros (`Documentado`):** `M3 Saúde`, `M4 Saneamento`, `M5 Clima` (`Onda 5B`) e `M6 Laboratório Científico`, `M8 Evidências & Métodos` (`Onda 5C`) ainda não foram implementados funcionalmente nem submetidos a validação empírica com usuários.
