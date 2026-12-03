# Relatório KW-08.5 — Hardening de Privacidade, Controle de Divulgação e Fechamento de Reprodutibilidade

- **Data de referência:** `2026-12-03`
- **Escopo:** implementação integral das recomendações de [kw08-precommit-privacy-review.md](kw08-precommit-privacy-review.md) sem alteração de resultados científicos originais, sem exclusão de arquivos locais e sem operações de staging/commit/push.
- **Referências de governança:** [AGENTS.md](../../AGENTS.md), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) e [checklist-kw08.md](../../evaluations/kw-08/checklist-kw08.md).

---

## 1. Decisões por arquivo

| Arquivo | Categoria | Situação Git após KW-08.5 | Decisão aplicada |
| :--- | :--- | :--- | :--- |
| `data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv` | Individual SIH-RD (`2.425` AIHs) | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Regenerável deterministicamente via `collect_datasus_sih_rd.py` a partir dos `21` `.dbc`. |
| `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv` | Individual SIH-RD (`177` AIHs) | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Prova agregada em `kw08_4_sih_rd_reconciliation_bridge.csv` e `kw08_4_validation_summary.json`; regenerável via `run_kw08_4_reconciliation_and_validation.py`. |
| `data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` | Individual SIH-RD (`188` AIHs) | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Substituído na divulgação pública por [kw08_5_sih_2024_in_2025_lag_summary_public.csv](../../data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv). |
| `data/kw-08/processed/kw08_3_sih_epi_characterization.csv` | Agregado detalhado com células `< 5` | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Substituído por [kw08_5_sih_epi_characterization_public.csv](../../data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv). |
| `data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv` | Agregado detalhado com células `< 5` | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Substituído por [kw08_5_sih_cid10_subgroups_public.csv](../../data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv). |
| `data/kw-08/processed/kw08_4_epi_audit_check.csv` | Auditoria detalhada com células `< 5` | **`git_tracked: false`** (no `.gitignore`) | **Excluído do Git, preservado localmente.** Substituído por [kw08_5_epi_audit_check_public.csv](../../data/kw-08/processed/kw08_5_epi_audit_check_public.csv). |
| `knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex.svg` | Figura SVG com contagens `< 5` | **`git_tracked: false`** (no `.gitignore`) | **Excluída do Git, preservada localmente.** Substituída por [fig09_sih_epi_profile_cid10_age_sex_public.svg](figures/fig09_sih_epi_profile_cid10_age_sex_public.svg). |
| `data/kw-08/raw/datasus_sih_rd/RDPA2501..2609.dbc` (`21`) e `data/kw-08/raw/inmet/inmet_A20{1,2}_2026.csv` (`2`) | Microdados/séries brutas pesadas | **`git_tracked: false`** (no `.gitignore`) | **Inalterados localmente** sob política **Option C (Hybrid)** (`71.910.733` bytes). |
| `data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv` | Agregado seguro SDC (`87` linhas) | **`git_tracked: true`** | **Aprovado.** Controle de divulgação `k >= 5` sem reconstrução por diferença. |
| `data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv` | Agregado seguro SDC (`8` linhas) | **`git_tracked: true`** | **Aprovado.** Subgrupos reagrupados + supressão primária e complementar em `obitos_n`. |
| `data/kw-08/processed/kw08_5_epi_audit_check_public.csv` | Auditoria segura SDC (`30` linhas) | **`git_tracked: true`** | **Aprovado.** Todas as linhas com `delta_n = 0` e `CONFERIDO_EXATO`. |
| `data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv` | Resumo agregado lag (`5` linhas) | **`git_tracked: true`** | **Aprovado.** Soma `188` sem datas diárias nem células `< 5`. |
| `knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg` | Figura SVG segura SDC | **`git_tracked: true`** | **Aprovado.** Exibe apenas categorias com `n >= 12` (`k >= 5`). |
| `data/kw-08/processed/kw08_5_disclosure_control_log.json` | Log de controle de divulgação | **`git_tracked: true`** | **Aprovado.** Registro auditável das supressões, reagrupamentos e verificações. |

---

## 2. Inventário antes e depois (transição no manifesto)

| Marco | Catalogados (`metadata-manifest.json`) | Rastreados em Git (`git_tracked: true`) | Somente locais / `.gitignore` (`git_tracked: false`) | Explicação da transição |
| :--- | :---: | :---: | :---: | :--- |
| **Pré-KW-08.5** | `97` | **`74`** (`14.904.868` B) | **`23`** (`71.910.733` B) | Linha de base pós-KW-08.4 (`21` `.dbc` + `2` INMET 2026 no `.gitignore`). |
| **Passo 1 (Privacidade: `-3` individuais)** | `97` | **`71`** | **`26`** | Retirada exata dos `3` CSVs individuais (`270.069` B) para o `.gitignore`. Cumpre integralmente a meta proposta de `74 -> 71` e `23 -> 26`. |
| **Passo 2 (SDC: `-4` detalhados `< 5`)** | `97` | **`67`** | **`30`** | Retirada dos `3` detalhados `< 5` + `fig09` original (`26.296` B) para evitar qualquer célula `{1..4}` no conjunto publicável. |
| **Passo 3 (`+6` seguros `kw08_5_*`)** | **`103`** | **`73`** (`14.637.266` B) | **`30`** (`72.206.433` B) | Inclusão determinística dos `6` artefatos públicos seguros (`+28.763` B brutos / `-267.602` B líquidos no Git). |

---

## 3. Regras de supressão e reagrupamento (Controle Estatístico de Divulgação — SDC)

Limiar mínimo aplicado: **`k = 5`** (nenhuma contagem divulgada em `{1, 2, 3, 4}` nem passível de reconstrução por subtração contra os totais `1.318` em `2025` e `930` em `2026*`):

1. **`kw08_5_sih_epi_characterization_public.csv` (`87` linhas vs. `105` originais):**
   - **Supressão primária + complementar (`carater_atendimento`, `2026_CMPT_9M_PARCIAL`):** `Eletivo` (`< 5`) recebeu `SUPRIMIDO_PRIMARIO (<5)` e `Urgencia` recebeu `SUPRIMIDO_COMPLEMENTAR` (`n_aihs = ""`, `pct_no_periodo = ""`), evitando reconstrução via `930 - Urgencia`. Em `2025_CMPT_12M` (`Eletivo = 7 >= 5`, `Urgencia = 1311`), ambas permanecem integrais.
   - **Reagrupamento territorial (`municipio_residencia`):** fusão de `Benevides` + `Santa Bárbara do Pará` na categoria `Benevides + Santa Bárbara do Pará (reagrupado)` (`codigo_bruto = 150150+150635`), elevando as contagens para `11` (`2025`, `0,83%`) e `9` (`2026*`, `0,97%`). *Perda de informação:* não se distingue separadamente `Benevides` de `Santa Bárbara` nesta tabela marginal (os totais anuais equivalentes ao TABNET permanecem no painel anual `iara_panel_v2`).
   - **Reagrupamento externo (`municipio_internacao_dos_residentes_rmb`):** fusão de todos os códigos `Externo RMB (*)` na categoria única `Outros municípios PA (fora da RMB)` (`codigo_bruto = EXTERNO_RMB_PA`), resultando em `24` (`2025`, `1,82%`) e `20` (`2026*`, `2,15%`). *Perda de informação:* elimina a exposição de `11+` municípios externos com `1..4` casos sem afetar a soma de `44` internações fora da RMB.
2. **`kw08_5_sih_cid10_subgroups_public.csv` (`8` linhas vs. `14` originais):**
   - **Reagrupamento clínico CID-10:** `A00`, `A01`, `A02`, `A05` e `A06` foram consolidados em **`Outros_A00_A03_A05_A07`** (`12` AIHs em `2025`, `0,91%`, média `2,83` diárias, `R$ 5.187,85`; `13` AIHs em `2026*`, `1,40%`, média `4,31` diárias, `R$ 13.344,96`), com todas as estatísticas recomputadas diretamente dos `21` `.dbc` locais pelo script `run_kw08_5_privacy_hardening.py`.
   - **Supressão primária + complementar em óbitos (`obitos_n`):** `A09` (`16` em `2025`; `10` em `2026*`) permanece pública (`>= 5`); `A08` e `A04` (`obitos < 5`) recebem `SUPRIMIDO_PRIMARIO (<5)`; **`Outros_A00_A03_A05_A07`** recebe **`SUPRIMIDO_COMPLEMENTAR`**, deixando `3` categorias suprimidas por período (`soma residual = 7` em `2025` e `5` em `2026*`). Isso impede matematicamente a reconstrução de qualquer contagem pequena ou do óbito isolado (`n = 1`) de `A04` em `2026*`.
3. **`kw08_5_epi_audit_check_public.csv` (`30` linhas vs. `36` originais):**
   - Espelha exatamente o reagrupamento CID-10 e a supressão de `carater_atendimento` `2026*`, preservando `delta_n = 0`, `delta_pct = 0.0` e `status_auditoria = CONFERIDO_EXATO` em `30/30` linhas.
4. **`kw08_5_sih_2024_in_2025_lag_summary_public.csv` (`5` linhas vs. `188` linhas individuais):**
   - Substitui as `188` linhas individuais por dois cortes agregados sem datas diárias (`COMPETENCIA_MES_FAIXA_LT5`, mínimo `7 >= 5`, e `FAIXA_LAG_MESES`, reagrupando `lag 1` e `lag 2` em `lag_1_a_2_meses = 14 >= 5` + `lag_3_meses = 174`), preservando o total `188`.
5. **`fig09_sih_epi_profile_cid10_age_sex_public.svg`:**
   - Exibe apenas `A09`, `A08`, `A04` e `Outros A00-A07` no Painel A e as `5` faixas etárias (mínimo `134`) no Painel B, sem nenhuma frequência `< 5`.

---

## 4. Evidências de controle de divulgação

- **Log automatizado:** [kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json) atesta `k_min_threshold = 5` e **`reconstructible_small_cells_count = 0`**.
- **Verificação programática na suíte de testes:** `test_kw08_5_disclosure_control_and_no_small_cells` varre todos os `4` CSVs `kw08_5_*_public.csv` e `fig09_..._public.svg`, confirmando ausência de contagens em `{1, 2, 3, 4}`, supressão complementar ativa e ausência de rótulos `< 5` no SVG.
- **Preservação matemática:** totais `1.318` (`2025`), `930` (`2026*`), `2.248` residentes RMB e `188` AIHs em lag 2024->2025 fecham exatamente sem exposição de subcélulas.

---

## 5. Impacto na reprodutibilidade e validação em clone limpo

A arquitetura separa estritamente:
1. **Artefatos publicáveis em Git (`73` entradas de dados/sondas/figuras + código + docs):** suficientes para validar toda a governança epistêmica, modelos `NB2`, matrizes territoriais, auditoria agregada segura e relatórios sem dependência de arquivos locais ausentes.
2. **Artefatos locais sob Option C (`30` entradas no `.gitignore`):** `21` `.dbc` + `2` INMET 2026 + `3` CSVs individuais SIH-RD + `4` detalhados `< 5`. Sempre que os `.dbc` forem reidratados (comandos registrados em `metadata-manifest.json`), `collect_datasus_sih_rd.py`, `run_kw08_1`, `run_kw08_3`, `run_kw08_4` e `run_kw08_5_privacy_hardening.py` regeneram `100%` dos arquivos locais de forma determinística.
3. **Prova experimental em clone limpo (`test_kw08_5_clean_clone_reproducibility_without_local_sih_files`):** executa `git clone --no-hardlinks`, replica exclusivamente os artefatos publicáveis **sem copiar nenhum dos `30` arquivos `git_tracked: false`**, confirma ausência dos `3` CSVs individuais, dos `4` detalhados `< 5` e dos `21` `.dbc`, e executa integralmente `test_kw08_integrity.py` e `test_markdown_utf8_and_relative_links` com sucesso.

---

## 6. Revisão de scripts, dependências e limitações

- **`build_kw08_manifest.py`:** atualizado com `LOCAL_ONLY_EXCLUSIONS` (`7` arquivos) marcando `git_tracked: false`, preservando `bytes`, `sha256` e `rehydration_command`.
- **`collect_datasus_sih_rd.py`, `build_kw08_integration.py`, `run_kw08_1..run_kw08_4`:** preservados integralmente (continuam lendo/gerando `sih_rd_pa_rmb_a00_a09_2025_2026.csv` localmente a partir dos `.dbc`, sem alterar nenhum resultado histórico).
- **`test_kw08_integrity.py`:** atualizado para `6` testes (`test_kw08_manifest_sha256_and_hybrid_policy`, `test_kw08_panel_v2_dimensions_and_epistemic_guards`, `test_kw08_interim_harmonization_and_datasus_reconciliation`, `test_kw08_privacy_and_hygiene`, `test_kw08_5_disclosure_control_and_no_small_cells`, `test_kw08_5_clean_clone_reproducibility_without_local_sih_files`), exigindo que arquivos locais sejam validados **quando presentes em disco** sem quebrar o clone limpo e bloqueando qualquer tentativa de rastrear arquivos individuais SIH-RD no Git.
- **Relatórios anteriores (`kw08-1`, `kw08-3`, `kw08-4`, `kw08-final-closure-report.md`):** links para arquivos movidos para fora do Git foram convertidos para referências em backtick + links para `*_public.*` e citações isoladas `< 5` em `kw08-3` L38 e `kw08-4` L37 foram atualizadas para a descrição protegida, mantendo `100%` dos links relativos válidos no clone limpo.

---

## 7. Hashes e integridade dos artefatos determinísticos (`KW-08.5`)

Confirmada idêntica assinatura SHA-256 em duas execuções consecutivas de `run_kw08_5_privacy_hardening.py`:

| Artefato | Bytes | SHA-256 verificada (2x determinística) |
| :--- | --: | :--- |
| `data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv` | `11.389` | `cf804c3fb73c1fba30d982b159f610d4e69af8b06449b7938c51ea2d162c0816` |
| `data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv` | `2.672` | `21fcea35514c8dcd94db7a9166bb95f0da95d0724c9de740efa48334406e1d49` |
| `data/kw-08/processed/kw08_5_epi_audit_check_public.csv` | `5.806` | `290ca21156257faf9079b305497a478d833708ef2aed9613feb7b35b70b43ece` |
| `data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv` | `749` | `a0ccd4d606690cc2a8b67a8520499df1d45e3ee51c17a00a3a2457df80f84913` |
| `knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg` | `5.333` | `c2276e18c45517adf1e9e6894bf42867a6477b3c2f426b401a6b350ae33b8b9d` |
| `data/kw-08/processed/kw08_5_disclosure_control_log.json` | `2.149` | `f6b767599c2834ceade2da3438e73c6dfab0850ddd413cb3b2f83ea33aaacd51` |

Todos os `30` arquivos locais (`21` `.dbc` + `2` INMET 2026 + `3` CSVs individuais + `4` detalhados `< 5`) foram preservados intactos em disco sem mutação.

---

## 8. Riscos residuais documentados

1. **Mitigação adicional concluída na `KW-08.6`:** conforme registrado em [kw08-6-final-disclosure-audit.md](kw08-6-final-disclosure-audit.md), `kw08_3_strategy_summary.json` (que expunha o percentual complementar de `Urgência` em `2026*`), `kw08_4_validation_summary.json`, `kw08_1_exploratory_stats.json` e `kw08_4_sih_rd_reconciliation_bridge.csv` foram movidos para `git_tracked: false` (Option C) e substituídos por versões públicas sanitizadas `kw08_5_*_public.*`, mantendo `iara_panel_v2_rmb_2017_2026.csv` e `sih_rd_pa_cobertura_competencia_municipio.csv` por equivalência direta ao TABNET já versionado em `KW-04`/`KW-05`.
2. **Artefatos locais reidratáveis:** na ausência local dos `21` `.dbc` em um novo clone, as tabelas linha-a-linha só voltam a estar disponíveis após reidratação via comandos do manifesto.

---

## 9. Veredito de prontidão para commit

**`APROVADO PARA STAGING E COMMIT NOMINAL`** — após execução e aprovação integral dos `38/38` testes automatizados (incluindo controle de divulgação e reprodutibilidade em clone limpo), ausência total de arquivos individuais SIH-RD no conjunto rastreável e preservação intacta do histórico KW-01..KW-07 e de todos os dados locais.
