# Plano de Processamento Reproduzível e Reconstrução do Painel IARA — Missão KW-04 (Bloco 2)

Este plano descreve o fluxo reproduzível de ingestão, transformação e reconciliação de fontes oficiais necessário tanto para reproduzir os diagnósticos da **KW-04** quanto para **reconstruir um painel municipal auditável equivalente ao histórico ausente `data/iara/iara_municipios_rmb.csv`**.

---

## 1. Reprodução Completa dos Snapshots e Diagnósticos da KW-04

Execução limpa do zero dentro do ambiente isolado `uv` (`projects/kw-04/`):

```bash
# 1. Instalar/sincronizar exatamente o lockfile isolado (sem pacotes globais)
uv sync --project projects/kw-04

# 2. Em clone limpo (sem os 18 CSVs INMET fora do Git): reidratar apenas os 18 CSVs INMET via HTTP Range (~4,45 MiB rede -> 13,60 MiB disco, com verificação SHA-256 obrigatória)
uv run --project projects/kw-04 python projects/kw-04/scripts/collect_official_samples.py --rehydrate-inmet

# (Opcional — coleta integral do zero: ~5,30 MiB rede HTTP + 1,78 MiB leitura local em cache se PDFs existirem = 7,08 MiB payloads)
# uv run --project projects/kw-04 python projects/kw-04/scripts/collect_official_samples.py

# 3. Executar motor quantitativo de diagnostico (gera data/kw-04/derived/; usar --skip-missing-inmet em clone limpo offline)
uv run --project projects/kw-04 python projects/kw-04/scripts/run_diagnostics.py

# 4. Rodar suite de testes reproduziveis de integridade, chaves, Politica Hibrida e recomputacao
uv run --project projects/kw-04 pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py
```

---

## 1.1 Política de Versionamento Híbrida (Opção C) e Protocolo de Reidratação INMET

Conforme decisão formal da **Rodada 3**:
- **Versionados no Git (`24` arquivos, `1,98 MiB` em disco):** `6` JSONs IBGE, `9` CSVs DATASUS TabNet, `2` catálogos INMET filtrados para PA, `5` PDFs normativos oficiais (proteção contra *link rot*) em `data/kw-04/raw/` e `2` artefatos técnicos de sondagem reposicionados em `sources/kw-04/` (`inmet_rmb_range_summary.json`, `sinisa_snis_catalog_probe.json`), além dos `4` derivados em `data/kw-04/derived/`.
- **Excluídos do Git via [`.gitignore`](../../.gitignore) (`18` arquivos, `13,60 MiB` em disco):** os `9` CSVs horários `inmet_A201_*.csv` e os `9` CSVs `inmet_A202_*.csv` (`2017–2025`), cada qual com URL de origem, entrada ZIP, `CRC-32`, tamanho exato em bytes e hash `SHA-256` registrados em [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json).
- **Procedimento de reidratação em clone limpo:** executar `collect_official_samples.py --rehydrate-inmet`, que baixa exclusivamente os 18 CSVs por HTTP `Range` e falha imediatamente se `bytes` ou `SHA-256` divergirem do manifesto.
- **Execução da suíte `pytest` em dois cenários:**
  - *Clone local completo (`18/18` INMET presentes):* executa todos os `12` testes (`12 passed`), validando inclusive os `18` checksums e a anomalia `A201/2020`.
  - *Clone limpo offline (`0/18` INMET ou `KW04_SIMULATE_CLEAN_CLONE=1`):* executa os `11` testes offline obrigatórios (`11 passed`) e pula com diagnóstico explícito o teste condicional de INMET (`1 skipped`); presença parcial (`1..17`) ou qualquer divergência de hash continua causando falha explícita (`FAIL`).

---

## 2. Plano de Reconstrução do Painel RMB a partir de Fontes Oficiais (Substituição Auditável ao `iara_municipios_rmb.csv`)

Como `data/iara/iara_municipios_rmb.csv` não existe no workspace, o painel analítico (`8` municípios atuais $\times$ `9` anos `2017–2025` = **`72` linhas**, permitindo recorte comparativo de `7` municípios pré-2023 = **`63` linhas**) deverá ser construído na **KW-05** seguindo exatamente as 6 etapas abaixo:

### Etapa 1 — Esqueleto Territorial (`IBGE 00601` + LCs `027/1995..164/2023`)
1. Construir tabela dimensional com os `8` códigos IBGE de 7 dígitos e 6 dígitos.
2. Gerar grelha cartesiana `municipio × ano` (`2017–2025`, `72` linhas) marcada com:
   - `in_rmb_vigente_ano`: `True` para todos os anos nos `7` municípios pré-2023 e `True` apenas para `ano >= 2023` em Barcarena (`1501303`);
   - `coorte_fixa_8`: `True` para todos (`8` municípios $\times$ `9` anos = `72` linhas).

### Etapa 2 — Denominadores Demográficos Reconciliados (`IBGE SIDRA`)
1. **Problema empírico medido na KW-04:** `SIDRA 6579` não possui os anos `2022` e `2023` e apresenta degrau de `-12,38%` (Marituba) a `-7,16%` (Belém) entre `2021` e `2024`.
2. **Ação de engenharia para KW-05:**
   - Usar `SIDRA 4714` para `2022`;
   - Obter junto ao IBGE (Notas Metodológicas `01/2023` e `01/2024` / série intercensitária oficial `2000–2022` e projeções revisadas para `2023`) os valores reconciliados de `2017–2023` **antes** de calcular taxas anuais contínuas;
   - **Proibição:** nunca interpolar `2023` linearmente sem registrar `pop_fonte` nem misturar estimativas pré-Censo (`2017–2021`) com pós-Censo (`2024–2025`) em regressões temporais sem ajuste de nível.

### Etapa 3 — Desfecho Hospitalar (`DATASUS SIH/SUS`)
1. **Curto prazo (TabNet `nrpa.def`):** utilizar `Linha=Município`, `Coluna=Ano_atendimento` ou `Ano/mês_atendimento`, `SLista_Morb__CID-10` = `1..6`, sempre por **residência (`nrpa`)**, excluindo os últimos `3–6` meses da série ao analisar `2026` (ou exigindo processamento de competências até `t + 6 meses` para consolidar dezembro de cada ano).
2. **Cenário avançado (`SIH-RD` `.dbc`, somente se justificado na KW-05):** caso se deseje remover `A05` (intoxicação alimentar bacteriana) ou auditar readmissões/longa permanência (`IDENT = 1`) e lags diários (`DT_INTER`), estimar previamente o download de `~117` arquivos `.dbc` do Pará via mirror HTTP oficial DATASUS e processar em streaming um mês por vez (pico RAM `< 150 MiB`), descartando registros fora dos `8` códigos `MUNIC_RES` da RMB imediatamente na leitura.

### Etapa 4 — Exposição Sanitária (`SNIS 2017–2022` + `SINISA 2023–2024` + `Censo 2022`)
1. Baixar de forma controlada na KW-05 `SINISA_Resultados_Ref2023.zip` (`18,93 MiB`, URL verificada) e a série histórica municipal `SNIS 2017–2022` via `appsnis.cidades.gov.br`, filtrando em disco apenas os `8` códigos IBGE da RMB.
2. Mapear **exclusivamente** pares metodologicamente auditados segundo os PDFs oficiais inspecionados na KW-04:
   - Água total: `IN055` $\leftrightarrow$ `IAG0001` (`[(GTA0001+GTA0002)/DFE0001]*100`, marcando revisão de denominador `DFE0001` pós-Censo 2022);
   - Água urbana: `IN023` $\leftrightarrow$ `IAG0002` (`(GTA0001/DFE0002)*100`);
   - Perdas distribuição: `IN049` $\leftrightarrow$ `IAG2013`;
   - Esgoto tratado vs água consumida: `IN046` $\leftrightarrow$ `IES2003`;
   - Esgoto tratado vs coletado: `IN016` $\leftrightarrow$ `IES2004`.
3. Manter `IN056` (`SNIS`) e `IES0001` (`SINISA`) em colunas distintas ou com `sistema_fonte` explícito, e incorporar **IBGE Censo 2022 (`SIDRA 6803` e `6805`)** como âncora estrutural independente contra autodeclaração do SNIS/SINISA.

### Etapa 5 — Exposição Climática (`INMET` via HTTP `Range`)
1. Estender o extrator `Range` já validado (`CRC-32` OK) para incluir metadados diários/sazonais a partir de `A201` (Belém) e `A202` (Castanhal).
2. Aplicar controle de qualidade explícito antes da agregação: marcar flag de anomalia física (ex.: `T < 15 °C` como o `-5,0 °C` em `A201/2020`), exigir `>= 80%` de horas válidas por dia/mês/ano (impedindo uso sem ressalva de `A202` em `2021–2023`) e **nunca atribuir `A201`/`A202` aos outros 6 municípios sem modelo explícito de proxy espacial ou dados secundários de satélite (CHIRPS/ERA5-Land)**.

### Etapa 6 — Variáveis de Controle e Confundimento (`ANS`, `IBGE Renda`, `COVID-19` e `Rotavírus`)
1. Extrair da **ANS (TabNet/Dados Abertos de Beneficiários)** a taxa municipal anual/trimestral de cobertura de planos privados de assistência médica (`2017–2025`) para ajuste de população SUS-dependente nos modelos de contagem.
2. Ingerir do **IBGE Censo `2022`** variáveis socioeconômicas municipais (rendimento domiciliar/alfabetização) como estratos/controles estruturais.
3. Incorporar indicadores explícitos de período (`covid_2020_2022` e marcador estrutural pós-vacina `rotavirus_2006+` / estrato `<5 anos`) em toda tabela derivada voltada à modelagem na KW-05.
