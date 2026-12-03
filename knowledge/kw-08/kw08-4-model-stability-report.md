# Relatório KW-08.4 — Estabilidade de Modelos e Sensibilidade Territorial

> **Governança:** Elaborado segundo [AGENTS.md](../../AGENTS.md). Este relatório testa a fragilidade ou estabilidade empírica dos achados de KW-08.2 e KW-08.3 sem seleção pós-hoc por p-valor e sem construção de modelos preditivos.

---

## 1. Estabilidade da Binomial Negativa Convencional e Dinâmica em Belém (Bloco 3)

Tabela integral (`72` combinações = `9` cenários × `2` modelos × `4` lags): [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv) | Sumário público (SDC): [kw08_5_validation_summary_public.json](../../data/kw-08/processed/kw08_5_validation_summary_public.json) (`kw08_4_validation_summary.json` mantido localmente sob Option C)

### 1.1 Síntese Geral dos `72` Ajustes Avaliados
- **Faixa de estimativas:** ao longo de todas as janelas temporais, exclusão de `2023`, especificações sazonais e exclusão de pontos influentes, o `IRR` por `+100 mm` variou entre **`0,9138` e `1,1349`**.
- **Ausência de robustez frente a comparações múltiplas:** em **`70` dos `72` ajustes**, `p_valor_hac >= 0,05`. Apenas **`2` ajustes** apresentaram `p < 0,05` sem correção de multiplicidade:
  1. `JANELA_POS2022_40M` (`2023-01..2026-06`, `n = 41`), `NB2 Dinâmico`, **lag 1**: `IRR = 1,1349` (`IC95% = [1,0567, 1,2188]`, `p = 0,0005`), contraste direto com `lag 0` na mesma janela (`IRR = 0,9931, p = 0,8736`) e com `lag 1` na série completa `64m` (`IRR = 0,9856, p = 0,7652`).
  2. `SENS_SEM_TOP2_INFLUENTES` (excluindo `2023-01` e `2024-01`), `NB2 Dinâmico`, **lag 0** (`n = 61`): `IRR = 0,9278` (`IC95% = [0,8621, 0,9986]`, `p = 0,0459`), em direção inversa.

### 1.2 Sensibilidade a Especificações e Diagnóstico Crítico
- **Influência da exclusão de `2023`:** ao remover os meses de `2023` (ano sem estimativa IBGE oficial, `n = 51`), os coeficientes de precipitação mantiveram-se próximos a `1,00` (`lag 0 NB2 Dinâmico: IRR = 0,9729, p = 0,5083`), mas o coeficiente autorregressivo `phi (log Y_{t-1})` subiu de `0,3890` (`64m`) para `0,5306` (`sem 2023`) e a autocorrelação residual retornou (`Ljung-Box lag 6 p = 0,0098`).
- **Sensibilidade à sazonalidade (`64m`):** harmônicos `k = 1`, `k = 1,2`, dummies trimestrais e binária chuvosa (`Dez–Mai`) produziram `IRR` nulos entre `0,9407` e `0,9856` nos lags `0` e `1`, sendo apenas o modelo harmônico `k = 1` e quadra chuvosa (no lag `0`) capazes de manter `Ljung-Box lag 12 p > 0,05` (`0,0682` e `0,0555`).
- **Observações influentes (Distância de Cook):** em `KW08_64M`, o mês **`2023-01`** apresentou elevada alavancagem e influência (`Cook D = 0,9326`, `hat = 0,4523`, desvio `1,955`), seguido de **`2024-01`** (`Cook D = 0,1861`). A retirada desses 2 meses altera `phi` de `0,3890` para `0,6011` (`p_LjungBox_lag12 = 0,1504`).
- **Limitações da série mensal curta (`n = 40..64`):** incluir `log(Y_{t-1})` em séries curtas reduz autocorrelação residual de curto prazo, mas **não valida o modelo**: (i) existe risco clássico de **viés de amostra finita em modelos dinâmicos (Nickell–Hurwicz)** e absorção de parte da variância sazonal pelo termo defasado; (ii) mesmo quando `Ljung-Box lag 6 p >= 0,05` (`0,0671` em `64m lag 0`), **`Ljung-Box lag 12` permanece significativo (`p = 0,0168`)**, revelando estrutura anual não totalmente capturada. Logo, Ljung-Box não significativo não autoriza inferência nem valida o modelo.

---

## 2. Sensibilidade dos Cenários de Priorização Territorial (Bloco 4)

Matriz integral: [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv)

| Município | Amplitude Intra Cenário A (5 variantes) | Amplitude Intra Cenário B (5 variantes) | Amplitude Entre Cenários (A–D) | Subamostra SINISA `n = 5` (`IES0001`) | Estabilidade Intra-Cenário |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Belém** | `0` (`pos 8` em todas) | `1` (`pos 2–3`) | `7` (`pos 1` em C; `pos 8` em A/D) | `5º` (de `5`) | Estável intra-cenário; oposto entre A e C |
| **Barcarena** | `0` (`pos 1` em todas) | `1` (`pos 1–2`) | `3` (`pos 1–4`) | `4º` | Estável no topo sanitário/relativo |
| **Santa Bárbara do Pará** | `0` (`pos 7` em todas) | `1` (`pos 7–8`) | `6` (`pos 2` em D; `pos 7–8` em A/B/C) | `EXCLUÍDO` | Estável baixa carga/alta lacuna |
| **Marituba** | `1` (`pos 4–5`) | `0` (`pos 6`) | `2` (`pos 4–6`) | `2º` | Estável intermediária |
| **Ananindeua** | `3` (`pos 3–6`) | `0` (`pos 5`) | `4` (`pos 2` em C; `pos 6` em A/D) | `3º` | Sensível ao peso da água (`A 50/25/25`) |
| **Benevides** | **`4`** (`pos 2–6`) | `1` (`pos 7–8`) | `6` (`pos 1` em D; `pos 7` em B/C) | `EXCLUÍDO` | Alta sensibilidade à normalização (rank `pos 2`) e pesos |
| **Santa Izabel do Pará** | `3` (`pos 2–5`) | `2` (`pos 1–3`) | `4` (`pos 1` em B; `pos 5` em C) | `EXCLUÍDO` | Sensível a pesos (água vs esgoto) |
| **Castanhal** | `3` (`pos 2–5`) | `0` (`pos 4`) | `4` (`pos 3` em C; `pos 7` em D) | `1º` | Sensível ao peso da rede de água (`Censo 2022`) |

- **Principais lições:** (1) trocar o Censo `2022` pelo SINISA `2024` exclui obrigatoriamente **3/8 municípios** (`Benevides`, `Santa Bárbara`, `Santa Izabel`) e desloca `Castanhal` para `1º` de `n = 5`; (2) `min-max`, `z-score` e `rank ordinal` preservam os extremos (`Barcarena 1º` e `Belém 8º` no Cenário A), mas alteram fortemente posições intermediárias (`Benevides` varia `4` posições); (3) **não existe ranking único universal de risco**.
