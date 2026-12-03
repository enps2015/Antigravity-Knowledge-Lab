# Plano de Pesquisa e Modelagem Explicativa — IARA Data Hub (KW-08.3)

> **Governança:** Estruturado em conformidade com [AGENTS.md](../../AGENTS.md) e com os resultados auditados de `KW-08.1`–`KW-08.3`. Este documento define o protocolo científico para a etapa subsequente de **modelagem explicativa**, explicitando que análises ecológicas municipais e análises de registros hospitalares individuais (`AIH`) respondem a escalas e pressupostos distintos.

---

## 1. Perguntas de Pesquisa Delimitadas

1. **P1 (Temporal intra-municipal — Belém):** Na série mensal de Belém (`2021-01..2026-06`), variações mensais de precipitação observada (`INMET A201`, lags `0` a `3` meses) associam-se às variações nas internações SUS (`AIHs A00–A09` e subgrupo `A09` em `<5` anos) após controle de tendência secular, mudança de nível pós-2022, sazonalidade harmônica e dinâmica autorregressiva?
2. **P2 (Sazonalidade vs choque climático — Castanhal e Tomé-Açu):** O padrão observado em Belém (`A201`) reproduz-se em `Castanhal` (`A202`, `2,94 km` da sede, `2017–2026`), e qual o impacto da ausência de dados fluviométricos (`ANA HydroWeb`) sobre a variância residual na quadra chuvosa amazônica?
3. **P3 (Perfil clínico-assistencial e polarização hospitalar — RMB):** Como diferem permanência, gravidade (`urgência`, óbito hospitalar), idade (`<5` anos) e categorias CID-10 (`A09` vs `A04`/`A08`) entre residentes dos `8` municípios atendidos localmente versus encaminhados para `Belém` e `Castanhal`?

---

## 2. Hipóteses Testáveis

- **H1 (Nula de choque agudo mensal em Belém):** Após remoção de tendência, sazonalidade amazônica (`12m`) e componente autorregressivo (`log(AIH_{t-1})`), desvios mensais de precipitação acumulada em `A201` não alteram a taxa esperada de AIHs `A00–A09` (`IRR = 1,00` dentro do `IC95%`). *(Hipótese preliminarmente corroborada na exploração diagnóstica KW-08.3.)*
- **H2 (Heterogeneidade etária e sazonal por CID-10):** A eventual resposta sazonal na quadra chuvosa concentra-se em AIHs pediátricas (`<5` anos) e código `A09` em comparação a internações bacterianas/virais em adultos (`A04`/`A08`).
- **H3 (Viés de acesso e fluxo referenciado):** Municípios sem leito hospitalar registrado para `A00–A09` (`Benevides` e `Santa Bárbara`) apresentam taxas de internação de residência artificialmente menores em comparação a polos com oferta local (`Belém`, `Castanhal`) ou adjacentes, confundindo regressões ecológicas transversais (`n = 8`).

---

## 3. Desfechos

- **Escala ecológica mensal (`P1`, `P2`):**
  - Primário: contagem mensal de AIHs aprovadas de residentes com `DIAG_PRINC` `A00–A09` (agrupadas por **`DT_INTER`** com janela mínima de maturação `>= 3` meses).
  - Secundários/específicos: contagem mensal restrita a `DIAG_PRINC = A09` e contagem pediátrica `<5` anos (`IDADE < 5` / `COD_IDADE in {2,3,4}`).
  - **Restrição epistêmica:** tratar estritamente como **contagem de AIHs hospitalares**, nunca como incidência comunitária nem número de indivíduos únicos.
- **Escala individual hospitalar (`P3`):** desfecho por AIH (permanência `DIAS_PERM`, óbito intra-hospitalar `MORTE`, valor aprovado `VAL_TOT`, deslocamento inter-municipal `MUNIC_RES != MUNIC_MOV`).

---

## 4. Exposições

- **Climática (`P1`, `P2`):** precipitação mensal acumulada (`mm`) e dias com chuva intensa observados exclusivamente em estações INMET locais válidas (`A201` Belém e `A202` Castanhal, completude horária `>= 80%`), avaliadas nos lags `0, 1, 2, 3` meses sem extrapolação para os `6` municípios não monitorados.
- **Estrutural sanitária (`P3` / estratificação apenas):** `Censo 2022` (`8/8` completo: `agua_rede`, `esgoto_rede_ou_fossa_ligada`, `fossa_rudimentar`) mantido estritamente separado de `SINISA 2023–2024` (`IAG0001`, `IES0001`) e `SNIS 2017–2022` (`IN055`, `IN056`).
- **Exposição ausente (bloqueada):** variáveis hidrológicas (`ANA/SNIRH`) registradas explicitamente como ausentes/omitidas até futura obtenção credenciada.

---

## 5. Variáveis de Controle

- **Temporais (`P1`, `P2`):** índice linear mensal (`t_idx`), indicador de mudança estrutural pós-pandemia/Censo (`is_pos_2022_nivel`), pares harmônicos sazonais anuais e semianuais (`sin/cos 2πm/12` e `4πm/12`), termo dinâmico `log(AIH_{t-1})` e `offset = log(pop_ibge / 100.000)`.
- **Socioeconômicas e assistenciais (`P2`, `P3`):** cobertura de saúde suplementar (`ANS`), população SUS-dependente estimada, razão `MUNIC_MOV / MUNIC_RES` (proxy de oferta local) e renda/alfabetização do `Censo 2022`.

---

## 6. Unidade de Análise e Diferenciação Ecológica vs Individual

| Aspecto | Nível Ecológico Agregado (`P1`, `P2`) | Nível Individual de Registro Hospitalar (`P3`) |
| :--- | :--- | :--- |
| **Unidade** | Município-mês (`Belém`, `Castanhal` via `A201`/`A202`) ou Município-ano (descritivo `8 × 10`) | Registro individual anonimizado de `AIH` (`RDPA*.dbc`, sem identificadores pessoais) |
| **Inferência permitida** | Co-variação temporal agregada da taxa hospitalar observada | Perfil clínico-demográfico, gravidade, custos, fluxo de referência e estratificação `A09` vs `A04`/`A08` |
| **Risco de falácia** | Falácia ecológica: associações agregadas municipais não se aplicam diretamente a indivíduos nem provam risco ambiental individual | Risco de confundimento institucional (múltiplas internações do mesmo paciente sem chave de vínculo individual no SIH-RD público) |

---

## 7. Desenho de Estudo

- **Estudo observacional ecológico de séries temporais interrompidas/dinâmicas** (`P1`, `P2`) restrito aos dois municípios com estação INMET contínua (`Belém` e `Castanhal`), combinado a **estudo descritivo seccional de base hospitalar (`SIH-RD`)** (`P3`) para todos os `8` municípios da RMB (`2025` completo e `2026` parcial até `09`).
- **Exclusão explícita de desenho inválido:** rejeita-se modelagem regressiva transversal com `n = 8` (`SNIS/SINISA/Censo` × `AIH`), dada potência `< 23%` para `rho = 0,50` e instabilidade severa LOO.

---

## 8. Estratégia Estatística

1. **Contagens mensais com superdispersão e autocorrelação (`P1`, `P2`):** modelo explicativo **Binomial Negativo (`NB2`) com offset populacional** (`offset = log(pop/100k)`), termo autorregressivo dinâmico (`log(AIH_{t-1})`) e erros-padrão robustos **Newey-West HAC** (`maxlags = 3`), complementado por **Moving-Block Bootstrap** (`L = 6m`) em análises de sensibilidade.
2. **Controle de multiplicidade:** ajuste obrigatório de **Holm–Bonferroni** para todos os `k = 4` lags (`0..3`) testados, relatando todos os lags independentemente do p-valor.
3. **Análise individual (`P3`):** regressão descritiva/explicativa em microdados apenas quando aplicável para desfechos intra-hospitalares (ex.: permanência ou probabilidade de deslocamento `MUNIC_MOV != MUNIC_RES`), sem inferência etiológica de saneamento domiciliar (ausente na AIH).

---

## 9. Limitações Estruturais Reconhecidas

- Ausência oficial da população IBGE `2023` (tratada em sensibilidade separada com exclusão vs Censo `2022`).
- Inexistência de estação INMET em `6/8` municípios (`36,88%` da população RMB) e indisponibilidade de dados hidrológicos `ANA`.
- Sub-representação ambulatorial/leve (SIH registra apenas internações graves financiadas pelo SUS) e possibilidade de AIHs de residentes de Belém internados fora do Pará (hipótese dos `-4` registros em `2025`).
- Incomparabilidade estrutural `IN056 -> IES0001` e ausência de prestador formal de esgoto em `3` municípios.

---

## 10. Critérios de Validação para Avançar a Modelos Explicativos Finais

Nenhum modelo explicativo final deverá ser reportado como conclusivo sem atender cumulativamente a:
1. Ausência de autocorrelação residual significativa (`Ljung-Box lag 6` e `lag 12` com `p >= 0,05` nos resíduos de Pearson/deviance).
2. Estabilidade do coeficiente sob exclusão explícita de `2023` e sob substituição da série `KW-05 (58m)` pela série estendida `KW-08 (64m)`.
3. Reporte integral de todos os lags especificados (`0..3`) com `IRR`, `IC95%` e p-valor corrigido por **Holm–Bonferroni**.
4. Preservação verificada dos dados brutos e aprovação simultânea de todas as suítes automatizadas de integridade (`KW-04`, `KW-05`, `KW-07` e `KW-08`).
