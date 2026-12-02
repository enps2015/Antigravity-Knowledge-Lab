# Inventário de Fontes e Proveniência — KW-05 (Pipeline IARA Data Hub)

Este documento registra a origem, o método de aquisição controlada, os hashes criptográficos, os volumes e as restrições de licenciamento/uso das fontes oficiais integradas na Missão KW-05, em conformidade com [AGENTS.md](../../AGENTS.md) e em continuidade ao inventário da KW-04 ([sources/kw-04/source-inventory.md](../kw-04/source-inventory.md)).

## 1. Status do arquivo histórico original

- **Caminho inspecionado:** `data/iara/iara_municipios_rmb.csv`
- **Resultado observado (`Exercitado` e `Validado`):** arquivo e diretório **inexistentes** no repositório (`arquivo_historico_original_presente = False`).
- **Decisão metodológica:** nenhuma tentativa de reconstrução sintética com a nomenclatura histórica foi realizada. O Painel Gold foi construído integralmente a partir de snapshots oficiais auditados (`painel_proveniencia = RECONSTRUCAO_OFICIAL_AUDITAVEL_KW05`).

## 2. Catálogo de artefatos brutos e sondas da KW-05

Todos os nove artefatos versionados em `data/kw-05/raw/` e `sources/kw-05/` constam no manifesto programático [metadata-manifest.json](metadata-manifest.json) (`54.327` bytes totais em disco) e possuem proveniência detalhada em [ingestion-log.json](ingestion-log.json). A filtragem territorial ocorreu **em memória** durante o download por intervalo (`GET-Range`) ou consulta parametrizada, armazenando apenas os **8 municípios da Região Metropolitana de Belém (RMB)**.

| Artefato | Agência / Fonte | Bytes | SHA-256 (primeiros 12 hex) | Cobertura / Recorte | Nível Epistêmico |
| :--- | :--- | ---: | :--- | :--- | :--- |
| [sinisa_agua_2023_rmb.json](../../data/kw-05/raw/sinisa_agua_2023_rmb.json) | MCID / SNSA (SINISA) | 15.730 | `d906f5a9df85` | Base Municipal Água `2023` (8 RMB) | Validado |
| [sinisa_esgoto_2023_rmb.json](../../data/kw-05/raw/sinisa_esgoto_2023_rmb.json) | MCID / SNSA (SINISA) | 12.097 | `26088842d84b` | Base Municipal Esgoto `2023` (8 RMB) | Validado |
| [snis_ae_2017_2022_rmb.json](../../data/kw-05/raw/snis_ae_2017_2022_rmb.json) | MCID / SNSA (SNIS) | 18.137 | `ace7ecfa80f8` | Planilhas AE `2017–2022` (COSANPA + Simplificada/LPU filtradas RMB) | Validado |
| [ibge_sidra_9543_censo2022_alfabetizacao_rmb.json](../../data/kw-05/raw/ibge_sidra_9543_censo2022_alfabetizacao_rmb.json) | IBGE (SIDRA 9543) | 1.321 | `fa6f6b670f83` | Taxa de alfabetização 15+ anos, Censo `2022` (8 RMB) | Validado |
| [ibge_sidra_10295_censo2022_renda_rmb.json](../../data/kw-05/raw/ibge_sidra_10295_censo2022_renda_rmb.json) | IBGE (SIDRA 10295) | 3.075 | `151ce57073d7` | Renda domiciliar per capita média e mediana, Censo `2022` (8 RMB) | Validado |
| [ans_tabnet_cobertura_rmb_2017_2025.csv](../../data/kw-05/raw/ans_tabnet_cobertura_rmb_2017_2025.csv) | ANS (TabNet `tabnet_tx.def`) | 702 | `5b41f2974ab0` | Taxa de cobertura assistência médica `dez/2017–dez/2025` (8 RMB) | Validado |
| [datasus_tabnet_nrpa_a00_a09_anual_lt5.csv](../../data/kw-05/raw/datasus_tabnet_nrpa_a00_a09_anual_lt5.csv) | DATASUS (`nrpa.def`) | 627 | `fa46c016ef92` | Internações `A00–A09` menores de 5 anos (`2017–2025`, 8 RMB) | Validado |
| [ibge_demography_probe.json](ibge_demography_probe.json) | IBGE (FTP + SIDRA 6579) | 2.233 | `6e1e4e783856` | Sonda negativa para `Estimativas_2022/2023` e `Retroprojeção 2010–2022` + check `POP2024`/`POP2025` | Validado |
| [sinisa_2024_availability_probe.json](sinisa_2024_availability_probe.json) | MCID / SNSA (SINISA) | 405 | `12150a2b79f1` | Sonda negativa para planilhas SINISA `2024` e `2025` | Validado |

## 3. Reuso controlado de snapshots da KW-04 (somente leitura)

Além dos 9 arquivos coletados na KW-05, [build_gold_panel.py](../../projects/kw-05/scripts/build_gold_panel.py) consome em modo estritamente somente leitura snapshots oficiais já validados em `data/kw-04/raw/`:

- **SIH / DATASUS (`nrpa.def` e `nipa.def`):** série anual de residência (`sih_res_atend_total`, `sih_res_proc_total`), local de internação (`sih_loc_atend_total`) e série mensal de Belém (`2021-01` a `2026-06`).
- **IBGE (`SIDRA 6579` e `SIDRA 9514`):** população municipal `2017–2021`, `2024–2025`, Censo `2022` total e população `0–4` anos do Censo `2022`.
- **Censo `2022` Saneamento (`SIDRA 6805`):** abastecimento de água por rede geral e esgotamento sanitário por rede/fossa ligada vs. fossa rudimentar/outros.
- **Clima INMET (`A201` Belém e `A202` Castanhal):** CSVs horários locais `2017–2025` em `data/kw-04/raw/` (ignorados pelo Git conforme Política Híbrida Opção C da KW-04).

## 4. Transparência sobre registro de rede e sondas

No arquivo [ingestion-log.json](ingestion-log.json), o bloco final registrou `7.592.993` bytes de rede na corrida de retomada (`--resume-from-ibge`: PDFs/XLS `POP2024`/`POP2025`, SIDRA `6579`/`9543`/`10295`, ANS TabNet e DATASUS `nrpa`), reutilizando em disco os artefatos `SINISA 2023` e `SNIS 2017–2022` já filtrados na primeira execução da sessão (onde `prior_session_sinisa_snis_network_bytes_logged = 48.545.811` contabilizou o subtotal dos ZIPs `2018–2022` e `SINISA 2023`; os três ZIPs de `2017` — COSANPA, LPU e Simplificada — foram lidos via `GET-Range` e mesclados na mesma corrida antes do bloco IBGE). Todos os hashes `sha256` em disco foram verificados por teste programático em [test_kw05_evals.py](../../projects/kw-05/tests/test_kw05_evals.py).
