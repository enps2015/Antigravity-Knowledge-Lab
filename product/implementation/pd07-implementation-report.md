# PD-07 — Relatório Técnico de Implementação (Onda 5C: M6 Laboratório Científico, M8 Evidências & Métodos e Fechamento dos 8 Módulos)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este relatório documenta exclusivamente os artefatos efetivamente implementados, integrados e verificados na **PD-07 (Onda 5C)**. Nenhuma conclusão científica histórica (`KW-01` a `KW-08`) foi alterada ou recalculada na interface. O walkthrough interno entre os `8` módulos (`M1` a `M8`) e os testes automatizados verificam comportamento de software, navegação e contratos de dados, mas **não substituem a validação empírica com usuários reais**, que permanece explícita como **`Documentado` / pendente**.

---

## 1. Resumo Executivo e Completude dos 8 Módulos

A **PD-07 (Onda 5C)** implementa os dois módulos finais do **IARA Data Hub** — **`M6 — Laboratório Científico`** e **`M8 — Evidências & Métodos`** —, elimina todos os placeholders remanescentes da aplicação e consolida o produto com **todos os 8 módulos ativos (`M1` a `M8`)** sobre uma arquitetura 100% estática regida pelo **Portão SDC (`fail-closed`, `4` barreiras)**.

### Inventário Consolidado de Rotas (`8/8` Módulos Ativos)

| Rota | Módulo | Estágio / Onda | Componente Principal | Nível Epistêmico |
| :--- | :--- | :--- | :--- | :---: |
| `/` (e `/visao-geral`) | `M1` — Visão Geral | Ativo (`Onda 5A`) | `apps/web/src/modules/M1Overview.tsx` | **`Validado`** |
| `/territorio` | `M2` — Inteligência Territorial | Ativo (`Onda 5A` + `E1`) | `apps/web/src/modules/M2Territorial.tsx` | **`Validado`** |
| `/saude` | `M3` — Saúde (`SIH-RD` / `TABNET A00–A09`) | Ativo (`Onda 5B`) | `apps/web/src/modules/M3Health.tsx` | **`Validado`** |
| `/saneamento` | `M4` — Saneamento (`Censo`, `SNIS`, `SINISA`) | Ativo (`Onda 5B`) | `apps/web/src/modules/M4Sanitation.tsx` | **`Validado`** |
| `/clima` | `M5` — Clima (`INMET A201/A202` & `ANA`) | Ativo (`Onda 5B`) | `apps/web/src/modules/M5Climate.tsx` | **`Validado`** |
| `/laboratorio` | `M6` — Laboratório Científico (`NB2` & `LOO`) | Ativo (`Onda 5C`) | `apps/web/src/modules/M6ScientificLab.tsx` | **`Validado`** |
| `/dados-qualidade` | `M7` — Dados & Qualidade | Ativo (`Onda 5A`) | `apps/web/src/modules/M7DataQuality.tsx` | **`Validado`** |
| `/evidencias-metodos` | `M8` — Evidências & Métodos | Ativo (`Onda 5C`) | `apps/web/src/modules/M8EvidenceMethods.tsx` | **`Validado`** |

---

## 2. Arquitetura, Contratos e Portão SDC (`Bloco D`)

### 2.1 Schemas, Validadores e Allowlist
- **Contratos JSON Schema:** criados `packages/iara-contracts/schemas/laboratory.schema.json` e `packages/iara-contracts/schemas/evidence.schema.json`, com documentação atualizada em `packages/iara-contracts/README.md`.
- **Validação Programática (`projects/kw-07/iara_hub/release/contracts.py`):** implementadas `_validate_laboratory_data` e `_validate_evidence_data` integradas a `validate_bundle_contracts`, verificando organização `9` blocos, `4` lags simultâneos (`0..3`) para `58m` e `64m`, grade `NB2` (`72` modelos), `Ljung-Box lag 12`, `Cook D`, `LOO` (`n=8` e `n=5`), potência `22,1%`, separação estrita entre integridade de dados vs evidência epidemiológica, exatamente `4` protocolos (`A..D`), glossário com `>= 15` conceitos e gerador de citações com campos ausentes honestos (`NA`).
- **Allowlist Fail-Closed (`projects/kw-07/iara_hub/release/sdc_gate.py`):** adicionados `"laboratory.json"` e `"evidence.json"` em `DEFAULT_ALLOWLIST_FILES` (agora `11` arquivos aprovados no bundle).

### 2.2 Public Release Bundle (`v1/2026-12-kw08-6`)
Construído de forma offline e determinística por `projects/kw-07/iara_hub/release/bundle_builder.py` (`_build_laboratory_payload` e `_build_evidence_payload`) sob **`sdc_gate_status = "APPROVED"`**:
- **Total de arquivos no bundle:** `11` (`overview.json`, `territorial.json`, `health.json`, `sanitation.json`, `climate.json`, `laboratory.json`, `quality.json`, `evidence.json`, `rmb-8mun.topojson`, `public-manifest.json`, `sdc-gate-report.json`).
- **Tamanho total do bundle:** `563.359` bytes (`~550,2 KiB` — estritamente `< 1 MiB`).
- **Novos payloads Onda 5C:**
  - `laboratory.json`: `146.680` bytes (SHA-256 `b8bc4775c7e29d611c50dec8faf19f1f3d117e0725e5e5db0b8959af402e1f55`).
  - `evidence.json`: `34.787` bytes (SHA-256 `4d291a2d9bb17dfeba548eff631d873ef912653dbedacaa1a0c46424badf326f`).
- **Restrição SDC e Option C:** nenhum artefato individualizado (`Option C`), identificador pessoal, município com célula `1..4` sem mascaramento ou indicador proibido consta nos payloads; tentativas adversariais são bloqueadas por testes negativos em `test_pd05_sdc_gate_and_bundle.py`.

---

## 3. Rastreabilidade Artefato Científico -> Payload -> Tela (`M6` e `M8`)

| Artefato de Origem (`KW-08` / `PD`) | Campo no Bundle (`laboratory.json` / `evidence.json`) | Exibição em Tela (`M6` / `M8`) | Guardrail Científico Preservado |
| :--- | :--- | :--- | :--- |
| `data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv` | `laboratory.lag_analysis` (`58m` + `64m`, lags `0..3`) | `M6` Aba 1 (*Lags 0..3 & Holm-Bonferroni*) — gráfico de barras + tabela | Exibe obrigatoriamente os `4` lags em conjunto com `p_Holm`, sem filtro por lag único |
| `data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv` | `laboratory.nb2_explanatory_models` | `M6` Aba 2 (*Modelos NB2 58m/64m*) — comparativo Poisson vs NB2 | Preserva dispersão Poisson (`7,131`–`12,564` nos `24` modelos; `7,131`–`12,574` na grade `72`) e `p HAC` + `p_Holm >= 0,05` |
| `data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv` & `kw08_5_validation_summary_public.json` | `laboratory.nb2_stability_grid` (`72` submodelos, `70/72 p >= 0,05`) | `M6` Aba 2 (*Grade Completa 72 Modelos*) + filtro por cenário + modo dual | Destaca `IRR [0,9138..1,1349]`, `phi` do modelo dinâmico e aprofundamento `Editorial` (`20` linhas) vs `Analítico` (`72`) |
| `data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv` & `kw08_5_strategy_summary_public.json` | `laboratory.diagnostics_guide` & `top5_influential_months` | `M6` Aba 3 (*Diagnósticos: Ljung-Box & Cook D*) | `Ljung-Box lag 6` (`p = 0,0671`) vs `lag 12` (`p = 0,0168`), `Cook D = 0,9326` em `2023-01` (`hat = 0,4523`), viés de `Nickell-Hurwicz` |
| `data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv` & `kw08_2_robustness_summary.json` | `laboratory.loo_sensitivity` (`6` pares, `n=8`/`n=5`, `22,1%`/`17,9%`) | `M6` Aba 4 (*Sensibilidade LOO*) — alerta de potência **antes** do gráfico | Exibe potência `22,1%` (`n=8`) e `17,9%` (`n=5`), `111` exclusões, `rho` observado e `p_perm >= 0,05` antes da leitura |
| `knowledge/kw-08/kw08-4-iara-scientific-protocol.md` & `kw08-3-belem-explanatory-modeling-audit.md` | `laboratory.scientific_framing` (`9` campos) | `M6` Bloco superior (*Enquadramento Cientifico Separado*) | Separa explicitamente pergunta, hipótese, dados, desenho, método, resultado, diagnósticos, limitações e interpretação |
| `data/kw-08/processed/kw08_3_evidence_review_separated.csv` & `kw08_2_evidence_matrix.csv` | `evidence.evidence_matrix` (`8` itens com `evidence_nature`) | `M8` Aba 1 (*Matriz de Evidências*) + filtro por natureza | Nunca classifica checagem de integridade (`SIH vs TabNet`, `SNIS -> SINISA`) como evidência epidemiológica |
| `knowledge/kw-08/kw08-4-iara-scientific-protocol.md` | `evidence.scientific_protocols` (`4` desenhos `A..D`) | `M8` Aba 2 (*4 Protocolos Científicos A..D*) | Preserva escopo exato dos `4` desenhos e link direto contextual para `M6` |
| `knowledge/kw-08/` & `product/ux-ui/` | `evidence.glossary_terms` (`18` conceitos >= `15`) | `M8` Aba 3 (*Glossário Interativo*) com busca e filtro por categoria | Cobre `IRR`, `p-valor`, `Holm-Bonferroni`, `HAC`, `Ljung-Box`, `Cook's D`, `LOO`, `Nickell-Hurwicz`, `SNIS vs SINISA`, `MUNIC_RES vs MUNIC_MOV`, `SDC k >= 5`, `Option C` e mais |
| `sources/kw-08/metadata-manifest.json` & `evidence_matrix` | `evidence.citation_catalog` | `M8` Aba 4 (*Gerador de Citações*) + cópia para clipboard | Exibe `"Nao disponivel (nao documentado)"` quando URL/ano/identificador não consta em documentação primária (ex.: ANS TabNet) |

---

## 4. Funcionalidades Implementadas (`M6`, `M8`, Shell e Integração)

### 4.1 `M6 — Laboratório Científico` (`apps/web/src/modules/M6ScientificLab.tsx`)
- **Enquadramento Científico Separado (`9` Blocos Auditáveis):** expõe os 9 campos obrigatórios no topo da bancada, com contraste editorial (*o que mostra* vs *o que não prova*) e nota territorial `HEUR-04` quando o filtro global seleciona um dos `6/8` municípios sem série climática em Belém (`A201`).
- **Alternância `58m` vs `64m` & Lags `0..3` com Holm-Bonferroni:** gráfico `ECharts` comparando `Spearman original` vs `Spearman ajustado` simultaneamente nos `4` lags, acompanhado de tabela acessível em texto.
- **Modelos `NB2` & Grade Completa de `72` Modelos:** mostra sobre-dispersão Poisson, comparação `NB2` com erros-padrão `HAC` + `p_Holm`, filtro por cenário na grade de `72` modelos (`70/72` com `p >= 0,05`, `IRR [0,9138..1,1349]`), aplicando aprofundamento progressivo em modo `Editorial` (`20` primeiros submodelos + instrução para `Analítica Completa`).
- **Diagnósticos Estatísticos (`Ljung-Box lag 6/12`, `Cook D`, `Nickell-Hurwicz`):** cards explicativos + gráfico de barras do Top-5 meses influentes liderado por `2023-01` (`Cook D = 0,9326`, `hat = 0,4523`).

> **Errata PD-08 (rastreabilidade):** na auditoria `PD-08`, foram corrigidos neste relatório dois erros de transcrição da PD-07 (`2021-02` -> `2023-01` no pico `Cook D` e `1,39–2,47` -> `7,131–12,564` na dispersão Poisson), conforme [discrepancy-register.md](../audit/discrepancy-register.md) (`D-01` e `D-02`).
- **Sensibilidade `LOO` (`n=8` e `n=5`) + `111` Exclusões:** aviso explícito de baixa potência estatística (`22,1%` em `n=8` e `17,9%` em `n=5`) posicionado **antes** do gráfico interativo para cada par `saneamento x desfecho`.

### 4.2 `M8 — Evidências & Métodos` (`apps/web/src/modules/M8EvidenceMethods.tsx`)
- **Matriz de Evidências Separada (`8` entradas):** permite filtrar separadamente *Integridade dos Dados* (`2`), *Série Temporal Climatológica* (`3`), *Transversal Ecológica* (`1`), *Limitação Espacial* (`1`) e *Bloqueio Externo* (`1`).
- **`4` Protocolos Científicos (`A..D`):** cartões individuais para Desenhos A, B, C e D com desenho estatístico, cobertura, limitação e link direto para o módulo correspondente (`M2`, `M4`, `M6`).
- **Glossário Metodológico Pesquisável (`18` conceitos):** busca em tempo real e filtro por categoria (`Modelagem`, `Inferência & Diagnóstico`, `Sistemas & Governança`), cobrindo integralmente os `15+` conceitos essenciais.
- **Gerador de Citações Honesto:** seleciona fontes oficiais (`SIH-RD`, `TABNET`, `CENSO 2022`, `SNIS`, `SINISA`, `INMET`, `ANA HydroWeb`, `IBGE Malhas v3`, `ANS TabNet`), formata referência `ABNT`/`BibTeX`, permite copiar com feedback visual e marca lacunas documentais explicitamente como não disponíveis.
- **Ficha Universal de Transparência (`11` campos):** acessível em um clique em `M6`, `M8` e por qualquer indicador (`KpiCard`), com link direto `Ver Protocolo em M8` no `TransparencyDrawer.tsx`.

### 4.3 Navegação Global e Integração Bidirecional (`M1`..`M8`)
- `GlobalHeader.tsx` e `App.tsx` ativam todas as `8` rotas sem nenhum `ModulePlaceholder` ativo; rotas desconhecidas redirecionam para `Visão Geral` (`/`).
- Links contextuais preservando `territorio`, `periodo`, `modo` e origem `from` interligam `M1..M8`, incluindo `M6 <-> M8` com `COMP-18` (`ReturnBreadcrumb.tsx`).

---

## 5. Verificação Técnica, Build Reprodutível e Ambiente ao Vivo

### 5.1 Suite Backend & Contratos (`Python / pytest`)
- `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py`: **`14 passed`** (inclui `test_13_wave5c_laboratory_and_evidence_contracts_and_traceability` e `test_14_negative_wave5c_contract_or_evidence_misclassification_blocked`).
- Regressões históricas pós-edição:
  - `projects/kw-07/tests/test_kw07_orchestrator.py`: preservada e aprovada na execução conjunta com `test_pd05_sdc_gate_and_bundle.py`.
  - `projects/kw-04/tests/test_kw04_integrity.py` e `projects/kw-08/tests/test_kw08_integrity.py`: executadas e aprovadas sem regressões após a última edição.

### 5.2 Frontend (`TypeScript`, `Vitest`, `Vite Build`)
- **`npm run typecheck` (`tsc --noEmit`):** zero erros.
- **`npm test` (`vitest run`):** `3` arquivos de teste aprovados (`app.test.tsx` `3/3`, `wave5b.test.tsx` `4/4`, `wave5c.test.tsx` `3/3` — total **`10 passed`**).
- **Build Reprodutível (`rm -rf dist && npm run build` executado `2x`):** comparação `sha256sum` de todos os artefatos gerados retornou **`REPRODUCIBLE_BUILD=IDENTICAL`**.
- **Chunks da Onda 5C em `apps/web/dist/assets/`:**
  - `M6ScientificLab-BD-eu5U0.js`: `22,96 kB` (`gzip: 7,18 kB`, raw `22.979` B)
  - `M8EvidenceMethods-BTExxIkK.js`: `15,37 kB` (`gzip: 4,28 kB`, raw `15.390` B)
  - `index-DK8C-ESG.js` (Shell): `14,78 kB` (`gzip: 5,56 kB`, raw `14.789` B)
  - `echarts-core-OmWRh-cM.js`: `594,04 kB` (`gzip: 200,41 kB`) — carregado sob demanda apenas fora do bundle inicial de boot.

### 5.3 Walkthrough Interno JTBD (Software) vs. Validação Empírica com Usuários
- **Walkthrough interno automatizado (`wave5c.test.tsx`):** percorreu sequencialmente `M1 -> M2 -> M3 -> M4 -> M5 -> M6 -> M7 -> M8` e o retorno `M8 -> M6` preservando `territorio=1501402` (Belém), `periodo=2025`, `modo=analitico`, verificando `ReturnBreadcrumb` e garantindo zero links para arquivos `Option C` (`.dbc` / `sih_rd_pa_rmb`). *(Nível: **`Validado`** enquanto teste de integração de software)*
- **Inspeção visual ao vivo via navegador (`http://127.0.0.1:5173/`):** servidor Vite HMR montado em daemon local e verificado no navegador integrado para `M1`, `M6` e `M8` com zero erros de console, zero exceções de página e zero falhas HTTP (`200 OK`).
- **Pendência explícita de validação com usuários reais:** testes empíricos moderados com pesquisadores, gestores públicos e educadores previstos em `product/discovery/user-validation-plan.md` permanecem no nível **`Documentado` (pendente)** e não foram reivindicados como concluídos.

---

## 6. Limites de Escopo, Segurança e Conformidade Git
- Nenhum arquivo `Option C` versionado ou linkado; nenhuma conclusão `KW-01`–`KW-08` modificada.
- Sem identificadores pessoais, hostnames ou caminhos absolutos pessoais nos artefatos gravados.
- Nenhuma operação de `git add`, staging, `git commit`, `git push` ou deploy externo executada.
