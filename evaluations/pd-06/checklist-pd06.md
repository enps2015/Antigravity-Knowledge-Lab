# Checklist da Missão PD-06 — Onda 5B: Health, Sanitation, Climate & Wave 5A Improvements

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este checklist foi atualizado continuamente ao longo da execução da **PD-06 (Onda 5B)**. Nenhuma capacidade foi classificada como **`Validado`** sem execução real e verificação programática após a implementação. Os módulos `M6` (`/laboratorio`) e `M8` (`/evidencias-metodos`) permanecem como rotas planejadas (**`Documentado`**) para a Onda 5C.

---

## 1. Pré-Condições e Limites de Autorização

- [x] **Leitura integral dos insumos obrigatórios (`PD-05`, `PD-03` M3/M4/M5, contratos `PD-04/05`, dados públicos `KW-08.5/08.6`, módulos `M1/M2/M7`):** referências e esquemas reais verificados antes da implementação. *(Nível: `Documentado`)*
- [x] **Limites de autorização preservados:** zero `git add`, staging, commit, push, deploy externo ou alteração de resultados científicos históricos `KW-01..KW-08`. *(Nível: `Validado` via estado Git)*

---

## 2. Entregáveis por Bloco (`A` a `F`)

| Bloco | Escopo | Status | Nível Epistêmico |
| :---: | :--- | :---: | :---: |
| **E1** | Geometria municipal oficial IBGE (API Malhas v3, `8/8` RMB, validação geométrica, proveniência/licença, `TopoJSON 1.0`) | `[x]` | `Validado` |
| **Contratos + SDC** | Schemas `health`, `sanitation`, `climate` (`packages/iara-contracts/`), `bundle_builder.py` e Portão SDC `4` barreiras (`381.289` B, `APPROVED`) | `[x]` | `Validado` |
| **E2** | Otimização modular `echarts/core` (`1.034,94 kB` → `594,04 kB`) + `echartsMapCore` + `React.lazy` por módulo (`vite.config.ts`) e build reprodutível (`28` arquivos) | `[x]` | `Validado` |
| **Bloco D** | Integração entre módulos (`territorio`, `periodo` compatível, `modo` dual, `ReturnBreadcrumb`, navegação `M1..M5, M7`) | `[x]` | `Validado` |
| **Bloco A** | `M3 — Saúde` (`MUNIC_RES` vs `MUNIC_MOV`, ponte `2.425 = 2.248 + 177`, `CID-10 A00–A09` SDC, idade/sexo, zeros reais `46`/`59`, lag `DT_INTER`, guardrails) | `[x]` | `Validado` |
| **Bloco B** | `M4 — Saneamento` (`Censo 2022` vs `SINISA 2024`, água/esgoto/tratamento/perdas, separação `SNIS | SINISA`, `3` `GM 2024 = Não`, De-Para ACERTAR, ausência investimentos `MISSING_STRUCTURAL`) | `[x]` | `Validado` |
| **Bloco C** | `M5 — Clima` (`A201`/`A202` `>= 80%`, `6/8` `MISSING_NO_STATION` bloqueando extrapolação, mapa cobertura real, referências externas PA, `ANA/SNIRH` `EXTERNAL_UNAVAILABLE`) | `[x]` | `Validado` |
| **Bloco F** | Testes automatizados (`22` pytest + `7` Vitest integrados + `KW-04` `12` + `KW-08` `7`) & Relatório `PD-06` | `[x]` | `Validado` |
| **Rotas Futuras (`M6, M8`)** | Placeholders honestos `/laboratorio` e `/evidencias-metodos` (`Onda 5C`) sem fabricação de dados | `[x]` | `Documentado` |

---

## 3. Verificações Finais Obrigatórias

- [x] **Portão SDC & Bundle Determinístico (`test_pd05_sdc_gate_and_bundle.py`):** `12/12` aprovados (`10` da PD-05 + testes positivos e negativos de `M3`, `M4`, `M5` e geometria IBGE `8/8`), com bundle `APPROVED` (`381.289` B `< 1 MiB`). *(Nível: `Validado`)*
- [x] **Frontend (`npm run typecheck`, `npm test`, `npm run build` otimizado e reprodutível):** `tsc --noEmit` (`0` erros), `vitest run` (`7/7` passando entre `app.test.tsx` e `wave5b.test.tsx`) e rebuild limpo com `BUILD_REPRODUCIBLE = True` (`28` arquivos em `dist/`). *(Nível: `Validado`)*
- [x] **Regressão Histórica (`test_kw04_integrity.py`, `test_kw07_orchestrator.py`, `test_kw08_integrity.py`):** `12/12` `KW-04`, `10/10` `KW-07` e `7/7` `KW-08` aprovados após a última edição. *(Nível: `Validado`)*
- [x] **Higiene e Git (`git diff --check`, staging vazio, histórico intacto):** conferência final sem pendências de formato, caminhos pessoais ou staging indevido. *(Nível: `Validado`)*
