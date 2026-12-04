# Template de Log Operacional de Sessão (`H-02` Blocos 2, 3, 4 e 5) — IARA Data Hub

> **Governança (`AGENTS.md`):** Modelo em branco (**`DOCUMENTADO` / `PENDENTE`**) para ser duplicado como `evaluations/homologation/sessions/session-H01-PXX.md` durante a execução real. Não alterar critérios de aceitação definidos em [acceptance-criteria.md](acceptance-criteria.md).

---

## 1. Identificação e Auditoria de Integridade Pré/Pós-Sessão (`Bloco 1` e `Bloco 5`)

- **ID da Sessão / Participante:** `H01-P__-ARQ0_` | **Data:** `____-__-__`
- **Versão Candidata Exigida:** `RC-H01` (`release_id = 2026-12-kw08-6`, `latest-release sha256 = 4a7992eb8f163f4fe1f70697055a2edfba8be1c0d22aeca1479cd5935d698fdd`)
- **Ambiente de Execução:** `SO: __________` | `Navegador/Versão: __________` | `Viewport: ______` | `AT: __________`
- **Check Pré-Sessão (`T-15min` — comando de [rc-h01-manifest.md](rc-h01-manifest.md)):**
  - `[ ]` `RC-H01_INTEGRITY_VERIFIED=OK` | `[ ]` `STAGING_EMPTY=True` | `[ ]` `SDC APPROVED` | `[ ]` `0 Option C`
- **Check Pós-Sessão (`T+15min`):**
  - `[ ]` `RC-H01_INTEGRITY_VERIFIED=OK` | `[ ]` Sem exceção JS/HTTP no console durante a sessão

---

## 2. Revisão e Verificação Operacional dos `10` Cenários (`Bloco 3`: `T-01`..`T-10`)

Conferir explicitamente durante cada sessão se os `5` requisitos do `Bloco 3` foram respeitados e registrar em formato estrito **Fato Observado vs. Interpretação Analítica**:

| Tarefa | Critério Observável Verificado (`task-scenarios.md`) | Moderador NÃO Induziu? (`Sim/Não`) | Tempo (`s`) / Status (`L0/L1/L2`) | Erros / Intervenções (`RUI-*` / `NAV-*`) | **Fato Observado (`Citação literal / Ação exata`)** | **Interpretação Analítica (`DIF-CIEN` vs `PROB-UI`)** |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| **`T-01`** | Reconhece `8` mun. e recusa comparar `2026*` (`9m`) com `2025` como queda real (`M1`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-02`** | Escolhe critério `A–D` com justificativa sem afirmar ranking único (`M2`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-03`** | Distingue `MUNIC_RES`/`MOV`, lê `SDC` sem inventar `< 5`, `AIH != pessoa` (`M3`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-04`** | Separa `SNIS` \| `SINISA` e lê `GM = Não` sem afirmar `0%` em Benevides (`M4`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-05`** | Identifica bloqueio `6/8` em Ananindeua, cobertura `2/8` e `ANA` indisponível (`M5`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-06`** | Explica resultado `inconclusivo` (`70/72 p>=0,05` != efeito zero + potência `22,1%`) (`M6`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-07`** | Diferencia `ZERO_REAL` de `MISSING_*` e identifica retenção local `Option C` (`M7`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-08`** | Localiza Ficha `11` campos `< 60s`, métodos e lacuna honesta `ans-tabnet` (`M8`) | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-09`** | Mantém `Belém + 2025` em `M6 -> M8?aba=protocolos` e retorna via breadcrumb | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |
| **`T-10`** | Alterna `Editorial` <-> `Analítica` e abre `"Ver tabela acessivel"` | `[ ]` | | | | *(Classificar: `[ ] DIF-CIEN` / `[ ] PROB-UI`)* |

> **Regra de Separação Diagnóstica (`Bloco 3`):**
> - **`DIF-CIEN` (Dificuldade Científica/Conceitual do Domínio):** usuário encontra a informação e lê o texto corretamente, porém desconhece previamente conceitos como valor-p, sobredispersão NB2, potência estatística ou falácia ecológica.
> - **`PROB-UI` (Problema de Interface / Rotulagem / Fluxo):** usuário não localiza o botão/aba/ficha, perde filtro, sofre com overflow/hierarquia visual ou é induzido ao erro por rótulo ambíguo na tela.

---

## 3. Verificação Real de Tecnologia Assistiva (`Bloco 4`)

Status auditado no host de preparação (`Linux x86_64`, kernel `7.3.5-1-default`) antes das sessões:

| Tecnologia Assistiva | Ambiente Exigido | Disponibilidade Auditada Neste Host | O que Pode Ser Testado Agora | Status Epistêmico |
| :--- | :--- | :--- | :--- | :---: |
| **Teclado puro (`Tab`/`Shift+Tab`/`Enter`/`Esc`)** | `Linux x86_64` + `Firefox` ou `Google Chrome` *(ambos presentes em `PATH`)* | **`DISPONÍVEL`** *(navegadores instalados; testes reais com usuário ainda não executados)* | Ordem de foco, `.skip-link`, `TransparencyDrawer` (`Esc`), atalhos e controles de formulário | **`DISPONÍVEL`** *(Execução `PENDENTE`)* |
| **`ORCA`** | `Linux GNOME/AT-SPI2` + `orca` + síntese de voz | **`Não instalado neste host`** (`orca`: ausente; `espeak-ng`: ausente; apenas `speech-dispatcher`/`spd-say` presentes) | Execução somente em estação Linux Desktop configurada com `ORCA` ativo + Firefox/Chromium | **`DOCUMENTADO` / `PENDENTE`** |
| **`NVDA`** | `Windows 10/11` + `NVDA` + `Firefox`/`Chrome` | **`Indisponível neste host Linux`** (`nvda`: ausente) | Execução somente em máquina Windows real com `NVDA` | **`DOCUMENTADO` / `PENDENTE`** |
| **`VoiceOver`** | `macOS` (`Safari`) ou `iOS` (`Safari Mobile`) | **`Indisponível neste host Linux`** | Execução somente em hardware Apple real | **`DOCUMENTADO` / `PENDENTE`** |

---

## 4. Registro de Interrupções e Incidentes (`Bloco 5` — `STOP-01`..`STOP-05`)

- **Houve disparo de algum critério de interrupção (`STOP-01`..`STOP-05`)?** `[ ] Não` | `[ ] Sim (Sessão INTERROMPIDA)`
- **Código (`STOP-01..05`):** `______` | **Horário do corte:** `____` | **Evidência objetiva:** `____________________`
- **Ação de quarentena aplicada:** `[ ] Versão isolada; registro reportado antes de qualquer nova sessão.`
