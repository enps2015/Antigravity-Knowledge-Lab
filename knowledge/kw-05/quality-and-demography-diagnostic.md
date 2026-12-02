# Diagnóstico Empírico de Qualidade, Demografia e Quebras de Regime — KW-05

Este relatório consolida as descobertas empíricas verificadas sobre os dados reais da RMB (`2017–2025` anual e `2021-01..2026-06` mensal), separando declarações anteriores de evidências observadas na KW-05.

## 1. Ausência oficial da estimativa populacional IBGE 2023 (`Validado`)

A sonda automática [ibge_demography_probe.json](../../sources/kw-05/ibge_demography_probe.json) confirmou em duas fontes primárias independentes (`ftp.ibge.gov.br` e `SIDRA 6579`):
- **Estimativas municipais `2022` e `2023` inexistentes:** o diretório `Estimativas_de_Populacao/` não possui `Estimativas_2022/` nem `Estimativas_2023/`, pois `2022` foi ano censitário e a reestimativa municipal pós-censitária retomou apenas em `Estimativas_2024/` (`POP2024_20241230.xls` e `.pdf`).
- **Retroprojeção municipal `2010–2022` inexistente:** `Retroprojecao_da_populacao/` não contém tabela municipal revisada `2010–2022`.
- **Diferença sistemática contra `DFE0001` (SINISA 2023):** ao confrontar `pop_sinisa_dfe0001_ref` (`2023`) contra o `Censo 2022` (`SIDRA 9514`), observa-se incremento uniforme próximo a `+1,0%` em todos os 8 municípios (`+0,994%` em Belém: `1.316.365` vs `1.303.403`; `+1,001%` em Ananindeua; `+1,020%` em Barcarena). Como o `DFE0001` constitui referência interna do SINISA (e não estimativa oficial divulgada pelo IBGE), **não** foi inserido em `pop_ibge`, permanecendo `pop_ibge = NaN` (`AUSENTE_IBGE_2023`) e `taxa_bruta_100k = NaN` para todas as 8 linhas de `2023`.

> **Nota de rigor epistêmico:** a revisão metodológica oficial entre séries pré-2022 (base `Censo 2010`) e pós-2022 (`POP2024`/`POP2025`, base `Censo 2022`) produz degrau visível em `2021 -> 2022` na RMB (`2.677.089` em `2021` contra `2.370.545` nos mesmos 8 municípios no `Censo 2022`, diferença de `-306.544` habitantes ou `-11,45%` sobre a estimativa pré-censitária).

## 2. Descontinuidades de saneamento: SNIS (`2017–2022`), SINISA (`2023`) e lacuna `2024–2025`

- **Ausência de `2024` e `2025`:** a sonda [sinisa_2024_availability_probe.json](../../sources/kw-05/sinisa_2024_availability_probe.json) confirmou que o portal do SINISA não publicou planilhas de resultados municipais para `2024` nem `2025`.
- **Desigualdade de cobertura no SNIS (`2017–2022`):** das `48` células município-ano (`8 × 6`), apenas **`24` pertencem à amostra completa da COSANPA com `IN055`** (`Belém`, `Ananindeua`, `Marituba` e `Castanhal` nos `6` anos), e apenas **`20` têm conjuntamente `IN055` e `IN056`** (Marituba não reportou `IN056` em `2017`; Castanhal não reportou `IN056` em `2017–2019`). Os outros quatro municípios (`Barcarena`, `Benevides`, `Santa Izabel do Pará` e `Santa Bárbara do Pará`) apresentam lacunas severas: `Santa Bárbara do Pará` está ausente em todos os `6` anos do SNIS, `Barcarena` aparece apenas em `2018` (`ASF`), e `Benevides`/`Santa Izabel` alternam `SNIS_SIMPLIFICADA` e ausência.
- **Rupturas estruturais `SNIS 2022 -> SINISA 2023`:**
  - `IN056` (`SNIS 2022`) vs. `IES0001` (`SINISA 2023`): em **Ananindeua**, salta abruptamente de `3,42%` para `37,39%` em um único ano, evidenciando mudança de definição/cadastro e validando a **proibição absoluta de concatenar `IN056` e `IES0001`**.
  - Artefatos em `IAG2013` (perdas totais na distribuição em `2023`): **Belém (`99,96%`)**, **Ananindeua (`99,95%`)**, **Marituba (`99,98%`)** e **Castanhal (`99,98%`)** exibem valores próximos a `100%`, incompatíveis com operação hidráulica real e indicativos de erro de preenchimento ou denominador volumétrico na declaração inaugural do SINISA `2023`.
  - Ausência de esgoto no `SINISA 2023`: `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` não possuem indicadores `IES0001`/`IES2003`/`IES2004`.

## 3. Saúde (`SIH A00–A09` e `ANS`), composição `< 5` anos e quebras temporais

- **Volume total (`2017–2025`):** o Painel Gold `8 × 9` soma **`28.982`** internações por residência (`A00–A09`), sendo **`16.385` (`56,54%`) em menores de 5 anos** e **`12.597` (`43,46%`) em 5 anos ou mais**. O recorte histórico `7 × 9` (excluindo Barcarena) soma `28.239` (`15.940` `< 5` anos).
- **Queda secular e choque pandêmico:** os totais anuais da RMB passam de `16.506` em `2017–2019` (`53,19% < 5`) para `8.178` em `2020–2022` (`64,70% < 5`, período COVID) e `4.298` em `2023–2025` (`53,86% < 5`).
- **Quebra específica de Ananindeua:** cai acentuadamente já antes da pandemia e permanece baixa (`2017: 959` total [`752 < 5`], `2018: 618`, `2019: 393`, `2020: 152`, `2021: 112`, `2022: 86` [`13 < 5`], `2023: 126` [`28 < 5`], `2024: 184`, `2025: 90`), sugerindo possível reestruturação ambulatorial, codificação diagnóstica ou fluxo assistencial para a rede hospitalar da capital (Belém concentra `1.186` casos em `2022` com `SIR = 1,367`, contra `SIR = 0,252` em Ananindeua).
- **Cobertura privada ANS (`dez/2017`–`dez/2025`):** mantém gradiente metropolitano estável — maior em **Belém** (`31,6%` -> `28,8%`), **Ananindeua** (`18,6%` -> `17,9%`) e em forte expansão em **Barcarena** (`9,6%` em `2017` -> `15,0%` em `2022` -> `20,5%` em `2025`), permanecendo baixa nos demais (`2,5%–7,6%`).

## 4. Qualidade climática (`INMET A201` e `A202`)

- **Cobertura espacial restrita:** apenas Belém (`A201`) e Castanhal (`A202`) possuem estações automáticas na RMB; os outros 6 municípios permanecem explicitamente com `estacao_inmet = "Nenhuma"` sem extrapolação espacial.
- **Gate anual (`>= 80%`):** `A201` (Belém) aprova todos os anos `2017–2025` (`91,27%` em `2025` até `100,00%` em `2024`), com `16` leituras anômalas `< 15 °C` filtradas da média térmica de `2020`. Já `A202` (Castanhal) falha o critério `< 80%` em `2021` (`53,87%`), `2022` (`57,31%`) e `2023` (`78,96%`), tendo suas médias anuais mascaradas.
- **Gate mensal de Belém (`A201`):** nos `60` meses consolidados (`2021-01..2025-12`), **`58`** atendem `>= 80%` e apenas **dois** meses são mascarados (`2022-06` com `65,42%` e `2025-12` com `0,00%`). Os `6` meses de `2026-01..06` permanecem sem arquivo INMET local (`clima_disponivel = False`).
