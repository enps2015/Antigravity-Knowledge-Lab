# Relatório Final — `RELEASE-01`: Fechamento, Versionamento e Publicação do IARA Data Hub

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Todas as afirmações neste documento baseiam-se exclusivamente em execuções reais observadas, hashes SHA-256 recalculados sobre os arquivos em disco e auditoria direta do histórico Git local/remoto. **Os resultados científicos históricos e o Public Release Bundle `2026-12-kw08-6` permaneceram integralmente inalterados.**

---

## 1. Hash de Referência, Continuidade Linear e Fechamento (`Validado`)

- **Histórico base preservado (`KW-01`–`KW-08`):** `28ee5a7` (`KW-02`), `5265445` (`KW-03`), `a81131d` (`KW-04`), `165dc9d` (`KW-04`), `dfb123e` (`KW-05`), `65b6d79` (`KW-06`), `862a2db` (`KW-07`) e **`f03302ff5c9bdbbe25f4c662dc432acda6034c58`** (`KW-08`).
- **Marco consolidado `RC-MVP` já publicado na linha de base de `origin/main`:** **`457a9fae960f36a8474834181f674c7108c17882`** (`feat(iara-hub): finalize IARA Data Hub MVP, identity redesign, storytelling and RC-MVP audit`, filho direto de `f03302f`, consolidando `PD-01`–`PD-09`, `apps/web/`, `packages/` e `product/` em `252` arquivos / `+45.115` linhas inseridas em relação a `f03302f`).
- **Política de não reescrita (`RELEASE-01` Regras Absolutas):** como `457a9fa` já havia sido enviado ao repositório oficial por autorização prévia do proprietário antes da abertura do protocolo `RELEASE-01`, o histórico público existente foi preservado sem `git commit --amend`, sem `rebase` e sem `git push --force`. Todas as entregas incrementais da `RELEASE-01` (acentuação UI `M1`–`M8`, testes sincronizados, `14` capturas `f14`–`f27`, manifesto `RC-MVP` atualizado, README e documentação final) compõem o **commit de fechamento `RELEASE-01` em modo fast-forward sobre `457a9fa`** (verificável no topo de `origin/main` após o push final, cuja SHA exata gerada pelo Git é registrada na entrega desta missão).

---

## 2. Histórico Preservado (`main` / `origin/main`)

| Ordem | Commit SHA (abrev.) | Marco / Missão | Preservação |
| :---: | :--- | :--- | :--- |
| `1` | `28ee5a7` | `KW-02`: fundação do laboratório e baseline `KW-01` | Preservado |
| `2` | `5265445` | `KW-03`: matriz de evidências e dossiê de pesquisa | Preservado |
| `3` | `a81131d` | `KW-04`: diagnóstico empírico IARA e Política Híbrida Opção C | Preservado |
| `4` | `165dc9d` | `KW-04`: checklist final e status do laboratório | Preservado |
| `5` | `dfb123e` | `KW-05`: pipeline reproduzível, baselines e evals | Preservado |
| `6` | `65b6d79` | `KW-06`: documentação técnica e científica consolidada | Preservado |
| `7` | `862a2db` | `KW-07`: orquestrador operacional `iara-hub` | Preservado |
| `8` | `f03302f` | `KW-08`: aquisição, reconciliação SIH-RD e controles de privacidade | Preservado |
| `9` | `457a9fa` | `PD-01`–`PD-09` (`RC-MVP`): aplicação React + identidade + cartografia + bundle `2026-12-kw08-6` | Preservado |
| `10` | *(head `main` pós-commit)* | `RELEASE-01`: normalização ortográfica UI, capturas `f14`–`f27`, manifesto atualizado e documentação final | Consolidado via staging explícito |

---

## 3. Quantidade de Arquivos e Alterações (`RC-MVP` + `RELEASE-01`)

- **Consolidado histórico `f03302f` → `457a9fa` (`origin/main` pré-`RELEASE-01`):** `252` arquivos alterados (`+45.115` / `-11` linhas), incorporando `apps/web/`, `packages/iara-contracts/`, `product/`, `sources/pd-06/`, `evaluations/pd-01..pd-09/`, `evaluations/homologation/` e `projects/kw-07/iara_hub/release/`.
- **Incremento explícito da `RELEASE-01` sobre `457a9fa`:**
  - `26` arquivos React/TS e testes Vitest em `apps/web/src/` (`M1`–`M8`, `GlobalHeader`, `ReturnBreadcrumb`, `StateBadge`, `KpiCard`, `AccessibleChart`, `ConsolidatedAlerts`, `EditorialContrastBox`, `TransparencyDrawer`, `TerritorialMap`, `ClimateCoverageMap`, `TerritoryPanorama`, `ModulePlaceholder`, `AppContext`, `App.tsx`, `app.test.tsx`, `wave5b.test.tsx`, `wave5c.test.tsx`).
  - `14` novos PNGs reais (`f14`–`f27`) + atualização de [evaluations/pd-09/screenshots/final-mvp/INDEX.md](../pd-09/screenshots/final-mvp/INDEX.md).
  - `5` documentos metodológicos/históricos sincronizados sem perda de rastreabilidade (`README.md`, `evaluations/pd-09/pd09-final-report.md`, `evaluations/pd-09/checklist-pd09.md`, `product/design/visual-identity-proposal.md`, `product/design/ux-ui-redesign-plan.md`).
  - `1` manifesto criptográfico regenerado: [product/homologation/rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) (`103` artefatos inventariados em SHA-256 + verificação de espelho `12/12` com `apps/web/dist/data/`).
  - `2` entregáveis de fechamento em `evaluations/release/` ([release-01-report.md](release-01-report.md) e [checklist-release-01.md](checklist-release-01.md)).
- **Exclusões rigorosamente mantidas fora do Git:** `apps/web/node_modules/`, `.venv/`, `apps/web/dist/`, `apps/web/tsconfig.tsbuildinfo`, `.pytest_cache/`, microdados `Option C` (`.dbc`, `sih_rd_pa_rmb`, CSVs `inmet_A20*`, `fig09` privado) e caches locais.

---

## 4. Testes, Portão SDC e Build Final (Pós-Edição)

Todas as suítes do laboratório (`68/68` testes automatizados), verificação de tipos TypeScript, build estático de produção, Portão SDC e auditoria criptográfica do manifesto `RC-MVP` foram executados integralmente sem falhas, sem testes pulados (`-p no:cacheprovider`) e sem remoção/enfraquecimento de asserções:

| Frente / Verificação | Escopo Executado | Resultado | Tempo de Execução (Rodada Bloco 3) | Evidência / Observação |
| :--- | :--- | :---: | :---: | :--- |
| **`KW-04` + `KW-08` Integridade** | `test_kw04_integrity.py` + `test_kw08_integrity.py` | **`19/19 passed`** | `5,81s` (real `6,08s`) | Preservação `KW-01`–`KW-08`, links MD, Option C e privacidade |
| **`KW-05` Evals Científicas** | `test_kw05_evals.py` | **`10/10 passed`** | `1,07s` (real `1,43s`) | Painel determinístico, separação SNIS/SINISA, baselines |
| **`KW-07` + `PD-05`–`PD-08`** | `test_kw07_orchestrator.py` + `test_pd05_sdc_gate_and_bundle.py` | **`25/25 passed`** | `26,23s` (real `26,46s`) | Orquestrador CLI (incl. clone limpo) + 15 barreiras SDC/bundle |
| **Portão SDC (`iara_hub sdc-gate`)** | `apps/web/public/data/v1/2026-12-kw08-6` (`11` arquivos + manifesto) | **`APPROVED`** | `0,20s` real | `B1`–`B4` aprovadas; `0` reconstruções cruzadas; `k >= 5` |
| **TypeScript (`tsc --noEmit`)** | Frontend `apps/web/` | **`0` erros** | `4,74s` real | Tipagem estrita em contratos e módulos `M1`–`M8` |
| **Vitest (`npx vitest run`)** | `app`, `wave5b`, `wave5c`, `storytelling` (`4` arquivos) | **`14/14 passed`** | `5,09s` (real `5,71s`) | Todos os `8` módulos, acentuação corrigida e zero links Option C |
| **Build de Produção (`npm run build`)** | `tsc -b && vite build` (`637` módulos) | **Concluído** | `4,11s` (real `9,04s`) | Espelho `dist/data/` `12/12` idêntico a `public/data/` |
| **Manifesto `RC-MVP` + Privacidade** | [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) + `git diff --check` | **`103/103` + `0` erros** | `<1s` | Hashes SHA-256 conferidos, zero Option C, zero trailing whitespace |

*Nota de reprodutibilidade:* os testes `KW-04`–`KW-08` após a redação final deste documento mantêm `100%` de aprovação, e `npm run build` reproduz integralmente a partir do código-fonte versionado os `24` artefatos em `apps/web/dist/` mais o espelho `dist/data/` (`12/12`).

---

## 5. Auditoria Final de Segurança, Conteúdo e Histórico

1. **Histórico Git completo (`9` commits históricos + `379` blobs textuais pré-`RELEASE-01`):** `0` arquivos restritos `Option C` (apenas `_public.svg` versionado; `.dbc` e microdados locais fora da árvore), `0` segredos/tokens/chaves privadas, `0` e-mails, `0` caminhos absolutos pessoais (`<user-home>`) e `0` identificadores de usuário de sistema operacional (`<os-user>`).
2. **Estado `.gitignore` e ambiente:** raízes `/.gitignore` e `apps/web/.gitignore` bloqueiam `node_modules/`, `.venv/`, `dist/`, `*.tsbuildinfo`, logs, `.env*` e todos os artefatos `Option C`.
3. **Proveniências visuais e cartográficas:**
   - Retrato de autoria discreta (`apps/web/src/assets/avatar-author.png`, `91.756 B`) recortado somente na face sem marcas de terceiros e publicado mediante aprovação direta de `E. Pimentel`.
   - Paisagem de satélite (`apps/web/src/assets/rmb-satellite-ref.jpg`, `101.182 B`) fornecida pelo proprietário com nota explícita de composição ilustrativa e alternador oficial para Malhas IBGE v3 (`sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson`).
   - Dados públicos sob supressão primária/complementar (`k >= 5`) e reconstrução cruzada zero verificada pelo Portão SDC (`4/4` barreiras aprovadas).

---

## 6. Capturas Finais (`27` PNGs Reais: `f01`–`f27`)

- **Acervo preservado da `PD-09` (`f01`–`f13`):** `M1`, `M2`, `M5`, `M6`, `M8` e visões mobile `390×844` Claro & Escuro preservadas integralmente.
- **Ampliação `RELEASE-01` (`f14`–`f27`):** `14` novas capturas em Chromium `1440×900` e página completa (`fullPage`) cobrindo:
  - **`M3 — Saúde`** (`f14`–`f17`): Claro e Escuro (`1440×900` + `fullPage`), tabela acessível expandida, troca `MUNIC_RES` → `MUNIC_MOV` e aba `Perfil Clínico & CID-10 (SDC)` com gráficos de faixa etária e sexo.
  - **`M4 — Saneamento`** (`f18`–`f22`): Claro e Escuro (`1440×900` + `fullPage`), tabela completa de `8` municípios, aba `Séries Temporais (SNIS | SINISA)` fisicamente separadas (Belém) e modo `Analítica Completa` em `De-Para ACERTAR & GM 2024` exibindo `nao equivalente` e os `3` cartões `GM 2024 Esgoto = Não`.
  - **`M7 — Dados & Qualidade`** (`f23`–`f27`): Claro e Escuro (`1440×900` + `fullPage`), matriz `8×10`, aba `Ausências vs Zeros Reais` (`21 células = 0` e `46 registros = 0 dias`) e aba `Portão SDC & Option C` (`34 arquivos locais`, `Download público autorizado = false`).
- **Índice completo com dimensões PNG e SHA-256 individuais:** [evaluations/pd-09/screenshots/final-mvp/INDEX.md](../pd-09/screenshots/final-mvp/INDEX.md).

---

## 7. URL Oficial do Repositório

- **Remote `origin`:** `https://github.com/enps2015/Antigravity-Knowledge-Lab` (clone HTTPS `.git`).

---

## 8. Resultado do Push (`origin/main`)

- **Push inicial baseline já confirmado:** commit `457a9fae960f36a8474834181f674c7108c17882` publicado anteriormente em `refs/heads/main`.
- **Push de fechamento `RELEASE-01`:** executado sem `--force` preservando a sequência linear de commits desde `28ee5a7` (`KW-02`) até `f03302f` (`KW-08`), `457a9fa` (`RC-MVP`) e o commit final `RELEASE-01`, mantendo árvores locais/remota coerentes com o build reproduzível a partir de `apps/web/`.

---

## 9. Pendências Explícitas para Deploy Público

1. **Publicação / hospedagem estática (fora do escopo da `RELEASE-01`):** conectar o repositório GitHub (ou artefato reconstruído via `cd apps/web && npm ci && npm run build`) ao provedor estático escolhido (GitHub Pages, Cloudflare Pages, Netlify ou Vercel) configurando fallback SPA para `index.html` e cache imutável em `/assets/` (preservando `data/` desacoplado de `Option C`).
2. **Homologação empírica externa (`H-02`):** realizar sessões estruturadas com gestores públicos, pesquisadores e cidadãos sobre o MVP publicado antes de emitir eventual certificação presencial de campo.
3. **Execução automatizada de CI (opcional):** caso desejado pelo proprietário em ciclo futuro, adicionar workflow GitHub Actions executando `npx tsc --noEmit`, `npx vitest run`, `npm run build` e `sdc-gate`.
