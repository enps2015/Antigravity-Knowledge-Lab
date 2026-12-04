# PD-06 — Relatório Técnico de Implementação (Onda 5B: M3 Saúde, M4 Saneamento, M5 Clima & Melhorias 5A)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este relatório documenta exclusivamente os artefatos efetivamente implementados, integrados e verificados na **PD-06 (Onda 5B)**. Nenhum módulo futuro (`M6` e `M8` — Onda 5C) foi promovido a `Validado`, e os limites metodológicos das fontes reais foram preservados integralmente sem extrapolação causal ou preenchimento artificial de lacunas.

---

## 1. Implementações Realizadas e Inventário Atualizado

A **PD-06** estende a fundação da **Onda 5A (PD-05)** mantendo arquitetura 100% estática sobre o **Public Release Bundle** validado pelo **Portão SDC (`fail-closed`, `4` barreiras)**, elevando os módulos ativos de `3` para `6` (`M1`, `M2`, `M3`, `M4`, `M5` e `M7`) e executando as duas melhorias técnicas (`E1` e `E2`).

### 1.1 Novos Artefatos e Atualizações

| Categoria | Arquivos Criados / Atualizados | Finalidade | Nível Epistêmico |
| :--- | :--- | :--- | :---: |
| **Geometria Oficial IBGE (`E1`)** | `projects/kw-07/iara_hub/release/fetch_ibge_geometry.py`, `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson`, `sources/pd-06/ibge_malhas_v3_provenance.json` | Aquisição, validação geométrica (`8/8` polígonos fechados na RMB) e registro formal de proveniência/licença IBGE Malhas v3 | **`Validado`** |
| **Contratos JSON Schema** | `packages/iara-contracts/schemas/{health,sanitation,climate}.schema.json`, `packages/iara-contracts/README.md`, `projects/kw-07/iara_hub/release/contracts.py` | Contratos formais e asserções programáticas para `M3`, `M4` e `M5` preservando tipagem `{ value, state }` | **`Validado`** |
| **Portão SDC & Bundle Builder** | `projects/kw-07/iara_hub/release/sdc_gate.py`, `projects/kw-07/iara_hub/release/bundle_builder.py`, `apps/web/public/data/v1/2026-12-kw08-6/{health,sanitation,climate}.json`, `rmb-8mun.topojson`, `public-manifest.json`, `sdc-gate-report.json`, `latest-release.json` | Allowlist atualizada, geração offline determinística de `health.json`, `sanitation.json`, `climate.json` e conversão da malha IBGE em `TopoJSON 1.0` sob `status = "APPROVED"` (`381.289` bytes totais) | **`Validado`** |
| **Otimização ECharts & Shell (`E2` & `Bloco D`)** | `apps/web/src/components/{echartsCore,echartsMapCore,ClimateCoverageMap,ReturnBreadcrumb,GlobalHeader}.tsx`, `apps/web/src/context/AppContext.tsx`, `apps/web/src/types/contracts.ts`, `apps/web/src/services/bundleClient.ts`, `apps/web/src/App.tsx`, `apps/web/vite.config.ts` | Importação modular `echarts/core`, separação de `MapChart` sob demanda, `React.lazy` por módulo, filtro temporal compartilhado (`periodo`) e retorno contextual estendido | **`Validado`** |
| **Módulos Onda 5B (`Blocos A–C`)** | `apps/web/src/modules/{M3Health,M4Sanitation,M5Climate}.tsx`, links em `{M1Overview,M2Territorial}.tsx` | Implementação funcional completa de `M3` Saúde, `M4` Saneamento e `M5` Clima integrada ao Shell | **`Validado`** |
| **Testes Automatizados (`Bloco F`)** | `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py`, `apps/web/src/__tests__/app.test.tsx`, `apps/web/src/__tests__/wave5b.test.tsx` | Verificação de contratos `M3–M5`, malha oficial IBGE `8/8`, testes negativos fail-closed SDC e fluxos UI integrados | **`Validado`** |
| **Documentação e Checklist** | `product/implementation/pd06-implementation-report.md`, `evaluations/pd-06/checklist-pd06.md` | Registro rastreável da implementação, benchmarks e evidências | **`Validado`** |

### 1.2 Inventário Atualizado de Rotas (`8` Módulos)

| Rota | Módulo | Estágio / Onda | Nível Epistêmico |
| :--- | :--- | :--- | :---: |
| `/` (e `/visao-geral`) | `M1` — Visão Geral | Ativo (`Onda 5A`) | **`Validado`** |
| `/territorio` | `M2` — Inteligência Territorial | Ativo (`Onda 5A` + malha oficial IBGE `E1`) | **`Validado`** |
| `/saude` | `M3` — Saúde (`SIH-RD` / `TABNET A00–A09`) | Ativo (`Onda 5B`) | **`Validado`** |
| `/saneamento` | `M4` — Saneamento (`Censo`, `SNIS`, `SINISA`) | Ativo (`Onda 5B`) | **`Validado`** |
| `/clima` | `M5` — Clima (`INMET A201/A202` & `ANA`) | Ativo (`Onda 5B`) | **`Validado`** |
| `/laboratorio` | `M6` — Laboratório Científico | Placeholder honesto (`Onda 5C`) | **`Documentado`** |
| `/dados-qualidade` | `M7` — Dados & Qualidade | Ativo (`Onda 5A`) | **`Validado`** |
| `/evidencias-metodos` | `M8` — Evidências & Métodos | Placeholder honesto (`Onda 5C`) | **`Documentado`** |

---

## 2. Funcionalidades por Módulo e Integração (`Blocos A–D`)

### 2.1 `M3 — Saúde` (`apps/web/src/modules/M3Health.tsx`)
- **Ponte Pública e Perspectivas `MUNIC_RES` vs `MUNIC_MOV`:** expõe a reconciliação `2.425` registros (`2.248` residentes RMB = `1.318` em `2025` + `930` em `2026*` parcial; `2.204` na RMB + `44` fora da RMB) somada a `177` não residentes atendidos na RMB (`Belém 118`, `Castanhal 44`, `Barcarena 6`, `Marituba + Ananindeua 9` reagrupados sob `SDC k >= 5`).
- **Série Anual e Supressão Municipal `SDC`:** aplica supressão primária (`0 < n < 5`) e complementar no par `Benevides` / `Santa Bárbara do Pará` nas contagens municipais anuais (`SUPPRESSED_SDC`), mantendo zeros locais reais como `ZERO_REAL` e marcando `2023` sem população IBGE (`MISSING_STRUCTURAL`).
- **Perfil Clínico e Subgrupos CID-10 `A00–A09`:** exibe `A09` (`80,65%` em 2025; `76,77%` em 2026*), `A08`, `A04` e `Outros_A00_A03_A05_A07` sob `SDC k >= 5` (`pct_urgencia` suprimido em todos os subgrupos; óbitos `< 5` suprimidos em `A08`/`A04`/`Outros`), além de faixa etária (`52,73%` `<5 anos` em 2025; `48,28%` em 2026*), sexo, caráter de atendimento (`2025`: `99,47%` urgência vs `0,53%` eletivo; `2026*`: `>99% [Suprimido SDC]`), zeros reais de permanência (`DIAS_PERM == 0`: `46` em 2025 e `59` em 2026*), óbitos hospitalares (`23` / `15`) e repasses `VAL_TOT`.
- **Competência Mensal & Lag `DT_INTER`:** mostra a série `2025-01` a `2026-09*` e as `188` AIHs ocorridas no último trimestre de 2024 processadas em 2025 (`92,55%` até lag de 3 meses; `7,45%` em 1–2 meses).

### 2.2 `M4 — Saneamento` (`apps/web/src/modules/M4Sanitation.tsx`)
- **Cobertura Multieixo (`Censo 2022` vs `SINISA 2024`):** consolida para os 8 municípios abastecimento de água (`Censo 2022`, `IAG0001`, `IAG0002`), perdas na distribuição (`IAG2013`), coleta de esgoto (`Censo 2022`, `IES0001`) e tratamento de esgoto (`IES2003`, `IES2004`), alertando contra a leitura equivocada de `IES2004 = 100%` quando a coleta é residual (ex.: Castanhal `IES0001 = 0,72%`).
- **Separação Física `SNIS | SINISA`:** a aba *Séries Temporais* renderiza dois gráficos e duas tabelas fisicamente isolados — `Regime 1 — SNIS (2017–2022)` e `Regime 2 — SINISA (2023–2024)` + faixa `2025–2026*` não publicada (`MISSING_STRUCTURAL`) — impedindo qualquer concatenação entre `IN056` e `IES0001`.
- **Declarações Negativas `GM 2024 = Não` e De-Para ACERTAR:** preserva `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` como `MISSING_DECLARATION_NEG` (nunca `0%`), exibindo ao lado os percentuais domiciliares reais do Censo 2022 (`7,17%`, `2,93%`, `8,09%` em esgoto ligado; `31,98%`, `6,66%`, `48,83%` em fossas rudimentares) e as 7 equivalências oficiais SNSA.
- **Investimentos Financeiros:** registra explicitamente em `investments_availability` o estado `MISSING_STRUCTURAL` (`available: false`), informando que dados financeiros/investimentos (`FN`/`DFN`) não constam nos datasets validados `KW-04`/`KW-08`.

### 2.3 `M5 — Clima` (`apps/web/src/modules/M5Climate.tsx` & `ClimateCoverageMap.tsx`)
- **Bloqueio Imediato nos `6/8` Municípios Sem Estação:** ao selecionar `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará` ou `Barcarena` no filtro global, o módulo bloqueia séries climáticas locais com `StateBadge MISSING_NO_STATION` ("extrapolação espacial proibida"), exibindo apenas distância geométrica às estações `A201`/`A202`.
- **Mapa Real de Cobertura + Estações `A201` (Belém) e `A202` (Castanhal):** utiliza a malha oficial do IBGE para destacar somente os `2/8` municípios cobertos (`63,12%` da pop.), apresentando séries `2017–2026*` (`2026*` Jan–Out parcial), corte mínimo `>= 80%` de completude horária (`A202` abaixo de `80%` em `2021–2023`; exclusões mensais `2022-06` e `2025-12` em `A201`) e as `16` anomalias térmicas `< 15 °C` filtradas em `A201/2020`.
- **Referências Externas PA & Hidrologia `ANA/SNIRH`:** marca estações externas (`A227` Soure, `A213` Tomé-Açu, `A236` Cametá etc.) como não aplicáveis à RMB e converte `0,0%` de completude (`A227` `2026*`, `A236` `2025`/`2026*`) em `MISSING_COLLECTION_FAIL` (jamais `0 mm` de chuva); apresenta a sonda `ANA/SNIRH` como `EXTERNAL_UNAVAILABLE` (nível **`Exercitado`**, `usable_data_obtained = false`).

### 2.4 Integração Entre Módulos (`Bloco D`)
- **Contexto Compartilhado na URL:** `AppContext.tsx` e `GlobalHeader.tsx` sincronizam `territorio`, `periodo` compatível (`2017-2026`, `2025`, `2026_PARCIAL`), `modo` dual (`Editorial Guiada` / `Analítica Completa`) e origem `from`, suportados pelo `ReturnBreadcrumb.tsx` em `M1`, `M2`, `M3`, `M4`, `M5` e `M7`.

---

## 3. Fontes Reais e Limitações Científicas Preservadas

- **Fontes consumidas por `bundle_builder.py`:** `iara_panel_v2_rmb_2017_2026.csv`, `kw08_5_sih_epi_characterization_public.csv`, `kw08_5_sih_cid10_subgroups_public.csv`, `kw08_5_sih_rd_reconciliation_bridge_public.csv`, `kw08_5_sih_2024_in_2025_lag_summary_public.csv`, `kw08_5_exploratory_stats_public.json`, `kw08_5_validation_summary_public.json`, `sinisa_2024_rmb_consolidado.csv`, `kw08_1_snis_sinisa_comparability_matrix.csv`, `climate_completeness_a201_a202.csv`, `inmet_pa_rmb_cobertura_distancias.csv`, `ana_availability_probe.json`, `rmb_territorio_reconciliacao.csv` e `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson`.
- **Zero exposição `Option C`:** nenhum arquivo bruto (`.dbc`, INMET horário, microdados individuais SIH-RD ou derivados com células `<5`) entra no bundle público (`381.289` bytes totais em `9` arquivos, todos aprovados pelo Portão SDC).
- **Guardrails mantidos intactos:** `AIH != pessoa única != incidência`; `A09` inespecífico não comprova transmissão hídrica; `MORTE == 1` não equivale a letalidade; `VAL_TOT` não mede custo econômico; `2026*` parcial isolado; separação física `SNIS | SINISA`; ausência institucional `GM 2024 = Não` distinta de `0%`; ausência de extrapolação meteorológica; ausência de causalidade ou previsão climática.

---

## 4. Melhorias Técnicas da Onda 5A (`Bloco E`)

### 4.1 `E1` — Geometria Municipal Oficial do IBGE (`8/8`)
- **Fonte, Escala e Licença:** API de Malhas Territoriais v3 do IBGE (`https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{cod_ibge_7}?formato=application/vnd.geo+json&qualidade=intermediaria`), resolução `intermediaria`, CRS `EPSG:4326`, sob licença de **Dados Abertos do IBGE / Decreto nº 8.777/2016** (captura registrada em `sources/pd-06/ibge_malhas_v3_provenance.json` em `2026-12-04T02:44:09+00:00`).
- **Validação e Armazenamento Offline:** os `8` municípios da RMB foram validados (`Polygon` com anéis fechados, entre `37` vértices em Marituba e `91` em Belém, integralmente contidos no bounding box da RMB). O GeoJSON consolidado (`39.669` bytes, SHA-256 `f4cd213e4a077c1ffc077d1a7c5a099bb2abb7f7044dd4f2b2604d67e800139f`) é versionado localmente em `sources/pd-06/` e convertido offline para `rmb-8mun.topojson` (`29.839` bytes), garantindo builds e testes 100% reprodutíveis sem rede.

### 4.2 `E2` — Otimização Modular do Apache ECharts e Code-Splitting
- **Estratégia Adotada:** substituição da importação monolítica `echarts` por importação tree-shakeable em `echartsCore.ts` (`echarts/core`, `BarChart`, `LineChart`, `ScatterChart`, `AriaComponent`, `GridComponent`, `LegendComponent`, `MarkAreaComponent`, `MarkLineComponent`, `TooltipComponent`, `SVGRenderer`), segregação de `MapChart` + `VisualMapComponent` em `echartsMapCore.ts` (carregado apenas por `M2` e `M5`), carregamento preguiçoso (`React.lazy`) por rota em `App.tsx` e ajuste de `manualChunks` em `vite.config.ts`. Todos os recursos de acessibilidade (`SVGRenderer`, `aria`, texturas `decal` e tabelas alternativas) foram preservados integralmente.
- **Comparativo Medido (`apps/web/dist/assets/`):**

| Artefato de Build | Antes (`PD-05`, bruto / gzip) | Depois (`PD-06`, bruto / gzip) | Variação |
| :--- | :---: | :---: | :--- |
| Chunk principal ECharts (`echarts` → `echarts-core`) | `1.034,94 kB` / `343,43 kB` | `594,04 kB` (`594.702 B`) / `200,41 kB` | **−42,6% bruto / −41,6% gzip** |
| Chunk de Mapas ECharts (`echarts-map`, lazy `M2`/`M5`) | Embutido no chunk único | `35,25 kB` (`35.253 B`) / `11,72 kB` | Carregado apenas em rotas com mapa |
| Entrada JS inicial (`index`) + `vendor-react` | `212,82 kB` / `67,07 kB` (bundle único) | `16,41 kB` (`index`, `6,25 kB` gzip) + `164,52 kB` (`vendor-react`, `53,52 kB` gzip) | Entrada da aplicação isolada por rota |
| Chunks individuais de módulos (`React.lazy`) | Incluídos no `index` único | `M1` `8,09 kB` \| `M7` `8,97 kB` \| `M2` `13,43 kB` \| `M4` `17,16 kB` \| `M5` `18,59 kB` \| `M3` `19,36 kB` | Carregamento sob demanda |

---

## 5. Testes Executados, Reprodutibilidade, Riscos e Próxima Fase

- **Resultados verificados após a última edição:**
  - `pytest` (`test_kw07_orchestrator.py` + `test_pd05_sdc_gate_and_bundle.py`): `22 passed` (`10` históricos `KW-07` + `12` `PD-05/PD-06` cobrindo geometria oficial `8/8`, contratos `M3–M5` e bloqueio negativo fail-closed).
  - Frontend (`apps/web/`): `npm run typecheck` (`0` erros), `npm test` (`7/7` passando entre `app.test.tsx` e `wave5b.test.tsx`), `npm run build` limpo e reprodutível (`DIST_FILES = 28`, `BUILD_REPRODUCIBLE = True`).
  - Regressão Histórica: `test_kw04_integrity.py` (`12 passed`) e `test_kw08_integrity.py` (`7 passed`) íntegros.
  - Governança Git: `git diff --check` limpo, staging vazio (`STAGING_EMPTY = True`) e histórico `KW-01..KW-08` intacto.
- **Pendências e riscos abertos:**
  1. **Ausência de Dados Financeiros de Saneamento (`M4`):** indicadores de receitas/investimentos (`FN`/`DFN`) não foram ingeridos na base histórica e permanecem marcados como `MISSING_STRUCTURAL`.
  2. **Escopo `Onda 5C` (`Documentado`):** `M6 — Laboratório Científico` e `M8 — Evidências & Métodos` permanecem como placeholders aguardando implementação, assim como validação empírica com usuários reais.
  3. **Aviso de tamanho residual do Vite (`594 kB` em `echarts-core`):** apesar da queda de `42,6%` com importação modular (`200,41 kB` gzip), o pacote `echarts/core + Bar/Line/Scatter + Grid/Tooltip/Aria` ultrapassa marginalmente o alerta padrão de `500 kB` minificados do Rollup sem prejudicar *code-splitting* por rota nem estabilidade.
- **Próxima fase recomendada:** **Onda 5C** — implementação de `M6` (Laboratório Científico: modelos Belém `58m` vs `64m`, `4` lags com Holm-Bonferroni, `Ljung-Box lag 12`, `Cook D` e análise `LOO n=8`) e `M8` (Evidências & Métodos: matriz separada, protocolo dos `4` desenhos, glossário completo e exportador multiperfil com carimbo epistêmico).
