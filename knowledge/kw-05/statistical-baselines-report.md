# Relatório de Baselines Estatísticos e Validação Temporal — KW-05

Este relatório documenta as execuções empíricas de [run_statistical_baselines.py](../../projects/kw-05/scripts/run_statistical_baselines.py) consolidadas em [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json). Todos os modelos seguiram rigorosamente os limites metodológicos estabelecidos: **nenhuma inferência causal ecológica**, **nenhuma padronização direta em 12 faixas etárias** e **proibição de `XGBoost`, `RandomForest` ou `SHAP`** em `N = 72`.

## 1. Taxas etárias (`< 5` e `>= 5` anos) e Padronização Indireta (`SIR`, Censo 2022)

Devido à disponibilidade de dois estratos etários (`< 5` e `>= 5` anos) e à baixa contagem absoluta em municípios menores (ex.: Santa Bárbara do Pará com `n = 3` em `2022`), aplicou-se **Padronização Indireta** tomando as taxas médias da RMB em `2022` como padrão interno (`810,70 / 100.000` em `< 5` anos e `23,91 / 100.000` em `>= 5` anos; taxa bruta regional `70,95 / 100.000`).

| Município | Obs. Total (`<5` / `>=5`) | Taxa `< 5` (`/100k`) | Taxa `>= 5` (`/100k`) | Esperados RMB | `SIR` (IC 95% Byar) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **Belém** | 1.186 (939 / 247) | 1.329,6 | 20,0 | 867,37 | **1,367** `[1,291; 1,448]` |
| **Castanhal** | 207 (102 / 105) | 766,9 | 58,7 | 150,62 | **1,374** `[1,194; 1,575]` |
| **Santa Izabel do Pará** | 59 (16 / 43) | 318,1 | 63,2 | 57,03 | **1,035** `[0,787; 1,335]` |
| **Barcarena** | 89 (51 / 38) | 503,7 | 32,6 | 109,95 | **0,809** `[0,650; 0,996]` |
| **Marituba** | 43 (22 / 21) | 285,9 | 20,2 | 87,28 | **0,493** `[0,356; 0,664]` |
| **Ananindeua** | 86 (13 / 73) | 45,0 | 16,2 | 341,79 | **0,252** `[0,201; 0,311]` |
| **Santa Bárbara do Pará** | 3 (1 / 2) | 66,0 | 10,2 | 16,97 | **0,177** `[0,035; 0,516]` |
| **Benevides** | 9 (5 / 4) | 109,9 | 6,8 | 51,00 | **0,176** `[0,081; 0,335]` |

## 2. Correlações transversais (`M = 8`, Censo 2022) — Paradoxo ecológico observado

As correlações de Spearman transversais (`M = 8`, baixíssimo poder estatístico e risco severo de falácia ecológica) exibem o padrão paradoxal típico de subnotificação/centralização hospitalar em capitais e polos regionais:
- `taxa_bruta_100k` vs. `censo2022_renda_media_pc_brl`: $\rho = +0{,}6667$ (`p = 0,0710`); vs. `censo2022_esgoto_rede_fossa_lig_pct`: $\rho = +0{,}5000$ (`p = 0,2070`); vs. `censo2022_agua_rede_principal_pct`: $\rho = -0{,}2857$ (`p = 0,4927`).
- `taxa_lt5_100k` vs. `censo2022_renda_media_pc_brl`: $\rho = +0{,}5000$ (`p = 0,2070`); vs. `censo2022_agua_rede_principal_pct`: $\rho = -0{,}1905$ (`p = 0,6514`).

**Interpretação cautelosa:** Belém (maior renda média e maior rede de esgoto censitária da RMB) registra a maior taxa `< 5` (`1.329,6/100k`), enquanto municípios periféricos ou dormitórios (`Ananindeua`, `Benevides`, `Santa Bárbara`) apresentam taxas `8x` a `30x` menores. Isso reflete heterogeneidade de oferta pediátrica hospitalar, busca por atendimento e classificação diagnóstica no SIH, **não** efeito nocivo da renda ou do esgotamento sanitário.

## 3. Modelos ecológicos anuais de contagem (`2017–2022`, estritamente SNIS)

Todos os modelos de regressão de contagem com `offset(log(pop))` foram confinados a `2017–2022` (sem mistura de `SINISA 2023` e sem imputação do `IBGE 2023`):

| Modelo | Amostra | Dispersão Poisson ($\phi$) | NB $\alpha$ (AIC) | Principal resultado (`NB MLE`, IRR [IC 95%], *p*) |
| :--- | :--- | ---: | ---: | :--- |
| `A1_snis_water_cosanpa_fe_2017_2022` | `n=24` (4 COSANPA) | `130,50` | `0,2162` (`338,99`) | `is_covid`: **0,4825** `[0,313; 0,743]` (`p=0,0009`); `in055/10pp`: `0,8157` `[0,574; 1,159]` (`p=0,256`) |
| `A2_snis_water_sewage_cosanpa_fe_2017_2022` | `n=20` (`in055+in056`) | `165,42` | `0,2385` (`293,11`) | `is_covid`: **0,3558** `[0,194; 0,653]` (`p=0,0009`); `in055/10pp`: `0,6744` (`p=0,238`); `in056/10pp`: `3,6025` (`p=0,418`) |
| `A2_sens_sus_dep_offset_2017_2022` | `n=20` (`offset SUS-dep`) | `166,60` | `0,2388` (`293,14`) | Resultados quase idênticos a A2 (`in055/10pp`: `0,6800`, `p=0,248`; `is_covid`: `0,3555`, `p=0,0009`) |
| `A1_lt5_exploratory_pop_total_offset` | `n=24` (`sih_res_atend_lt5`) | `51,14` | `0,2209` (`297,87`) | `is_covid`: **0,3954** `[0,253; 0,617]` (`p<0,001`); `in055/10pp`: `0,8567` (`p=0,382`) |
| `A3_all_8_rmb_ans_covid_fe_2017_2022` | `n=48` (8 RMB s/ SNIS) | `64,21` | `0,1504` (`523,56`) | `is_covid`: **0,4332** `[0,339; 0,554]` (`p<0,001`); `ans/10pp`: `2,7583` (`p=0,218`) |

**Achado central:** a extrema sobredispersão no Poisson ($\phi = 51{,}1\text{–}166{,}6$) invalida erros-padrão Poisson simples e exige Binomial Negativa ou Quasi-Poisson. Apenas a contração do período pandêmico (`2020–2022`) mostra sinal estatisticamente consistente (`IRR` entre `0,356` e `0,483` na Binomial Negativa); as variações anuais municipais reportadas de água (`IN055`) e esgoto (`IN056`) na subamostra COSANPA não alcançam precisão estatística sob `n = 20–24` e efeitos fixos municipais.

## 4. Validação temporal rigorosa na série mensal de Belém (`2021-01..2026-06`)

A série mensal de Belém (`n = 66`) exibe queda acentuada de nível: média de `150,38` internações/mês em `2021–2022`, passando para `77,50`/mês em `2023–2025` e `49,33`/mês nos dados provisórios de `2026-01..2026-06`.

Toda validação foi executada estritamente fora da amostra (`h = 1`, `max(train_t) < test_t`, padronizadores *z-score* ajustados **exclusivamente** no fold de treino, e descarte automático de colunas com variância zero no fold):

| Janela de validação (`n` meses de teste) | `SeasonalNaive` ($y_{t-12}$) MAE / RMSE / sMAPE | `LastValueNaive` ($y_{t-1}$) MAE / RMSE / sMAPE | `SeasonalNB_Time` MAE / RMSE / sMAPE | `SeasonalNB_ClimaLag1` (mesmo subconjunto `n=36`) MAE / RMSE / sMAPE |
| :--- | :--- | :--- | :--- | :--- |
| **Expanding `2023-01..2025-12` (`n=36`)** | `42,556` / `50,917` / `54,95%` | **`24,444`** / **`31,900`** / **`33,73%`** | `26,948` / `35,320` / `37,24%` | `28,572` / `36,902` / `38,40%` *(vs `26,760` s/ clima)* |
| **Rolling-24 `2023-01..2025-12` (`n=36`)** | `42,556` / `50,917` / `54,95%` | **`24,444`** / **`31,900`** / **`33,73%`** | `33,986` / `44,289` / `42,16%` | `36,177` / `48,644` / `43,33%` *(vs `32,866` s/ clima)* |
| **Expanding estendida `2023-01..2026-06` (`n=42`)** | `40,048` / `48,293` / `53,17%` | **`22,667`** / **`29,950`** / **`32,44%`** | `24,605` / `32,994` / `35,01%` | N/A em `2026-01..06` (sem CSV INMET) |

**Conclusão preditiva negativa (anti-hype):**
1. O modelo sazonal `SeasonalNB_Time` supera amplamente `SeasonalNaive (t-12)` (`MAE 26,95` vs `42,56` na janela `36m`), pois captura a mudança estrutural de nível pós-2022 que o lag anual demora `12` meses para absorver.
2. Entretanto, **nenhum modelo paramétrico testado superou o baseline ingênuo de persistência imediata `LastValueNaive (t-1)`** (`MAE 24,44` em `36m`, `22,67` em `42m`), e a adição de precipitação/temperatura defasadas de `A201` (`SeasonalNB_ClimaLag1`) **piorou** ligeiramente o erro fora da amostra (`MAE 28,57` vs `26,76` sob idênticos meses de treino e teste). Logo, em séries curtas (`n = 66`) sob forte mudança de regime, variáveis climáticas mensais agregadas de `A201` não demonstram ganho preditivo em `h = 1`.
