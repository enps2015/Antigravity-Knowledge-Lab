# Dicionário de Dados — Painel Gold e Série Mensal de Belém (KW-05)

Este dicionário documenta o esquema completo dos três conjuntos de dados derivados produzidos por [build_gold_panel.py](../../projects/kw-05/scripts/build_gold_panel.py) em `data/kw-05/processed/`.

## 1. Datasets derivados produzidos

| Arquivo | Grão | Dimensões | Regra de corte |
| :--- | :--- | :--- | :--- |
| [iara_gold_panel_rmb_8x9.csv](../../data/kw-05/processed/iara_gold_panel_rmb_8x9.csv) | Município × Ano (`2017–2025`) | `72` linhas × `58` colunas | 8 municípios atuais da RMB, inclusive Barcarena pré-2023 com flag `in_rmb_vigente_ano = False` |
| [iara_gold_panel_rmb_7x9_pre2023.csv](../../data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv) | Município × Ano (`2017–2025`) | `63` linhas × `58` colunas | Recorte histórico pré-2023 (`7` municípios originais, sem Barcarena `1501303`) |
| [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv) | Belém × Mês (`2021-01`..`2026-06`) | `66` linhas × `15` colunas | Série mensal consolidada SIH (`60` meses `2021–2025`) + provisórios `2026-01..06`, com clima INMET `A201` mascarado quando completude `< 80%` |

## 2. Dicionário de colunas do Painel Gold (`58` colunas)

### Bloco A — Proveniência, Chaves Territoriais e Vigência RMB

| Coluna | Tipo | Domínio / Unidade | Descrição e regra de governança |
| :--- | :--- | :--- | :--- |
| `painel_proveniencia` | string | `RECONSTRUCAO_OFICIAL_AUDITAVEL_KW05` | Marca explicitamente a origem a partir de fontes oficiais |
| `arquivo_historico_original_presente` | bool | `False` | Confirma ausência de `data/iara/iara_municipios_rmb.csv` |
| `cod_ibge_7` | string (7d) | `1500800`..`1506500` | Código IBGE completo (chave primária territorial com `ano`) |
| `cod_ibge_6` | string (6d) | `150080`..`150650` | Código IBGE sem dígito verificador (chave DATASUS/ANS/SNIS) |
| `municipio` | string | 8 nomes oficiais IBGE | Nome oficial do município paraense |
| `ano` | int | `2017..2025` | Ano de atendimento / referência |
| `in_rmb_vigente_ano` | bool | `True`/`False` | `False` para Barcarena em `2017–2022`; `True` a partir de `2023` (LC estadual nº 141/2023) |
| `in_historico_7_pre2023` | bool | `True`/`False` | `True` para os 7 membros pré-2023; `False` para Barcarena |

### Bloco B — Demografia e Regimes Populacionais

| Coluna | Tipo | Domínio / Unidade | Descrição e regra de governança |
| :--- | :--- | :--- | :--- |
| `pop_ibge` | float (int) | Habitantes ou `NaN` | População oficial IBGE (`Estimativas 2017–2021, 2024–2025` e `Censo 2022`). **Estritamente nulo em `2023`** |
| `pop_fonte` | string | Rótulo de origem | Fonte oficial da estimativa/censo ou marcador de ausência em `2023` |
| `pop_ano_ref` | int / `NaN` | Ano | Ano de referência da série IBGE usada |
| `pop_regime` | string | Rótulo categórico | Distingue `ESTIMATIVA_POS_2010`, `CENSO_2022`, `AUSENTE_IBGE_2023` e `ESTIMATIVA_POS_2022` |
| `pop_sinisa_dfe0001_ref` | float / `NaN` | Habitantes (`2023` apenas) | Campo auxiliar `DFE0001` do SINISA `2023`; **nunca misturado a `pop_ibge`** |
| `pop_0_4_censo_2022` | int | Habitantes (`Censo 2022`) | População de `0` a `4` anos no Censo `2022` (constante por município no painel para referência) |

### Bloco C — Saneamento SNIS (`2017–2022`) e SINISA (`2023`)

| Coluna(s) | Sistema | Unidade | Regras de separação |
| :--- | :--- | :--- | :--- |
| `sistema_fonte` | Todos | `SNIS`, `SNIS_SIMPLIFICADA`, `SNIS_AUSENTE_MUNICIPIO`, `SINISA`, `AUSENTE_SINISA_NAO_PUBLICADO` | Regime de reporte sanitário por célula |
| `snis_sinisa_prestador` | SNIS / SINISA | Sigla | Prestador principal reportado (`COSANPA`, `PMB`, `PMSBP`, `SAAE`, `ASF`) |
| `snis_in055`, `snis_in023`, `snis_in049`, `snis_in056`, `snis_in046`, `snis_in016` | SNIS (`<=2022`) | `%` | Água total/urbana, perdas, esgoto total, esgoto tratado por água consumida e coletado |
| `sinisa_iag0001`, `sinisa_iag0002`, `sinisa_iag2013`, `sinisa_ies0001`, `sinisa_ies2003`, `sinisa_ies2004` | SINISA (`2023`) | `%` | Indicadores SINISA equivalentes temáticos; **nulos fora de `2023`** |
| `harm_agua_total_in055_iag0001`, `harm_agua_urbana_in023_iag0002`, `harm_perdas_in049_iag2013`, `harm_esg_trat_agua_in046_ies2003`, `harm_esg_trat_col_in016_ies2004` | Exploratório | `%` | Pares exploratórios mapeados pela matriz KW-04; **não existe** par para `IN056` + `IES0001` e **nunca** são usados diretamente em modelagem sem quebra de regime |

### Bloco D — Censo 2022 (Saneamento e Socioeconomia), Saúde (SIH + ANS) e Clima (INMET)

| Coluna(s) | Origem | Unidade / Observação |
| :--- | :--- | :--- |
| `censo2022_agua_rede_principal_pct`, `censo2022_esgoto_rede_fossa_lig_pct`, `censo2022_esgoto_fossa_rudimentar_pct` | IBGE SIDRA `6805` | `%` de domicílios particulares permanentes ocupados (`Censo 2022`) |
| `censo2022_alfabetizacao_15m_pct`, `censo2022_renda_media_pc_brl`, `censo2022_renda_mediana_pc_brl` | IBGE SIDRA `9543` e `10295` | Alfabetização 15+ anos (`%`) e renda domiciliar per capita nominal (`BRL`, `Censo 2022`) |
| `sih_res_atend_total`, `sih_res_proc_total`, `sih_loc_atend_total` | DATASUS SIH (`nrpa.def` / `nipa.def`) | Internações `CID-10 A00–A09` por residência (ano atend./process.) e por local de internação |
| `sih_res_atend_lt5`, `sih_res_atend_ge5`, `sih_pct_lt5` | DATASUS `nrpa.def` + resíduo | Internações `< 5` anos, `>= 5` anos (`total - lt5`) e percentual `< 5` |
| `taxa_bruta_100k`, `taxa_lt5_100k_censo2022` | Derivadas | Taxa bruta por `100.000` hab. (`NaN` em `2023`) e taxa `< 5` anos por `100.000` (`pop_0_4_censo_2022`, **sem ajuste demográfico interanual**; rigorosa apenas em `2022`) |
| `ans_cobertura_medica_pct`, `pop_sus_dependente_est`, `taxa_bruta_sus_dep_100k` | ANS TabNet + IBGE | Cobertura assistência médica (`dez/ano`, `%`), `pop_ibge * (1 - ans/100)` e taxa no denominador SUS-dependente |
| `periodo_covid`, `is_covid_2020_2022` | Indicador temporal | Classificação `pre_covid_2017_2019`, `covid_2020_2022`, `pos_covid_2023_2025` e dummy binária (`1` em `2020–2022`) |
| `estacao_inmet`, `inmet_precip_completude_pct`, `inmet_valido_80pct`, `inmet_temp_anomalias_lt15c`, `inmet_precip_anual_mm`, `inmet_temp_media_c_limpa` | INMET `A201` (Belém) e `A202` (Castanhal) | Somente municípios com estação física (`Nenhuma` para os outros 6); valores anuais mascarados se completude `< 80%` e leituras `< 15 °C` filtradas da média térmica |

## 3. Dicionário da série mensal de Belém (`15` colunas)

Em [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv) (`66` linhas, `2021-01` a `2026-06`):
- Identificação e tempo: `cod_ibge_7` (`1501402`), `cod_ibge_6` (`150140`), `municipio` (`Belém`), `ano_mes` (`YYYY-MM`), `ano`, `mes`, `t_idx` (`0..65`).
- Saúde e cobertura: `sih_res_atend_a00_a09` (contagem mensal consolidada/provisória `2026`), `is_pos_2022_nivel` (`1` se `ano >= 2023`), `ans_cobertura_medica_pct` (`dez/ano` em `2021–2025`, `NaN` em `2026`).
- Clima (`A201`): `inmet_estacao` (`A201`), `clima_disponivel` (`True` em `58` de `60` meses `2021–2025`; `False` em `2022-06` com `65,42%`, `2025-12` com `0,00%` e `2026-01..06` sem CSV), `inmet_completude_pct`, `inmet_precip_total_mm`, `inmet_temp_media_c_limpa`.
