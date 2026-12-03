# Auditoria Final de Divulgação Cruzada e Prontidão de Commit — KW-08.6

- **Data de referência:** `2026-12-03`
- **Escopo:** resolução integral do risco residual apontado na [kw08-5-privacy-hardening-report.md](kw08-5-privacy-hardening-report.md), auditoria cruzada completa de todos os artefatos candidatos ao commit `KW-08` (CSV, JSON, SVG, PDF, XLS/XLSX, scripts e Markdown) e reconciliação final do inventário sob [AGENTS.md](../../AGENTS.md).
- **Restrições observadas:** nenhum dado original ou resultado científico histórico foi alterado; nenhum arquivo local foi apagado; nenhuma operação de `git add`, `git commit` ou `git push` foi executada.

---

## 1. Investigação matemática do risco residual (`pct_urgencia` em `2026*`) e resolução

Em `data/kw-08/processed/kw08_3_strategy_summary.json` (seção `bloco2_epi_characterization["2026_CMPT_9M_PARCIAL"]`), o campo `pct_urgencia` registrava percentual com duas casas decimais (`> 99%`) aplicado sobre o denominador conhecido `n_aihs_res_rmb = 930`.

Como $\text{round}(930 \times \text{pct\_urgencia} / 100)$ recupera deterministicamente a contagem inteira de urgências e $930 - n_{\text{urgência}}$ recupera a contagem complementar `Eletivo (< 5)`, a presença simultânea de `pct_urgencia` e `930` no conjunto publicável anulava a supressão primária e complementar aplicada em `kw08_5_sih_epi_characterization_public.csv`.

A inspeção completa de todos os campos de `kw08_3_strategy_summary.json` verificou ainda que:
- `bloco2_epi_characterization["2025_CMPT_12M"]`: `n_aihs_res_rmb = 1318`, `pct_lt5 = 52.73` (`695`), `pct_urgencia = 99.47` (`1311`, complementar `Eletivo = 7 >= 5`), `obitos_n = 23` — todas as células implícitas têm frequência **`>= 7`**;
- `bloco2_epi_characterization["2026_CMPT_9M_PARCIAL"]`: `pct_lt5 = 48.28` (`449`), `obitos_n = 15` (`>= 15`); apenas `pct_urgencia` em `2026*` produzia complementar `< 5`;
- `bloco1_review_kw08_2`, `bloco3_territorial_scenarios` e `bloco4_explanatory_modeling`: contêm estatísticas inferenciais (`rho`, `p`, `IRR`, `NB2 alpha`, escores territoriais `0..1`), sem contagens clínicas pequenas.

**Resolução aplicada (sem alterar resultados históricos):**
1. O arquivo original `data/kw-08/processed/kw08_3_strategy_summary.json` foi movido para `git_tracked: false` no `.gitignore` e em `metadata-manifest.json`, mantido apenas localmente.
2. Foi criada a versão pública sanitizada [kw08_5_strategy_summary_public.json](../../data/kw-08/processed/kw08_5_strategy_summary_public.json), na qual `"pct_urgencia"` em `2026_CMPT_9M_PARCIAL` é `null`, acompanhada de `"pct_urgencia_faixa_sdc": ">99% (suprimido por SDC k>=5: complementar <5)"`.
3. A mesma atualização foi aplicada na tabela descritiva de [kw08-3-analytical-strategy-and-modeling-report.md](kw08-3-analytical-strategy-and-modeling-report.md#L31).

---

## 2. Auditoria cruzada de divulgação sobre todo o conjunto candidato

A inspeção cruzada entre `CSV`, `JSON`, `SVG` e `Markdown` detectou **quatro vetores adicionais** de exposição ou reconstrução indireta de células `< 5` além de `pct_urgencia` em `2026*`, todos imediatamente remediados na `KW-08.6`:

| Achado na auditoria cruzada | Vetor de reconstrução / exposição detectado | Resolução aplicada na KW-08.6 |
| :--- | :--- | :--- |
| **V1. Proporções em `kw08_5_sih_cid10_subgroups_public.csv`** | Em `kw08_5_sih_cid10_subgroups_public.csv` (v1), o complemento de `pct_urgencia` (`n_aihs × (1 - pct_urgencia/100)`) permitia reconstruir as contagens `Eletivo (< 5)` por subgrupo e recuperar o total suprimido em `2026*`, enquanto `pct_lt5_anos` em `Outros_A00_A03_A05_A07` expunha contagem `< 5` (e era reconstruível contra os totais `695` e `449`). | Em `run_kw08_5_privacy_hardening.py`: suprimido **`pct_urgencia`** em todas as `8` linhas (`""`) e suprimido **`pct_lt5_anos`** tanto em **`Outros_A00_A03_A05_A07`** (primária) quanto em **`A04`** (complementar) nos dois períodos. Em `A09` (`652`/`409`) e `A08` (`25`/`14`), `k_pos` e `k_neg` permanecem `>= 14`. |
| **V2. `data/kw-08/processed/kw08_1_exploratory_stats.json`** | Expunha contagem individual `< 5` (`A049`) em `belem_lag_by_diag` e células `< 5` na distribuição de lag 2024→2025. | Movido para `git_tracked: false` (Option C); substituído por [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json) com `belem_lag_by_diag = {"A09": 180, "Outros_A00_A08_reagrupado": 8}` e `belem_lag_months_distribution = {"1_a_2": 14, "3": 174}` (e texto sincronizado em `kw08-1-scientific-consolidation-report.md`). |
| **V3. `data/kw-08/processed/kw08_4_validation_summary.json`** | Expunha contagem `< 5` para `Ananindeua` em `excluded_by_mov_hospital_rmb` no detalhamento dos `177` não residentes excluídos. | Movido para `git_tracked: false` (Option C); substituído por [kw08_5_validation_summary_public.json](../../data/kw-08/processed/kw08_5_validation_summary_public.json), reagrupando `"Marituba + Ananindeua (reagrupado SDC)": 9` (`>= 5`; e texto sincronizado em `kw08-4`, `kw08-final-closure-report.md` e `kw08-precommit-privacy-review.md`). |
| **V4. `data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv`** | A coluna textual `justificativa` nas `21` linhas `POR_ARQUIVO_DBC` citava mensalmente `mov_fora_rmb` com valores `< 5` em quase todos os meses. | Movido para `git_tracked: false` (Option C); substituído por [kw08_5_sih_rd_reconciliation_bridge_public.csv](../../data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv) com `justificativa` contendo exclusivamente totais `>= 5` (`interim`, `res_rmb_total`, `excluidos_nao_res_mov_rmb`), mantendo a soma global `2.204 + 44 = 2.248` na linha `RESUMO_ETAPA`. |

Verificações adicionais confirmadas nos demais candidatos:
- **`CSV` individuais e quase-identificadores:** zero arquivos com `N_AIH` ou (`dt_inter` + `dt_saida`) no conjunto rastreável (`11` arquivos sob `LOCAL_ONLY_EXCLUSIONS` + `23` brutos pesados = `34` excluídos no `.gitignore`).
- **Demais `JSON` (`kw08_2_robustness_summary.json`, `kw08_2_municipal_matrix_wide_metadata.json`, `kw08_5_disclosure_control_log.json`, `kw08_integration_summary.json`):** contêm métricas estruturais/estatísticas ou contagens municipais anuais sem exposição clínica `< 5` indevida (salvo séries anuais equivalentes ao TABNET de `KW-04`/`KW-05`, analisadas na Seção 7).
- **`11` figuras `.svg` publicáveis (`fig01..fig08`, `fig09_..._public.svg`, `fig10..fig11`):** `fig09_..._public.svg` tem contagem mínima `12`; nenhuma figura de caracterização clínica exibe células `1..4` (apenas `fig04` reflete os totais anuais de `2025` equivalentes ao TABNET de `KW-05`).
- **`sources/kw-08/` e `data/kw-08/raw/` versionáveis:** contêm somente tabelas públicas IBGE/SINISA/INMET extra `.csv.gz`, dicionário PDF SIHSUS e metadados de proveniência (`URL`, `SHA-256`, `rehydration_command`).

---

## 3. Consistência e reconciliação formal de inventário

A aparente diferença numérica entre `103 = 73 + 30` (manifesto pré-KW-08.6), `108` (candidatos Git pré-KW-08.6), **`107 = 73 + 34`** (manifesto pós-KW-08.6) e **`109`** (candidatos ao futuro commit pós-KW-08.6) decorre exclusivamente de três conjuntos bem definidos e disjuntos:

| Conjunto / Escopo | Contagem pré-KW-08.6 | Contagem pós-KW-08.6 | Composição exata |
| :--- | :---: | :---: | :--- |
| **A. Catálogo completo do manifesto (`metadata-manifest.json`)** | `103` (`73 + 30`) | **`107`** (`73 + 34`) | Registra exclusivamente arquivos de **dados, sondas e figuras** em `data/kw-08/`, `sources/kw-08/{baseline,ana}*` e `knowledge/kw-08/figures/`. |
| **A1. Entradas `git_tracked: true` no manifesto** | `73` | **`73`** (`14.639.562` B) | `6` `interim/` + `29` `processed/` (`-4` originais cruzados `+4` `*_public.*`) + `25` `raw/` leves + `2` JSONs sondas + `11` SVGs públicos. |
| **A2. Entradas `git_tracked: false` no manifesto (`.gitignore`)** | `30` | **`34`** (`72.257.161` B) | `21` `.dbc` + `2` INMET 2026 + `3` individuais SIH-RD + `4` detalhados KW-08.5 + `4` cruzados KW-08.6. **Não entram no commit.** |
| **B. Arquivos versionáveis da KW-08 não catalogados como dados no manifesto** | `33` | **`34`** | `1` checklist (`evaluations/kw-08/checklist-kw08.md`) + **`13`** relatórios `.md` (`knowledge/kw-08/*.md`, `+1` com este relatório) + `14` arquivos em `projects/kw-08/` (`13` em `scripts/` + `1` em `tests/`) + `6` arquivos de meta-proveniência em `sources/kw-08/`. |
| **Total de arquivos novos não rastreados (`A1 + B = ??`)** | `106` | **`107`** | Exatamente `73 + 34 = 107` arquivos listados por `git ls-files --others --exclude-standard`. |
| **C. Arquivos rastreados modificados (`M`)** | `2` | **`2`** | `.gitignore` e `projects/kw-07/tests/test_kw07_orchestrator.py`. |
| **Total nominal de candidatos ao futuro commit (`A1 + B + C`)** | `108` | **`109`** | **Biunívoco 1-para-1 com o estado atual do Git.** |

---

## 4. Lista nominal dos `109` arquivos publicáveis candidatos ao commit

### 4.1 Modificados (`2`)
1. `.gitignore`
2. `projects/kw-07/tests/test_kw07_orchestrator.py`

### 4.2 Novos não rastreados (`107`)
- **`data/kw-08/interim/` (`6`):** `ibge_estimativas_2024_2026_revisoes_rmb.csv`, `inmet_pa_rmb_cobertura_distancias.csv`, `sih_rd_pa_cobertura_competencia_municipio.csv`, `sinisa_2024_rmb_consolidado.csv`, `sinisa_acertar_de_para_matches.json`, `snis_sinisa_correspondencia_oficial.csv`.
- **`data/kw-08/processed/` (`29`):** `iara_panel_v2_rmb_2017_2026.csv`, `kw08_1_missing_data_audit.csv`, `kw08_1_municipal_scientific_matrix.csv`, `kw08_1_sih_reconciliation_table.csv`, `kw08_1_snis_sinisa_comparability_matrix.csv`, `kw08_2_belem_lag_robustness_comparison.csv`, `kw08_2_evidence_matrix.csv`, `kw08_2_missing_data_taxonomy.csv`, `kw08_2_municipal_analytical_matrix_wide.csv`, `kw08_2_municipal_matrix_wide_metadata.json`, `kw08_2_robustness_summary.json`, `kw08_2_sanitation_sensitivity_loo.csv`, `kw08_3_evidence_review_separated.csv`, `kw08_3_explanatory_modeling_diagnostics.csv`, `kw08_3_prioritization_scenarios.csv`, `kw08_3_territorial_vulnerability_matrix.csv`, `kw08_4_nb2_stability_diagnostics.csv`, `kw08_4_territorial_sensitivity_matrix.csv`, `kw08_5_disclosure_control_log.json`, `kw08_5_epi_audit_check_public.csv`, `kw08_5_exploratory_stats_public.json`, `kw08_5_sih_2024_in_2025_lag_summary_public.csv`, `kw08_5_sih_cid10_subgroups_public.csv`, `kw08_5_sih_epi_characterization_public.csv`, `kw08_5_sih_rd_reconciliation_bridge_public.csv`, `kw08_5_strategy_summary_public.json`, `kw08_5_validation_summary_public.json`, `kw08_coverage_matrix.csv`, `kw08_integration_summary.json`.
- **`data/kw-08/raw/` (`25`):** `datasus_sih_rd/IT_SIHSUS_1603.pdf`; `ibge/` (`POP2024_20241101.xls`, `POP2024_20241230.xls`, `POP2025_20251031.xls`, `POP2025_20260113.xls`, `POP2025_20260828.xls`, `POP2026_20261029.xlsx`, `estimativa_dou_2024.xls`, `estimativa_dou_2025.xls`, `estimativa_dou_2026.xlsx`); `inmet_pa_extra/` (`inmet_A213_2025.csv.gz`, `inmet_A213_2026.csv.gz`, `inmet_A227_2025.csv.gz`, `inmet_A227_2026.csv.gz`, `inmet_A236_2025.csv.gz`, `inmet_A236_2026.csv.gz`); `sinisa/` (`230125_De_Para_SINISA_SNIS_ACERTARVersofinal.xlsx`, `GlossrioIndicadores_ESGOTO_2024.pdf`, `GlossriodeIndicadores_GUA_2024.pdf`, `GlossriodeInformaes_GESTAOMUNICIPAL_2025.pdf`, `Planilha_De_Para_SINISA_SNIS_ACERTAR___20250623.pdf`, `copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx`, `sinisa_agua_2024_rmb.json`, `sinisa_esgoto_2024_rmb.json`, `sinisa_gestao_municipal_2024_rmb.json`).
- **`evaluations/kw-08/` (`1`):** `checklist-kw08.md`.
- **`knowledge/kw-08/figures/` (`11`):** `fig01_population_evolution_rmb_2017_2026.svg`, `fig02_sanitation_water_sewage_rmb_2017_2024.svg`, `fig03_sih_a00_a09_evolution_rmb_2017_2026.svg`, `fig04_sih_municipal_distribution_res_vs_loc.svg`, `fig05_exploratory_sanitation_precip_vs_sih.svg`, `fig06_belem_acf_pacf_diagnostics.svg`, `fig07_belem_trend_seasonality_residuals.svg`, `fig08_belem_original_vs_adjusted_lags.svg`, `fig09_sih_epi_profile_cid10_age_sex_public.svg`, `fig10_territorial_prioritization_scenarios.svg`, `fig11_explanatory_count_models_belem.svg`.
- **`knowledge/kw-08/` (`13`):** `kw08-1-missing-data-report.md`, `kw08-1-scientific-consolidation-report.md`, `kw08-2-statistical-robustness-report.md`, `kw08-3-analytical-strategy-and-modeling-report.md`, `kw08-3-research-and-modeling-plan.md`, `kw08-4-epidemiological-audit-report.md`, `kw08-4-iara-scientific-protocol.md`, `kw08-4-model-stability-report.md`, `kw08-5-privacy-hardening-report.md`, `kw08-6-final-disclosure-audit.md`, `kw08-acquisition-and-integration-report.md`, `kw08-final-closure-report.md`, `kw08-precommit-privacy-review.md`.
- **`projects/kw-08/` (`14`):** `scripts/` (`build_initial_inventory.py`, `build_kw08_integration.py`, `build_kw08_manifest.py`, `collect_datasus_sih_rd.py`, `collect_ibge_sinisa.py`, `collect_inmet_ana.py`, `dbc_decoder.py`, `dbc_explode.c`, `run_kw08_1_scientific_consolidation.py`, `run_kw08_2_robustness_validation.py`, `run_kw08_3_strategy_and_modeling.py`, `run_kw08_4_reconciliation_and_validation.py`, `run_kw08_5_privacy_hardening.py`) e `tests/test_kw08_integrity.py`.
- **`sources/kw-08/` (`8`):** `ana_availability_probe.json`, `baseline-data-inventory.json`, `ingestion-log.json`, `metadata-manifest.json`, `records_datasus.json`, `records_ibge_sinisa.json`, `records_inmet_ana.json`, `source-inventory.md`.

---

## 5. Resultados das suítes de testes e reprodutibilidade em clone limpo

Regressão completa executada após todas as edições (`39/39 passed`, `0` falhas, `0` skipped):

- `projects/kw-08/tests/test_kw08_integrity.py`: **`7 passed`** (incluindo `test_kw08_6_cross_artifact_proportion_and_json_disclosure_audit` e `test_kw08_5_clean_clone_reproducibility_without_local_sih_files` em `git clone --no-hardlinks` real sem nenhum dos `34` arquivos locais);
- `projects/kw-07/tests/test_kw07_orchestrator.py`: **`10 passed`**;
- `projects/kw-05/tests/test_kw05_evals.py`: **`10 passed`**;
- `projects/kw-04/tests/test_kw04_integrity.py`: **`12 passed`** (incluindo verificação integral de links relativos `.md` e higiene LF/EOF/privacidade no clone limpo e no workspace).

---

## 6. Hashes SHA-256 dos artefatos determinísticos (`KW-08.5` / `KW-08.6`)

Confirmada idêntica assinatura SHA-256 em duas execuções consecutivas de `run_kw08_5_privacy_hardening.py`:

| Artefato público seguro (`git_tracked: true`) | Bytes | SHA-256 verificada (2x determinística) |
| :--- | --: | :--- |
| `data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv` | `11.389` | `cf804c3fb73c1fba30d982b159f610d4e69af8b06449b7938c51ea2d162c0816` |
| `data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv` | `3.345` | `5944f98e3390e0fca67882ecd21d823b0d5a810238d886ba2a1b277de49a8825` |
| `data/kw-08/processed/kw08_5_epi_audit_check_public.csv` | `5.806` | `290ca21156257faf9079b305497a478d833708ef2aed9613feb7b35b70b43ece` |
| `data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv` | `749` | `a0ccd4d606690cc2a8b67a8520499df1d45e3ee51c17a00a3a2457df80f84913` |
| `data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv` | `6.117` | `6ad6b9cdddfcbb1f86ddb178071b7936dc4a260b7a2d6ae994c0607edbb855f6` |
| `data/kw-08/processed/kw08_5_exploratory_stats_public.json` | `13.455` | `61b14950f00be7748b78a0d69249880880e674d34ed82e21e36a9ab7b4d266d4` |
| `data/kw-08/processed/kw08_5_strategy_summary_public.json` | `23.810` | `682d1631d92008b950a4f75f43041c3939ad058fb4bcdac1c6b19939854a8088` |
| `data/kw-08/processed/kw08_5_validation_summary_public.json` | `8.156` | `edd2c115dbf92d72ded78e5a14e95aa67aae590da80fe61fccb59831aab6d701` |
| `knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg` | `5.333` | `c2276e18c45517adf1e9e6894bf42867a6477b3c2f426b401a6b350ae33b8b9d` |
| `data/kw-08/processed/kw08_5_disclosure_control_log.json` | `2.962` | `1e1ddcf4bc2b82f10ba7b11dee089658192dc6a114bb858c20850f4db61b8df6` |

Todos os `34/34` arquivos locais sob `.gitignore` permanecem íntegros em disco com SHA-256 idêntico ao manifesto.

---

## 7. Riscos ainda existentes explicitamente justificados por evidência

1. **Séries mensais/anuais municipais equivalentes ao TABNET público (`iara_panel_v2_rmb_2017_2026.csv`, `sih_rd_pa_cobertura_competencia_municipio.csv`, `kw08_1_sih_reconciliation_table.csv`, `kw08_5_exploratory_stats_public.json` seção `bloco6_municipal_distribution_2025_2026` e `fig04`):**
   - Municípios menores da RMB (como Santa Bárbara do Pará, `~22,5 mil` hab.) possuem contagens anuais ou mensais entre `1` e `4` AIHs para o capítulo amplo `CID-10 A00–A09`.
   - *Justificativa de aceitação documental e epistêmica:* essa exata granularidade (`município × mês/ano` apenas para total `A00–A09` e `<5` anos) replica o tabulado agregado público oficial do TABNET/DATASUS já versionado nas missões consolidadas **KW-04** (`a81131d`) e **KW-05** (`dfb123e`), sem expor datas diárias, sexo, idade exata, subgrupo clínico CID-10 específico, hospital de atendimento nem desfecho de óbito.
2. **Reconstrução em clone limpo dos `11` derivados locais:** depende da reidratação prévia dos `21` `.dbc` via comandos FTP/SHA-256 em `metadata-manifest.json`; na ausência dos `.dbc`, todos os `73` artefatos versionáveis e os `39/39` testes continuam operacionalmente válidos.

---

## 8. Veredito final de prontidão

**`APROVADO PARA STAGING NOMINAL E COMMIT LOCAL (`109` ARQUIVOS CANDIDATOS)`** — zero riscos residuais não tratados de reconstrução `< 5` nos artefatos `*_public.*` e zero registros individuais no conjunto versionável, comprovado por `39/39` testes aprovados e reconciliação exata Git × manifesto.
