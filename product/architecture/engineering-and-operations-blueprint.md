# Blueprint de Engenharia, Testes, CI/CD e Operações — IARA Data Hub (PD-04)

> **Escopo (Frente G):** Especifica organização de repositório/pacotes para futura construção, ambientes isolados, pirâmide de testes com integração obrigatória do **Portão SDC**, pipeline CI/CD, observabilidade sem rastreamento invasivo, backup/recuperação, segredos e governança de releases. Classificação: **`Documentado`** (sobre infraestrutura local `KW-07`/`KW-08` **`Validado`**).

---

## 1. Evolução Planejada da Estrutura de Repositório e Pacotes

Para preservar intacto o histórico científico `KW-01..KW-08` e respeitar o princípio YAGNI de [AGENTS.md](../../AGENTS.md) (§2.4), o código de produto futuro **não** modifica diretórios históricos, evoluindo de forma modular:

```text
Antigravity-Knowledge-Lab/
├── AGENTS.md, README.md, .gitignore
├── data/                        # Snapshots historicos KW-04..08 + Option C (.gitignore)
├── sources/                     # Inventarios e manifestos SHA-256 (KW-04..08)
├── knowledge/ & docs/           # Dossies e relatorios cientificos auditados
├── evaluations/                 # Checklists KW-01..08 e PD-01..04
├── product/                     # discovery/, ux-ui/ e architecture/ (PD-01..04)
├── projects/
│   ├── kw-04/, kw-05/, kw-08/   # Pipelines cientificos e testes historicos preservados
│   └── kw-07/                   # Orquestrador local iara-hub (evolui c/ submodulo release/sdc_gate)
└── apps/                        # (A CRIAR SOMENTE NA FASE DE IMPLEMENTACAO)
    ├── iara-contracts/          # JSON Schemas compartilhados (RF-TR-01..11, EST-01..10, M1..M8)
    └── web/                     # SPA TypeScript + React + Vite + ECharts SVG + TopoJSON
```

---

## 2. Estratégia de Ambientes

| Ambiente | Base de Dados / Artefatos | Acesso e Finalidade |
| :--- | :--- | :--- |
| **1. Local (`iara-hub` Dev/Lab)** | Acesso completo aos `73` versionados + `34` arquivos locais `Option C` (em máquina do operador). | Execução de coleta controlada, decodificação `.dbc`, modelagem `NB2`, geração do release bundle e execução local do Portão SDC. |
| **2. Homologação (`Staging Web`)** | **Exclusivamente** `Public Release Bundle` aprovado pelo Portão SDC (zero arquivo `Option C`). | Pré-visualização de releases por `ARQ-05`, testes E2E, verificação `WCAG 2.1 AA` e validação assistida de conceito. |
| **3. Produção (`Web Pública`)** | **Exclusivamente** `Public Release Bundle` assinado e aprovado em `main`/release tag. | Consumo público aberto (`ARQ-01..04`) via CDN HTTPS com cache imutável. |

---

## 3. Pirâmide de Testes e Integração Obrigatória do Portão SDC

| Camada da Pirâmide | Ferramenta / Escopo Conceitual | Bloqueio em Falha (*Fail-Closed*) |
| :--- | :--- | :--- |
| **Base — Científico & Regressão (`KW-04..08`)** | `pytest` validando biunivocidade IBGE, `IBGE 2023` nulo, zeros reais, `SNIS/SINISA`, `SHA-256` manifestos e clone limpo. | Sim — bloqueia qualquer geração de release se histórico divergir. |
| **Camada Crítica — Portão SDC Automatizado** | Script auditado verificando: (1) `0` arquivos de `LOCAL_ONLY_EXCLUSIONS`; (2) `0` células `< 5` não suprimidas; (3) `0` reconstruções cruzadas via `% × denom.`; (4) `0` colunas `N_AIH`/`dt_inter+dt_saida`. | **Sim — bloqueio rígido local E no CI/CD** antes de qualquer build Web. |
| **Contrato & Schema (`JSON Schema`)** | Valida 100% dos arquivos de `/data/v1/{release_id}/` contra `iara-contracts/` (incluindo presença dos `11` campos de `transparency_card` e `state_flags`). | Sim — impede deploy com contrato quebrado ou metadado ausente. |
| **Unitário UI & Guardrails (`TypeScript`)** | Testa renderização de `EST-01..10`, `0` real vs `null`, trava `2026*` parcial, exibição obrigatória dos `4` lags juntos em `M6` e `COMP-16`. | Sim — no PR de frontend. |
| **Acessibilidade & E2E (`WCAG 2.1 AA`)** | Auditoria automatizada (`axe` / foco de teclado / contraste / presença de tabela irmã `COMP-11` em todo gráfico/mapa) + cenários `TESTE-01..04`. | Sim — no staging antes da promoção para produção. |

---

## 4. Pipeline CI/CD (`GitHub Actions` + Portão Integrado)

Fluxo declarativo em **dois workflows desacoplados**:
1. **Workflow de Verificação de PR (`ci-verify.yml`):**
   - Roda em **clone limpo** (sem os `34` arquivos `Option C`) → executa `test_kw04_integrity.py`, `test_kw05_evals.py`, `test_kw07_orchestrator.py`, `test_kw08_integrity.py` → valida JSON Schemas do bundle público → executa **Portão SDC & Allowlist Check** (`test_no_option_c_in_bundle`) → build `apps/web` + testes unitários/acessibilidade.
2. **Workflow de Publicação Imutável (`release-publish.yml`):**
   - Acionado somente por tag/aprovação em `main` → revalida `SHA-256` do release manifest e Portão SDC → gera artefato `dist/` com cabeçalhos HTTP (`CSP`/`HSTS`/`Cache-Control`) → faz deploy em **Staging** → roda E2E + auditoria `WCAG` → promove ponteiro `latest-release.json` na **Produção CDN**.

---

## 5. Observabilidade, Logs, Backup, Segredos e Rastreabilidade de Releases

- **Observabilidade e Logs sem PII:**
  - *Ambiente Local:* `iara-hub` grava logs estruturados JSON sanitizados por `sanitize_text`/`sanitize_obj` (`latest_run_manifest.json` + métricas de duração por estágio, hashes `SHA-256`, contagens de linhas e resultado do Portão SDC).
  - *Camada Web Pública:* métricas agregadas puramente operacionais na camada CDN (latência de edge, códigos HTTP `2xx/4xx/5xx`, volume de download por bundle) **sem cookies rastreadores, IPs salvos em log de aplicação ou rastreamento individual de usuário**.
- **Backup e Recuperação:**
  - Código, manifestos `SHA-256`, tabelas públicas versionadas e histórico de releases ficam versionados em Git + snapshots imutáveis na CDN.
  - Artefatos pesados `Option C` (`.dbc`, INMET horários) possuem **reidratação determinística documentada** (`rehydration_command` + `SHA-256` em `metadata-manifest.json`). Em caso de falha abrupta (`SIGKILL`) no lab local, recuperação usa `git checkout -- <caminho>` conforme documentado na `KW-07`.
  - Rollback em produção Web ocorre em segundos re-apontando `latest-release.json` para a versão anterior assinada.
- **Gestão de Segredos:** zero segredos no código ou no bundle Web; tokens futuros de deploy/APIs externas (`ANA`) vivem exclusivamente em cofres criptografados de ambiente CI/local com menor privilégio.
- **Rastreabilidade de Releases:** cada versão publicada no rodapé Web (`COMP-02` e `M7`) exibe `release_id`, commit/tag de origem, `manifest_sha256` e link para o `disclosure_control_log.json` daquela exata compilação.
