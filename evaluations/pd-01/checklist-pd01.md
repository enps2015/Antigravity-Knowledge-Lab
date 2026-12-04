# Checklist da Missão PD-01 — IARA Data Hub | Product Discovery Integral

> **Governança:** Alinhado a [AGENTS.md](../../AGENTS.md) e à estrutura de acompanhamento das missões em `evaluations/`. Nenhuma entrevista com usuário real foi fabricada; hipóteses comportamentais permanecem marcadas como **`Hipótese — pendente validação empírica`**.

---

## 1. Inspeção Prévia e Preservação do Acervo (§2 e §9)

- [x] **Inspeção de documentos existentes:** revisados [AGENTS.md](../../AGENTS.md), [README.md](../../README.md), [adr-0001-lab-architecture.md](../../docs/adr-0001-lab-architecture.md), [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md), [projects/kw-07/README.md](../../projects/kw-07/README.md) e os relatórios de fechamento, protocolo e SDC da `KW-08` (`kw08-1` a `kw08-final-closure-report.md`). *(Nível: `Documentado`)*
- [x] **Verificação da lacuna de entrada:** busca completa no workspace confirmou que **`Product Brief v1.0`** e **`Plano Diretor UX/UI Engineering`** não constam no repositório; lacuna registrada explicitamente sem fabricação em [product-discovery-charter.md](../../product/discovery/product-discovery-charter.md) e [product-discovery-decisions.md](../../product/discovery/product-discovery-decisions.md) (`OPEN-01`). *(Nível: `Validado` no workspace)*
- [x] **Preservação científica e histórica:** zero alterações nos scripts, dados, resultados e commits de `KW-01` a `KW-08`, mantendo intactas as duas pendências documentais pós-commit da `KW-08`. *(Nível: `Validado` via Git)*

---

## 2. Entregáveis Produzidos em `product/discovery/` (§8)

- [x] `1.` [product-discovery-charter.md](../../product/discovery/product-discovery-charter.md) — Missão, decisões pré-aprovadas, lacuna `Brief/Plano`, guardrails e não-objetivos *(Nível: `Documentado`)*
- [x] `2.` [user-segments-and-archetypes.md](../../product/discovery/user-segments-and-archetypes.md) — `5` arquétipos funcionais (`ARQ-01..05`), sem personas fictícias inventadas *(Nível: `Documentado` / hipóteses marcadas)*
- [x] `3.` [jobs-to-be-done.md](../../product/discovery/jobs-to-be-done.md) — `16` JTBDs (`JTBD-01..16`) cobrindo as `6` questões-exemplo, auditoria metodológica e operação híbrida/SDC *(Nível: `Documentado`)*
- [x] `4.` [problem-opportunity-map.md](../../product/discovery/problem-opportunity-map.md) — Separação `Fato vs Inferência vs Hipótese`, `PROB-01..10`, `OPP-01..14`, `RUI-01..08` e lacunas para pesquisa real *(Nível: `Documentado`)*
- [x] `5.` [user-journeys.md](../../product/discovery/user-journeys.md) — `5` jornadas ponta a ponta (`JRN-01..05`) com os `7` blocos obrigatórios *(Nível: `Documentado`)*
- [x] `6.` [functional-requirements.md](../../product/discovery/functional-requirements.md) — Contrato transversal `RF-TR-01..11` (`11` campos), especificação completa dos `8` módulos (`11` subseções cada) e `Adm/Operação` (`RF-T-01..08`) *(Nível: `Documentado`)*
- [x] `7.` [information-architecture.md](../../product/discovery/information-architecture.md) — AI, navegação, triangulação Território ↔ Ciência ↔ Evidência, blueprint estrutural, `8` estados de ausência/SDC, `WCAG 2.1 AA` e responsividade sem telas finais *(Nível: `Documentado`)*
- [x] `8.` [mvp-definition.md](../../product/discovery/mvp-definition.md) — MVP (`Must/Should/Won't-Have`), exclusão explícita de `ANA`, predição, ranking único e microdados na Web, critérios de entrada/saída *(Nível: `Documentado`)*
- [x] `9.` [product-roadmap.md](../../product/discovery/product-roadmap.md) — Matriz de priorização (`V/I/VT/E/R/D`), `3` horizontes baseados em gates empíricos e matriz de riscos *(Nível: `Documentado`)*
- [x] `10.` [user-validation-plan.md](../../product/discovery/user-validation-plan.md) — `HIP-01..10`, recrutamento, roteiros não indutivos, `4` tarefas de conceito e critérios de sucesso sem resultados fabricados *(Nível: `Documentado`; execução com usuários reais: `Não Validado — pendente pesquisa`)*
- [x] `11.` [product-discovery-decisions.md](../../product/discovery/product-discovery-decisions.md) — `DEC-PD01-01..12`, questões abertas `OPEN-01..07` para o PO e rastreabilidade `PD-01 <-> KW-01..08` *(Nível: `Documentado`)*

---

## 3. Verificações Estruturais, Higiene e Governança Git (§9)

- [x] **Verificação automatizada de links relativos, UTF-8, LF/EOF e privacidade (`test_kw04_integrity.py`):** **`12/12 passed`** validando todos os `12` novos arquivos `.md` quanto a links relativos, encoding, ausência de trailing whitespace, EOF LF e privacidade. *(Nível: `Validado`)*
- [x] **Verificação de integridade e não regressão `KW-08` (`test_kw08_integrity.py`):** **`7/7 passed`** confirmando manifestos, SDC `k >= 5` e reprodutibilidade em clone limpo intactos. *(Nível: `Validado`)*
- [x] **Conferência de escopo e estado Git (`git status --short`, `git diff --check`, `git diff --cached`):** zero staging, zero commit, zero push, `git diff --check` limpo e preservação integral das `2` pendências documentais pós-commit `KW-08` (`M evaluations/kw-08/checklist-kw08.md` e `?? knowledge/kw-08/kw08-7-commit-and-closure-report.md`). *(Nível: `Validado`)*
- [ ] **Execução empírica da pesquisa com usuários (`user-validation-plan.md`):** pendente aprovação e agendamento junto ao proprietário do produto (`OPEN-06`).
- [ ] **Commit local `PD-01`:** pendente revisão e autorização explícita do responsável pelo laboratório.
