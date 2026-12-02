# Guia de Dados, Proveniência e Governança — IARA Data Hub (KW-06)

Este guia consolida todas as fontes de dados, contratos de chaves territoriais e temporais, dicionário de variáveis e controles de qualidade do IARA Data Hub (`Tópicos 4, 5 e 7`).

---

## 1. Fontes oficiais, proveniência e aquisição (Tópico 4)

### 1.1 Inventário consolidado das fontes

| Domínio | Fonte oficial e endpoint/serviço | Janela / Cobertura | Artefatos principais em disco | Nível Epistêmico |
| :--- | :--- | :--- | :--- | :---: |
| **Território e População** | IBGE API Localidades `00601`; `SIDRA 6579` (Estimativas), `4714` & `9514` (Censo `2022`), `9543` (Alfabetização 15+), `10295` (Renda per capita), `FTP POP2024`/`POP2025` | `8` municípios RMB; estimativas `2017–2021`, Censo `2022`, estimativas `2024–2025` (`2023` ausente) | JSONs em `data/kw-04/raw/` e `data/kw-05/raw/`; [ibge_demography_probe.json](../../sources/kw-05/ibge_demography_probe.json) | **Validado** |
| **Saúde (`SIH/SUS`)** | DATASUS TabNet `sih/cnv/nrpa.def` (residência) e `nipa.def` (local de internação), registros de **AIHs** para o agrupamento `CID-10 A00–A09` (`< 5 anos` e total; não equivale a pessoas únicas, incidência ou apenas veiculação hídrica) | Anual `2017–2025` (`8` RMB) e Mensal Belém `2021-01..2026-06` (`66` meses) | CSVs UTF-8 em `data/kw-04/raw/` e [datasus_tabnet_nrpa_a00_a09_anual_lt5.csv](../../data/kw-05/raw/datasus_tabnet_nrpa_a00_a09_anual_lt5.csv) | **Validado** |
| **Saúde Suplementar** | ANS TabNet `dados/tabnet_tx.def` (taxa de cobertura de assistência médica, competência `dez/ano`) | `2017–2025` (`8` RMB) | [ans_tabnet_cobertura_rmb_2017_2025.csv](../../data/kw-05/raw/ans_tabnet_cobertura_rmb_2017_2025.csv) | **Validado** |
| **Saneamento (`SNIS` & `SINISA`)** | MCID / SNSA: Planilhas `AE 2017–2022` (SNIS), Planilhas `Base Municipal Água/Esgoto 2023` (SINISA), PDFs normativos `2024 v2` | `SNIS 2017–2022` (parcial fora COSANPA), `SINISA 2023` (`8` em água; `5` em esgoto), `Censo 2022` (`SIDRA 6805`) | JSONs filtrados em `data/kw-05/raw/`; PDFs em `data/kw-04/raw/`; [sinisa_2024_availability_probe.json](../../sources/kw-05/sinisa_2024_availability_probe.json) | **Validado** |
| **Clima** | INMET Séries Horárias Automáticas (`dadoshistoricos/2017..2025.zip`) via HTTP `Range` | Estações `A201` (Belém) e `A202` (Castanhal), `157.776` linhas horárias (`2017–2025`) | `18` CSVs em `data/kw-04/raw/` (fora do Git; manifestados em [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json)) | **Validado** |
| **Arquivo legado IARA** | `data/iara/iara_municipios_rmb.csv` (referenciado no histórico inicial) | **Inexistente** em todo o histórico auditado | Ausência verificada em `test_iara_not_fabricated` (KW-04) e `test_02` (KW-05) | **Validado** |

### 1.2 Contabilidade auditada de transferência e manifesto

- **Manifesto KW-04 ([sources/kw-04/metadata-manifest.json](../../sources/kw-04/metadata-manifest.json)):** `42` arquivos (`16.333.083 B` totais), divididos em **`24` arquivos versionáveis no Git (`2.073.954 B`)** e **`18` CSVs INMET (`14.259.129 B`)** ignorados pela Política Híbrida Opção C. Rede real na coleta: `5.559.563 B` (`31` requisições) + cache local `1.863.740 B` (`5` PDFs).
- **Manifesto KW-05 ([sources/kw-05/metadata-manifest.json](../../sources/kw-05/metadata-manifest.json)):** `9` arquivos versionados (`54.327 B` em disco, 100% filtrados para os `8` municípios da RMB). Na corrida `--resume-from-ibge` em [ingestion-log.json](../../sources/kw-05/ingestion-log.json), foram transferidos `7.592.993 B` (`18` entradas de log), somando-se aos `48.545.811 B` registrados para `SINISA 2023` + `SNIS 2018–2022` na coleta inicial da mesma sessão (e aos 3 ZIPs `SNIS 2017` lidos via `Range`).

---

## 2. Dicionário consolidado e modelo analítico (Tópico 5)

O inventário detalhado coluna a coluna reside em [knowledge/kw-05/data-dictionary.md](../../knowledge/kw-05/data-dictionary.md). Abaixo sintetizam-se os três produtos derivados de `data/kw-05/processed/` e a compatibilização territorial.

### 2.1 Coorte territorial de `7` vs. `8` municípios (RMB)

| Código IBGE 7d | Código 6d (`DATASUS`/`SNIS`/`ANS`) | Município | Ingresso legal documentado na RMB | No recorte `7×9`? | Pop. Censo `2022` (`0–4 anos`) | Estação INMET |
| :---: | :---: | :--- | :--- | :---: | ---: | :---: |
| `1501402` | `150140` | Belém | LC Estadual nº `027/1995` | Sim | `1.303.403` (`70.625`) | `A201` |
| `1500800` | `150080` | Ananindeua | LC Estadual nº `027/1995` | Sim | `478.778` (`28.889`) | Nenhuma |
| `1504422` | `150442` | Marituba | LC Estadual nº `027/1995` | Sim | `111.785` (`7.695`) | Nenhuma |
| `1501501` | `150150` | Benevides | LC Estadual nº `027/1995` | Sim | `63.567` (`4.550`) | Nenhuma |
| `1506351` | `150635` | Santa Bárbara do Pará | LC Estadual nº `072/2010` | Sim | `21.087` (`1.516`) | Nenhuma |
| `1506500` | `150650` | Santa Izabel do Pará | LC Estadual nº `072/2010` | Sim | `73.019` (`5.029`) | Nenhuma |
| `1502400` | `150240` | Castanhal | LC Estadual nº `076/2011` | Sim | `192.256` (`13.300`) | `A202` |
| `1501303` | `150130` | Barcarena | **LC Estadual nº `164/2023`** | **Não** | `126.650` (`10.125`) | Nenhuma |

> **Nota de transparência (errata textual em documentos anteriores da KW-05):** os arquivos [knowledge/kw-05/data-dictionary.md](../../knowledge/kw-05/data-dictionary.md) e [evaluations/kw-05/evals-audit.md](../../evaluations/kw-05/evals-audit.md) grafaram pontualmente `"LC nº 141/2023"` ao referenciar Barcarena em `2023`. A norma estadual correta documentada desde a KW-03/KW-04 ([territorial-temporal-compatibility.md](../../knowledge/kw-04/territorial-temporal-compatibility.md)) é a **Lei Complementar Estadual nº `164/2023` (`05/04/2023`)**; a lógica booleana do código (`inicio: 2023`) não é afetada.

### 2.2 Blocos analíticos dos datasets Gold

1. **Painel Gold `8×9` (`72` linhas × `58` colunas)** — [iara_gold_panel_rmb_8x9.csv](../../data/kw-05/processed/iara_gold_panel_rmb_8x9.csv):
   - *Chaves e vigência:* `painel_proveniencia`, `arquivo_historico_original_presente`, `cod_ibge_7`, `cod_ibge_6`, `municipio`, `ano` (`2017–2025`), `in_rmb_vigente_ano`, `in_historico_7_pre2023`.
   - *Demografia:* `pop_ibge`, `pop_fonte`, `pop_ano_ref`, `pop_regime`, `pop_sinisa_dfe0001_ref`, `pop_0_4_censo_2022`.
   - *Saneamento:* `sistema_fonte`, `snis_sinisa_prestador`, `6` colunas `snis_in*` (`2017–2022`), `6` colunas `sinisa_i*` (`2023`), `5` colunas `harm_*` (pares exploratórios sem junção `IN056+IES0001`) e `3` indicadores censitários `censo2022_*` (`SIDRA 6805`).
   - *Socioeconomia e Saúde:* `censo2022_alfabetizacao_15m_pct`, `censo2022_renda_media_pc_brl`, `censo2022_renda_mediana_pc_brl`, `sih_res_atend_total`, `sih_res_proc_total`, `sih_loc_atend_total`, `sih_res_atend_lt5`, `sih_res_atend_ge5`, `sih_pct_lt5`, `taxa_bruta_100k`, `taxa_lt5_100k_censo2022`, `ans_cobertura_medica_pct`, `pop_sus_dependente_est`, `taxa_bruta_sus_dep_100k`, `periodo_covid`, `is_covid_2020_2022`.
   - *Clima:* `estacao_inmet`, `inmet_precip_completude_pct`, `inmet_valido_80pct`, `inmet_temp_anomalias_lt15c`, `inmet_precip_anual_mm`, `inmet_temp_media_c_limpa`.
2. **Recorte histórico pré-2023 (`63` linhas × `58` colunas)** — [iara_gold_panel_rmb_7x9_pre2023.csv](../../data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv): subconjunto exato `in_historico_7_pre2023 == True`.
3. **Série mensal de Belém (`66` linhas × `15` colunas)** — [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv): grão `Belém × mês` (`2021-01..2026-06`, `t_idx` `0..65`) integrando `sih_res_atend_a00_a09`, `is_pos_2022_nivel`, `ans_cobertura_medica_pct` e precipitação/temperatura mensal limpa de `A201`.

---

## 3. Qualidade, integridade e controles implementados (Tópico 7)

| Risco / Anomalia detectada | Evidência empírica | Regra de controle aplicada e verificada |
| :--- | :--- | :--- |
| **Falta da estimativa IBGE `2023`** | `Estimativas_2022/`, `Estimativas_2023/` e `Retroprojecao 2010–2022` inexistentes no IBGE; `DFE0001` difere ~`+1,0%` do Censo `2022` | `pop_ibge`, `taxa_bruta_100k` e `pop_sus_dependente_est` ficam `NaN` em `2023` (`test_04`) |
| **Degrau intercensitário `2021->2022`** | RMB cai `-306.544` hab. (`-11,45%`) entre `Estimativa 2021` (`2.677.089`) e `Censo 2022` (`2.370.545`) | Coluna `pop_regime` marca mudança metodológica; `SIR 2022` usa denominador censitário puro |
| **Ruptura `SNIS 2022 -> SINISA 2023`** | Ananindeua salta `IN056 = 3,42%` -> `IES0001 = 37,39%`; `IAG2013` exibe `99,95%–99,98%` em `4` municípios | Proibida concatenação `IN056+IES0001`; modelos anuais confinados a `2017–2022` (`test_03`, `test_07`) |
| **Lacunas no `SNIS` e `SINISA`** | `Santa Bárbara` ausente nos `6` anos `SNIS`; apenas `24/48` têm `in055` e `20/48` têm `in055+in056`; `SINISA 2024/2025` não publicados | Nenhuma imputação silenciosa; subamostras declaradas explicitamente (`A1 n=24`, `A2 n=20`, `A3 n=48`) |
| **Falhas climáticas `INMET`** | `A202` falha `< 80%` em `2021` (`53,87%`), `2022` (`57,31%`), `2023` (`78,96%`); `A201` tem `16` temperaturas `< 15 °C` em `2020`, `65,42%` em `2022-06` e `0%` em `2025-12` | Máscara `NaN` abaixo de `80%`, remoção `< 15 °C`, `Nenhuma` estação nos outros `6` municípios (`test_06`) |
| **Defasagem SIH `2026`** | Meses recentes após `2026-06` incompletos por processamento hospitalar | Série mensal cortada exatamente em `2026-06` (`60` consolidados + `6` provisórios, `test_05`) |

### Salvaguardas epidemiológicas sobre o uso dos dados do SIH/SUS (`A00–A09`)

1. **AIHs como registros administrativos de eventos:** cada unidade registrada no `SIH/SUS` corresponde a uma Autorização de Internação Hospitalar financiada pelo SUS, **não equivalendo a pessoas únicas nem a incidência populacional** (existem potenciais reinternações e exclusão de atendimentos privados/ambulatoriais).
2. **Escopo do agrupamento `CID-10 A00–A09`:** compreende doenças infecciosas intestinais com múltiplas vias de transmissão (hídrica, alimentar, fecal-oral e relacionadas à higiene), **não devendo ser tratado automaticamente como sinônimo exclusivo de doença de veiculação hídrica**.
3. **Condicionantes operacionais:** taxas derivadas (`taxa_bruta_100k`, `sir_rmb_ref`, `RTI`/`IRR`) expressam estritamente **padrões de hospitalizações observadas**, sujeitos a acesso aos serviços, codificação clínica, cobertura suplementar e processamento administrativo do `SIH/SUS`.
