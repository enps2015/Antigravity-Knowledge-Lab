# Checklist da Missão PD-08 — Auditoria Integrada de Produto, Científica, Segurança e Prontidão

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Checklist atualizado continuamente ao longo da execução da **PD-08**. Nenhum artefato é classificado como **`Validado`** sem inspeção direta e verificação programática após a última alteração. Testes automatizados não são tratados como validação com usuários reais.

---

## 1. Pré-Condições e Limites de Autorização

- [x] **Inspeção primária de `KW-08` (`scripts/`, `processed/`, `knowledge/`), `projects/kw-07/iara_hub/release/` e `apps/web/`:** `11` discrepâncias reais identificadas (`D-01` a `D-11`) sem alteração de resultados científicos históricos `KW-01`–`KW-08`. *(Nível: **`Validado`**)*
- [x] **Limites de autorização respeitados:** zero `git add`, staging (`STAGING_EMPTY=True`), `git commit`, `git push` e deploy externo. *(Nível: **`Validado`** após verificação pós-edição)*

---

## 2. Blocos da Auditoria (`A` a `G`)

| Frente / Bloco | Escopo Verificado & Ações | Status | Nível Epistêmico / Risco |
| :--- | :--- | :---: | :---: |
| **Bloco A — Funcional (`M1..M8`)** | Todos os `8` módulos inspecionados em `1280x800` e `390x844`; fluxos `M1->M8` e retorno `M8<->M6`; correções **`D-10`** e **`D-11`** validadas no navegador real (`HTTP 200`, `0` erros) | `[x]` | **`Validado`** / `Baixo` |
| **Bloco B — Científica (`B1..B7`)** | Auditoria direta dos scripts `KW-08.2/.3/.4` e reexecução independente (`NB2 58m/64m`, `70/72`, `Cook D 2023-01`, `Ljung-Box 6/12`, potência Monte Carlo `22,1%/17,9%` + ressalva `n=5` exata, `LOO 111`, `Holm-Bonferroni`); corrigidos **`D-01`**, **`D-02`** e **`D-06`** | `[x]` | **`Validado`** *(com ressalvas explícitas)* / `Baixo–Médio` |
| **Bloco C — Epidemiológica** | Verificação dos `12` guardrails diretamente nas telas `M1..M8`; corrigido **`D-08`** (`M1`, `M2`, `M4`) | `[x]` | **`Validado`** / `Baixo` |
| **Bloco D — Privacidade & SDC** | Revisão Local -> Dist (`33` arquivos, `0` `.map`, `0` PII); corrigidos **`D-03`** e **`D-04`** + teste fail-closed `test_15`; cabeçalhos HTTP de deploy marcados como dependência externa (`P0-2`) | `[x]` | **`Validado`** *(fronteira local)* / `Baixo` *(dados)*, `Médio` *(host)* |
| **Bloco E — Performance & A11y** | Build limpo `2x` bit-a-bit idêntico (`953.539` B total, `~61,9 kB` shell gzip, `echarts-core` diferido), contraste `WCAG 2.1 AA` (`6,70:1..17,85:1`), `D-05`/`D-07`/`D-11` corrigidos | `[x]` | **`Validado`** *(técnico)* / `Médio` *(leitor de tela pendente)* |
| **Bloco F — Suítes de Testes** | Execução e crítica honesta de `KW-04`, `KW-07`, `KW-08`, `PD-05..08`, `Vitest`, `TypeScript` e `vite build` | `[x]` | **`Validado`** |
| **Bloco G — Homologação Real** | Protocolo objetivo `ARQ-01..04` (`P0-1`, `P0-3`); **nenhum teste empírico simulado** | `[x]` | **`Documentado`** *(pendente execução externa)* / `Médio` |

---

## 3. Entregáveis Obrigatórios (`product/audit/` e `evaluations/pd-08/`)

- [x] `product/audit/integrated-product-audit.md`
- [x] `product/audit/scientific-statistical-audit.md`
- [x] `product/audit/epidemiological-methodological-audit.md`
- [x] `product/audit/security-privacy-audit.md`
- [x] `product/audit/performance-accessibility-audit.md`
- [x] `product/audit/test-coverage-audit.md`
- [x] `product/audit/homologation-readiness.md`
- [x] `product/audit/discrepancy-register.md` (`D-01` a `D-11`)
- [x] `product/audit/remediation-plan.md`
- [x] `product/audit/pd08-decisions.md`
- [x] `evaluations/pd-08/checklist-pd08.md` (atualizado após todas as correções)

---

## 4. Verificações Finais Obrigatórias (Executadas Após Última Edição)

- [x] `KW-07` + `PD-05/06/07/08`: `test_kw07_orchestrator.py` + `test_pd05_sdc_gate_and_bundle.py` (`25 passed`, incluindo `test_15`).
- [x] `KW-04` (`test_kw04_integrity.py`, `12 passed`) e `KW-08` (`test_kw08_integrity.py`, `7 passed`).
- [x] Frontend (`apps/web`): `npm run typecheck` (`0` erros), `npm test` (`3` arquivos / `10 passed`) e `npm run build` limpo.
- [x] Privacidade e Higiene (`product/audit/`, `evaluations/pd-08/`, `apps/web/public/`, `apps/web/dist/`): `0` caminhos pessoais, `0` nomes pessoais/hostnames, `0` `.map`, `0` referências nominais a `Option C`.
- [x] Git: `git diff --check` limpo e `STAGING_EMPTY=True`.
