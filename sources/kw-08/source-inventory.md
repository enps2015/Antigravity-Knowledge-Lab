# Inventário de Fontes e Proveniência — KW-08

> **Regra de Governança:** Este inventário segue integralmente a taxonomia epistêmica e as regras de privacidade definidas em [AGENTS.md](../../AGENTS.md). Todas as somas de bytes, contagens e hashes SHA-256 estão registradas de forma auditável em [sources/kw-08/metadata-manifest.json](metadata-manifest.json) e [sources/kw-08/ingestion-log.json](ingestion-log.json).

---

## 1. Resumo Quantitativo do Catálogo KW-08

| Métrica | Valor Observado | Observação |
| :--- | :---: | :--- |
| Política de Versionamento | **Option C (Hybrid)** | Compatível com KW-04/KW-05 + Hardening KW-08.5/KW-08.6 |
| Total de arquivos catalogados | **107** | `metadata-manifest.json` (`97` KW-08..08.4 + `10` derivados públicos seguros KW-08.5/08.6) |
| Arquivos rastreados em Git (`git_tracked: true`) | **73** (`14.639.562` bytes) | Raw IBGE/SINISA, PDF SIHSUS, INMET `.csv.gz`, sondas, agregados/sumários públicos seguros `*_public.*` e `figures/` SVG |
| Arquivos mantidos apenas localmente no `.gitignore` (`git_tracked: false`) | **34** (`72.257.161` bytes) | `21` `.dbc` DATASUS + `2` CSVs horários INMET 2026 + `3` CSVs individuais SIH-RD + `4` detalhados `< 5` + `4` originais de risco cruzado KW-08.6 |

*Transição de inventário KW-08.5 → KW-08.6:* da linha de base (`97 = 74 rastreados + 23 locais`), a KW-08.5 moveu `3` individuais + `4` detalhados `< 5` para local-only e adicionou `6` derivados públicos (`103 = 73 + 30`); em seguida, a KW-08.6 moveu `4` originais de risco cruzado (`kw08_1_exploratory_stats.json`, `kw08_3_strategy_summary.json`, `kw08_4_validation_summary.json`, `kw08_4_sih_rd_reconciliation_bridge.csv`) para local-only e adicionou `4` substitutos públicos sanitizados, mantendo **`73` rastreados** (`107 = 73 + 34`).

---

## 2. Fontes Oficiais Adquiridas / Sondadas

### 2.1 IBGE — Estimativas Populacionais (2024, 2025 e 2026)

- **Origem:** `https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_{2024,2025,2026}/`
- **Arquivos brutos (9):**
  - 2024: `estimativa_dou_2024.xls`, `POP2024_20241101.xls`, `POP2024_20241230.xls`
  - 2025: `estimativa_dou_2025.xls`, `POP2025_20251031.xls`, `POP2025_20260113.xls`, `POP2025_20260828.xls`
  - 2026: `estimativa_dou_2026.xlsx`, `POP2026_20261029.xlsx`
- **Método:** `GET` via `curl -4` (em substituição à biblioteca padrão em IPv6 devido a stall observado em portais gov.br).
- **Diretórios ausentes mantidos explicitamente:** `Estimativas_2022/` e `Estimativas_2023/` continuam inexistentes no FTP IBGE.
- **Resultado na RMB (Belém como sentinela):** `2024=1.398.531`, `2025=1.397.315`, `2026=1.396.157`; nenhuma divergência entre revisões internas (`0` deltas contra SIDRA 6579 para 2024–2025).
- **Derivado:** `data/kw-08/interim/ibge_estimativas_2024_2026_revisoes_rmb.csv`.

### 2.2 SINISA 2025 (Ano-Referência 2024) e De-Para SNIS–SINISA (ACERTAR)

- **Origem:** Ministério das Cidades (SNSA) — `https://www.gov.br/cidades/pt-br/.../sinisa/`
- **Documentação e De-Para preservados:**
  - `230125_De_Para_SINISA_SNIS_ACERTARVersofinal.xlsx` (75 linhas extraídas em `sinisa_acertar_de_para_matches.json`)
  - `Planilha_De_Para_SINISA_SNIS_ACERTAR___20250623.pdf`
  - Glossários 2024/2025: Água, Esgoto e Gestão Municipal
  - `copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx`
- **Bases municipais extraídas seletivamente via HTTP Range (`206 Partial Content`):**
  - `SINISA_Resultados_Ref2024.zip` (`19.078.026 B` remoto; `8.355.858 B` baixados via Range) -> `sinisa_agua_2024_rmb.json`
  - `SINISA_ESGOTO_Planilhas_2024.zip` (`8.656.342 B` remoto; `3.926.638 B` baixados via Range) -> `sinisa_esgoto_2024_rmb.json`
- **Derivados:** `data/kw-08/interim/sinisa_2024_rmb_consolidado.csv`, `data/kw-08/interim/snis_sinisa_correspondencia_oficial.csv`, `data/kw-08/interim/sinisa_acertar_de_para_matches.json`.

### 2.3 DATASUS SIH-RD (`.dbc`) UF PA (2025-01 a 2026-09)

- **Origem:** `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDPA{2501..2512,2601..2609}.dbc` e `/Doc/IT_SIHSUS_1603.pdf`
- **Método:** `FTP-RETR` passivo (`ftplib`), decodificação PKWARE/DCL -> DBF em memória via biblioteca C dedicada (`projects/kw-08/scripts/dbc_explode.c` + `dbc_decoder.py`), sem gravar arquivos `.dbf` nem exportar identificadores individuais (`N_AIH`, `CGC_HOSP`, `CEP`, `NASC`).
- **Volume:** 21 arquivos `.dbc` decodificados com conferência integral de contagem (`row_count == n_rec`), gerando `2.425` registros filtrados da RMB com CID-10 `A00-A09` (`DIAG_PRINC` ou secundário) e tabela de cobertura de `168` competências-município.
- **Derivados:** `data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `data/kw-08/interim/sih_rd_pa_cobertura_competencia_municipio.csv`.

### 2.4 INMET Dados Históricos (2025 e 2026 — UF PA completo)

- **Origem:** `https://portal.inmet.gov.br/uploads/dadoshistoricos/{2025,2026}.zip`
- **Método:** `GET-Range` (`curl -4 --http1.1 -A "Mozilla/5.0"`) inspecionando 33 estações PA em 2025 e 32 estações PA em 2026.
- **Reconciliação KW-04:** `inmet_A201_2025.csv` e `inmet_A202_2025.csv` de KW-04 conferem byte-a-byte com o conteúdo extraído de `2025.zip` (`raw_eq=True`).
- **Expansão 2026 e vizinhança PA:** extraídos `inmet_A201_2026.csv` e `inmet_A202_2026.csv` (`2026/01/01..2026/10/31`) e as 3 estações externas mais próximas em `.csv.gz` determinístico (`A227` Soure `80,96 km`, `A213` Tomé-Açu `127,40 km`, `A236` Cametá `140,83 km`).
- **Derivado:** `data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv`.

### 2.5 ANA / SNIRH HydroWeb (Sonda de Disponibilidade — Bloco B6)

- **Status:** **Indisponível / Bloqueado sem autenticação nesta execução** (`usable_data_obtained: false` em [sources/kw-08/ana_availability_probe.json](ana_availability_probe.json)).
- **Endpoints sondados:**
  - `telemetriaws1.ana.gov.br/ServiceANA.asmx?WSDL` -> HTTP `200` (apenas definição WSDL)
  - `telemetriaws1.ana.gov.br/ServiceANA.asmx/HidroInventario?...` -> HTTP `500` (`Missing parameter: nmMunicipio`)
  - `www.snirh.gov.br/hidroweb/rest/api/documento/convencionais` -> HTTP `401` (`Token de Autenticação da API Inexistente ou mal Formatado`)
  - `www.ana.gov.br/hidrowebservice/EstacoesTelemetricas/HidroInventarioEstacoes/v1` -> HTTP `401` (`Unauthorized`)
  - `dadosabertos.ana.gov.br/api/3/action/package_search?q=hidroweb` -> HTTP `404`

### 2.6 Consolidação Científica KW-08.1 (Derivados e Figuras Vetoriais)

- **Tabelas e métricas (`data/kw-08/processed/`):** `kw08_1_sih_reconciliation_table.csv`, `kw08_1_sih_2024_in_2025_lag.csv` (`188` registros 2024->2025), `kw08_1_snis_sinisa_comparability_matrix.csv` (`7` linhas normativas), `kw08_1_municipal_scientific_matrix.csv` (`640` linhas), `kw08_1_missing_data_audit.csv` e `kw08_1_exploratory_stats.json`.
- **Visualizações exploratórias (`knowledge/kw-08/figures/`):** `5` arquivos `.svg` puros (`fig01` a `fig05`), todos catalogados com SHA-256 em [metadata-manifest.json](metadata-manifest.json).

### 2.7 Validação Estatística e Robustez KW-08.2 (Derivados e Diagnósticos SVG)

- **Tabelas e diagnósticos (`data/kw-08/processed/`):** `kw08_2_municipal_analytical_matrix_wide.csv` (`80` linhas × `31` colunas), `kw08_2_municipal_matrix_wide_metadata.json`, `kw08_2_belem_lag_robustness_comparison.csv`, `kw08_2_sanitation_sensitivity_loo.csv`, `kw08_2_missing_data_taxonomy.csv`, `kw08_2_evidence_matrix.csv` e `kw08_2_robustness_summary.json`.
- **Visualizações diagnósticas (`knowledge/kw-08/figures/`):** `3` arquivos `.svg` puros (`fig06` a `fig08`), elevando o total de figuras vetoriais rastreadas para `8`.

### 2.8 Estratégia Analítica e Modelagem Explicativa KW-08.3

- **Tabelas e diagnósticos (`data/kw-08/processed/`):** `kw08_3_evidence_review_separated.csv`, `kw08_3_sih_epi_characterization.csv`, `kw08_3_sih_cid10_subgroups.csv`, `kw08_3_territorial_vulnerability_matrix.csv`, `kw08_3_prioritization_scenarios.csv`, `kw08_3_explanatory_modeling_diagnostics.csv` e `kw08_3_strategy_summary.json`.
- **Visualizações (`knowledge/kw-08/figures/`):** `3` arquivos `.svg` puros (`fig09` a `fig11`), totalizando `11` gráficos SVG rastreados em [metadata-manifest.json](metadata-manifest.json).

### 2.9 Reconciliação Epidemiológica e Protocolo IARA KW-08.4

- **Tabelas e diagnósticos versionados (`data/kw-08/processed/`):** `kw08_4_sih_rd_reconciliation_bridge.csv`, `kw08_4_nb2_stability_diagnostics.csv`, `kw08_4_territorial_sensitivity_matrix.csv` e `kw08_4_validation_summary.json` (os artefatos locais `kw08_4_sih_rd_excluded_177_nonresidents.csv` e `kw08_4_epi_audit_check.csv` permanecem fora do Git sob Option C, com comando de regeneração em `metadata-manifest.json`).
- **Documentos científicos, protocolo e fechamento (`knowledge/kw-08/`):** `kw08-4-epidemiological-audit-report.md`, `kw08-4-model-stability-report.md`, `kw08-4-iara-scientific-protocol.md` e `kw08-final-closure-report.md`.

### 2.10 Privacidade, Controle de Divulgação Cruzado e Reprodutibilidade KW-08.5 / KW-08.6

- **Script gerador e manifesto:** `projects/kw-08/scripts/run_kw08_5_privacy_hardening.py` e `projects/kw-08/scripts/build_kw08_manifest.py`.
- **Artefatos publicáveis seguros (`git_tracked: true`, `10` arquivos):**
  - `data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv`
  - `data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv`
  - `data/kw-08/processed/kw08_5_epi_audit_check_public.csv`
  - `data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv`
  - `data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv`
  - `data/kw-08/processed/kw08_5_exploratory_stats_public.json`
  - `data/kw-08/processed/kw08_5_strategy_summary_public.json`
  - `data/kw-08/processed/kw08_5_validation_summary_public.json`
  - `knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg`
  - `data/kw-08/processed/kw08_5_disclosure_control_log.json`
- **Artefatos derivados mantidos apenas localmente (`git_tracked: false` no `.gitignore` e em `metadata-manifest.json`, `11` arquivos + `23` brutos = `34`):** `sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `kw08_1_sih_2024_in_2025_lag.csv`, `kw08_4_sih_rd_excluded_177_nonresidents.csv` (individuais SIH-RD); `kw08_3_sih_epi_characterization.csv`, `kw08_3_sih_cid10_subgroups.csv`, `kw08_4_epi_audit_check.csv`, `fig09_sih_epi_profile_cid10_age_sex.svg` (detalhados `< 5`); `kw08_1_exploratory_stats.json`, `kw08_3_strategy_summary.json`, `kw08_4_validation_summary.json`, `kw08_4_sih_rd_reconciliation_bridge.csv` (originais de risco cruzado KW-08.6).
- **Relatórios de auditoria e governança (`knowledge/kw-08/`):** `kw08-precommit-privacy-review.md`, `kw08-5-privacy-hardening-report.md` e `kw08-6-final-disclosure-audit.md`.
