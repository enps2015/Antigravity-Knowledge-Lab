# Relatório Científico KW-08.1 — Consolidação Metodológica e Análise Exploratória Inicial (RMB, 2017–2026)

> **Governança e Rigor Epistêmico:** Elaborado segundo [AGENTS.md](../../AGENTS.md) com classificação em quatro níveis (**Disponível**, **Documentado**, **Exercitado**, **Validado**) e separação explícita entre **Descrição (Fato)**, **Associação Estatística** e **Hipótese Causal**. Nenhuma inferência causal ecológica é autorizada pelos achados desta etapa, nem modelos preditivos foram treinados.

---

## 1. Síntese das Correções e Reconciliação Executada

1. **Correção do teste de clone limpo da KW-07 (`Bloco 1`):** `test_10_clean_clone_first_use_without_data_kw07` em [projects/kw-07/tests/test_kw07_orchestrator.py](../../projects/kw-07/tests/test_kw07_orchestrator.py) foi ajustado para clonar o `HEAD` atual (`862a2db`), não sobrescrever diretórios já rastreados, remover `data/kw-07/` no clone para simular primeiro uso e validar `status`, `verify`, `run` (`6/6` estágios) e artefatos publicados sem atenuar nenhuma asserção.
2. **Preservação dos dados brutos e painéis históricos:** Os arquivos de `data/kw-04/` e `data/kw-05/processed/` permanecem intactos, com os novos produtos científicos gravados em `data/kw-08/processed/` e figuras vetoriais em [knowledge/kw-08/figures/](figures/).

---

## 2. Investigação DATASUS: `656` (SIH-RD) vs `660` (TabNet) e as `188` AIHs de 2024->2025

Tabela integral: [kw08_1_sih_reconciliation_table.csv](../../data/kw-08/processed/kw08_1_sih_reconciliation_table.csv) | Resumo público lag 2024->2025: [kw08_5_sih_2024_in_2025_lag_summary_public.csv](../../data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv) (detalhe individual em `data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` mantido apenas localmente sob Option C)

### 2.1 Achados Fatuais
- **Local de atendimento (`MUNIC_MOV`, `DT_INTER = 2025` em `RDPA2501..2609`) vs TabNet `sih_loc_atend_total`:** conciliação exata (`diff = 0`) nos **8/8 municípios** da RMB, incluindo Belém (`747 == 747`), Ananindeua (`108 == 108`), Castanhal (`170 == 170`) e Barcarena (`83 == 83`).
- **Residência por data de internação (`MUNIC_RES`, `DT_INTER = 2025`) vs TabNet `sih_res_atend_total`:** conciliação exata (`diff = 0`) em **7/8 municípios** e **`656` vs `660` (`diff = -4`) em Belém**. No detalhamento mensal, ocorrem exatamente `-1` registro em `2025-02` (`96` vs `97`), `-1` em `2025-03` (`57` vs `58`), `-1` em `2025-07` (`42` vs `43`) e `-1` em `2025-09` (`44` vs `45`), além de `-1` em `2026-04` (`33` vs `34`) e `-1` em `2026-05` (`43` vs `44`).
- **Residência por competência contábil (`ANO_CMPT = 2025` em `RDPA2501..2512`) vs TabNet `sih_res_proc_total`:** conciliação exata em **7/8 municípios** e **`818` vs `822` (`diff = -4`) em Belém**, mantendo exatamente a mesma diferença de `-4` AIHs.
- **Critérios técnicos verificados nos 2.425 microdados RMB:** 100% possuem `IDENT = 1` (AIH normal); filtro `DIAG_PRINC` `A00-A09` não excluiu variantes por falha de código; e `26` AIHs de Belém internadas em 2025 apareceram apenas em competências de `2026` (`RDPA26xx`).
- **Os `188` registros de 2024 faturados em 2025 (Belém):** correspondem a internações com `DT_INTER` entre outubro e dezembro de 2024 (`2024-10: 68`, `2024-11: 75`, `2024-12: 45`), processadas nas competências `2025-01` (`81`), `2025-02` (`72`) e `2025-03` (`35`). A defasagem de faturamento agrupada foi de `1–2` meses em `14` casos (`lag 3` meses em `174` casos, `92,6%`), com predomínio de `A09` (`180`) e demais subgrupos `A00–A08` reagrupados (`8` AIHs sob controle de divulgação `k >= 5`).

### 2.2 Classificação da Diferença de `4` Registros em Belém
- **Explicado (`EXPLICADA_CONCILIACAO_EXATA`):** diferença estrutural entre `ANO_CMPT` e `DT_INTER` (incluindo as `188` AIHs de 2024->2025 e as `26` de 2025->2026), bem como 100% dos atendimentos hospitalares ocorridos no Estado do Pará (`8/8` `MUNIC_MOV` idênticos).
- **Não explicado no recorte `RDPA` (`DIFERENCA_NAO_EXPLICADA_EM_RDPA` — hipótese aberta):** os `-4` registros de residência em Belém (`-4` tanto em atendimento quanto em processamento) **não** foram alterados nem forçados. Como `MUNIC_MOV` em estabelecimentos do Pará fechou com zero diferença e `nrpa` no TabNet nacional agrega residentes independentemente da UF do hospital, a **hipótese estrutural mais provável** é a ocorrência de `4` internações de residentes de Belém em estabelecimentos de outras UFs (fora do escopo estadual `RDPA*.dbc`), o que exigiria inspeção dos `.dbc` das demais 26 UFs para validação definitiva.

---

## 3. Comparabilidade SNIS vs SINISA e os Três Municípios sem `IES0001`

Tabela integral: [kw08_1_snis_sinisa_comparability_matrix.csv](../../data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv)

| Par de Indicadores | Fórmula Oficial SINISA (`Glossários 2024`) | Classificação Epistêmica | Evidência Empírica na RMB |
| :--- | :--- | :---: | :--- |
| `IAG0001` vs `IN055` | `[(GTA0001 + GTA0002) / DFE0001] x 100` (`%`) | **parcialmente equivalente** | Altera numerador (população atendida urbana+rural SINISA vs `AG001`) e adota `DFE0001` pós-Censo (`Belém: 95,52% -> 94,62% -> 88,18%`). |
| `IAG2013` vs `IN049` | `[(GTA1001 + GTA1009 - GTA1207 - GTA1211 - GTA1203) / (GTA1001 + GTA1009)] x 100` (`%`) | **parcialmente equivalente** | Em 2023 gerou artefatos `~99,98%` (`Belém 99,96%`); em 2024 retornou à faixa `16,14%–72,54%` (`Belém 58,96%`). |
| `IES0001` vs `IN056` | `[(GTE0001 + GTE0002) / DFE0001] x 100` (`%`) | **não equivalente** | Ruptura severa na RMB (`Ananindeua: 3,42%` em 2022 vs `37,39%` em 2023 e `37,27%` em 2024). Proibido concatenar. |
| `IES0001` nos 3 sem dado vs `IN056` | Módulo Esgoto vazio + `GM 2024` | **indeterminado** | Sem entidade prestadora declarante; proibido imputar `0%`. |

- **Auditoria dos 3 municípios sem `IES0001` (`Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará`):** na planilha oficial [copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx](../../data/kw-08/raw/sinisa/copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx) (aba `Detalhamento Prestadores Serv`), todos os três declararam explicitamente **`Existe a prestação do serviço no município? = Não`** para **Esgotamento Sanitário** (`prestador = None`), enquanto declararam `Sim` para Abastecimento de Água, Resíduos e Drenagem. Ao mesmo tempo, no **Censo 2022**, esses municípios exibem `7,17%`, `2,93%` e `8,09%` em rede/fossa ligada e `31,98%`, `6,66%` e `48,83%` em fossas rudimentares, evidenciando divergência entre **existência institucional de prestador formal** e **soluções domiciliares locais**.

---

## 4. Matriz Científica Municipal e Análise Exploratória (Descrição vs Associação vs Hipótese)

Matriz consolidada (`640` linhas = `8` municípios × `10` anos × `8` variáveis/cobertura): [kw08_1_municipal_scientific_matrix.csv](../../data/kw-08/processed/kw08_1_municipal_scientific_matrix.csv) | Estatísticas públicas (SDC): [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json) (`kw08_1_exploratory_stats.json` mantido apenas localmente sob Option C)

### 4.1 Evolução Populacional (`2017–2026`)
- **Descrição (`Fig. 1`):** ![Evolução Populacional](figures/fig01_population_evolution_rmb_2017_2026.svg)
  As estimativas pré-Censo (`2017–2021`) sofreram quebra estrutural no Censo `2022`, sobretudo em **Marituba (`-17,69%`)**, **Belém (`-13,48%`)** e **Ananindeua (`-11,40%`)**, enquanto **Santa Izabel (`+0,22%`)** manteve estabilidade. Entre `2022` e `2026`, todos cresceram entre `+6,64%` (Ananindeua) e `+11,14%` (Barcarena), com `2023` mantido nulo (`AUSENTE_IBGE_2023`).

### 4.2 Evolução do Saneamento (`2017–2024`)
- **Descrição (`Fig. 2`):** ![Saneamento RMB](figures/fig02_sanitation_water_sewage_rmb_2017_2024.svg)
  Na transição para o SINISA (`2023–2024`), todos os `8/8` municípios passaram a informar água (`IAG0001` em 2024 entre `25,53%` Castanhal e `89,91%` Benevides) e `IAG2013` convergiu para valores operacionais plausíveis em `2024` (`16,14%–72,54%`). Em esgoto (`IES0001`), persiste cobertura formal muito baixa (`0,72%` Castanhal a `37,27%` Ananindeua em 2024) e ausência em 3 municípios.

### 4.3 Evolução e Distribuição Municipal das Internações (`AIHs A00–A09`, `2017–2026*`)
- **Descrição (`Fig. 3` e `Fig. 4`):**
  ![Evolução SIH RMB](figures/fig03_sih_a00_a09_evolution_rmb_2017_2026.svg)
  ![Distribuição Municipal SIH 2025](figures/fig04_sih_municipal_distribution_res_vs_loc.svg)
  - O total anual da RMB (TabNet `atend`) caiu de `5.833` (`2017`) para `1.359` (`2023`), oscilou em `1.795` (`2024`) e `1.144` (`2025`), somando `930` AIHs parciais em `2026*` (`RDPA2601..2609`, 9 meses, `ano_incompleto=True`).
  - **Fluxo hospitalar (`MUNIC_RES` vs `MUNIC_MOV`):** em `2025`, Belém (`747` loc vs `660` res; razão `1,132`) e Castanhal (`170` vs `152`; `1,118`) atuam como polos de atração hospitalar, enquanto Benevides (`9` res / `0` loc) e Santa Bárbara (`2` res / `0` loc) dependem integralmente de outros municípios.
  - Em `2025`, as maiores taxas brutas de AIH por `100 mil` habitantes ocorreram em **Santa Izabel (`98,49`)**, **Castanhal (`72,68`)** e **Barcarena (`62,56`)**, com maior participação pediátrica (`<5` anos) em Barcarena (`63,22%`) e Belém (`61,06%`).

### 4.4 Relações Exploratórias (`Fig. 5`) — Associação vs Hipótese Causal
![Relações Exploratórias](figures/fig05_exploratory_sanitation_precip_vs_sih.svg)

| Eixo Exploratório | Escopo Temporal / Espacial | Resultado Estatístico (Spearman) | Limite Metodológico / Hipótese |
| :--- | :--- | :--- | :--- |
| Saneamento (`Censo 2022` água/esgoto/fossa) vs Taxa AIH `2025` | Transversal ecológico (`n = 8`) | Esgoto ligado: `rho = 0,2857 (p = 0,4927)`; Fossa rud.: `rho = 0,5238 (p = 0,1827)`; Água rede: `rho = -0,3333 (p = 0,4198)` | Poder estatístico baixíssimo (`n = 8`); viés de acesso hospitalar e subnotificação rural/periférica. **Hipótese** aberta sobre exposição por fossas rudimentares exige modelo hierárquico ajustado por oferta hospitalar e renda. |
| Saneamento `SINISA 2024` vs Taxa AIH `2024` | Transversal (`n = 8` água; `n = 5` esgoto) | `IAG0001`: `rho = -0,4048 (p = 0,3199)`; `IES0001`: `rho = -0,4000 (p = 0,5046)` | Sem significância transversal; exclusão de 3 municípios sem `IES0001` introduz viés de seleção se tratados como zeros. |
| Precipitação mensal `INMET A201` vs AIHs/mês Belém | Longitudinal mensal `2021-01..2026-06` (`n = 58` meses com clima válido) | **Lag-0:** `rho = 0,3480 (p = 0,0074)`; **Lag-1:** `rho = 0,2960 (p = 0,0241)` | **Associação observada apenas em Belém (`A201`)**. Pode refletir sazonalidade amazônica (quadra chuvosa Jan–Mai), tendência secular simultânea pós-2021 ou atraso clínico/faturamento — **não** comprova causalidade nem se aplica sem estações aos outros 6 municípios. |
