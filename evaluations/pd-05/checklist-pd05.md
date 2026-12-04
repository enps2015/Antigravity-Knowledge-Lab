# Checklist da Missão PD-05 — Onda 5A: Technical Foundation & First Vertical Slice

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este checklist foi atualizado continuamente ao longo da execução da **PD-05 (Onda 5A)**. Nenhuma capacidade foi classificada como **`Validado`** sem execução real e verificação programática após a implementação. Os módulos `M3`, `M4`, `M5`, `M6` e `M8` permanecem em estágio de rota preparada e documentação (`Documentado`), fora do escopo funcional da Onda 5A.

---

## 1. Pré-Condições, Leitura e Limites (§2 e §12)

- [x] **Leitura integral dos artefatos `PD-04`, `PD-01..PD-03` e `KW-08`:** contratos, ADRs, Portão SDC, manifesto e fluxos inspecionados antes do código. *(Nível: `Documentado`)*
- [x] **Limites de autorização preservados:** zero `git add`, staging, commit, push, deploy externo ou modificação de dados/resultados científicos históricos `KW-08`. *(Nível: `Validado` via estado Git)*

---

## 2. Entregáveis por Bloco (`A` a `H`)

| Bloco | Escopo | Status | Nível Epistêmico |
| :---: | :--- | :---: | :---: |
| **Contratos** | Schemas JSON + documentação em `packages/iara-contracts/` (`11` campos + `{ value, state }`) | `[x]` | `Validado` |
| **Bloco A** | Fundação técnica frontend (`apps/web/`: TypeScript + React + Vite + ECharts SVG + rotas `8` módulos) | `[x]` | `Validado` |
| **Bloco B** | Portão SDC automatizado em `4` barreiras (`projects/kw-07/iara_hub/release/sdc_gate.py`) + `9` testes negativos & positivos | `[x]` | `Validado` |
| **Bloco C** | Geração determinística do `Public Release Bundle` (`bundle_builder.py`, `< 1 MiB`, `SHA-256`) | `[x]` | `Validado` |
| **Bloco D** | Shell Web e Design System v1 (`COMP-01..18`, `EST-01..10`, Dual `Editorial/Analítica`, `WCAG 2.1 AA`) | `[x]` | `Validado` |
| **Bloco E** | `M1` — Visão Geral com dados reais `KW-08.6` e estados explícitos (`PARTIAL_PERIOD`, `UNAVAILABLE_SOURCE`, `MISSING_STRUCTURAL`) | `[x]` | `Validado` |
| **Bloco F** | `M2` — Inteligência Territorial (`4` cenários `A–D`, `SINISA n=5` sem `0%`, `TopoJSON` esquemático proporcional, sem ranking único) | `[x]` | `Validado` |
| **Bloco G** | `M7` — Dados & Qualidade (núcleo Cobertura `8×10`, Taxonomia vs `21` zeros reais e Status Portão SDC sem expor `Option C`) | `[x]` | `Validado` |
| **Bloco H** | Testes integrados (`KW-08 -> Bundle -> UI`), `npm run build` reprodutível (`12` arquivos), `KW-04/08` verdes e relatório `PD-05` | `[x]` | `Validado` |
| **Rotas Futuras (`M3..M6, M8`)** | Rotas `/saude`, `/saneamento`, `/clima`, `/laboratorio`, `/evidencias-metodos` com placeholders honestos (`Onda 5B/5C`) | `[x]` | `Documentado` |

---

## 3. Verificações Finais Obrigatórias (§13)

- [x] **Portão SDC (`pytest`: teste positivo + `9` testes negativos):** `10/10` aprovados em `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py`, bloqueando `k < 5`, reconstrução `99,57%` de `930`, supressão complementar insuficiente, arquivo `Option C`, arquivo fora de allowlist, campo faltante na Ficha, `0` mascarando ausência, erro de schema e vazamento de privacidade. *(Nível: `Validado`)*
- [x] **Bundle Público Determinístico (`2x` hashes idênticos, `< 1 MiB`, `0` `Option C`):** `total_bundle_bytes = 133.872` (`under_1mb_limit = true`), `sdc_gate_status = "APPROVED"` e hashes `SHA-256` idênticos em duas execuções independentes. *(Nível: `Validado`)*
- [x] **Frontend (`npm run typecheck`, `npm test`, `npm run build` reprodutível):** `tsc --noEmit` sem erros, `vitest run` (`3/3`) consumindo `apps/web/public/data/` em `M1 -> M2 -> M7` + `/saude`, e `dist/` (`12` arquivos) com `BUILD_REPRODUCIBLE = True`. *(Nível: `Validado`)*
- [x] **Regressão Histórica (`test_kw04_integrity.py`, `test_kw07_orchestrator.py`, `test_kw08_integrity.py`):** todas as suítes reexecutadas após a última alteração desta missão (com ajuste documentado de `node_modules` em `test_kw04_integrity.py`). *(Nível: `Validado`)*
- [x] **Higiene e Git (`git diff --check`, staging vazio, histórico intacto):** `git diff --check` limpo, zero staging (`git diff --cached` vazio) e resultados científicos históricos preservados integralmente. *(Nível: `Validado`)*
