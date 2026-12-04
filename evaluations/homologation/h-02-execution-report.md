# Relatório de Execução H-02 — Preparação Operacional da Homologação Empírica (`RC-H01`)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Nenhuma sessão empírica com participante real foi inventada, simulada ou adiantada. Todos os resultados aguardando execução humana externa, leitores de tela reais ou agendamento permanecem explicitamente classificados como **`DOCUMENTADO`** ou **`PENDENTE`**. A versão **`RC-H01`** permaneceu 100% intacta durante toda a execução da `H-02`.

---

## 1. Identificação Integral da `RC-H01` (`VALIDADO`)

- **Branch / `HEAD` base:** `main` @ `f03302ff5c9bdbbe25f4c662dc432acda6034c58` (staging vazia, `STAGING_EMPTY=True`, zero `commit`/`push`/`deploy`).
- **Alterações locais não commitadas herdadas da janela `KW-08.7` / `PD-01..08` / `H-01`:**
  - `3` arquivos rastreados modificados (`evaluations/kw-08/checklist-kw08.md`, `projects/kw-04/tests/test_kw04_integrity.py`, `projects/kw-07/iara_hub/cli.py`).
  - `12` frentes não rastreadas (`apps/`, `packages/`, `product/`, `sources/pd-06/`, `projects/kw-07/iara_hub/release/`, `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py`, `evaluations/pd-01`..`pd-08/`, `evaluations/homologation/`, `knowledge/kw-08/kw08-7-commit-and-closure-report.md`).
- **Release Bundle congelado:** `release_id = 2026-12-kw08-6`, `total_bundle_bytes = 563.399`, `manifest_sha256 = dac0472ae419ed80fcbcb635f0f9c0e20997072c179be39624918b6e33486fb1`, `sdc_gate_status = "APPROVED"` (`4/4` barreiras aprovadas).
- **Manifesto criptográfico completo (`136` arquivos únicos em `8` categorias + `12` arquivos espelhados em `dist/data/`):** [rc-h01-manifest.md](../../product/homologation/rc-h01-manifest.md).

---

## 2. Evidências do Congelamento e Verificação Não Destrutiva (`VALIDADO` / `EXERCITADO`)

- **Compostos SHA-256 verificados sem modificação da `RC-H01` (`product/homologation/rc-h01-manifest.md`):**
  - `apps/web/src/` + `index.html` (`34` arquivos, `274.781` B): `143173ff99ea1e90c6095c0b118604a363baa49697d7952dbc1a62b3ff5803c5`
  - `projects/` scripts & testes (`30` arquivos, `673.899` B): `c6ce6d67883a3006394a20acacbc9fdcc78e50dec8784b6a8dd5e6c0a8f136b7`
  - `packages/iara-contracts/` + `sources/pd-06/` (`13` arquivos, `63.499` B): `aebfbd30ac30450f38b629e813ba341b539dce3093a1e4a50ec5b1cb124fe4f7`
  - Configurações (`.gitignore`, `tsconfig`, `vite`, `pyproject.toml` — `7` arquivos, `4.576` B): `a7f316dd4c98e17e95a404586980f218ce00117675a9de55812de6bc748d2742`
  - Dependências & lockfiles (`4` arquivos, `281.168` B): `bd634bacf7d96930b3b618d8b8776b7af83e00c37dc1a2e06b1c738b7654f0fc`
  - Public Release Bundle (`12` arquivos, `563.666` B): `0f06dbb3c03f99cf84b1bc7d92a38599edd080d1f2be0356a3e0c64e5886f5b8`
  - Build `apps/web/dist/index.html` + `assets/*` (`21` arquivos, `954.068` B, `0` `.map`): `a6b938c0a55d570aee16aaf4abc0b3437f00c65a8ea04b87d673d317b1f8c21a`
  - Governança & `H-01` (`15` arquivos, `85.510` B): `db28bad4c3ebea6f714b950be9801dda0d7234cd3e482f7a602793cc511be5ac`
- **Espelhamento 1-para-1:** `apps/web/public/data/` (`12` arquivos) e `apps/web/dist/data/` (`12` arquivos) possuem SHA-256 idênticos (`MIRROR_CHECK: EXACT MATCH`), permissões `0o755`/`0o644` e `0` exposições `Option C`.
- **Execução real do script de integridade pré/pós-sessão + suítes:** `RC-H01_INTEGRITY_VERIFIED=OK`, `KW-04` (`12 passed`), `KW-07`/`PD-05..08` (`25 passed`), `KW-08` (`7 passed`), `tsc --noEmit` (`0` erros) e `vitest run` (`10 passed`).

---

## 3. Situação dos Quatro Grupos de Participantes (`Bloco 2` — `DOCUMENTADO` / `PENDENTE`)

Instrumentos criados sem inventar participantes, contatos ou consentimentos:
- [recruitment-plan.md](../../product/homologation/recruitment-plan.md)
- [session-schedule-template.md](../../product/homologation/session-schedule-template.md)
- [participant-tracking-template.md](../../product/homologation/participant-tracking-template.md)
- [session-log-template.md](../../product/homologation/session-log-template.md)

| Grupo | Meta | Contatados / TCLE | Agendados | Realizados | Status |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`ARQ-01` (Pesquisadores)** | `3–4` | `0` | `0` | `0` | **`PENDENTE`** |
| **`ARQ-02` (Gestores Públicos)** | `3–4` | `0` | `0` | `0` | **`PENDENTE`** |
| **`ARQ-03` (Estudantes / Educadores)** | `3–4` | `0` | `0` | `0` | **`PENDENTE`** |
| **`ARQ-04` (Sociedade Civil / Jornalismo)** | `3–4` | `0` | `0` | `0` | **`PENDENTE`** |

---

## 4. Situação dos Testes de Tecnologia Assistiva (`Bloco 4`)

Verificação real executada neste host (`Linux x86_64`, kernel `7.3.5-1-default`):

| Tecnologia / Ambiente | Verificação Real no Host | Status Atual |
| :--- | :--- | :---: |
| **Navegação 100% Teclado (`Firefox` / `Google Chrome`)** | `firefox` e `google-chrome` presentes (`True`), mas testes com usuário real ainda não conduzidos | **`DISPONÍVEL`** *(Execução `PENDENTE`)* |
| **`ORCA` (`Linux GNOME/AT-SPI2`)** | `orca = False`, `espeak-ng = False` (apenas `spd-say` / `speech-dispatcher = True`) | **`DOCUMENTADO` / `PENDENTE`** |
| **`NVDA` (`Windows 10/11 + Firefox/Chrome`)** | `nvda = False` (incompatível nativamente com Linux sem host Windows real) | **`DOCUMENTADO` / `PENDENTE`** |
| **`VoiceOver` (`macOS / iOS + Safari`)** | Indisponível neste host Linux (requer hardware Apple real) | **`DOCUMENTADO` / `PENDENTE`** |

**Nenhuma acessibilidade assistiva foi declarada `VALIDADO`.**

---

## 5. Sessões Realizadas e Ainda Pendentes

- **Sessões realizadas até o momento:** **`0`**.
- **Sessões pendentes:** **`12` a `16` sessões humanas** distribuídas em **`ARQ-01..04`** (`SLOT-01`..`SLOT-16`) + **`3` sessões assistivas reais** (`SLOT-AT1` `NVDA`, `SLOT-AT2` `ORCA`, `SLOT-AT3` `VoiceOver`), com revisão estrutural dos `10` cenários (`T-01`..`T-10`) e separação diagnóstica `DIF-CIEN` vs `PROB-UI` pronta em [session-log-template.md](../../product/homologation/session-log-template.md).

---

## 6. Incidentes e Desvios (`Bloco 5`: `STOP-01`..`STOP-05`)

- **Incidentes observados durante o congelamento e preparação `H-02`:** **`0`** (`STOP-01` a `STOP-05` sem ocorrências).
- **Desvios frente aos critérios `H-01`:** **`0`** (os critérios de aceitação em [acceptance-criteria.md](../../product/homologation/acceptance-criteria.md) foram integralmente preservados sem alteração).

---

## 7. Próximas Ações Operacionais & Estado Real de Prontidão

- **Estado real de prontidão (`H-02`):** **PRONTO PARA CONDUZIR AS SESSÕES EMPÍRICAS** sobre a versão congelada **`RC-H01`** (ambiente local ativo em `http://127.0.0.1:5173/`, manifesto criptográfico auditado, protocolos e templates completos sem PII). **NÃO VALIDADO EMPIRICAMENTE** até a efetiva coleta com usuários reais e leitores de tela.
- **Próximas ações operacionais:**
  1. Abrir recrutamento neutro pelos canais descritos em [recruitment-plan.md](../../product/homologation/recruitment-plan.md), atribuindo IDs `H01-P01`..`H01-P16` fora do Git com assinatura do TCLE.
  2. Preencher [participant-tracking-template.md](../../product/homologation/participant-tracking-template.md) e [session-schedule-template.md](../../product/homologation/session-schedule-template.md) conforme confirmações reais.
  3. Antes (`T-15min`) e após (`T+15min`) cada sessão, rodar o script de integridade de [rc-h01-manifest.md](../../product/homologation/rc-h01-manifest.md), observando `STOP-01`..`STOP-05`.
  4. Alocar máquinas Windows (`NVDA`) e Apple (`VoiceOver`) ou Linux com `orca` + síntese de voz para executar os `12` checkpoints de [assistive-accessibility-matrix.md](../../product/homologation/assistive-accessibility-matrix.md).
