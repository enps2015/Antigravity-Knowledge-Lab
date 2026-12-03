# Relatório de Aquisição e Integração Analítica IARA v2 — KW-08

> **Regra de Governança:** Classificação epistêmica estrita em 4 níveis (**Disponível**, **Documentado**, **Exercitado**, **Validado**) e separação explícita entre **Fato**, **Inferência** e **Hipótese**, conforme [AGENTS.md](../../AGENTS.md). Este relatório **não** autoriza inferência causal ecológica entre saneamento/clima e hospitalizações.

---

## 1. Síntese Executiva

A missão **KW-08** consolidou o fechamento local da **KW-07** (commit `862a2db4553768913a3502487605318b1e1dbbd3`, 16 arquivos, sem push) e executou a atualização empírica das bases oficiais do **IARA Data Hub**, expandindo o painel analítico da Região Metropolitana de Belém (RMB) de `8 × 9` (`2017–2025`, KW-05) para **`8 × 10` (`2017–2026`, `80 × 76`)** em [data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv).

Todos os 60 artefatos catalogados foram verificados contra SHA-256 em [sources/kw-08/metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) sob política híbrida **Option C** (`37` rastreados em Git = `14.334.820 B`; `23` brutos pesados reidratáveis no `.gitignore` = `71.910.733 B`).

---

## 2. Descobertas Empíricas e Reconciliação Metodológica (Fatos Observados)

### 2.1 IBGE Estimativas 2024–2026
- **Fato:** Todos os 9 arquivos oficiais (`estimativa_dou_{2024,2025,2026}` e revisões `POP2024_*`, `POP2025_*`, `POP2026_20261029`) foram adquiridos e validados para os 8 municípios da RMB. Belém registra `1.398.531` (2024), `1.397.315` (2025) e `1.396.157` (2026).
- **Fato:** Não houve divergência (`0` deltas) entre as edições revisadas de 2024–2025 e a tabela SIDRA `6579` usada na KW-04/KW-05.
- **Preservação epistêmica:** O ano `2023` mantém `pop_ibge` vazio/nulo (`AUSENTE_IBGE_2023`), preservando a proibição de interpolação silenciosa.

### 2.2 SINISA 2025 (Ano-Ref 2024) e Correspondência SNIS–SINISA (ACERTAR)
- **Fato:** As planilhas de Água, Esgoto e Gestão Municipal do **SINISA 2024** preencheram a lacuna de saneamento do ano `2024` na RMB:
  - **Água (`IAG0001`):** cobertura presente para `8/8` municípios, variando de `25,53%` (Castanhal) e `39,39%` (Ananindeua) até `88,18%` (Belém) e `89,91%` (Benevides).
  - **Perdas na distribuição (`IAG2013`):** enquanto o SINISA 2023 exibia artefatos próximos a `~99,98%` (por exemplo Belém `99,96%`), o SINISA 2024 retornou a valores numericamente plausíveis (`Belém 58,96%`, `Ananindeua 26,40%`, `Marituba 68,48%`, `Benevides 28,23%`, `Santa Bárbara 59,00%`, `Santa Izabel 16,14%`, `Castanhal 72,54%`, `Barcarena 40,38%`).
  - **Esgoto (`IES0001`):** permanece ausente (`ESGOTO_AUSENTE`) em `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` (`5/8` municípios com dado: Belém `25,27%`, Ananindeua `37,27%`, Marituba `12,98%`, Castanhal `0,72%`, Barcarena `27,13%`).
- **Fato:** O arquivo oficial `230125_De_Para_SINISA_SNIS_ACERTARVersofinal.xlsx` utiliza códigos de informação SNIS (`AG001`, `AG006`, `AG010`, `ES001`, `ES005`, `ES006`) e seus correspondentes SINISA (`GTA*`, `GTE*`) em `75` linhas estruturadas. A tabela `snis_sinisa_correspondencia_oficial.csv` mantém `IN056 -> IES0001` como `nao equivalente`.

### 2.3 DATASUS SIH-RD `.dbc` (2025-01 a 2026-09) vs TabNet KW-05
- **Fato:** Decodificados todos os 21 arquivos mensais (`RDPA2501.dbc`..`RDPA2609.dbc`), sem uso de utilitários externos opacos, por meio de parser C/Python auditado matematicamente (`row_count == n_rec`).
- **Fato (Descoberta de Reconciliação):** Ao comparar os microdados `.dbc` por **competência contábil (`ANO_CMPT == 2025`)** contra o TabNet da KW-05 (extraído por **data de atendimento/internação**), Belém apresentou `818` AIHs por competência contra `660` no TabNet (`+158`). Porém, ao filtrar os microdados pela **data real de internação (`DT_INTER == 2025`)** ao longo de `RDPA2501..2609`:
  - **7 de 8 municípios conciliam ao inteiro exato:** Ananindeua (`136 == 136`), Marituba (`20 == 20`), Benevides (`9 == 9`), Santa Bárbara (`2 == 2`), Santa Izabel (`78 == 78`), Castanhal (`152 == 152`) e Barcarena (`87 == 87`).
  - **Belém:** `630` AIHs em `RDPA25xx` + `26` processadas em `RDPA26xx` = **`656`** (`-4` frente a `660` no TabNet), enquanto `188` AIHs faturadas em `RDPA25xx` referiam-se a internações com `DT_INTER` em `2024`.
- **Inferência explícita:** A divergência observada entre séries `.dbc` brutas por competência mensal e painéis TabNet por mês de atendimento decorre majoritariamente do **atraso de apresentação/faturamento das AIHs** entre exercícios (`2024 -> 2025` e `2025 -> 2026`), não de erro de decodificação.
- **Expansão 2026 (parcial, `RDPA2601..2609`):** `9` competências disponíveis (`ano_incompleto=True`), registrando `562` AIHs de residência em Belém (`652` por local de internação `MUNIC_MOV`), `103` em Ananindeua, `123` em Castanhal, `79` em Santa Izabel e `41` em Barcarena. Nota-se um pico em `2026-08` em Belém (`181` res / `198` mov), cuja origem (repasse/processamento em lote vs surto) exige verificação posterior.

### 2.4 INMET 2025–2026 e Lacuna ANA HydroWeb
- **Fato:** Para 2026 (`2026/01/01..2026/10/31`), `A201` (Belém, `8,77 km`) soma `3.263,2 mm` (`99,52%` completude, `27,26 °C`) e `A202` (Castanhal, `2,94 km`) soma `2.128,2 mm` (`99,99%` completude, `26,88 °C`). O campo legado `inmet_precip_anual_mm` foi mantido nulo em 2026 para não confundir acumulado parcial com total anual.
- **Fato:** Entre as 3 estações externas mais próximas da RMB (`A227` Soure `80,96 km`, `A213` Tomé-Açu `127,40 km`, `A236` Cametá `140,83 km`), `A227` (`0,0%` em 2026) e `A236` (`0,0%` em 2025 e 2026) estão inoperantes em medições válidas; apenas **`A213` (Tomé-Açu)** manteve completude operacional alta (`99,25%` em 2025; `99,95%` em 2026). Seis municípios da RMB continuam sem estação INMET própria.
- **Fato:** Todos os endpoints REST públicos sondados da **ANA / SNIRH** retornaram HTTP `401` ou `404`, enquanto `ServiceANA.asmx/HidroInventario` retornou HTTP `500` por ausência do parâmetro `nmMunicipio`. Hidrologia permanece `ana_hidrologia_disponivel = False` sem fabricação de dados.

---

## 3. Classificação Epistêmica Final da KW-08

| Componente / Capacidade | Nível Alcançado | Evidência Independente |
| :--- | :---: | :--- |
| Fechamento local KW-07 (`862a2db`) | **Validado** | Commit local conferido sem push |
| Inventário baseline KW-04/KW-05 (`51` arquivos) | **Validado** | `B1_INVENTORY_OK`, SHA-256 conferido |
| IBGE 2024–2026 (`9` planilhas revisadas) | **Validado** | `8/8` RMB extraídos + conferência SIDRA 6579 |
| SINISA 2024 + De-Para ACERTAR (`75` linhas) | **Validado** | Range HTTP 206 + parser `openpyxl` + consolidação `8/8` |
| Decodificador C/Python `.dbc` DATASUS (`21` arquivos) | **Validado** | `row_count == n_rec` + reconciliação `7/8` exata via `DT_INTER` |
| INMET PA 2025–2026 e distâncias Haversine | **Validado** | CRC32 ZIP + `raw_eq=True` vs KW-04 + métricas `A201`/`A202`/`A213` |
| ANA HydroWeb (`5` endpoints sondados) | **Exercitado** | Probe HTTP gravado em `ana_availability_probe.json` (bloqueio 401/404/500) |
| Painel integrado IARA `v2` (`80 × 76`) | **Validado** | Suíte `pytest` KW-08 (`4/4`) + KW-05 (`10/10`) + KW-04 (`12/12`) |

---

## 4. Verificação Independente de Regressão e Ressalva KW-07 Pós-Commit

- **KW-08 (`projects/kw-08/tests/test_kw08_integrity.py`):** **4 passed**.
- **KW-05 (`projects/kw-05/tests/`):** **10 passed**.
- **KW-04 (`projects/kw-04/tests/`):** **12 passed** (incluindo integridade SHA-256, política híbrida `.gitignore`, privacidade e preservação KW-01..KW-03).
- **KW-07 (`projects/kw-07/tests/`):** **9 passed, 1 failed**. A falha ocorreu exclusivamente em `test_10_clean_clone_first_use_without_data_kw07` (`projects/kw-07/tests/test_kw07_orchestrator.py:292`, `FileExistsError`), porque esse teste assume que `projects/kw-07`, `evaluations/kw-07` e `data/kw-07` ainda não foram commitados em `HEAD` (`shutil.copytree` sem `dirs_exist_ok=True` + asserção `not (clone_dir / "data" / "kw-07").exists()`). Após a consolidação da KW-07 no commit local `862a2db`, o `git clone` já traz esses diretórios; conforme regra de preservação da missão, `projects/kw-07/` foi mantido intocado sem edição fora de escopo.
