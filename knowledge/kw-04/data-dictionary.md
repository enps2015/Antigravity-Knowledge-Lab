# Dicionário Empírico de Dados — Missão KW-04 (Bloco 2 / Bloco 3)

Este dicionário descreve exclusivamente variáveis, arquivos e códigos **efetivamente observados** nos snapshots oficiais em `data/kw-04/raw/` e nas tabelas derivadas em `data/kw-04/derived/`, registrando também as lacunas em relação ao formato histórico atribuído ao dataset ausente `data/iara/iara_municipios_rmb.csv`.

---

## 1. Chaves Canônicas de Integração

| Campo canônico | Tipo / Formato | Origem oficial | Regra de integridade |
| :--- | :--- | :--- | :--- |
| `cod_ibge_7` | `string` (7 dígitos, ex.: `"1501402"`) | IBGE Localidades `00601` / SIDRA | Chave primária municipal obrigatória para IBGE e SINISA. |
| `cod_ibge_6` | `string` (6 dígitos, ex.: `"150140"`) | `cod_ibge_7[:6]` | Chave obrigatória de junção com DATASUS TabNet (`nrpa`/`nipa`) e série SNIS. |
| `ano` | `int` (`2017..2026`) | Série temporal comum | Ano calendário (`Ano_atendimento` no SIH/SUS; ano-referência no IBGE/INMET). |
| `ano_mes` | `string` (`YYYY-MM`, ex.: `"2024-03"`) | DATASUS TabNet mensal / INMET | Chave exclusiva para análises climáticas $\leftrightarrow$ saúde; **proibido** inventar variação mensal para SNIS/SINISA/IBGE. |

---

## 2. Variáveis Observadas por Fonte Oficial

### 2.1 IBGE — Demografia e Saneamento Censitário (`ibge_rmb_00601.json`, `ibge_sidra_*.json`)

| Variável / Tabela | Tipo / Unidade | Cobertura temporal observada | Observações empíricas |
| :--- | :--- | :--- | :--- |
| `localidade.id` (`00601`) | `int/string` (7 dígitos) | Vigente (`2026`) | `8` municípios exatos da RMB. |
| `SIDRA 6579` var `9324` (`População residente estimada`) | `int` (pessoas) | `2017–2021`, `2024–2026` | **Faltam `2022` e `2023`**; salto estrutural pós-Censo 2022 (`2021` $\rightarrow$ `2024`: Marituba `-12,38%`, Belém `-7,16%`). |
| `SIDRA 4714` vars `93`, `6318`, `614` (`Censo 2022`) | `int` / `float` (`hab`, `km²`, `hab/km²`) | `2022` | Cobertura completa `8/8` municípios em `2022`. |
| `SIDRA 6803` vars `381`, `1000381` (`Água — Censo 2022`) | `int` (domicílios) / `float` (`%`) | `2022` | `18` categorias de abastecimento (`classificacao=1821`); `"-"` em subcategorias raras sem ocorrência. |
| `SIDRA 6805` vars `381`, `1000381` (`Esgoto — Censo 2022`) | `int` (domicílios) / `float` (`%`) | `2022` | `10` categorias (`classificacao=11558`), desde `Rede geral/pluvial` até `Fossa rudimentar` e `Rio, lago, córrego ou mar`. |
| `SIDRA 9514` var `93` (`Idade × Sexo — Censo 2022`) | `int` (pessoas) | `2022` | `21` grupos etários quinquenais (`0 a 4 anos` até `100 anos ou mais`) $\times$ `3` categorias de sexo (`Total`, `Homens`, `Mulheres`). |

### 2.2 DATASUS TabNet SIH/SUS (`datasus_tabnet_n{r,i}pa_*.csv`)

| Campo / Dimensão | Valores / Domínio observados | Unidade | Limitações e cuidados contratuais |
| :--- | :--- | :--- | :--- |
| `Município` (`nrpa.def`) | `"150080 ANANINDEUA"` ... `"150650 SANTA IZABEL DO PARA"` | `MUNIC_RES` (residência) | Representa residências hospitalizadas na rede SUS (AIHs aprovadas sem prorrogação de longa permanência). |
| `Município` (`nipa.def`) | Mesmos `8` códigos; Benevides e Santa Bárbara = `0` (`-`) | `MUNIC_MOV` (local de internação) | Reflete **oferta hospitalar**, não morbidade populacional local; impróprio como variável resposta municipal. |
| `Ano_atendimento` / `Ano/mês_atendimento` | `2016–2026` (`anual`), `2020/Out–2026/Set` (`mensal`) | AIHs aprovadas | Atraso de faturamento afeta competências recentes (`2026/Set` caiu `-54,42%` vs `2026/Ago`; `2023/Dez` teve `46,34%` processado em `2024+`). |
| `Lista_Morb__CID-10` (`1..6`) | `Cólera` (`58`), `Febres tifóide/paratifóide` (`30`), `Shiguelose` (`4`), `Amebíase` (`60`), `Diarréia e gastroenterite origem infecc presum` (`21.181`), `Outras doenças infecciosas intestinais` (`8.947`) | AIHs (`2016–Set/2026`, `N = 30.280`) | `A09` responde por **`69,95%`**; `A02, A04, A05, A07, A08` vêm agregadas em `"Outras"` (**`29,55%`**), impedindo isolar `A05` (intoxicação alimentar) ou etiologia viral vs. bacteriana no TabNet. |
| `Faixa_Etária_1` | `12` faixas (`Menor 1 ano`, `1 a 4 anos`, ..., `80 anos e mais`) | AIHs | `<5 anos` = `56,58%` na RMB (`74,46%` Belém vs `21,14%` Ananindeua); em `datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv` (recorte de **ano de processamento `2024`**, `N = 1.627` AIHs, distinto das `1.795` AIHs por ano de atendimento `2024`, diferença `-168` AIHs / `-9,36%`), `46,88%` das células (`45/96`) têm `< 5` casos e `21,88%` (`21/96`) são zero (`-`). |
| `Sexo` | `Masc` (`14.806`), `Fem` (`15.474`) | AIHs (`N = 30.280`) | `0` registros com sexo ignorado nas tabelas extraídas. |

### 2.3 SINISA / SNIS — Fórmulas Oficiais Verificadas em PDF (`sinisa_indicadores_*_2024_v2.pdf`)

| Código SINISA | Fórmula oficial extraída do PDF | Código SNIS similar oficial no PDF | Status de comparabilidade |
| :--- | :--- | :--- | :--- |
| **`IAG0001`** | `[(GTA0001 + GTA0002) / DFE0001] × 100` | `IN055` (*Índice de atendimento total de água*) | **Parcial:** novo denominador `DFE0001` (população residente pós-Censo 2022). |
| **`IAG0002`** | `(GTA0001 / DFE0002) × 100` | `IN023` (*Índice de atendimento urbano de água*) | **Parcial:** formalização estrita de recorte urbano (`DFE0002`). |
| **`IAG2013`** | `[(GTA1001 + GTA1009 - GTA1207 - GTA1211 - GTA1203) / (GTA1001 + GTA1009)] × 100` | `IN049` (*Índice de Perdas na Distribuição*) | **Parcial:** fórmula algébrica estruturalmente alinhada, sujeita a regras do Projeto ACERTAR. |
| **`IES0001`** | `[(GTE0001 + GTE0002) / DFE0001] × 100` | `IN056` (*referido aos municípios atendidos com água*) | **Ruptura de universo:** **proibido** concatenar diretamente `IN056` e `IES0001`. |
| **`IES2003`** | `[(GTE1014 + GTE1013) / GTA1211] × 100` | `IN046` (*Esgoto tratado referido à água consumida*) | **Parcial:** atenção — corrige atribuição secundária incorreta da KW-03 (`IES1008`). |
| **`IES2004`** | `[(GTE1014 + GTE1015 + GTE1013) / (GTE1002 + GTE1009)] × 100` | `IN016` (*Índice de Tratamento de Esgoto*) | **Parcial:** atenção — corrige atribuição secundária incorreta da KW-03 (`IES1009`). |

### 2.4 INMET — Séries Horárias e Catálogo (`inmet_estacoes_*.json`, `inmet_A201_*.csv`, `inmet_A202_*.csv`)

| Variável INMET (linha 9 do CSV) | Tipo / Unidade | Formato / Sentinelas de nulo | Cobertura medida (`2017–2025`) |
| :--- | :--- | :--- | :--- |
| `DATA (YYYY-MM-DD)` / `Data` | Data UTC | Mudou de `YYYY-MM-DD` (`2017–2018`) para `YYYY/MM/DD` (`2019–2025`) | `A201` (Belém): `91,27%–100,0%` anual; `A202` (Castanhal): **`53,87%` (`2021`), `57,31%` (`2022`), `78,96%` (`2023`)** e `96,95%–99,93%` nos demais anos |
| `HORA (UTC)` / `Hora UTC` | Hora UTC | Mudou de `HH:MM` (`2017–2018`) para `HHMM UTC` (`2019–2025`) | `8.760` horas/ano (`8.784` em `2020` e `2024`) |
| `PRECIPITAÇÃO TOTAL, HORÁRIO (mm)` | `float` (`mm`) | Vírgula decimal; `-9999` (`2017–2018`) ou `""` (`2019–2025`) | Máximo horário observado: `81,2 mm` (`A201`, `2020`) |
| `TEMPERATURA DO AR - BULBO SECO, HORARIA (°C)` | `float` (`°C`) | Vírgula decimal; `-9999` ou `""` | Artefato físico crítico em `A201/2020` nas **linhas CSV `1682–1699`** (`16` horas com `T < 15 °C`, além de `L1689–1690` vazias): `-2,3 °C` na linha `1682` (`2020-03-10 16:00 UTC`, precipitação `10,2 mm`, umidade vazia) e `-5,0 °C` na linha `1691` (`2020-03-11 01:00 UTC`, precipitação `0,2 mm`, umidade vazia); reduz média anual de `26,995 °C` (`n=8.397`) para `26,958 °C` (`n=8.413`, impacto `-0,037 °C`). |
| `UMIDADE RELATIVA DO AR, HORARIA (%)` | `float` (`%`) | Inteiro/decimal; `-9999` ou `""` | Vazia em `L1682` (`10,2 mm` de chuva) e em `L1689–1697`, `L1699` (incluindo `L1691` com `0,2 mm` e `-5,0 °C`) durante o episódio anômalo de `2020/03/10–11`. |

---

## 3. Lacunas em Relação ao Conceito Histórico do IARA (`63` linhas)

Como `data/iara/iara_municipios_rmb.csv` não foi encontrado, não existem metadados diretos dos nomes de colunas desse CSV específico. Para compatibilidade com o escopo científico do IARA Data Hub, os indicadores municipais anuais de saneamento (`SNIS 2017–2022` e `SINISA 2023–2024`) permanecem como **lacuna tabular pendente de extração na KW-05**, embora seus códigos, fórmulas oficiais e rupturas já estejam documentados e verificados acima.
