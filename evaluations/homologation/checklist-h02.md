# Checklist da Missão H-02 — Homologação Empírica do IARA Data Hub (`RC-H01`)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Cada atividade abaixo é classificada explicitamente como **`DISPONÍVEL`**, **`DOCUMENTADO`**, **`EXERCITADO`**, **`VALIDADO`** ou **`PENDENTE`**. Nenhum resultado empírico, participante, consentimento ou teste com leitor de tela foi simulado ou inventado.

---

## Bloco 1 — Auditoria Final do Congelamento `RC-H01`

- [x] **Inspeção Git (`main`, `HEAD = f03302ff5c9bdbbe25f4c662dc432acda6034c58`, `STAGING_EMPTY=True`, `0` commits/push/deploy):** **`VALIDADO`**
- [x] **Identificação de alterações locais não commitadas (`3` rastreados modificados + `12` novos frentes `apps/`, `packages/`, `product/`, etc.):** **`VALIDADO`**
- [x] **Manifesto SHA-256 integral (`product/homologation/rc-h01-manifest.md` — `136` arquivos únicos em `8` categorias + exclusões justificadas):** **`VALIDADO`**
- [x] **Verificação 1-para-1 entre bundle (`apps/web/public/data/` `12` arquivos), build (`apps/web/dist/data/` `12` arquivos + `21` assets, `0` `.map`) e `SDC APPROVED` (`0` `Option C`):** **`VALIDADO`**
- [x] **Procedimento executável de integridade pré e pós-sessão (`rc-h01-manifest.md` §5):** **`EXERCITADO`** / **`VALIDADO`**

## Bloco 2 — Gestão Operacional dos Participantes (`ARQ-01`..`ARQ-04`)

- [x] `product/homologation/recruitment-plan.md` *(Sem dados pessoais / `0` participantes inventados)* — **`DOCUMENTADO`**
- [x] `product/homologation/session-schedule-template.md` — **`DOCUMENTADO`**
- [x] `product/homologation/participant-tracking-template.md` — **`DOCUMENTADO`**
- [x] `product/homologation/session-log-template.md` — **`DOCUMENTADO`**
- [ ] **Execução do recrutamento, coleta de TCLE e condução real das `12–16` sessões (`ARQ-01..04`):** **`PENDENTE`** *(externo / humano)*

## Bloco 3 — Revisão e Preparação Operacional das Sessões (`T-01`..`T-10`)

- [x] Revisão dos `10` cenários `H-01` sem alterar critérios de aceitação, garantindo condução não indutiva, `Fato` vs `Inferência` e separação `DIF-CIEN` vs `PROB-UI` (`session-log-template.md` §2) — **`DOCUMENTADO`**

## Bloco 4 — Tecnologia Assistiva (`NVDA`, `ORCA`, `VoiceOver`)

- [x] Auditoria real do ambiente local (`firefox`/`google-chrome`/`spd-say` presentes; `orca`/`nvda`/`espeak-ng` ausentes) registrada honestamente em `session-log-template.md` §3 — **`DISPONÍVEL`** *(browsers teclado)* / **`DOCUMENTADO`** *(limites locais)*
- [ ] **Execução real dos testes com usuários de `NVDA`, `ORCA` e `VoiceOver` (`SLOT-AT1..AT3`):** **`PENDENTE`**

## Bloco 5 — Critérios de Interrupção Imediata (`STOP-01`..`STOP-05`)

- [x] Regras formais de interrupção imediata e quarentena em `rc-h01-manifest.md` §5 e `session-log-template.md` §4 (`0` incidentes ocorridos) — **`DOCUMENTADO`** / **`VALIDADO`** *(em prontidão)*

## Bloco 6 — Relatório Final e Verificações Pós-Edição

- [x] `evaluations/homologation/h-02-execution-report.md` (Seções 1 a 7 + estado real de prontidão) — **`VALIDADO`** *(registro operacional)*
- [x] Verificação não destrutiva pós-edição (`RC-H01_INTEGRITY_VERIFIED=OK`, `KW-04`, `KW-07`/`PD-05..08`, `KW-08`, `typecheck`, `Vitest`, `git diff --check`) — **`VALIDADO`**
