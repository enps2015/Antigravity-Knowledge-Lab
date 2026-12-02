# Matriz de Limitações, Riscos Metodológicos e Taxonomia Epistêmica — KW-05

Esta matriz registra limitações estruturais observadas nos dados, riscos residuais (incluindo o risco `m-R3-1` herdado da KW-04) e a classificação epistêmica estrita conforme [AGENTS.md](../../AGENTS.md).

## 1. Matriz de limitações empíricas dos dados

| Domínio | Limitação observada | Evidência verificada | Mitigação aplicada na KW-05 | Risco residual |
| :--- | :--- | :--- | :--- | :--- |
| **Arquivo legado IARA** | Ausência permanente de `data/iara/iara_municipios_rmb.csv` | Inexistência verificada em disco e em [test_kw05_evals.py](../../projects/kw-05/tests/test_kw05_evals.py) (`test_02`) | Painel Gold reconstruído exclusivamente de fontes oficiais com flags `painel_proveniencia` e `arquivo_historico_original_presente = False` | Nenhum arquivo legado pode ser auditado |
| **Demografia `2023`** | IBGE não publicou estimativa municipal `2022`/`2023` nem retroprojeção `2010–2022` | Sonda [ibge_demography_probe.json](../../sources/kw-05/ibge_demography_probe.json) (`FTP` + `SIDRA 6579`) | `pop_ibge` e `taxa_bruta_100k` mantidos `NaN` em `2023`; `DFE0001` mantido em coluna isolada `pop_sinisa_dfe0001_ref` | Série anual `taxa_bruta_100k` possui lacuna de `1` ano em `2023` |
| **Transição `SNIS -> SINISA`** | Ruptura de definição (`IN056` Ananindeua `3,42% -> IES0001 37,39%`), `IAG2013` ~`99,98%` e falta de `2024–2025` | Dados brutos `SNIS`/`SINISA` e [sinisa_2024_availability_probe.json](../../sources/kw-05/sinisa_2024_availability_probe.json) | Colunas separadas; modelos longitudinais anuais confinados estritamente a `2017–2022`; proibição de `IN056+IES0001` | Impossibilidade de modelar saneamento longitudinal até `2025` |
| **Cobertura SNIS (`2017–2022`)** | Metade da RMB fora do cadastro completo COSANPA (Santa Bárbara ausente em todos os `6` anos) | `24/48` linhas com `in055` e `20/48` com `in055+in056` | Subamostras explícitas (`A1 n=24`, `A2 n=20`) + modelo `A3 (n=48)` sem SNIS; zero imputação silenciosa | Viés de seleção para municípios operados pela COSANPA nos modelos A1/A2 |
| **Saúde (`SIH A00–A09`)** | Variação por oferta/codificação (Ananindeua cai `959 -> 86` entre `2017` e `2022`; subnotificação periférica) | `SIR 2022` (`Belém 1,367` vs `Ananindeua 0,252`, `Benevides 0,176`) | Proibição de inferência causal ecológica; divulgação explícita de paradoxo transversal (`M=8`) | Impossibilidade de separar morbidade real de fluxo hospitalar com dados agregados |
| **Faixas etárias `<5`** | `nrpa` anual fornece `<5` e total, sem população `<5` anual IBGE intercensitária `2017–2021` | `SIDRA 9514` (`Censo 2022`) | Padronização indireta (`SIR`) restrita ao `Censo 2022`; modelo `A1_lt5` rotulado como exploratório | Taxas `<5` anuais fora de `2022` dependem de população fixa do Censo `2022` |
| **Clima (`INMET`)** | Apenas `Belém (A201)` e `Castanhal (A202)`; `A202` falha `<80%` em `2021–2023`; `A201` falha em `2022-06` (`65,42%`) e `2025-12` (`0%`) | `compute_inmet_annual_clean` e `compute_belem_a201_monthly` | Gate `>=80%`, remoção de leituras `<15 °C`, zero extrapolação espacial para os outros `6` municípios | Clima disponível apenas em `58/60` meses consolidados de Belém |

## 2. Resolução do risco `m-R3-1` (regressão KW-04 pós-commit)

- **Origem (`m-R3-1`):** durante a KW-04, [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) (`test_privacy_whitespace_eof_and_kw01_to_03_preservation`) exigia estado transitório pré-commit (`git diff --name-only == ['.gitignore', 'README.md']` e staging vazio), falhando inevitavelmente após o commit `a81131db...` e na execução integrada da KW-05 (`11/12`).
- **Correção autorizada aplicada (`Validado`):** a expectativa transitória foi substituída por checagens permanentes de preservação byte a byte dos `11` arquivos KW-01..KW-03 contra `5265445da87237ac5e89decd46b87ad167796bca`, presença e ancestralidade dos `4` commits reais (`28ee5a7c...`, `5265445d...`, `a81131db...`, `165dc9d9...`), preservação byte a byte dos demais arquivos protegidos da KW-04, `git diff --check`, `git diff --cached --check` e varredura completa de segredos/whitespace/EOF. Com a correção, a suíte KW-04 passa integralmente (`12/12`, e `11 passed, 1 skipped` com `KW04_SIMULATE_CLEAN_CLONE=1`).

## 3. Classificação epistêmica das capacidades da KW-05 (4 Níveis)

| Capacidade / Afirmação | Nível Epistêmico | Evidência objetiva que sustenta a classificação |
| :--- | :--- | :--- |
| Ambiente `uv` isolado (`projects/kw-05/.venv`) com `statsmodels`, `pandas`, `scipy`, `pytest`, `xlrd`, `pypdf` | **Validado** | Execuções bem-sucedidas de `build_gold_panel.py`, `run_statistical_baselines.py` e `pytest` (`10/10`) |
| Reconstrução determinística dos painéis `8×9` (`72`), `7×9` (`63`) e série mensal (`66`) | **Validado** | Reexecução subprocess em `test_01` confirmando SHA-256 idêntico bit-a-bit entre corridas |
| Ausência de `Estimativas_2022/2023`, `Retroprojeção 2010–2022` e `SINISA 2024/2025` | **Validado** | Sondas reproduzíveis em `ftp.ibge.gov.br`, `SIDRA 6579` e portal `SINISA` registradas com timestamps/hashes |
| Bloqueio de concatenação `SNIS+SINISA`, nulidade de `IBGE 2023`, e gate climático `80%` | **Validado** | Verificado programaticamente por `test_03`, `test_04` e `test_06` |
| `SIR` `2022` e modelos `NB/Quasi-Poisson` `2017–2022` mostrando sobredispersão e queda pandêmica | **Validado** | Código executado sem warnings e conferido em `test_10` (`tot_obs == 1682`, ICs Byar consistentes) |
| Ausência de ganho preditivo do clima mensal `A201` sobre `LastValueNaive (t-1)` em `h=1` | **Validado** | Validação temporal sem vazamento em 3 janelas (`Expanding 36m`, `Rolling-24 36m`, `Expanding 42m`), verificada por `test_07` |
| Estabilidade causal das associações entre saneamento municipal e internações na RMB | **Não sustentado / Vetado** | Poder amostral limitado (`n=20–24`), viés hospitalar (`SIR`) e heterogeneidade de cobertura impedem afirmação causal |
