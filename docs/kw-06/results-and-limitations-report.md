# Relatório Consolidado de Resultados, Baselines e Limitações — KW-06

Este relatório sintetiza a metodologia estatística, os resultados empíricos reproduzidos em [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json), as limitações científicas invioláveis e a matriz epistêmica consolidada de **KW-01 a KW-06** (`Tópicos 8, 9 e 10`).

---

## 1. Metodologia estatística e portões de rigor (Tópico 8)

1. **Taxas etárias (`< 5` e `>= 5`) e Padronização Indireta (`SIR`, Censo `2022`):** os dados anuais `nrpa` oferecem dois estratos etários e contagens baixas em municípios menores (`Santa Bárbara O = 3` em `2022`). Por isso, a **padronização direta em 12 faixas etárias foi formalmente vetada** por instabilidade numérica, adotando-se a **Razão Padronizada de Internações / AIHs** (`SIR = O / E`, mantendo a sigla `SIR` por compatibilidade com a chave técnica `sir_rmb_ref` já existente em [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json), **sem** representar incidência populacional nem pessoas únicas) com intervalo de confiança de 95% de **Byar**, usando as taxas de hospitalização da própria RMB em `2022` como padrão interno (`810,70 / 100.000` em `< 5` anos e `23,91 / 100.000` em `>= 5` anos).
2. **Regressões ecológicas anuais de contagem (`2017–2022`, estritamente SNIS + IBGE + ANS):** ajustados modelos `Poisson`, `Quasi-Poisson (scale="X2")` e `Binomial Negativa MLE` com `offset(log(pop_ibge))` (e sensibilidade com `offset(log(pop_sus_dependente_est))`), efeitos fixos municipais e dummy `is_covid_2020_2022`. O indicador exponenciado dos coeficientes (`IRR` nos arquivos JSON) representa, neste estudo, uma **Razão de Taxas de Internação (`RTI`)** calculada sobre contagens administrativas de **AIHs**, **não** representando risco individual nem incidência de doença. Os modelos foram confinados estritamente a `2017–2022` para não misturar `SNIS` com `SINISA 2023` nem imputar população `2023`.
3. **Validação temporal rigorosa na série mensal de Belém (`n = 66`, `2021-01..2026-06`):** horizonte `h = 1` em três protocolos (`Expanding 36m 2023-01..2025-12`, `Rolling-24 36m 2023-01..2025-12` e `Expanding 42m 2023-01..2026-06`), garantindo `max(train_t) < test_t`, cálculo de média/desvio-padrão **exclusivamente no fold de treino** e descarte automático de preditores de variância zero dentro do fold. Comparados `SeasonalNaive (t-12)`, `LastValueNaive (t-1)`, `SeasonalNB_Time` e `SeasonalNB_ClimaLag1` pelas métricas `MAE`, `RMSE` e `sMAPE (%)`.
4. **Proibição de modelos de alta capacidade em `N = 72`:** **`XGBoost`, `RandomForest`, `SHAP` e `train_test_split` aleatório foram formalmente proibidos** e auditados negativamente em `test_07` de [test_kw05_evals.py](../../projects/kw-05/tests/test_kw05_evals.py).

---

## 2. Resultados e interpretação científica (Tópico 9)

### 2.1 Evolução descritiva (`8×9` vs `7×9`)

- Total regional (`8×9`, `2017–2025`): **`28.982`** internações `A00–A09` por residência, sendo **`16.385` (`56,54%`) em `< 5` anos** e **`12.597` (`43,46%`) em `>= 5` anos** (recorte `7×9` soma `28.239`, com `15.940 < 5` anos).
- Contração temporal em três regimes: **`16.506`** no pré-COVID (`2017–2019`, `53,19% < 5`), **`8.178`** na pandemia (`2020–2022`, `64,70% < 5`) e **`4.298`** no pós-COVID (`2023–2025`, `53,86% < 5`).
- Em **Ananindeua**, observa-se quebra estrutural acentuada entre `2017` (`959` internações, `752 < 5`) e `2022` (`86` internações, `13 < 5`), mantendo patamar baixo em `2023–2025` (`126`, `184`, `90`), sugerindo mudança assistencial/ambulatorial ou redirecionamento hospitalar para Belém.

### 2.2 Padronização Indireta (`SIR 2022`) e paradoxo transversal (`M = 8`)

| Município | Obs. Total (`<5` / `>=5`) | Taxa `< 5` (`/100k`) | Taxa `>= 5` (`/100k`) | Esperados RMB | `SIR` [IC 95% Byar] |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **Belém** | `1.186` (`939`/`247`) | `1.329,6` | `20,0` | `867,37` | **`1,367`** `[1,291; 1,448]` |
| **Castanhal** | `207` (`102`/`105`) | `766,9` | `58,7` | `150,62` | **`1,374`** `[1,194; 1,575]` |
| **Santa Izabel do Pará** | `59` (`16`/`43`) | `318,1` | `63,2` | `57,03` | **`1,035`** `[0,787; 1,335]` |
| **Barcarena** | `89` (`51`/`38`) | `503,7` | `32,6` | `109,95` | **`0,809`** `[0,650; 0,996]` |
| **Marituba** | `43` (`22`/`21`) | `285,9` | `20,2` | `87,28` | **`0,493`** `[0,356; 0,664]` |
| **Ananindeua** | `86` (`13`/`73`) | `45,0` | `16,2` | `341,79` | **`0,252`** `[0,201; 0,311]` |
| **Santa Bárbara do Pará** | `3` (`1`/`2`) | `66,0` | `10,2` | `16,97` | **`0,177`** `[0,035; 0,516]` |
| **Benevides** | `9` (`5`/`4`) | `109,9` | `6,8` | `51,00` | **`0,176`** `[0,081; 0,335]` |

Em `M = 8` (`2022`), a correlação de Spearman transversal entre `taxa_bruta_100k` e `censo2022_renda_media_pc_brl` resulta positiva ($\rho = +0{,}6667$, `p = 0,0710`), assim como com rede de esgoto censitária ($\rho = +0{,}5000$, `p = 0,2070`). **Interpretação científica:** trata-se de **paradoxo ecológico e viés de centralização/codificação hospitalar**, já que polos com maior renda e rede hospitalar pediátrica (`Belém` e `Castanhal`) concentram diagnósticos `A00–A09`, enquanto municípios periféricos/dormitórios registram taxas `< 5` até `30×` inferiores.

### 2.3 Regressões ecológicas anuais (`2017–2022`) e série mensal de Belém

- **Contagens anuais (`n = 20–48`):** todos os modelos Poisson exibiram extrema sobredispersão ($\phi = 51{,}14$ a `166,60`). Na Binomial Negativa MLE, o período COVID (`2020–2022`) associa-se à queda de internações (`IRR` [RTI sobre AIHs] = `0,4825` em `A1`, `0,3558` em `A2`, `0,4332` em `A3`, `p <= 0,0009`), mas nem `snis_in055` (`IRR` [RTI sobre AIHs] = `0,6744`–`0,8567`, `p >= 0,238`) nem `snis_in056` (`p >= 0,418`) atingem precisão estatística. O uso do denominador `pop_sus_dependente_est` manteve resultados quase idênticos (`IRR` [RTI sobre AIHs] = `0,6800` vs. `0,6744`).
- **Série mensal de Belém (`h = 1`, out-of-sample):** na janela consolidada `Expanding 36m (2023-01..2025-12)`, `SeasonalNB_Time` (`MAE = 26,948`) supera `SeasonalNaive (t-12)` (`MAE = 42,556`) ao adaptar-se ao degrau de `150,38`/mês (`2021–2022`) para `77,50`/mês (`2023–2025`), mas **perde para `LastValueNaive (t-1)` (`MAE = 24,444`, `RMSE = 31,900`, `sMAPE = 33,73%`)**. A adição de clima defasado `A201` (`SeasonalNB_ClimaLag1`) **piorou** o erro (`MAE = 28,572` vs. `26,760` em idêntico conjunto de treino). Logo, não há evidência de ganho preditivo do clima mensal agregado de `A201` em `h = 1` nesta amostra curta.

---

## 3. Limitações, vieses, riscos e restrições de inferência (Tópico 10)

1. **Natureza administrativa das AIHs:** os dados do `SIH/SUS` constituem registros administrativos de eventos de internação (AIHs) financiados pelo SUS. **Não equivalem a pessoas únicas nem a incidência populacional**, podendo incluir reinternações e estando sujeitos a limitações de cobertura frente à rede privada e ao atendimento ambulatorial.
2. **Abrangência etiológica do `CID-10 A00–A09`:** trata-se de agrupamento de doenças infecciosas intestinais com múltiplas vias de transmissão (hídrica, alimentar, fecal-oral e ligadas à higiene). **Não deve ser tratado automaticamente como sinônimo de doença de veiculação hídrica.**
3. **Condicionantes assistenciais dos padrões observados:** todas as métricas (`SIR`, `RTI`/`IRR`, `MAE`, `RMSE`, `sMAPE`) devem ser interpretadas estritamente como **padrões de hospitalizações observadas**, sujeitos a acesso aos serviços, codificação diagnóstica, cobertura assistencial e dinâmica de processamento do SIH/SUS.
4. **Vedação estrita à inferência causal ecológica:** dados agregados municipais sob confusão assistencial (fluxo entre municípios, subnotificação em periferia, transição vacinal/pandêmica) não autorizam conclusões causais entre saneamento ou renda e morbidade diarreica.
5. **Lacunas estruturais preservadas sem preenchimento artificial:** ausência de `data/iara/iara_municipios_rmb.csv`, ausência oficial de população `IBGE 2023`, inexistência de `SINISA 2024–2025`, falta de `SNIS` contínuo fora dos `4` municípios da COSANPA e ausência de população anual `< 5` intercensitária (`2017–2021`).
6. **Cobertura climática espacial limitada:** estações INMET existem apenas em Belém (`A201`) e Castanhal (`A202`, reprovada `< 80%` em `2021–2023`), deixando `36,91%` da população RMB (`2022`) sem medição climática local.
7. **Resolução documentada do risco `m-R3-1`:** a verificação histórica de working tree em [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) foi substituída por checagens permanentes de preservação byte a byte e ancestralidade Git, restabelecendo `12/12 PASSED` na KW-04 sem enfraquecer controles.

---

## 4. Matriz epistêmica consolidada (`KW-01` a `KW-06`)

| Elemento / Afirmação | Nível Epistêmico | Evidência verificada |
| :--- | :---: | :--- |
| Existência de scripts `collect_*`, `run_diagnostics.py`, `build_gold_panel.py`, `run_statistical_baselines.py` e pacotes `uv` | **Validado** | Executados integralmente com saída `exit 0` e artefatos conferidos por `SHA-256` |
| Ausência de `data/iara/iara_municipios_rmb.csv`, `Estimativas_2022/2023`, `Retroprojecao 2010–2022` e `SINISA 2024/2025` | **Validado** | Sondas negativas registradas + testes automatizados (`test_iara_not_fabricated`, `test_02`) |
| Reconstrução determinística do Painel Gold `72`, recorte `63`, série `66`, e separação `SNIS`/`SINISA`/`IBGE 2023`/`INMET 80%` | **Validado** | Conferido bit a bit em `test_01..test_06` e reexecução direta na KW-05 |
| Ausência de ganho preditivo de clima mensal `A201` sobre `LastValueNaive (t-1)` em `h = 1` em Belém | **Validado** | Três janelas temporais *out-of-sample* auditadas sem vazamento em `test_07` e `test_10` |
| Evidências qualitativas de literatura revisada por pares (`SCI-001..020`) e normas `ADM-002` citadas na KW-03 | **Documentado** | Sintetizadas na KW-03 (`5` textos completos PMC lidos e `15` avaliados apenas por resumo/síntese) |
| Registro preliminar de literatura cinzenta `CIN-001` listado apenas por metadados | **Disponível** | Listado em OpenAlex na KW-03 sem leitura de texto completo ou avaliação metodológica |

> **Nota sobre hipóteses metodologicamente vetadas:** inferência causal entre saneamento municipal e internações por `A00–A09` na RMB permanece **não sustentada empiricamente** e fora de escopo devido ao viés hospitalar (`SIR`), baixa amostra COSANPA (`n = 20–24`) e ausência de dados individuais.
