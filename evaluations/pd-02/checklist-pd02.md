# Checklist da Missão PD-02 — UX/UI Architecture, Wireflows & Concept Validation

> **Governança:** Alinhado a [AGENTS.md](../../AGENTS.md) e construído sobre a linha de base de [PD-01](../../evaluations/pd-01/checklist-pd01.md). Este checklist é atualizado progressivamente durante a execução integrada da **PD-02**. Nenhuma entrevista foi fabricada nem foi recrutado participante real.

---

## 1. Consolidação da Linha de Base e Restrições (§1, §2 e §8)

- [x] **Fontes obrigatórias inspecionadas e preservadas:** todos os `11` documentos de `product/discovery/` e [checklist-pd01.md](../pd-01/checklist-pd01.md), sem alterar `KW-01..KW-08` nem `PD-01`. *(Nível: `Documentado`)*
- [x] **Decisões de produto preservadas:** público misto (`ARQ-01..04` + `ARQ-05`), implantação híbrida (`Lab Local + Web`), identidade científica/tecnológica/editorial, `8` módulos + transversal, Ficha Universal de `11` campos e experiência dual (`Editorial Guiada` + `Analítica Completa`). *(Nível: `Documentado`)*
- [x] **Proveniência e lacuna histórica formalizadas:** ausência de `Product Brief v1.0` e `Plano Diretor UX/UI` no workspace registrada explicitamente sem fabricação. *(Nível: `Documentado`)*
- [x] **Restrições técnicas respeitadas:** zero escolha de framework/banco/provedor, zero implementação frontend e zero identidade visual definitiva antes da validação. *(Nível: `Documentado`)*

---

## 2. Entregáveis em `product/ux-ui/` (§7)

- [x] `1.` [ux-ui-architecture.md](../../product/ux-ui/ux-ui-architecture.md) — Arquitetura UX/UI, linha de base, hierarquia visual, camada dual e Ficha de Transparência
- [x] `2.` [navigation-model.md](../../product/ux-ui/navigation-model.md) — Navegação global/contextual, rotas conceituais, persistência territorial e trilhas
- [x] `3.` [master-screen-specifications.md](../../product/ux-ui/master-screen-specifications.md) — Especificação das `4` Telas-Mestras (`M1`, `M2`, `M6`, `M7`) + fluxos funcionais dos outros `4` módulos (`M3`, `M4`, `M5`, `M8`)
- [x] `4.` [wireflows.md](../../product/ux-ui/wireflows.md) — `4` Wireflows de baixa fidelidade (`M1`, `M2`, `M6`, `M7`) com todos os `9` blocos obrigatórios
- [x] `5.` [design-system-foundation.md](../../product/ux-ui/design-system-foundation.md) — Proposta inicial (não definitiva) de tokens, tipografia, espaçamento, grid, cores/contraste e componentes científicos (`COMP-01..16`)
- [x] `6.` [interaction-and-state-model.md](../../product/ux-ui/interaction-and-state-model.md) — Padrões de interação e catálogo completo de estados (`EST-01..10`)
- [x] `7.` [accessibility-and-responsive-guidelines.md](../../product/ux-ui/accessibility-and-responsive-guidelines.md) — Diretrizes `WCAG 2.1 AA`, layout responsivo por breakpoint e coerência híbrida Local ↔ Web
- [x] `8.` [concept-validation-kit.md](../../product/ux-ui/concept-validation-kit.md) — Kit para `4` testes de conceito, roteiros não indutivos, tarefas, rubrica e registro de hipóteses sem participantes inventados
- [x] `9.` [ux-ui-decisions.md](../../product/ux-ui/ux-ui-decisions.md) — Decisões operacionais `DEC-PD02-*`, pendências `OPEN-UX-*` e rastreabilidade `PD-01 <-> PD-02 <-> KW-08`

---

## 3. Verificações Estruturais e Governança Git (§8)

- [x] **Verificação automatizada de higiene, links relativos e privacidade (`test_kw04_integrity.py`):** **`12/12 passed`** sobre todo o repositório, incluindo todos os `10` arquivos da `PD-02` (`UTF-8`, `LF`, EOF único, zero trailing whitespace, zero links quebrados e privacidade). *(Nível: `Validado`)*
- [x] **Verificação de integridade e não regressão `KW-08` (`test_kw08_integrity.py`):** **`7/7 passed`** confirmando manifestos, `SDC k >= 5` e reprodutibilidade em clone limpo intactos. *(Nível: `Validado`)*
- [x] **Conferência de estado Git (`git diff --check`, `git diff --cached`, `git status --short`):** zero staging, zero commit, zero push, `git diff --check` limpo e preservação integral das pendências documentais anteriores (`KW-08` e `PD-01`). *(Nível: `Validado`)*
- [ ] **Execução real da validação de conceito com usuários:** pendente aprovação e recrutamento autorizado (`OPEN-UX-02`).
- [ ] **Commit local `PD-02`:** pendente revisão e autorização explícita do responsável pelo laboratório.
