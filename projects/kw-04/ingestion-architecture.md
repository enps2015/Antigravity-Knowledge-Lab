# Arquitetura de Ingestão e Contratos de Dados — Missão KW-04 (Bloco 2)

Este documento define a arquitetura técnica de ingestão, as estimativas de volume, o comportamento empírico dos formatos observados e as regras contratuais de validação do pipeline local do IARA Data Hub em `<workspace-root>` (utilizando exclusivamente caminhos relativos à raiz do repositório).

---

## 1. Ambiente Isolado e Restrições de Hardware

- **Runtime e isolamento:** projeto `uv` isolado em `projects/kw-04/` (`pyproject.toml`, `uv.lock`) com `CPython 3.11.15`, `pypdf==7.2.0` e `pytest==9.2.0`, mantendo `.venv/` excluído do Git (`.gitignore`) e zero alterações no Python global do sistema (`python3 3.13.18`).
- **Restrição de memória observada:** `11 GiB` RAM total com apenas **`~818 MiB` disponíveis** (`154 MiB` livres + buffer/cache) e `5,0 GiB` em swap no início da missão. Consequentemente, a arquitetura evita bibliotecas pesadas em memória (`pandas`/`pyarrow`) na fase de coleta/diagnóstico, empregando **streaming e parsing nativo em `stdlib` (`csv`, `json`, `zlib`, `struct`)** com consumo de RAM de pico `< 50 MiB`.

---

## 2. Formatos, Codificações, Separadores e Chaves Observados Empiricamente

| Fonte | Formato bruto | Codificação real medida | Separador / Estrutura | Decimal / Milhar / Nulo | Chave territorial e compatibilização |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IBGE Localidades & SIDRA** | `JSON` (arrays aninhados) | `UTF-8` | Objetos JSON `resultados -> series` | Inteiro/ponto decimal; ausência codificada como **`"-"`** ou omissão da chave do ano (ex.: `2022` e `2023` ausentes na tabela `6579`) | `localidade.id` = **7 dígitos** (`1501402`, etc.) |
| **DATASUS TabNet (`nrpa`/`nipa`)** | `CSV` dentro de `<pre>` HTML | **`ISO-8859-1` (`latin-1`)** no HTTP bruto (convertido para `UTF-8` ao salvar); entidades HTML (`&iacute;`) | `;` com aspas `"` nos rótulos; primeira linha = cabeçalho; últimas linhas = `"Total"` | Zero explícito = **`-`**; separador de milhar `.` quando não truncado; sem separação explícita entre zero verdadeiro e célula não notificada | Prefixo dos **6 primeiros dígitos** no campo `Município` (`150140 BELEM`), requerendo `cod_ibge_7[:6]` |
| **INMET Séries Horárias (`2017–2025`)** | `CSV` dentro de `.zip` nacional | **`ISO-8859-1` (`latin-1`)** | `;` com **8 linhas de metadados** antes do cabeçalho na **linha 9** (`0`-indexed: `8`) e coluna vazia ao final de cada linha (`;`) | Decimal = **vírgula** incluindo sem zero à esquerda (`;,9;` = `0,9`); nulos = **`-9999`** (`2017–2018`) e **`""` (string vazia)** (`2019–2025`) | Código WMO da estação (`A201`, `A202`) $\rightarrow$ mapeado apenas para `1501402` (Belém) e `1502400` (Castanhal) |
| **SINISA Indicadores/Glossários** | `PDF` vetorial (tabular) | Texto embutido legível via `pypdf` | Tabelas multilinhas com código alfanumérico (`IAG*`, `IES*`, `DFE*`, `GTA*`, `GTE*`) e coluna de similar no SNIS (`IN*`) | Fórmulas algébricas explícitas | Códigos municipais IBGE nos arquivos XLSX/ZIP (`2023+`) |

---

## 3. Estimativas de Volume e Estratégia de Contenção de Custo

Antes de baixar quaisquer conjuntos completos, a KW-04 mediu tamanhos reais via `Range: bytes=0-0`/`0-15` e dimensionou a ingestão incremental:

| Conjunto de dados | Volume completo estimado/medido (Brasil/Pará) | Volume efetivamente ingerido na KW-04 | Estratégia de redução aplicada | Decisão para KW-04/KW-05 |
| :--- | :--- | :--- | :--- | :--- |
| **INMET `dadoshistoricos/2017..2025.zip`** | `9` ZIPs nacionais (`80,57–117,90 MB` cada $\rightarrow$ **`920,46 MB`** / **`877,82 MiB`** total comprimido; > 565 estações/ano) | **`13,60 MiB`** (`14.259.129 B`) descomprimido (`18` CSVs `A201`+`A202`), obtidos com **HTTP `Range`** (EOCD + Diretório Central + faixas comprimidas exatas; **`4,45 MiB`** / `4.670.283 B` transferidos na rede!) | Leitura remota do índice ZIP via `Range` e descompressão seletiva em memória apenas de `*_A201_*` e `*_A202_*` com verificação de `CRC-32` | **Aprovado e exercitado** — economia de **>99%** de tráfego e disco |
| **DATASUS `TabNet` vs. `SIH-RD .dbc`** | Microdados completos `RDPA201701..202609.dbc` (`117` arquivos estaduais; ordem estimada de **`~1,8–3,0 GB`** para todo o Pará — estimativa documental, pois FTP passivo não completou na sonda) | **`7,11 KiB`** (`7.277 B`) em `9` tabelas filtradas para `A00–A09` e os `8` municípios da RMB | Filtragem server-side no `tabcgi.exe` por `SMunicípio` (8 RMB) e `SLista_Morb__CID-10` (`1..6`) | Na KW-04 usa-se **TabNet**; só baixar `SIH-RD .dbc` na KW-05 se for estritamente necessário `DT_INTER` diário ou desagregação `A02/A04/A05/A07/A08` |
| **SINISA Planilhas (`2023+`) & SNIS histórico** | `SINISA_Resultados_Ref2023.zip` medido via `Range`: **`19.854.365 B` (`18,93 MiB`)**; planilhas SNIS variadas | **`1,22 MiB`** (`1.278.308 B`, `4` PDFs oficiais lidos via `pypdf`) + sonda técnica em `sources/kw-04/sinisa_snis_catalog_probe.json` (`22,66 KiB` / `23.200 B`) | Leitura direta dos PDFs normativos via `pypdf` e retenção de descarga de dados tabulares até fase de pipeline de dados (KW-05) | Planejar extração incremental filtrada pelos `8` códigos IBGE da RMB descartando os demais `5.562` municípios brasileiros |
| **IBGE APIs (`00601` + SIDRA)** | Consultas filtradas a `N6[1500800,...,1506500]` | **`146,68 KiB`** (`150.197 B`) em `6` arquivos JSON | Seleção direta por `localidades=N6[...]` e variáveis específicas | Ingestão integral leve e incremental por ano |

**Contabilidade estrita da coleta registrada em [ingestion-log.json](../../sources/kw-04/ingestion-log.json):**
- **`network_bytes_downloaded` (tráfego HTTP real da execução):** **`5.559.563` bytes (`5,30 MiB`)** (`31` requisições HTTP ao vivo).
- **`cached_bytes_read` (leitura local de cache `"200-cached"`):** **`1.863.740` bytes (`1,78 MiB`)** (`5` PDFs oficiais já presentes em disco na rodada registrada).
- **`total_payload_bytes` (soma total dos payloads processados):** **`7.423.303` bytes (`7,08 MiB`)** *(nota: o campo legado `total_bytes_downloaded` do log inicial somava rede + cache; preservado historicamente como `historical_total_bytes_downloaded_legacy`)*.

---

## 4. Camadas de Armazenamento, Classificação Inequívoca (4 Categorias) e Política Híbrida (Opção C)

Os **`42` artefatos catalogados** em [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json) (`16.333.083 B` totais após newline EOF nos `2` JSONs de sondagem) são classificados estritamente em **4 categorias**:
1. **Respostas oficiais brutas (`29` arquivos):** `6` JSONs IBGE (`150.197 B`) + `5` PDFs oficiais (`1.863.740 B`) — **versionados em `data/kw-04/raw/`** — e `18` CSVs horários INMET (`14.259.129 B` / `13,60 MiB`) extraídos via HTTP `Range` — **mantidos fora do Git pela Política Híbrida (Opção C)**.
2. **Dados oficiais extraídos/transcodificados (`9` arquivos):** `9` CSVs TabNet (`7.277 B`) extraídos de `<pre>` HTML, filtrados para a RMB e convertidos de `iso-8859-1` para `UTF-8` — **versionados em `data/kw-04/raw/`**.
3. **Catálogos filtrados/reempacotados (`2` arquivos):** `inmet_estacoes_T_pa.json` e `inmet_estacoes_M_pa.json` (`21.130 B`) filtrados para `SG_ESTADO == "PA"` — **versionados em `data/kw-04/raw/`**.
4. **Artefatos técnicos/sondagem gerados pelo script (`2` arquivos):** [inmet_rmb_range_summary.json](../../sources/kw-04/inmet_rmb_range_summary.json) (`8.410 B`) e [sinisa_snis_catalog_probe.json](../../sources/kw-04/sinisa_snis_catalog_probe.json) (`23.200 B`) — **reposicionados de `data/kw-04/raw/` para `sources/kw-04/` e versionados no Git**.

Total versionável no Git pela **Política Híbrida (Opção C)**: **`24` arquivos (`2.073.954 B` / `1,98 MiB` em disco)** [`22` leves/PDFs em `data/kw-04/raw/` + `2` sondas em `sources/kw-04/`]; fora do Git via [`.gitignore`](../../.gitignore): **`18` CSVs horários INMET (`14.259.129 B` / `13,60 MiB`)**, reidratáveis via `--rehydrate-inmet` com verificação `SHA-256`.

```text
data/kw-04/
├── raw/        # 40 arquivos locais: 22 leves/PDFs versionados no Git + 18 CSVs INMET ignorados pela Opção C
└── derived/    # Camada Prata/Diagnóstico: 4 tabelas/JSON derivados reproduzíveis gerados por run_diagnostics.py
sources/kw-04/
├── source-inventory.md              # Catálogo descritivo `SRC-01..11` e limitações
├── ingestion-log.json               # Log com separação rede (5,30 MiB) vs. cache (1,78 MiB) e agências corrigidas
├── metadata-manifest.json           # Manifesto SHA-256 dos 42 artefatos (24 versionados + 18 reidratáveis INMET)
├── inmet_rmb_range_summary.json     # Resumo técnico das extrações HTTP Range INMET (reposicionado)
└── sinisa_snis_catalog_probe.json   # Registro técnico de sondagem SNSA/SNIS e snippets PDF (reposicionado)
```

Para a futura camada **Gold / Analítica** (`KW-05`), recomenda-se manter os derivados analíticos em `data/kw-05/processed/` sem jamais alterar `data/kw-04/raw/`.

---

## 5. Contratos de Dados e Regras de Validação Obrigatórias

Todo pipeline que consumir as camadas acima deve aplicar e falhar explicitamente (*fail-fast*) diante das seguintes violações contratuais:

1. **Contrato Territorial (`mun_key`):**
   - `cod_ibge_7` deve ser string numérica exata de 7 dígitos pertencente ao conjunto oficial retornado por `IBGE 00601`.
   - `cod_ibge_6` deve ser obrigatoriamente `cod_ibge_7[:6]` (junção TabNet/SNIS), sendo proibido cruzamento por nome textual de município devido a acentuação e variações (`BELEM` vs `Belém`, `SANTA BARBARA DO PARA` vs `Santa Bárbara do Pará`).
   - Todo painel histórico deve carregar dois atributos booleanos explícitos: `in_rmb_vigente_ano` e `in_historico_7_pre2023`.
2. **Contrato Epidemiológico (`sih_a00_a09`):**
   - Origem obrigatória **`nrpa`** (`MUNIC_RES`, local de residência), **nunca `nipa`** (`MUNIC_MOV`), como variável de desfecho municipal.
   - `Ano_atendimento` / `Ano/mês_atendimento` obrigatório para cruzamento temporal; `Ano_processamento` usado apenas em auditoria de atraso.
   - Exclusão explícita dos meses finais sob atraso severo de processamento (comprovado: `2026/Set` caiu `-54,42%` e `2023/Dez` teve `46,34%` faturado no ano seguinte).
3. **Contrato Sanitário (`snis_sinisa`):**
   - Coluna obrigatória `sistema_fonte` (`SNIS` | `SINISA` | `CENSO_2022`).
   - **Proibição contratual:** nunca concatenar `IN056` (`SNIS`) com `IES0001` (`SINISA`) como série contínua homogênea (mudança de universo documentada no PDF oficial do SINISA).
4. **Contrato Climático (`inmet_rmb`):**
   - Conversão unificada de `-9999` e `""` para `NA`/`None`; conversão decimal `,` $\rightarrow$ `.`; normalização de `DATA (YYYY-MM-DD)`/`HORA (UTC)` (`2017–2018`) e `Data`/`Hora UTC` (`2019–2025`).
   - Regra de sanidade física (`hard flag`, sem exclusão silenciosa): temperatura do ar fora de `[15,0; 42,0] °C` em Belém/Castanhal gera flag de anomalia de sensor (ex.: bloco nas **linhas CSV `1682–1699`** de `inmet_A201_2020.csv` com `16` horas `< 15 °C`, atingindo `-2,3 °C` em `L1682` com `10,2 mm` de chuva e `-5,0 °C` em `L1691` com `0,2 mm` de chuva e umidade vazia).
   - Regra de completude: agregações mensais/anuais exigem `>= 80%` de horas válidas (bloqueando uso automático de `A202` em `2021` [`53,87%`], `2022` [`57,31%`] e `2023` [`78,96%`]).
5. **Contrato de Integridade e Política Híbrida (`metadata-manifest.json`):**
   - Nenhum dos `24` arquivos versionados no Git (`22` em `data/kw-04/raw/` + `2` sondas em `sources/kw-04/`) pode divergir em bytes ou `SHA-256` do manifesto; os `18` CSVs INMET fora do Git devem bater em `bytes` e `SHA-256` sempre que presentes em disco ou reidratados.
