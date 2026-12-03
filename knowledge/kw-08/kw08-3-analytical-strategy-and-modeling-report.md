# Relatório KW-08.3 — Estratégia Analítica, Caracterização Epidemiológica e Modelagem Explicativa do IARA

> **Governança e Rigor Epistêmico:** Elaborado segundo [AGENTS.md](../../AGENTS.md), mantendo separação estrita entre achados de **integridade de dados**, **descrição epidemiológica** (AIH como unidade de internação, não pessoa única ou incidência) e **estratégia de modelagem explicativa** (sem treinamento de modelos preditivos e sem inferência causal não fundamentada).

---

## 1. Revisão Formal dos Resultados KW-08.2 (Bloco 1)

Tabela revisada: [kw08_3_evidence_review_separated.csv](../../data/kw-08/processed/kw08_3_evidence_review_separated.csv)

- **Correção de linguagem analítica:** os achados originais de KW-08.1 e KW-08.2 foram preservados integralmente, corrigindo-se a interpretação para afirmar que a associação mensal precipitação–AIH em Belém **não resistiu aos ajustes empregados** (tendência linear, quebra pós-2022, sazonalidade harmônica, Moving-Block Bootstrap, HAC e `GLSAR(2)`), evitando afirmar que tendência e sazonalidade "causaram" a correlação original.
- **Autocorrelação residual e comparações múltiplas (`4` lags):**
  - Persiste autocorrelação significativa nos resíduos ajustados de Belém (`OLS Ljung-Box lag 6 p = 0,000205`; `GLSAR(2) lag 0 p = 0,0098`).
  - Sob correção de **Holm–Bonferroni** nos `4` lags testados (`0..3`), na série ajustada `58m` nenhum lag atinge significância (`p_Holm = 1,0` em lags `0–2` e `0,3692` em lag `3` para HAC; `0,8276` para MBB). Mesmo na correlação original sem ajuste, ao estender para `64m` (`2026-06`), `lag 0` apresenta `p_bruto = 0,1263` (`p_Holm = 0,5052`).
- **Separação conceitual:** a reconciliação SIH-RD (`8/8` `MUNIC_MOV`, `7/8` `MUNIC_RES`) e a ruptura `SNIS -> SINISA` são registradas como evidências de **integridade de dados** (`2` eixos), enquanto as análises precipitação–AIH e saneamento–AIH pertencem à **evidência epidemiológica** (`5` eixos), tendo a estrutura temporal de Belém (`1` eixo) caráter híbrido descritivo/estrutural.

---

## 2. Caracterização Epidemiológica das AIHs SIH-RD (`A00–A09`, `2025` e `2026*`) (Bloco 2)

Tabelas públicas seguras (controle de divulgação `k >= 5`): [kw08_5_sih_epi_characterization_public.csv](../../data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv) e [kw08_5_sih_cid10_subgroups_public.csv](../../data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv) (detalhamento interno com células `< 5` em `kw08_3_sih_epi_characterization.csv` e `kw08_3_sih_cid10_subgroups.csv`, mantidos apenas localmente sob Option C)

![Perfil Epidemiológico SIH-RD RMB](figures/fig09_sih_epi_profile_cid10_age_sex_public.svg)

| Métrica Descritiva (Unidade = **AIH**, não pessoa única) | `2025` (`12` competências completas) | `2026*` (`9` competências parciais) |
| :--- | :---: | :---: |
| Total de AIHs de residentes na RMB (`MUNIC_RES`) | **`1.318`** (`1.077` `DT_INTER=2025`; `241` `2024`) | **`930`** (`867` `DT_INTER=2026`; `63` `2025`) |
| Total de AIHs atendidas em hospitais da RMB (`MUNIC_MOV`) | **`1.378`** | **`1.003`** |
| Faixa etária `<5 anos` (`<1 ano` + `1–4 anos`) | **`52,73%`** (`13,66%` `<1`; `39,07%` `1–4`) | **`48,28%`** (`14,84%` `<1`; `33,44%` `1–4`) |
| Sexo (`Masculino` / `Feminino`) | `50,30%` / `49,70%` | `47,96%` / `52,04%` |
| Caráter de atendimento (`Urgência`) | **`99,47%`** (`1.311` AIHs) | **`>99%`** *(suprimido por SDC `k >= 5`: complementar `< 5` suprimido)* |
| Permanência hospitalar (`DIAS_PERM`, mediana / média / total diárias) | `3,0` / `4,31` / `5.681` diárias | `3,0` / `4,47` / `4.155` diárias |
| Óbitos hospitalares registrados (`MORTE == 1`) | `23` (`1,75%` das AIHs) | `15` (`1,61%` das AIHs) |
| Valor financeiro total aprovado (`VAL_TOT` / `VAL_SH` / `VAL_SP`) | **R\$ 834.005,26** (mediana R\$ 356,90) | **R\$ 684.177,97** (mediana R\$ 364,90) |

- **Distribuição diagnóstica CID-10 (`A00–A09` não implica transmissão hídrica exclusiva):**
  - **`A09`** (Diarreia e gastroenterite de origem infecciosa presumível) responde por **`80,65%`** (`1.063`) das AIHs em `2025` e **`76,77%`** (`714`) em `2026*`, concentrando o perfil pediátrico (`61,34%` `<5` anos em `2025`). Por ser clinicamente inespecífica, `A09` **não** permite presumir etiologia hídrica automática.
  - **`A08`** (Infecções intestinais virais, `10,02%` em `2025`; `8,49%` em `2026*`) e **`A04`** (Outras infecções bacterianas, `8,42%` em `2025`; `13,33%` em `2026*`) apresentam perfil etário mais adulto/idoso (`<5` anos entre `15%` e `19%`) e maior permanência/custo médio. Os demais subgrupos específicos (`A00`, `A01`, `A02`, `A05`, `A06`), por apresentarem frequências individuais pequenas (`< 5` em um ou ambos os períodos), foram reagrupados na divulgação pública em **`Outros CID-10 específicos (A00–A03, A05–A07)`** (`12` AIHs em `2025`, `0,91%`; `13` AIHs em `2026*`, `1,40%`), exigindo confirmação epidemiológica complementar (`SINAN`) para qualquer interpretação clínica.

---

## 3. Priorização Territorial e Vulnerabilidade Sanitária (Bloco 3)

Matrizes completas: [kw08_3_territorial_vulnerability_matrix.csv](../../data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv) e [kw08_3_prioritization_scenarios.csv](../../data/kw-08/processed/kw08_3_prioritization_scenarios.csv)

![Cenários Alternativos de Priorização Territorial](figures/fig10_territorial_prioritization_scenarios.svg)

Para evitar um ranking único arbitrário, construíram-se **quatro cenários alternativos explícitos** (normalização min-max `[0, 1]` nos 8 municípios, com análise de sensibilidade de pesos):

| Cenário Alternativo | Critério e Pesos Explícitos | Municípios em Destaque (`pos 1–3`) | Limitação Metodológica |
| :--- | :--- | :--- | :--- |
| **A — Déficit Sanitário (`Censo 2022`)** | Pesos iguais `(1/3, 1/3, 1/3)`: déficit rede água, déficit esgoto ligado e % fossa rudimentar (`8/8` completo) | **Barcarena** (`0,9184`), **Santa Izabel** (`0,6792`), **Castanhal** (`0,6148`); sob pesos `20/40/40`, Benevides sobe de 5º para 3º | Captura infraestrutura censitária de `2022`, não qualidade da água nem sazonalidade. |
| **B — Carga Relativa AIH (`2025`)** | Pesos iguais `(0,5, 0,5)`: `taxa_sus_dep_100k` e `taxa_lt5_100k` | **Santa Izabel** (`0,8736`), **Barcarena** (`0,8503`), **Belém** (`0,8095`) | Denominador `<5` baseado no Censo 2022; municípios pequenos têm alta variância em taxas. |
| **C — Volume Absoluto de Demanda (`2025`)** | Pesos iguais `(0,5, 0,5)`: população `2025` e total AIHs residência | **Belém** (`1,0000`), **Ananindeua** (`0,2788`), **Castanhal** (`0,1818`) | Reflete escala demográfica metropolitana e concentração hospitalar urbana. |
| **D — Lacunas Informacionais e de Serviço** | Pesos iguais `(1/3, 1/3, 1/3)`: % células ausentes, ausência INMET e falta de `IES0001`/leito local | **Benevides** (`1,0000`), **Santa Bárbara** (`1,0000`), **Santa Izabel** (`0,8333`) | Prioriza vigilância/infraestrutura de coleta de dados, não morbidade isolada. |

---

## 4. Avaliação de Modelos Explicativos de Contagem em Belém (Bloco 4)

Tabela completa: [kw08_3_explanatory_modeling_diagnostics.csv](../../data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv)

![Modelos Explicativos de Contagem Belém](figures/fig11_explanatory_count_models_belem.svg)

- **Restrição explícita para análises inviáveis:** modelos de contagem transversais com `n = 8` (`n = 5` em `IES0001`) e modelos espaço-temporais climáticos para os `6` municípios sem estação INMET **não foram ajustados**, pois a razão parâmetros/observações e a ausência de exposição inviabilizariam inferência válida.
- **Avaliação na série mensal de Belém (`n = 58m` KW-05 e `n = 64m` KW-08 ext., com `offset = log(pop/100k)` e controles `t_idx + is_pos_2022_nivel + harmônicos 12m`):**
  1. **Poisson GLM ingênuo vs HAC:** razão de dispersão de Pearson atingiu **`12,564`** (lag `0`, `58m`), confirmando superdispersão severa e invalidando erros-padrão Poisson clássicos.
  2. **Binomial Negativa (`NB2`) com erros Newey-West HAC:** absorveu a superdispersão (`alpha = 0,1220` em `58m` lag `0` e `0,1148` em `64m` lag `0`, estimativa nula para chuva em todos os lags), porém manteve autocorrelação residual (`Ljung-Box lag 6 p = 0,00073` em `58m` e `0,00023` em `64m`).
  3. **NB2 Dinâmico (`+ log(AIH_{t-1})`):** reduziu substancialmente a autocorrelação residual (`Ljung-Box lag 6 p` subiu para `0,0475`..`0,4105` em `58m` e **`0,0638`..`0,4570` em `64m`**, passando o critério `p > 0,05` nos `4` lags de `64m`). As razões de taxa de incidência explicativa (`IRR` por `+100 mm`) permaneceram nulas nos `4` lags: p.ex. `64m` `lag 0` `IRR = 0,9638` (`IC95% = [0,8927, 1,0405]`, `p = 0,3447`, `p_Holm = 1,0`); resultados idênticos na sensibilidade excluindo `2023` (ano sem estimativa IBGE oficial).

---

## 5. Nota de Reconciliação e Auditoria (KW-08.4)

Na auditoria independente executada em **KW-08.4** ([kw08-4-epidemiological-audit-report.md](kw08-4-epidemiological-audit-report.md) e [kw08-4-model-stability-report.md](kw08-4-model-stability-report.md)):

1. **Ponte `2.425` vs `2.248` AIHs:** confirmou-se que a diferença de `177` registros entre `sih_rd_pa_rmb_a00_a09_2025_2026.csv` (`2.425`) e o universo de residentes caracterizado na KW-08.3 (`1.318 + 930 = 2.248`) corresponde integralmente a **internações de não residentes da RMB atendidos em hospitais da RMB** (`MUNIC_RES NOT in RMB` e `MUNIC_MOV in RMB`, `0` duplicidades, `0` diagnósticos secundários exclusivos).
2. **Esclarecimento semântico:** a proporção de óbitos (`1,75%` em `2025`; `1,61%` em `2026*`) refere-se exclusivamente a óbitos hospitalares entre AIHs aprovadas (não letalidade populacional), e os valores aprovados (`VAL_TOT`) representam apenas repasse federal SIH (não custo econômico total).
3. **Limite diagnóstico da NB2 Dinâmica:** embora `Ljung-Box lag 6` atinja `p >= 0,05` em `64m`, **`Ljung-Box lag 12` permanece significativo (`p = 0,0168` no lag `0`)**, reforçando que a NB2 dinâmica em série curta (`n <= 64`) não está validada para inferência causal nem preditiva.
