# Relatório de Validação Estatística e Robustez — KW-08.2 (IARA Data Hub)

> **Governança e Rigor Epistêmico:** Elaborado segundo [AGENTS.md](../../AGENTS.md), preservando integralmente os achados originais da [KW-08.1](kw08-1-scientific-consolidation-report.md) sem alteração de registros históricos nem treinamento de modelos preditivos. Toda associação descrita permanece **não causal**.

---

## 1. Síntese Executiva

A **KW-08.2** testou a estabilidade empírica das correlações exploratórias apresentadas na KW-08.1 frente a dependência temporal, tendência secular, sazonalidade amazônica, sensibilidade *leave-one-out* (LOO), baixa potência estatística e mecanismos diferenciados de dados ausentes.

O achado central é que a associação bruta entre precipitação mensal (`INMET A201`) e internações hospitalares `A00-A09` em Belém (**lag 0:** `rho = 0,3480, p = 0,0074`; **lag 1:** `rho = 0,2960, p = 0,0241`) **não resiste ao controle de tendência, sazonalidade e autocorrelação serial**, deslocando-se para efeito estatisticamente compatível com zero sob **Moving-Block Bootstrap**, **OLS Newey-West HAC** e **GLSAR(2)**. As relações transversais de saneamento (`n = 8` / `n = 5`) apresentam baixa potência (`0,221` em `n = 8` para `|rho| = 0,50`) e elevada instabilidade LOO. Assim, ambos os eixos permanecem classificados como **inconclusivos** nesta fase, enquanto as reconciliações SIH e a ruptura estrutural SNIS–SINISA são confirmadas como **robustas**.

---

## 2. Auditoria Estrutural da Matriz Municipal (Bloco 1)

- **Artefato auditado:** [kw08_1_municipal_scientific_matrix.csv](../../data/kw-08/processed/kw08_1_municipal_scientific_matrix.csv) (`640` linhas).
- **Derivado analítico wide:** [kw08_2_municipal_analytical_matrix_wide.csv](../../data/kw-08/processed/kw08_2_municipal_analytical_matrix_wide.csv) (`80` linhas × `31` colunas) com metadados preservados em [kw08_2_municipal_matrix_wide_metadata.json](../../data/kw-08/processed/kw08_2_municipal_matrix_wide_metadata.json).
- **Verificações executadas:**
  - Zero chaves compostas duplicadas em `(cod_ibge_7, ano_referencia, variavel)`; cobertura exata de `8` municípios × `10` anos (`2017–2026`) × `8` variáveis/métricas.
  - As `640` linhas representam medidas repetidas longitudinais de `8` unidades espaciais (**não** `640` observações independentes).
  - Separação íntegra entre `dado_ausente = True` (`211` células vazias na matriz long) e **zeros observados reais** (`9` células explícitas, todas concentradas em `internacoes_a00_a09_local_atendimento = 0` em Benevides e Santa Bárbara do Pará).

---

## 3. Série Mensal de Belém: Dependência Temporal e Múltiplos Lags (Bloco 2)

Tabela completa: [kw08_2_belem_lag_robustness_comparison.csv](../../data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv)

### 3.1 Diagnóstico de Tendência, Sazonalidade e Autocorrelação (`n = 66` meses: `2021-01..2026-06`)
- **Tendência e quebra de nível:** regressão harmônica + tendência linear + degrau pós-2022 em `log(AIH)` explica **`R² = 0,5852`**, com inclinação negativa de **`-0,0141` log/mês** e degrau **`-0,5521`** (`is_pos_2022_nivel`).
- **Não estacionariedade e dependência serial:** na série original `log(AIH)`, o teste `ADF` não rejeitou raiz unitária (`estat = -1,7686, p = 0,3962`) e o teste `Ljung-Box` rejeitou ruído branco fortemente (`lag 6: p = 0,0000`, `lag 12: p = 0,0000`). Mesmo nos resíduos após tendência e harmônicos, persiste autocorrelação residual (`Ljung-Box lag 6: p = 0,000205`; `ADF p = 0,0855`), exigindo estimação com erros `AR(2)` ou `HAC`.
- **Gráficos diagnósticos:**
  ![ACF e PACF de Belém](figures/fig06_belem_acf_pacf_diagnostics.svg)
  ![Decomposição STL e Resíduos](figures/fig07_belem_trend_seasonality_residuals.svg)
  ![Comparação Lags Originais vs Ajustados](figures/fig08_belem_original_vs_adjusted_lags.svg)

### 3.2 Comparação Completa das Defasagens Plausíveis (`lags 0, 1, 2, 3`)

| Série Climática | Lag | Spearman Orig. (`p` ingênuo) | Spearman Ajust. Resíduos (`MBB IC95%` / `p`) | OLS HAC `% / +100mm` (`IC95%` / `p`) | GLSAR(2) `% / +100mm` (`IC95%` / `p`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| KW-05 (`58m`) | **0** | `0,3480` (`0,0074`) | `-0,0429` (`[-0,2794, 0,2002]`, `p=0,7746`) | `-2,62%` (`[-12,08%, 7,85%]`, `0,6099`) | `-5,05%` (`[-16,42%, 7,85%]`, `0,4173`) |
| KW-05 (`58m`) | **1** | `0,2960` (`0,0241`) | `-0,0918` (`[-0,3118, 0,1656]`, `p=0,4618`) | `-5,31%` (`[-17,35%, 8,50%]`, `0,4322`) | `-3,42%` (`[-15,03%, 9,77%]`, `0,5874`) |
| KW-05 (`58m`) | **2** | `0,2205` (`0,0963`) | `-0,1032` (`[-0,2840, 0,1409]`, `p=0,4983`) | `-1,99%` (`[-12,83%, 10,20%]`, `0,7365`) | `+6,37%` (`[-5,96%, 20,31%]`, `0,3185`) |
| KW-05 (`58m`) | **3** | `0,0683` (`0,6103`) | `-0,1752` (`[-0,4639, 0,0677]`, `p=0,2069`) | `-10,07%` (`[-20,53%, 1,76%]`, `0,0923`) | `-9,35%` (`[-19,80%, 2,46%]`, `0,1137`) |
| KW-08 ext. (`64m`) | **0** | `0,1931` (`0,1263`) | `-0,0563` (`[-0,2776, 0,1470]`, `p=0,6667`) | `-3,88%` (`[-12,36%, 5,43%]`, `0,4018`) | `-4,97%` (`[-14,94%, 6,16%]`, `0,3601`) |
| KW-08 ext. (`64m`) | **1** | `0,1401` (`0,2735`) | `-0,0754` (`[-0,3114, 0,1370]`, `p=0,5352`) | `-4,09%` (`[-15,44%, 8,79%]`, `0,5163`) | `-2,41%` (`[-12,89%, 9,34%]`, `0,6689`) |

- **Interpretação:** Na série `58m`, mesmo na correlação original não ajustada de lag 0, o intervalo de confiança Moving-Block Bootstrap cruza zero (`[-0,0987, 0,489]`). Ao controlar tendência e sazonalidade (ou ao incluir os meses válidos de `2026-01..2026-06` em `64m`), nenhum dos 4 lags apresenta associação estatisticamente distinguível de zero. A associação inicial refletia co-sazonalidade e tendência secular compartilhadas, e não resposta aguda consistente mês a mês.

---

## 4. Saneamento × Internações: Potência, Taxas Alternativas e Sensibilidade LOO (Bloco 3)

Tabela completa LOO: [kw08_2_sanitation_sensitivity_loo.csv](../../data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv)

- **Baixa potência estatística (`alpha = 0,05`):** com `n = 8` municípios, é necessário `|rho| >= 0,738` para alcançar `p < 0,05`; a potência simulada é de apenas **`10,7%`** (`rho = 0,30`), **`22,1%`** (`rho = 0,50`) e **`44,9%`** (`rho = 0,70`). Com `n = 5` (`IES0001`), a potência para `rho = 0,50` cai para **`17,9%`** (`|rho| >= 0,900` exigido). **Regra:** ausência de significância não prova ausência de efeito real.
- **Sensibilidade Leave-One-Out (LOO) e escolha da taxa:**
  - `Censo 2022 Esgoto Ligado` vs `Taxa Bruta 2025`: `rho = +0,2857` oscila entre **`-0,0714` e `+0,4643`** (inversão de sinal ao retirar **Benevides**); na taxa pediátrica `<5` (`rho = +0,4286`), oscila `[+0,1429, +0,6429]`. A direção positiva paradoxal reflete viés de concentração hospitalar e infraestrutura urbana em Belém.
  - `Censo 2022 Fossa Rudimentar` vs `Taxa SUS-Dep 2025`: sinal mais estável positivamente (`rho = +0,5952`, LOO `[+0,3929, +0,7500]`, sem inversão de sinal), porém cai a **`rho = +0,0476`** (inversão `[−0,1786, +0,3929]`) na taxa pediátrica `<5` (`Censo 2022` pop. `0–4`), indicando sensibilidade à estrutura etária e a **Santa Bárbara do Pará** / **Belém**.
  - `SINISA 2024 IAG0001` vs `2024`: `rho = -0,4048` na taxa bruta (LOO `[-0,5714, -0,1786]`), mas sofre inversão de sinal nas taxas SUS-dependente (`[-0,5714, +0,0357]`) e pediátrica (`[-0,6429, +0,0714]`).
  - `SINISA 2024 IES0001` (`n = 5`): `rho = -0,4000` oscila de **`-1,0000` a `+0,2000`** ao remover **Marituba**.

---

## 5. Taxonomia de Dados Ausentes e Cobertura INMET (Bloco 4)

Tabela integral: [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv)

- **Classificação dos eventos de ausência registrados (`221` registros na taxonomia detalhada):**
  - `ausencia_estrutural` (`112`): falta oficial de `Estimativas_2023` no IBGE, SINISA `2025–2026` ainda não publicado e bloqueio de acesso ANA (`401/404/500`).
  - `indisponibilidade_de_estacao` (`63`): `6/8` municípios da RMB (`Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara`, `Santa Izabel` e `Barcarena`) sem estação INMET dentro de seus limites em `2017–2026` (`60` células + lacuna parcial).
  - `ausencia_de_declaracao` (`44`): não resposta histórica no SNIS (`2017–2022`) e declaração negativa oficial de prestação de esgotamento sanitário em `GM 2024` nos `3` municípios sem `IES0001`.
  - `falha_de_coleta` (`2`): meses em Belém (`A201`) reprovados pelo critério `< 80%` de completude horária (`2022-06` e `2025-12`).
- **Impacto quantitativo do INMET na RMB (`2025`):** apenas **`2/8` municípios (`25,0%`)** têm estação local, cobrindo **`63,12%`** da população e **`70,98%`** das AIHs de residência, deixando **`36,88%` da população** sem monitoramento direto. Entre as 3 estações externas mais próximas em `2026`, `A227` (Soure, `81 km`) e `A236` (Cametá, `141 km`) operaram com `0,0%` de chuva válida, restando apenas `A213` (Tomé-Açu, `127 km`, `99,95%`).

---

## 6. Matriz de Evidências IARA (`KW-08.2`)

Arquivo: [kw08_2_evidence_matrix.csv](../../data/kw-08/processed/kw08_2_evidence_matrix.csv)

| Eixo Analítico | Classificação | Síntese Objetiva da Robustez |
| :--- | :---: | :--- |
| Reconciliação SIH-RD vs TabNet (`2025`, lag `2024->2025`) | **robusta** | `8/8` `MUNIC_MOV` idênticos; `7/8` `MUNIC_RES` exatos; `188` AIHs de 2024->2025 isoladas deterministicamente. |
| Ruptura SNIS (`IN056`) -> SINISA (`IES0001`) e 3 sem prestador | **robusta** | Fórmulas ACERTAR/Glossários + `GM 2024` + descontinuidade numérica confirmam quebra estrutural. |
| Tendência secular, sazonalidade e autocorrelação AIHs Belém | **robusta** | `Ljung-Box p = 0,0000`; `R² = 0,5852` por tendência+sazonalidade; dependência serial comprovada. |
| Precipitação `A201` vs AIHs Belém — **Lag 0** | **inconclusiva** | Desaparece após ajuste (`rho = -0,0429, MBB p = 0,7746`; `HAC p = 0,6099`; `GLSAR(2) p = 0,4173`; `64m HAC p = 0,4018`). |
| Precipitação `A201` vs AIHs Belém — **Lags 1, 2 e 3** | **inconclusiva** | Nenhum lag sobrevive ao controle de tendência, sazonalidade e erros AR/HAC (`p >= 0,0923`). |
| Saneamento transversal (`n = 8` / `n = 5`) vs Taxa AIH | **inconclusiva** | Baixa potência (`22,1%` para `rho = 0,50`), inversões de sinal em LOO e viés de oferta hospitalar. |
| Efeito climático nos `6` municípios sem estação INMET | **não avaliável** | Ausência física de estações (`36,88%` da população fora de Belém/Castanhal). |
| Hidrologia fluvial (`ANA HydroWeb`) vs AIHs | **não avaliável** | Bloqueio de acesso (`HTTP 401/404/500`); zero observações adquiridas. |

---

## 7. Nota de Revisão Epistêmica (KW-08.3)

Em revisão metodológica executada na **KW-08.3** ([kw08_3_evidence_review_separated.csv](../../data/kw-08/processed/kw08_3_evidence_review_separated.csv)), registram-se três precisões linguísticas e estatísticas mantendo todos os cálculos originais intactos:

1. **Linguagem não causal sobre o ajuste temporal em Belém:** não se afirma que tendência e sazonalidade "causaram" a correlação original; registra-se que **a associação observada não resistiu aos ajustes empregados** (tendência linear, quebra pós-2022, harmônicos sazonais, Moving-Block Bootstrap, HAC e GLSAR(2)), tornando o sinal compatível com variabilidade nula após controle temporal.
2. **Autocorrelação residual e comparações múltiplas:** mesmo nos resíduos ajustados persiste autocorrelação (`Ljung-Box lag 6 p = 0,000205` nos resíduos OLS e `p = 0,0098` no `GLSAR(2)` em `lag 0`). Aplicando ajuste de **Holm–Bonferroni** aos `4` lags (`0..3`), `lag 0` na série `58m` ajustada mantém `p_Holm = 1,0` (MBB e HAC) e na série não ajustada de `64m` também perde significância (`p_Holm = 0,5052`).
3. **Separação de natureza dos achados:** os resultados de reconciliação SIH-RD e ruptura SNIS–SINISA são classificados como achados de **integridade de dados**, distintos das análises de **evidência epidemiológica** sobre fatores ambientais e hospitalizações.
