# Auditoria Científica e Estatística (`Bloco B`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Esta auditoria baseia-se exclusivamente na leitura direta dos scripts `projects/kw-08/scripts/run_kw08_2_robustness_validation.py`, `run_kw08_3_strategy_and_modeling.py`, `run_kw08_4_reconciliation_and_validation.py`, dos arquivos em `data/kw-08/processed/`, do payload `laboratory.json` e da interface `M6ScientificLab.tsx`, somada à reexecução programática independente dos modelos em Python (`statsmodels` / `scipy`). Nenhuma conclusão científica histórica (`KW-01`–`KW-08`) foi alterada silenciosamente.

---

## 1. B1 — Modelos `NB2` (`58m` vs `64m`) em Belém

| Item Auditado | Evidência Direta nos Scripts e Dados Primários | Verificação Cruzada & Avaliação |
| :--- | :--- | :--- |
| **Definição exata de `58m` e `64m`** | Em `run_kw08_2_robustness_validation.py:317-322`, `run_kw08_3_strategy_and_modeling.py:537-542` e `run_kw08_4_reconciliation_and_validation.py:387-392`: base de partida é `data/kw-05/processed/belem_monthly_modeling_series.csv` (`66` meses `2021-01..2026-06`). `58m` (`KW05_58m_2021_2025`) contém os `58` meses válidos da janela até `2025-11` (`8` lacunas originais por completude `< 80%` ou pós-2025-11); `64m` (`KW08_64m_2021_2026_06`) preenche `6` meses válidos de `2026-01..2026-06` com `inmet_A201_2026.csv` (`completude >= 80%`), mantendo excluídos os meses sem completude (ex.: `2022-06` e `2025-12`). | **Confirmado:** nenhum mês faltante foi imputado estatisticamente; a diferença de `58` para `64` resulta exclusivamente da extensão temporal com dados reais `A201` de `2026`. |
| **Especificação matemática, variável dependente e offset** | Resposta mensal $Y_t$: `sih_res_atend_a00_a09` (AIHs `A00–A09` residentes em Belém) em regressão GLM Binomial Negativa (`family=NegativeBinomial(alpha)`, função de ligação logarítmica) com offset demográfico $\log(\text{pop\_bel}_t / 100.000)$ (`offsets_sens23`, usando `Censo 2022` apenas para sensibilidade em `2023` sem imputar o painel público). Regressores base: intercepto, tendência linear `t_idx`, degrau `pos22` (`>= 2023`), harmônicos sazonais $k=1,2$ (`sin/cos` 12m e 6m) e `precip_mm / 100`. Especificação dinâmica adiciona $\log(Y_{t-1})$ (`n` cai de `58`/`64` para `57`/`63` no lag 0). | **Confirmado:** parametrização coerente com modelo de taxas/contagens populacionais (`IRR` expresso por `+100 mm` mensais de precipitação). |
| **Estimação de `alpha` e erros-padrão** | Primeiro ajusta `Poisson GLM`; em seguida estima `alpha` via MLE em `sm.NegativeBinomial(yk, X, offset=offk).fit(maxiter=200)` (`clip` em `[1e-4, 5.0]`, com fallback por método dos momentos); por fim reajusta `sm.GLM(..., NegativeBinomial(alpha=alpha_est)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})`. | **Confirmado com ressalvas (`Limitação conhecida`):** o segundo estágio trata `alpha` como conhecido ao aplicar `HAC` de Newey-West (`maxlags=3`), e `n = 40..64` situa o ajuste em regime assintótico de amostra moderada/pequena. |
| **Sobredispersão Poisson vs NB2** | Nos `24` modelos explicativos (`kw08_3`), a razão Pearson $\chi^2 / df$ em Poisson variou de **`7,131` a `12,564`**, com `nb2_alpha` entre `0,0582` e `0,1220`. Na grade de `72` modelos (`kw08_4`), variou de **`7,131` a `12,574`**. | **Confirmado no código e CSVs; `Defeito confirmado D-02` corrigido no relatório `PD-07`** (que citara erroneamente `1,39–2,47`). |
| **Reprodutibilidade independente (`NB2_Dinamico_HAC 64m lag 0`)** | Reexecução independente em `statsmodels` reproduziu exatamente **`mle_alpha = 0,0919`**, **`IRR = 0,9638`**, **`p_hac = 0,3447`**, **`LB6 = 0,0671`** e **`LB12 = 0,0168`**. | **Validado** por reexecução independente. |

---

## 2. B2 — Investigação do Resultado `70/72` com `p >= 0,05`

Inspeção de `data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv` (`72` linhas):
- **Composição:** `9` cenários (`JANELA_58M_KW05`, `JANELA_64M_KW08`, `JANELA_64M_SEM_2023`, `JANELA_POS2021_52M`, `JANELA_POS2022_40M`, `SAZONAL_HARM_K1`, `SAZONAL_TRIMESTRAL`, `SAZONAL_QUADRA_CHUVOSA`, `SENS_SEM_TOP2_INFLUENTES`) $\times$ `2` estruturas (`NB2_Convencional_HAC` e `NB2_Dinamico_HAC`) $\times$ `4` lags (`0, 1, 2, 3`) = **`72` especificações**.
- **Distribuição de `p_valor_hac`:** exatamente **`70` com `p >= 0,05`** (`IRR` global no intervalo `0,9138` a `1,1349`, todos os intervalos de confiança `95%` incluídos no CSV) e **`2` com `p < 0,05`**:
  1. `JANELA_POS2022_40M`, `NB2_Dinamico_HAC`, lag `1`, `n=41`: `IRR = 1,1349` (`IC95% [1,0567; 1,2188]`), `p_valor_hac = 0,0005`, porém `ljungbox_lag12_p = 0,021` (autocorrelação sazonal residual).
  2. `SENS_SEM_TOP2_INFLUENTES`, `NB2_Dinamico_HAC`, lag `0`, `n=61`: `IRR = 0,9278` (`IC95% [0,8621; 0,9986]`), `p_valor_hac = 0,0459` (efeito negativo limítrofe após remover pontos influentes).
- **Avaliação estatística crítica (`Confirmado com ressalvas`):**
  1. Os `72` resultados **NÃO são modelos independentes**, mas variações sistemáticas da **mesma série mensal de Belém** (`A201`). Logo, `70/72` não pode ser tratado como `70` réplicas independentes.
  2. Os `p_valor_hac` na grade `72` **não possuem ajuste para testes múltiplos** (ao contrário dos modelos de `kw08_3`, onde há `nb2_hac_p_holm_4lags`).
  3. Um resultado `p >= 0,05` **não prova ausência de efeito (efeito nulo)**; ele indica ausência de evidência estatística consistente sob os dados e especificações atuais (inconclusivo).
- **Correção aplicada (`D-06`):** em `apps/web/src/modules/M6ScientificLab.tsx`, substituiu-se a expressão imprecisa `"70/72 modelos nulos"` por `"70/72 especificacoes sem evidencia estatistica (p >= 0,05 — nao prova efeito nulo; especificacoes dependentes da mesma serie de Belem, p HAC sem correcao multipla)"`.

---

## 3. B3 — Diagnósticos, Influência e Viés de Série Dinâmica

| Diagnóstico | Procedimento / Fórmula Verificada no Script | Resultado de Origem & Reexecução | Critério, Limitações & Classificação |
| :--- | :--- | :--- | :--- |
| **Distância de Cook (`0,9326`)** | `run_kw08_4_reconciliation_and_validation.py:439-458`: ajusta `sm.GLM(y[m0], X_inf, NegativeBinomial(alpha=0.0919), offset=offsets[m0]).fit()` e extrai `get_influence().cooks_distance[0]`, `hat_matrix_diag` e `resid_deviance`. | Pico em **`2023-01`**: `cooks_d = 0,9326`, `aih = 114`, `hat = 0,4523`, `resid_deviance = 1,955` (reexecução deu `0,9329` usando float completo `mle_alpha` vs literal `0.0919`). | **Confirmado com ressalvas:** valor único não anula nem valida o modelo isoladamente. Além disso, o script fixa `alpha=0.0919` manualmente (coincidente com MLE até a 4ª casa neste conjunto) e exclui `2023-01` e `2024-01` (`top_inf_order[:2]`) no cenário de sensibilidade sem promover exclusão como modelo principal (`D-01` corrigido no relatório PD-07). |
| **Ljung-Box Lag 6 e Lag 12** | `acorr_ljungbox(nb_fit.resid_pearson, lags=[6])` e `lags=[12]` na série `64m` dinâmica lag `0` (`n=63`). | **`LB6 p = 0,0671`** (`>= 0,05`), **`LB12 p = 0,0168`** (`< 0,05`). Reexecução idêntica. | **Confirmado:** evidencia que passar em lag 6 **não garante** ausência de autocorrelação sazonal anual (lag 12 rejeita ruído branco residual), reforçando insuficiência diagnóstica de teste único. |
| **Nota `Nickell-Hurwicz`** | Presença de $\log(Y_{t-1})$ em série temporal curta (`n=40..64`) combinada com tendência/quebra de nível. | Explicitada na nota `nickell_hurwicz_note` em `kw08_5_validation_summary_public.json`, `laboratory.json` e `M6`. | **Confirmado com ressalvas (`Limitação conhecida`):** tecnicamente em séries puras ($N=1$) o viés de parâmetro autorregressivo com tendência/intercepto é mais rigorosamente associado a **Hurwicz (1950) / Marriott-Pope (1954)** (enquanto Nickell 1981 trata de painel dinâmico de $N$ unidades pequenas de $T$), mas a advertência prática de viés em série dinâmica curta é legítima e preservada. |

---

## 4. B4 — Poder Estatístico (`22,1%` e `17,9%`)

- **Origem exata (`run_kw08_2_robustness_validation.py:468-494`):** simulação Monte Carlo (`default_rng(42)`, `3.000` réplicas por cenário) com variáveis normais bivariadas padronizadas de correlação verdadeira $\rho_{\text{true}} \in \{0,30; 0,50; 0,70\}$, testadas com `scipy.stats.spearmanr` (`alpha = 0,05`, bicaudal). Trata-se de **poder prospectivo de desenho** (não poder observado pós-hoc).
- **Reexecução exata confirmou:**
  - `n = 8`: `10,7%` ($\rho=0,30$), **`22,1%`** ($\rho=0,50$), `44,9%` ($\rho=0,70$); corte assintótico indicado no JSON: $|\rho| \ge 0,738$.
  - `n = 5`: `10,9%` ($\rho=0,30$), **`17,9%`** ($\rho=0,50$), `30,3%` ($\rho=0,70$); corte assintótico indicado no JSON: $|\rho| \ge 0,900$.
- **Ressalva estatística crítica (`Confirmado com ressalvas`):** na permutação exata para `n = 5` (`5! = 120` permutações), há `10` permutações com $|\rho| \ge 0,90$ (**`p_exato = 10/120 = 0,0833 > 0,05`**), sendo necessários $|\rho| = 1,00$ (`p_exato = 2/120 = 0,0167`) para alcançar significância exata `< 0,05`. Ou seja, o cálculo baseado em `scipy` assintótico superestima discretamente a taxa de detecção exata em `n = 5`.
- **Correção aplicada (`D-06`):** `M6ScientificLab.tsx` Aba 4 explicita agora que `22,1%`/`17,9%` é potência prospectiva Monte Carlo e inclui expressamente a ressalva do teste exato em `n = 5` (`p_exato = 0,0833`).

---

## 5. B5 — Análise Leave-One-Out (`LOO`, `n=8`, `n=5`, `111` exclusões)

Contabilidade verificada diretamente em `data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv`:
- **`4` indicadores com `n=8` municípios** (`Censo2022_Agua_Rede`, `Censo2022_Esgoto_Ligado`, `Censo2022_Fossa_Rudimentar`, `SINISA2024_IAG0001`) $\times$ `3` taxas de desfecho (`Taxa Bruta 100k`, `Taxa SUS-Dep 100k`, `Taxa Pediátrica <5`) $\times$ `8` exclusões = **`96` linhas**.
- **`1` indicador com `n=5` municípios** (`SINISA2024_IES0001_n5` — exclui os `3` municípios `GM 2024 = Não`) $\times$ `3` taxas $\times$ `5` exclusões = **`15` linhas**.
- Total: $96 + 15 =$ **`111` exclusões únicas**, **`15` combinações par-a-par**, **`0` duplicatas** (`EXACT DUPLICATES = 0`).
- **Comparabilidade e interpretação (`Confirmado com ressalvas`):** pares `SINISA 2024` usam desfecho `2024`, enquanto pares `Censo 2022` usam desfecho `2025`; subamostras `n=8` e `n=5` têm unidades diferentes; e `M6` proíbe uso como ranking municipal ou evidência causal.

---

## 6. B6 — Análise dos `4` Lags e Correção de Holm-Bonferroni

Reexecução conferiu integralmente as hipóteses ($H_0$: coeficiente da precipitação no lag $k \in \{0,1,2,3\}$ = `0`), estatísticas (`Spearman orig`, `Spearman ajustado` por tendência/degrau/sazonalidade, `Moving Block Bootstrap 6m`, `OLS HAC`, `GLSAR(2)` e `NB2-HAC`), e famílias de `4` lags por série (`58m` e `64m`):
- **Janela `58m` (`KW05_A201_58m_2021_2025`):** no `Spearman` bruto não ajustado (`p_orig = [0,0074; 0,0241; 0,0963; 0,6103]`), Holm resulta `[0,0296; 0,0723; 0,1926; 0,6103]`; após remoção determinística de tendência, quebra 2023 e sazonalidade (`OLS HAC` `[0,6099; 0,4322; 0,7365; 0,0923]`), `p_Holm = [1,0; 1,0; 1,0; 0,3692]`.
- **Janela `64m` (`KW08_A201_64m_2021_2026_06`):** nem no bruto (`p_orig = [0,1263; 0,2735; 0,3682; 0,9415]`, `p_Holm = [0,5052; 0,8205; 0,8205; 0,9415]`) nem no ajustado (`p_hac = [0,4018; 0,5163; 0,8426; 0,1766]`, `p_Holm = [1,0; 1,0; 1,0; 0,7064]`) qualquer lag permanece significativo.
- **Apresentação no `M6`:** todos os `4` lags são sempre mostrados simultaneamente em gráfico e tabela, impedindo filtragem pós-hoc pelo lag `0`.

---

## 7. B7 — Classificação Formal dos Achados Científicos

| Achado Auditado | Classificação B7 | Nível Epistêmico | Risco | Ação / Discrepância |
| :--- | :--- | :---: | :---: | :--- |
| Especificação `NB2` `58m` vs `64m` com offset populacional e `HAC` | **Confirmado** | **`Validado`** | `Baixo` | Reproduzido por reexecução independente (`IRR 0,9638`, `alpha 0,0919`). |
| Sobredispersão Poisson (`7,131–12,564` / `12,574`) e adequação `NB2` | **Confirmado** (após correção de errata documental `D-02`) | **`Validado`** | `Baixo` | Errata aplicada em `pd07-implementation-report.md` (`1,39–2,47` -> `7,131–12,564`). |
| Grade de estabilidade `70/72` com `p >= 0,05` | **Confirmado com ressalvas** | **`Validado`** | `Médio` | Texto de tela corrigido (`D-06`): especificações dependentes da mesma série, `p >= 0,05` != efeito nulo, sem correção múltipla nos `72`. |
| `Cook D = 0,9326` (`2023-01`) e influência temporal | **Confirmado com ressalvas** (após errata `D-01`) | **`Validado`** | `Baixo` | Corrigido `2021-02` -> `2023-01` em `pd07-implementation-report.md`. Nota técnica: script usa `alpha=0.0919` literal (`remediation-plan.md`). |
| `Ljung-Box` Lag 6 (`p=0,0671`) vs Lag 12 (`p=0,0168`) & viés dinâmico | **Confirmado com ressalvas** | **`Validado`** | `Baixo` | Reforça que lag 6 isolado não valida ausência de autocorrelação sazonal; denominação `Hurwicz`/`Marriott-Pope` anotada como ressalva conceitual. |
| Potência transversal `22,1%` (`n=8`) e `17,9%` (`n=5`) | **Confirmado com ressalvas** | **`Validado`** | `Médio` | Tela corrigida (`D-06`): declarado como poder prospectivo Monte Carlo com ressalva do teste exato de permutação para `n=5`. |
| Contabilidade `LOO` (`n=8`, `n=5`, `15` pares, `111` exclusões únicas) | **Confirmado com ressalvas** | **`Validado`** | `Baixo` | Pares `Censo 2022` (`2025`) vs `SINISA 2024` (`2024`) preservados sem fusão de ranking. |
| Análise conjunta dos `4` lags + correção `Holm-Bonferroni` (`58m`/`64m`) | **Confirmado** | **`Validado`** | `Baixo` | Vetores `p` originais e ajustados verificados numericamente. |
