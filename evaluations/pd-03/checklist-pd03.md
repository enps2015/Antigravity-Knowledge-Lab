# Checklist da Missão PD-03 — UX Refinement, Full Wireflows and Visual Design

> **Governança:** Alinhado a [AGENTS.md](../../AGENTS.md) e construído sobre [PD-01](../pd-01/checklist-pd01.md) e [PD-02](../pd-02/checklist-pd02.md). Este checklist é atualizado progressivamente durante a execução integrada da **PD-03**. Avaliação heurística e walkthroughs internos (`Exercitado` sobre especificações) permanecem estritamente separados de validação empírica com usuários reais (`Não Validado — pendente autorização`).

---

## 1. Inspeção Prévia, Preservação e Restrições (§1 e §8)

- [x] **Fontes obrigatórias inspecionadas e preservadas:** `product/discovery/`, `product/ux-ui/` (`PD-02`), `evaluations/pd-01/`, `evaluations/pd-02/` e documentação científica `KW-08` (`kw08-1..kw08-7`), mantendo integralmente decisões anteriores e pendências Git. *(Nível: `Documentado`)*
- [x] **Dados públicos sanitizados verificados:** uso exclusivo de agregados públicos `KW-08.5`/`KW-08.6` (`SDC k >= 5`) e painéis versionados (`Censo 2022`, `SINISA 2024`, `INMET`, `kw08_5_*_public.*`), sem valores fictícios e sem células `< 5` suprimidas. *(Nível: `Validado` nos CSV/JSON originais)*
- [x] **Restrições invioláveis:** zero backend, zero seleção prematura de framework/banco/provedor, zero alteração científica `KW-01..KW-08`, zero participantes inventados e identidade visual mantida como proposta v1 sujeita a avaliação. *(Nível: `Documentado`)*

---

## 2. Entregáveis em `product/ux-ui/` (§7)

- [x] `1.` [full-module-wireflows.md](../../product/ux-ui/full-module-wireflows.md) — Wireflows completos para `M3`, `M4`, `M5` e `M8` integrados aos `4` wireflows existentes (`M1`, `M2`, `M6`, `M7`)
- [x] `2.` [heuristic-evaluation.md](../../product/ux-ui/heuristic-evaluation.md) — Revisão heurística sistemática (`8` módulos × `8` dimensões), catálogo `HEUR-01..14`, severidades e correções
- [x] `3.` [visual-direction.md](../../product/ux-ui/visual-direction.md) — Direção visual v1 (paleta científica/tecnológica, tipografia, visualizações, incerteza/ausência, desktop/tablet/mobile; não definitiva)
- [x] `4.` [design-system-v1.md](../../product/ux-ui/design-system-v1.md) — Tokens semânticos v1 e catálogo de componentes `COMP-01..18` incorporando correções heurísticas
- [x] `5.` [prototype-specifications.md](../../product/ux-ui/prototype-specifications.md) — Especificações de alta fidelidade para as `4` telas prioritárias (`M1`, `M2`, `M6`, `M7`) com payloads reais públicos e integração `M3/M4/M5/M8`
- [x] `6.` [ux-validation-results.md](../../product/ux-ui/ux-validation-results.md) — Walkthroughs internos `JTBD-01..16`, dry-run dos `4` testes conceituais e prontidão do kit real (sem participantes inventados)
- [x] `7.` [ux-ui-decisions-pd03.md](../../product/ux-ui/ux-ui-decisions-pd03.md) — Decisões reversíveis `DEC-PD03-*`, pendências `OPEN-PD03-*` e rastreabilidade `KW-08 <-> PD-01 <-> PD-02 <-> PD-03`

---

## 3. Verificações Estruturais e Governança Git (§8)

- [x] **Verificação automatizada de higiene, links relativos e privacidade (`test_kw04_integrity.py`):** **`12/12 passed`** validando todo o repositório e os `8` artefatos da `PD-03` (`UTF-8`, `LF`, EOF único, zero trailing whitespace, zero links quebrados e privacidade). *(Nível: `Validado`)*
- [x] **Verificação de integridade e não regressão `KW-08` (`test_kw08_integrity.py`):** **`7/7 passed`** confirmando manifestos, `SDC k >= 5` e reprodutibilidade em clone limpo intactos. *(Nível: `Validado`)*
- [x] **Conferência de estado Git (`git diff --check`, `git diff --cached`, `git status --short`):** zero staging, zero commit, zero push, `git diff --check` limpo e preservação integral do histórico e pendências anteriores (`KW-08`, `PD-01`, `PD-02`). *(Nível: `Validado`)*
- [ ] **Avaliação empírica com usuários reais (`concept-validation-kit.md`):** pendente autorização formal de recrutamento e campo (`OPEN-PD03-02`).
- [ ] **Commit local `PD-03`:** pendente revisão e autorização explícita do responsável pelo laboratório.
