# Revisão Pré-Commit de Privacidade e Governança SIH-RD — KW-08 (`KW-08` a `KW-08.4`)

- **Data de referência da revisão:** `2026-12-03`
- **Escopo auditado:** artefatos epidemiológicos oriundos do SIH-RD/DATASUS candidatos ao commit `KW-08` (`data/kw-08/interim/`, `data/kw-08/processed/` e `data/kw-08/raw/datasus_sih_rd/`)
- **Referências normativas e documentais:** [AGENTS.md](../../AGENTS.md), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) e [kw08-final-closure-report.md](kw08-final-closure-report.md)
- **Nota metodológica de confidencialidade:** esta auditoria inspecionou exclusivamente nomes de colunas, tamanhos de string, preenchimento, cardinalidade (`nunique`), métricas agregadas de classes de equivalência (`k`-anonimato) e dependências de código/testes. **Nenhum valor individual de registro hospitalar foi reproduzido neste documento.**

---

## 1. Resumo executivo e achado adicional de inventário

A avaliação de risco de privacidade e reidentificação sobre todos os arquivos tabulares e JSONs de `KW-08` identificou **três** CSVs em nível de registro hospitalar individual (`1` linha = `1` AIH) atualmente listados como candidatos ao commit (`git_tracked: true` no manifesto):

1. `data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv` (`2.425` registros, prioritário)
2. `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv` (`177` registros, prioritário)
3. **`data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` (`188` registros — achado adicional da auditoria)**, também granular por AIH e contendo datas exatas de internação e alta (`dt_inter`, `dt_saida`), município de residência (`munic_res_6`), município do hospital (`munic_mov_6`) e diagnóstico principal (`diag_princ`).

Embora esses três arquivos **não contenham identificadores nominais diretos** (`N_AIH`, nome, CPF, `CNES`, `CEP` ou `NASC`), eles combinam múltiplos quase-identificadores com resolução **diária** e **municipal**, gerando singularização severa (*singling out*): **`98,3%`** de registros únicos (`k = 1`) em `sih_rd_pa_rmb_a00_a09_2025_2026.csv`, **`100,0%`** (`k = 1`) em `kw08_4_sih_rd_excluded_177_nonresidents.csv` e **`42,6%`** (`k = 1`, `90,4%` com `k <= 3`) em `kw08_1_sih_2024_in_2025_lag.csv`.

Em face da distinção fundamental entre **dado originalmente disponibilizado em portal público governamental** e **dado seguro para republicação permanente no histórico de um repositório Git**, recomenda-se **não versionar nenhum arquivo em nível de registro individual no Git**, estendendo a política híbrida (**Option C**) aos `3` CSVs individuais enquanto a reprodutibilidade é integralmente preservada pelos `21` arquivos `.dbc` locais/reidratáveis e pelas tabelas agregadas.

---

## 2. Inventário e diagnóstico estrutural dos artefatos em nível de registro

### 2.1 `data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv` (`2.425` linhas, `18` colunas, `233.835` bytes)

- **Identificadores diretos:** ausentes (`N_AIH`, `CNES`, `CEP`, `NASC`, `CPF_AUT`, nome e prontuário não foram extraídos).
- **Esquema, preenchimento e cardinalidade (`nunique`):**
  - Origem/competência: `arquivo_dbc` (`2.425/2.425`, `nunique = 21`), `ano_cmpt` (`2.425/2.425`, `nunique = 2`), `mes_cmpt` (`2.425/2.425`, `nunique = 12`).
  - Quase-identificadores temporais diários: `dt_inter` (`2.425/2.425`, `nunique = 682` datas `YYYYMMDD`), `dt_saida` (`2.425/2.425`, `nunique = 695` datas `YYYYMMDD`).
  - Quase-identificadores geográficos: `munic_res_6` (`2.425/2.425`, `nunique = 69` municípios IBGE-6), `munic_res_nome` (`2.248/2.425`, `nunique = 8`), `munic_mov_6` (`2.425/2.425`, `nunique = 19` municípios), `munic_mov_nome` (`2.381/2.425`, `nunique = 6`).
  - Quase-identificadores demográficos: `idade` (`2.425/2.425`, `nunique = 97` idades exatas), `cod_idade` (`2.425/2.425`, `nunique = 4` unidades etárias), `faixa_lt5` (`2.425/2.425`, `nunique = 2`), `sexo` (`2.425/2.425`, `nunique = 2`).
  - Atributos clínicos/administrativos sensíveis: `diag_princ` (`2.425/2.425`, `nunique = 25` subcategorias CID-10), `diag_princ_a00_a09` (`2.425/2.425`, `nunique = 1`), `diag_sec_a00_a09` (`1/2.425` preenchido — célula única no arquivo), `morte` (`2.425/2.425`, `nunique = 2` — óbito intra-hospitalar), `ident` (`2.425/2.425`, `nunique = 1`).
- **Métricas agregadas de singularização (`k`-anonimato):**
  - `munic_res_6 + dt_inter`: `1.479` classes; **`965/2.425` (`39,8%`)** com `k = 1`; `78,1%` com `k <= 3`; `94,7%` com `k <= 5` (`max_k = 10`).
  - `munic_res_6 + dt_inter + dt_saida`: `2.092` classes; **`1.846/2.425` (`76,1%`)** com `k = 1`; `96,7%` com `k <= 3`; `99,4%` com `k <= 5` (`max_k = 8`).
  - `munic_res_6 + dt_inter + sexo + idade`: `2.353` classes; **`2.285/2.425` (`94,2%`)** com `k = 1`; **`100,0%`** com `k <= 3` (`max_k = 3`).
  - `munic_res_6 + dt_inter + dt_saida + sexo + idade`: `2.403` classes; **`2.383/2.425` (`98,3%`)** com `k = 1`; **`100,0%`** com `k <= 3` (`max_k = 3`).
  - Mesmo sob agregação mensal × faixa binária (`ano_cmpt + mes_cmpt + munic_res_6 + sexo + faixa_lt5`): `564` classes; `272/2.425` (`11,2%`) com `k = 1`; `33,0%` com `k <= 5`.

### 2.2 `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv` (`177` linhas, `12` colunas, `23.663` bytes)

- **Identificadores diretos:** ausentes.
- **Esquema, preenchimento e cardinalidade (`nunique`):**
  - Origem/competência: `arquivo_dbc` (`177/177`, `nunique = 21`), `ano_cmpt` (`177/177`, `nunique = 2`), `mes_cmpt` (`177/177`, `nunique = 12`).
  - Quase-identificador temporal diário: `dt_inter` (`177/177`, `nunique = 154` datas `YYYYMMDD`).
  - Quase-identificadores geográficos de alta esparsidade: `munic_res_6` (`177/177`, `nunique = 61` municípios distintos de fora da RMB distribuídos entre apenas `177` eventos), `munic_mov_6` (`177/177`, `nunique = 5`), `munic_mov_nome` (`177/177`, `nunique = 5`).
  - Quase-identificadores demográficos/clínicos: `diag_princ` (`177/177`, `nunique = 14`), `faixa_lt5` (`177/177`, `nunique = 2`), `sexo` (`177/177`, `nunique = 2`), `ident` (`177/177`, `nunique = 1`), `motivo_exclusao_kw08_3` (`177/177`, `nunique = 1`).
- **Métricas agregadas de singularização (`k`-anonimato):**
  - `munic_res_6 + dt_inter`: **`177` classes para `177` registros (`100,0%` únicos, `k = 1`, `max_k = 1`)**.
  - Mesmo suprimindo a data diária (`ano_cmpt + mes_cmpt + munic_res_6 + munic_mov_6 + sexo + faixa_lt5`): `170` classes; **`163/177` (`92,1%`)** permanecem únicos (`k = 1`) e `100,0%` têm `k <= 2` (`max_k = 2`), devido à alta fragmentação em `61` municípios de origem externa.

### 2.3 `data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` (`188` linhas, `11` colunas, `12.571` bytes — *achado adicional*)

- **Identificadores diretos:** ausentes.
- **Esquema, preenchimento e cardinalidade (`nunique`):**
  - Origem/competência/lag: `arquivo_dbc` (`188/188`, `nunique = 3`), `ano_cmpt` (`188/188`, `nunique = 1`), `mes_cmpt` (`188/188`, `nunique = 3`), `lag_meses` (`188/188`, `nunique = 3`).
  - Quase-identificadores temporais diários: `dt_inter` (`188/188`, `nunique = 77` datas `YYYYMMDD`), `dt_saida` (`188/188`, `nunique = 77` datas `YYYYMMDD`).
  - Demais colunas: `munic_res_6` (`188/188`, `nunique = 1`), `munic_mov_6` (`188/188`, `nunique = 4`), `diag_princ` (`188/188`, `nunique = 3`), `faixa_lt5` (`188/188`, `nunique = 2`), `ident` (`188/188`, `nunique = 1`).
- **Métricas agregadas de singularização (`k`-anonimato):**
  - `munic_res_6 + dt_inter`: `77` classes; `20/188` (`10,6%`) com `k = 1`; `68,1%` com `k <= 3`.
  - `munic_res_6 + dt_inter + dt_saida`: `121` classes; **`76/188` (`40,4%`)** com `k = 1`; `86,2%` com `k <= 3`; `100,0%` com `k <= 5`.
  - `munic_res_6 + munic_mov_6 + dt_inter + dt_saida + diag_princ`: `124` classes; **`80/188` (`42,6%`)** com `k = 1`; `90,4%` com `k <= 3`; `100,0%` com `k <= 5` (`max_k = 5`).

### 2.4 Microdados brutos `data/kw-08/raw/datasus_sih_rd/RDPA2501.dbc` .. `RDPA2609.dbc` (`21` arquivos, `70.538.513` bytes)

- **Situação atual no Git:** já excluídos pelo [.gitignore](../../.gitignore#L35) (`git_tracked: false` no manifesto).
- **Risco estrutural:** layout completo de AIH reduzida descrito em [IT_SIHSUS_1603.pdf](../../data/kw-08/raw/datasus_sih_rd/IT_SIHSUS_1603.pdf) inclui campos como `N_AIH` (`13` chars), `NASC`, `CEP`, `CNES`, `DT_INTER`, `DT_SAIDA`, `DIAG_PRINC`, `MORTE` e `VAL_TOT` (com `CPF_AUT` zerado conforme item `58` do informe técnico). Nunca devem ingressar no histórico Git.

---

## 3. Verificação das tabelas epidemiológicas agregadas

Inspeção de todas as demais tabelas derivadas em `data/kw-08/` e JSONs de `data/kw-08/` e `sources/kw-08/`:

| Artefato | Granularidade / Unidade | Diagnóstico de células pequenas e identificabilidade |
| :--- | :--- | :--- |
| `data/kw-08/interim/sih_rd_pa_cobertura_competencia_municipio.csv` | `168` linhas (`município RMB × ano_cmpt × mes_cmpt`) | Contagens mensais sem datas diárias, sem idade exata, sem sexo e sem CID granular (`43` células `1..4` em total A00–A09 e `75` em `< 5` anos — equivalente ao TABNET já público e versionado em `KW-04`/`KW-05`). |
| `data/kw-08/processed/kw08_1_sih_reconciliation_table.csv` | `45` linhas (agregado anual por município RMB) | Agregados anuais (`4` células `1..4` em defasagem anual 2024→2025 e `2` em 2025→2026), sem atributos demográficos ou datas diárias. |
| `data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv` | `25` linhas (`4` resumo + `21` por arquivo `.dbc` mensal) | Contagem mínima positiva igual a **`66`** AIHs (`0` células `< 5`); identifica apenas competência mensal de origem. |
| `data/kw-08/processed/kw08_3_sih_epi_characterization.csv` | `105` linhas (distribuições marginais univariadas por competência RMB) | Sem cruzamento por município nem data diária; contém **`19`** células entre `1` e `4` (das quais `13` iguais a `1`, concentradas em subcategorias etárias/CID raras na escala metropolitana agregada). |
| `data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv` | `14` linhas (subgrupos CID-10 `A00..A09` por período `2025` e `2026*` RMB) | Sem estratificação municipal nem diária; contém **`7`** células `1..4` em `n_aihs` e **`4`** em `obitos_n` (incluindo `1` célula de óbito igual a `1` na janela metropolitana anual/9m). |
| `data/kw-08/processed/kw08_4_epi_audit_check.csv` | `36` linhas (auditoria marginal `kw08_3` vs `.dbc` na RMB) | Espelha marginais de `kw08_3` com **`8`** células entre `2` e `4` (sem células `= 1`), sem data diária ou município. |
| Painéis e matrizes (`iara_panel_v2_rmb_2017_2026.csv`, `kw08_1_municipal_scientific_matrix.csv`, `kw08_2_municipal_analytical_matrix_wide.csv`) | Agregados anuais municipais (`8` municípios × `2017..2026`) | Agregação anual municipal com volume substancial; sem registros individuais nem datas diárias. |

*Nota sobre arquivos JSON (`kw08_2_robustness_summary.json`, `kw08_3_strategy_summary.json`, `kw08_integration_summary.json`, `baseline-data-inventory.json`):* ocorrências das strings `DT_INTER` e `n_aih` referem-se apenas a nomes de variáveis, chaves metodológicas e resumos agregados; nenhum JSON contém linhas individuais de pacientes.

---

## 4. Documentação da fonte e distinção entre dado público e republicação segura

1. **Condições na fonte primária ([IT_SIHSUS_1603.pdf](../../data/kw-08/raw/datasus_sih_rd/IT_SIHSUS_1603.pdf)):**
   - Os arquivos `RD*.dbc` do SIH-SUS são microdados reduzidos de disseminação pública disponibilizados pelo Ministério da Saúde/DATASUS em FTP público (`ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/`), sem nome civil do paciente e com `CPF_AUT` zerado (`SEQ 58`).
   - Ainda assim, preservam datas exatas de internação e saída (`DT_INTER`, `DT_SAIDA`), idade exata, sexo, óbito, diagnóstico CID-10, município de residência (`MUNIC_RES`), município de movimento (`MUNIC_MOV`), `CNES` e `CEP` nos arquivos `.dbc`.
2. **Por que "dado público na origem" != "seguro para republicação em Git":**
   - **Imutabilidade e amplificação de alcance:** um commit em repositório Git replica permanentemente dados clínicos em nível de evento para múltiplos clones e espelhos, tornando inviável a revogação ou retratação simples sem reescrita de histórico.
   - **Enquadramento regulatório (LGPD, Lei nº 13.709/2018):** dados relativos à saúde constituem dados pessoais sensíveis (art. 5º, II); para efeito da lei, um dado só é considerado anonimizado quando o titular **não puder ser identificado**, considerando os meios técnicos razoáveis disponíveis (art. 12), além de incidir o princípio da necessidade/minimização (art. 6º, III) — republicar registros individuais quando o propósito científico do repositório se cumpre integralmente com séries e tabelas agregadas contraria a minimização.
   - **Vetor técnico concreto de risco nos 3 CSVs:**
     - **Singularização (*singling out*):** `98,3%` (`k = 1` em `sih_rd_pa_rmb_a00_a09_2025_2026.csv`), `100,0%` (`k = 1` em `kw08_4_sih_rd_excluded_177_nonresidents.csv`) e `42,6%` (`k = 1` em `kw08_1_sih_2024_in_2025_lag.csv`). Em particular, há `1` único registro em `sih_rd_pa_rmb_a00_a09_2025_2026.csv` com `diag_sec_a00_a09` preenchido.
     - **Ligabilidade (*linkability*):** qualquer terceiro com acesso aos `.dbc` públicos do DATASUS pode cruzar `(munic_res_6, munic_mov_6, dt_inter, dt_saida, sexo, idade, diag_princ)` para recuperar `N_AIH`, `NASC`, `CEP` e `CNES` do estabelecimento; igualmente, um vizinho, familiar ou profissional que conheça a data aproximada de internação e o município de residência singulariza o caso clínico exato (`morte`, `diag_princ`) sem necessidade de acesso ao sistema hospitalar.
     - **Inferência de atributo sensível:** com classes `k = 1` (`max_k <= 3` e `max_k = 1` para os `177` não residentes), a identificação do evento revela imediatamente diagnóstico infeccioso intestinal (`CID-10 A00–A09`) e eventual desfecho de óbito (`morte`).

---

## 5. Avaliação comparativa das alternativas de governança

| Alternativa | Descrição | Vantagens | Desvantagens / Riscos | Parecer |
| :--- | :--- | :--- | :--- | :--- |
| **1. Versionamento integral** | Commitar os `3` CSVs individuais no Git junto aos `.dbc` ou sem os `.dbc` | Facilita inspeção direta imediata em clone Git sem reidratação | Fixa permanentemente no histórico Git `2.425` + `177` + `188` registros individuais com `42,6%..100,0%` de singularização (`k = 1`); desnecessário para consumo dos agregados | **Rejeitada** |
| **2. Versionamento exclusivo de dados agregados** | Versionar no Git somente tabelas agregadas e scripts; remover CSVs individuais sem substituí-los no repositório | Elimina exposição de linhas individuais no Git mantendo resultados científicos e relatórios | Exige ajuste em `test_kw08_integrity.py` e no fluxo de reexecução local a partir dos `.dbc` | **Aceita em conjunto com a Alternativa 3/4** |
| **3. Exclusão dos registros individuais do Git, mantendo-os localmente (Option C ampliada)** | Adicionar os `3` CSVs individuais ao `.gitignore` e marcar `git_tracked: false` em `metadata-manifest.json`, mantendo-os localmente | Simetria exata com os `21` `.dbc` e os `18` CSVs INMET (KW-04); zero risco de exposição no Git; auditoria local e testes locais continuam idênticos quando presentes | Exige atualização pontual do `.gitignore`, manifesto, `test_kw08_integrity.py` (guarda de presença condicional) e docs de inventário | **Recomendada (alternativa mais conservadora com preservação local)** |
| **4. Armazenamento restrito e reidratação controlada** | Manter apenas os `21` `.dbc` em armazenamento local/controlado via FTP/URL oficial + SHA-256 (`collect_datasus_sih_rd.py`) e regenerar os `3` CSVs individuais localmente sob demanda | Nenhuma cópia derivada em nível de linha precisa ser armazenada fora de execução local; trilha SHA-256 garantida pelos scripts | Requer execução local dos scripts após reidratação dos `.dbc` para reconstruir tabelas linha-a-linha em clone limpo | **Complementar à Alternativa 3** (CSVs locais podem ser regenerados de forma 100% determinística a partir dos `.dbc`) |

**Recomendação conservadora adotada:** combinar **Alternativa 2 + Alternativa 3/4** — excluir os `3` CSVs em nível de registro do rastreamento Git (mantendo-os apenas localmente e integralmente regeneráveis a partir dos `21` `.dbc` oficiais verificados por SHA-256) e versionar no Git apenas os artefatos agregados e os scripts determinísticos.

---

## 6. Decisão formal por arquivo

| Arquivo | Natureza / Granularidade | Decisão | Justificativa resumida |
| :--- | :--- | :--- | :--- |
| `data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv` | `2.425` AIHs individuais (`dt_inter`, `dt_saida`, `idade`, `sexo`, `munic_res_6`, `diag_princ`, `morte`) | **`NÃO VERSIONAR EM FORMATO INDIVIDUAL`** | `98,3%` de registros únicos (`k = 1`) por `(munic_res_6, dt_inter, dt_saida, sexo, idade)` e `1` único caso com diagnóstico secundário; passível de singularização e cruzamento com `.dbc`. Regenerável por `collect_datasus_sih_rd.py`. |
| `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv` | `177` AIHs individuais de não residentes (`dt_inter`, `61` `munic_res_6`, `munic_mov_6`, `sexo`, `faixa_lt5`, `diag_princ`) | **`NÃO VERSIONAR EM FORMATO INDIVIDUAL`** | **`100,0%` (`177/177`) de unicidade (`k = 1`)** por `(munic_res_6, dt_inter)` e `92,1%` mesmo sem data diária. A prova científica da reconciliação (`177 = 118+44+6+9` reagrupado; `84+93`) já está preservada nos agregados públicos sanitizados (`kw08_5_sih_rd_reconciliation_bridge_public.csv` e `kw08_5_validation_summary_public.json`). Regenerável por `run_kw08_4_reconciliation_and_validation.py`. |
| `data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` | `188` AIHs individuais (`dt_inter`, `dt_saida`, `munic_res_6`, `munic_mov_6`, `diag_princ`, `faixa_lt5`) | **`NÃO VERSIONAR EM FORMATO INDIVIDUAL`** | Achado adicional da auditoria: granularidade em nível de AIH individual com `42,6%` (`k = 1`) e `90,4%` (`k <= 3`) por `(munic_res_6, munic_mov_6, dt_inter, dt_saida, diag_princ)`. Regenerável por `run_kw08_1_scientific_consolidation.py`. |
| `data/kw-08/raw/datasus_sih_rd/RDPA2501.dbc` .. `RDPA2609.dbc` (`21` arquivos) | Microdados brutos SIH-RD reduzidos (`70.538.513` bytes) | **`NÃO VERSIONAR EM FORMATO INDIVIDUAL`** *(já cumprido no `.gitignore`)* | Contêm `N_AIH`, `CNES`, `CEP`, `NASC`, datas diárias e desfechos; já cobertos pela política Option C com SHA-256 e comando de reidratação no manifesto. |
| `data/kw-08/processed/kw08_3_sih_epi_characterization.csv` | `105` linhas (marginais univariados metropolitanos por período, sem município nem data diária) | **`VERSIONAMENTO CONDICIONADO`** | Contém `19` células marginais `< 5` (`13` iguais a `1`). Sem registros individuais nem cruzamento geográfico/diário; risco residual aceito somente mediante ciência do responsável e **sem** versionar conjuntamente os 3 CSVs individuais. Alternativa ainda mais restritiva (se desejar risco mínimo): suprimir/agrupar classes marginais `< 5`. |
| `data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv` | `14` linhas (subgrupos CID-10 `A00–A09` agregados para toda a RMB em `2025` e `2026*`) | **`VERSIONAMENTO CONDICIONADO`** | Contém `7` células `< 5` em `n_aihs` e `4` em `obitos_n` (incluindo `1` óbito isolado na escala metropolitana de 9–12 meses, sem data ou município). Condicionado à aprovação do responsável com os registros individuais fora do Git. |
| `data/kw-08/processed/kw08_4_epi_audit_check.csv` | `36` linhas (conferência exata dos marginais de `kw08_3` contra `.dbc` na RMB) | **`VERSIONAMENTO CONDICIONADO`** | Espelha `8` células `2..4` já presentes em `kw08_3_sih_epi_characterization.csv` (`0` células `= 1`), sem data diária nem município; segue a mesma condição dos dois itens acima. |
| `data/kw-08/interim/sih_rd_pa_cobertura_competencia_municipio.csv` | `168` linhas (`8` municípios × `21` competências mensais) | **`APROVADO PARA VERSIONAMENTO`** | Mesma granularidade mensal × município do TABNET público já versionado em `KW-04`/`KW-05`, sem idade exata, sexo, CID específico ou data diária. |
| `data/kw-08/processed/kw08_1_sih_reconciliation_table.csv` | `45` linhas (reconciliação anual por município RMB) | **`APROVADO PARA VERSIONAMENTO`** | Agregado anual sem atributos demográficos individuais ou datas diárias. |
| `data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv` | `25` linhas (fluxo por competência `.dbc`, mínimo `66` AIHs) | **`APROVADO PARA VERSIONAMENTO`** | Agregado por competência mensal com contagem mínima de `66` AIHs (`0` células `< 5`). |
| `data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv`, `kw08_1_municipal_scientific_matrix.csv`, `kw08_2_municipal_analytical_matrix_wide.csv` | Séries e matrizes agregadas municipais anuais (`8` municípios) | **`APROVADO PARA VERSIONAMENTO`** | Agregação anual em nível municipal, sem exposição de eventos individuais. |
| `data/kw-08/raw/datasus_sih_rd/IT_SIHSUS_1603.pdf` | Manual técnico oficial DATASUS (`6` páginas) | **`APROVADO PARA VERSIONAMENTO`** | Documentação técnica pública de layout de esquema; zero dado clínico ou individual. |

---

## 7. Impacto na reprodutibilidade e plano de preservação

### 7.1 Mapeamento exato de dependências se os 3 CSVs individuais saírem do Git

1. **`projects/kw-08/tests/test_kw08_integrity.py`:**
   - Linhas `43–60` (`test_kw08_manifest_sha256_and_hybrid_policy`): exige exatamente `97 = 74 + 23` arquivos e executa `git check-ignore -q` exigindo retorno `1` para `git_tracked: true` e `assert p.is_file()` + `SHA-256` para todos os `97` arquivos.
   - Linha `117` (`test_kw08_interim_harmonization_and_datasus_reconciliation`): lê `data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv` diretamente e valida `len(lag_rows) == 188`.
   - Linha `184` (`test_kw08_interim_harmonization_and_datasus_reconciliation`): lê `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv` diretamente e valida `len(ex_177) == 177`.
2. **Scripts geradores e consumidores locais:**
   - `collect_datasus_sih_rd.py` (linha `274`) **gera** `sih_rd_pa_rmb_a00_a09_2025_2026.csv` diretamente dos `21` `.dbc` em memória (`dbc_decoder.py` / `dbc_explode.c`).
   - `build_kw08_integration.py` (linha `108`), `run_kw08_1_scientific_consolidation.py` (linhas `87, 657`) e `run_kw08_4_reconciliation_and_validation.py` (linhas `80, 167`) **leem** `sih_rd_pa_rmb_a00_a09_2025_2026.csv` para construir os derivados agregados e reproduzem deterministicamente `kw08_1_sih_2024_in_2025_lag.csv` (linha `273` de `run_kw08_1`) e `kw08_4_sih_rd_excluded_177_nonresidents.csv` (linha `225` de `run_kw08_4`).

### 7.2 Como preservar `100%` da reprodutibilidade sem versionar registros individuais

Sem executar nenhuma alteração nesta etapa somente leitura, registra-se o caminho técnico seguro caso o responsável aprove a exclusão:

1. **Estender a política Option C no `.gitignore` e em `build_kw08_manifest.py`:** incluir os `3` caminhos individuais no `.gitignore` e classificá-los com `git_tracked: false`, preservando seu `SHA-256` oficial e o comando de regeneração local em `metadata-manifest.json` (passando a `71` artefatos versionados em Git + `26` locais reidratáveis/regeneráveis sob `Option C`, com impacto líquido de redução de `-270.069` bytes no repositório Git).
2. **Garantir evidência agregada suficiente em clone limpo:**
   - `kw08_5_sih_rd_reconciliation_bridge_public.csv` e `kw08_5_validation_summary_public.json` preservam a ponte completa `2.425 = 2.248 + 177`, a decomposição `2.204 + 44 + 177`, o detalhamento seguro por município de atendimento (`118/44/6/9` reagrupado) e por ano (`84/93`).
   - Opcionalmente, extrair um resumo agregado de defasagem 2024→2025 por `ano_cmpt × mes_cmpt × lag_meses` (`total = 188`, já parcialmente refletido em `kw08_1_sih_reconciliation_table.csv`) para dispensar qualquer dependência do CSV linha-a-linha em verificações offline.
3. **Alinhar `test_kw08_integrity.py` ao padrão *clean-clone* já adotado na KW-04 (`test_inmet_local_csvs_integrity_and_anomalies_when_present`):**
   - Validar **sempre** os `71` artefatos versionados (incluindo integridade de todos os agregados, painéis, ponte `2425=2248+177`, auditoria `36/36`, `72` NB2 e sensibilidade territorial);
   - Validar os `26` artefatos locais (`21` `.dbc`, `2` INMET 2026 e `3` CSVs individuais SIH-RD) com verificação completa de `SHA-256` e esquema **quando presentes localmente**, preservando a reprodução completa por reidratação (`collect_datasus_sih_rd.py` → `run_kw08_1` → `run_kw08_4`).
4. **Atualizar documentação de fechamento pós-ajuste:** sincronizar `source-inventory.md`, `checklist-kw08.md` e `kw08-final-closure-report.md` após eventual aprovação e reexecução dos testes.

---

## 8. Atualização formal da recomendação de fechamento KW-08

- **Veredito científico e técnico (inalterado):** os resultados epidemiológicos, estatísticos, territoriais, a ponte `2.425 = 2.248 + 177`, as `36/36` conferências exatas e a suíte atual `36/36 passed` permanecem válidos e íntegros.
- **Veredito pré-commit de governança e privacidade (ATUALIZADO):** **`COMMIT BLOQUEADO NO INVENTÁRIO ATUAL DE 106 ARQUIVOS — ENCERRAMENTO CONDICIONADO À REMOÇÃO DOS 3 CSVs INDIVIDUAIS SIH-RD DO ESCOPO DO COMMIT`** (`sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `kw08_4_sih_rd_excluded_177_nonresidents.csv` e `kw08_1_sih_2024_in_2025_lag.csv`).

Nenhuma operação Git, modificação de arquivo existente, anonimização ou exclusão foi executada durante esta revisão; aguarda-se decisão explícita do responsável sobre:
1. Autorizar a exclusão dos `3` CSVs individuais via `.gitignore` + ajuste *clean-clone* de `metadata-manifest.json` e `test_kw08_integrity.py`; e
2. Confirmar o tratamento dos `3` agregados marginais metropolitanos (`VERSIONAMENTO CONDICIONADO` vs. agrupamento adicional das células `< 5`).
