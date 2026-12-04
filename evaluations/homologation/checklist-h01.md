# Checklist da Missão H-01 — Homologação Controlada do IARA Data Hub (`RC-H01`)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este checklist registra separadamente o congelamento técnico local da versão candidata pós-`PD-08` (`Validado`) e todo o pacote operacional preparado para execução futura com participantes reais, tecnologias assistivas e infraestrutura de publicação (`Documentado` / `Pendente de Validação`). Nenhum participante, entrevista ou execução assistiva foi simulado.

---

## 1. Bloco 1 — Congelamento da Versão Candidata (`RC-H01`)

- [x] **Identificação de versão, código-fonte e Git:** branch `main`, `HEAD = f03302ff5c9bdbbe25f4c662dc432acda6034c58`, `STAGING_EMPTY=True`, zero `commit`/`push`/`deploy`. *(Nível: **`Validado`**)*
- [x] **Inventário SHA-256 do bundle e build:** `latest-release.json`, `11` artefatos de `apps/web/public/data/v1/2026-12-kw08-6/`, hash composto de `apps/web/src/` (`80f12ace...`) e todos os `21` artefatos de `apps/web/dist/` (`954.068` B). *(Nível: **`Validado`**)*
- [x] **Aprovação SDC Gate & ausência de `Option C`:** `sdc-gate-report.json` com `status = "APPROVED"`, `4` barreiras aprovadas, diretório `0o755`, arquivos `0o644` e `0` referências `Option C` ou `.map`. *(Nível: **`Validado`**)*
- [x] **Reexecução das suítes de integridade e frontend:** `KW-04` (`12/12`), `KW-07` + `PD-05..08` (`25/25`), `KW-08` (`7/7`), `typecheck`, `Vitest` (`10/10`) e `vite build`. *(Nível: **`Validado`**)*

---

## 2. Blocos 2, 3 e 4 — Pacote de Protocolo em `product/homologation/`

- [x] `product/homologation/homologation-protocol.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/participant-profile.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/moderator-guide.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/consent-and-privacy.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/task-scenarios.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/observation-sheet.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/severity-and-priority-rubric.md` *(Nível: **`Documentado`**)*
- [x] `product/homologation/acceptance-criteria.md` *(Nível: **`Documentado`**)*

---

## 3. Blocos 5 e 6 — Acessibilidade Assistiva e Segurança de Publicação

- [x] `product/homologation/assistive-accessibility-matrix.md` (`NVDA`, `ORCA`, `VoiceOver` — matriz preparada; execução real `Pendente de Validação`) *(Nível: **`Documentado`**)*
- [x] `product/homologation/publication-security-spec.md` (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` + checklist pós-deploy; sem deploy executado) *(Nível: **`Documentado`**)*

---

## 4. Entregável Final e Execuções Pendentes Externas (`Não Simuladas`)

- [x] `evaluations/homologation/h-01-execution-report.md` (seções 1–7, manifesto congelado e parecer objetivo) *(Nível: **`Validado`** quanto ao registro local)*
- [ ] **Execução real de sessões com participantes `ARQ-01..04` (`12–16` participantes):** *Pendente de execução humana externa (`Documentado`).*
- [ ] **Execução real com leitores de tela (`NVDA`, `ORCA`, `VoiceOver`):** *Pendente de ambiente/usuário assistivo real (`Documentado`).*
- [ ] **Deploy em hospedagem definitiva e conferência pós-deploy de headers HTTP:** *Pendente de autorização e infraestrutura externa (`Documentado`).*
