# Checklist da Missão PD-07 — Onda 5C: M6 Laboratório Científico, M8 Evidências & Métodos e Fechamento dos 8 Módulos

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este checklist reflete o estado real verificado ao término da **PD-07 (Onda 5C)**. Capacidades de software e contratos só recebem **`Validado`** após execução real e verificação programática posterior à implementação. O walkthrough interno automatizado entre os `8` módulos **não substitui a validação empírica com usuários reais**, que permanece explicitamente classificada como **`Documentado` (pendente)**.

---

## 1. Pré-Condições e Limites de Autorização

- [x] **Leitura integral dos insumos obrigatórios (`PD-05`, `PD-06`, `PD-03` M6/M8, contratos `PD-04`, protocolo `KW-08.4` e resultados `NB2`/`LOO`/`lags`):** rastreabilidade entre resultados exibidos e artefatos de origem verificada antes e durante a implementação. *(Nível: `Documentado`)*
- [x] **Limites de autorização preservados:** zero `git add`, staging (`STAGING_EMPTY=True`), `git commit`, `git push`, deploy externo, zero exposição `Option C` e zero recálculo/alteração de conclusões históricas. *(Nível: `Validado`)*

---

## 2. Entregáveis por Bloco (`A` a `G`)

| Bloco | Escopo | Status | Nível Epistêmico |
| :---: | :--- | :---: | :---: |
| **Contratos + SDC (`Bloco D`)** | Schemas `laboratory.schema.json` e `evidence.schema.json`, `contracts.py`, `sdc_gate.py` (`11` arquivos allowlist) e `bundle_builder.py` (`563.359` B `< 1 MiB`, `APPROVED`) | `[x]` | **`Validado`** |
| **Bloco A (`M6`)** | `M6 — Laboratório Científico` (organização `9` blocos, `58m` vs `64m`, `4` lags + Holm-Bonferroni, `72` `NB2`, `Ljung-Box lag 6/12`, `Cook D 0,9326`, `Nickell-Hurwicz`, `LOO n=8/n=5` + potência `22,1%`, dual) | `[x]` | **`Validado`** |
| **Bloco B (`M8`)** | `M8 — Evidências & Métodos` (matriz separando integridade vs epidemiológica, `4` protocolos `A..D`, glossário `18` termos `>=15`, gerador de citações com lacunas honestas, Ficha `11` campos) | `[x]` | **`Validado`** |
| **Bloco C + E** | Integração bidirecional `M6 <-> M8` e `M1..M8`, `COMP-18` (`ReturnBreadcrumb`), aprofundamento progressivo (`Editorial`/`Analítica`), acessibilidade `WCAG 2.1 AA` e visualização ao vivo (`http://127.0.0.1:5173/`) | `[x]` | **`Validado`** |
| **Bloco F** | Testes automatizados (`test_pd05_sdc_gate_and_bundle.py` `14/14`, `wave5c.test.tsx`, `wave5b.test.tsx`, `app.test.tsx` `10/10`, `KW-04/07/08`, `build` reprodutível bit a bit) | `[x]` | **`Validado`** |
| **Bloco G (Software)** | Fechamento dos `8/8` módulos ativos, walkthrough interno JTBD (`M1..M8`) e relatório `product/implementation/pd07-implementation-report.md` | `[x]` | **`Validado`** |
| **Validação Empírica com Usuários** | Sessões reais moderadas com pesquisadores, gestores e educadores (`product/discovery/user-validation-plan.md`) | `[ ]` *(Pendente externo)* | **`Documentado`** |

---

## 3. Verificações Finais Obrigatórias (Pós-Última Edição)

- [x] **Portão SDC & Bundle Determinístico (`test_pd05_sdc_gate_and_bundle.py`):** `14/14` aprovados (incluindo contratos `M6`/`M8` e testes negativos fail-closed). *(Nível: `Validado`)*
- [x] **Frontend (`npm run typecheck`, `npm test` `M1..M8`, `npm run build` reprodutível):** `tsc --noEmit` sem erros, Vitest `3` arquivos / `10` testes aprovados (`app.test.tsx`, `wave5b.test.tsx`, `wave5c.test.tsx`) e build limpo `2x` bit-a-bit idêntico (`REPRODUCIBLE_BUILD=IDENTICAL`). *(Nível: `Validado`)*
- [x] **Ambiente Navegador Montado (HMR):** servidor Vite ativo em `http://127.0.0.1:5173/` com carregamento de `M1`, `M6` e `M8` verificado no navegador integrado (`HTTP 200`, zero erros de console). *(Nível: `Exercitado` / `Validado`)*
- [x] **Regressão Histórica (`test_kw04_integrity.py`, `test_kw07_orchestrator.py`, `test_kw08_integrity.py`):** todas as suítes executadas após a última edição sem falhas ou regressões. *(Nível: `Validado`)*
- [x] **Higiene e Git (`git diff --check`, staging vazio, histórico intacto):** `git diff --check` limpo, `STAGING_EMPTY=True`, zero arquivos fora do escopo autorizado e zero segredos/identificadores pessoais. *(Nível: `Validado`)*
