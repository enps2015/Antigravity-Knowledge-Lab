# Compatibilidade Territorial, Temporal e Sanitária — Missão KW-04 (Bloco 1 / Bloco 3)

Este documento reconcilia a evolução territorial da Região Metropolitana de Belém (RMB), os códigos IBGE de 6 e 7 dígitos, a compatibilidade entre regimes demográficos/sanitários (`IBGE`, `SNIS`, `SINISA`) e os requisitos temporais para integração com saúde e clima.

---

## 1. Reconciliação Territorial da RMB (`4` $\rightarrow$ `6` $\rightarrow$ `7` $\rightarrow$ `8` Municípios)

A API oficial do IBGE (`00601`, nível **`Exercitado`**) confirma **`8` municípios vigentes** em `2026`, enquanto a evolução legal estadual (`ADM-002`, nível **`Documentado`** da KW-03) estabelece quatro marcos:

| Código IBGE (7 dígitos) | Código SIH/SNIS (6 dígitos) | Município | Marco legal (fonte `Documentado`) | Vigência legal | No recorte histórico de `7` (pré-2023)? | Pop. Censo `2022` (`SIDRA 4714`) | Estação INMET oficial (`Exercitado`) |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| `1501402` | `150140` | Belém (sede) | LC Estadual nº `027/1995` | `1995+` | Sim | `1.303.403` | `A201` (Belém) |
| `1500800` | `150080` | Ananindeua | LC Estadual nº `027/1995` | `1995+` | Sim | `478.778` | Nenhuma |
| `1504422` | `150442` | Marituba | LC Estadual nº `027/1995` | `1995+` | Sim | `111.785` | Nenhuma |
| `1501501` | `150150` | Benevides | LC Estadual nº `027/1995` | `1995+` | Sim | `63.567` | Nenhuma |
| `1506351` | `150635` | Santa Bárbara do Pará | LC Estadual nº `072/2010` | `2010+` | Sim | `21.087` | Nenhuma |
| `1506500` | `150650` | Santa Izabel do Pará | LC Estadual nº `072/2010` | `2010+` | Sim | `73.019` | Nenhuma |
| `1502400` | `150240` | Castanhal | LC Estadual nº `076/2011` | `2011+` | Sim | `192.256` | `A202` (Castanhal) |
| `1501303` | `150130` | Barcarena | LC Estadual nº `164/2023` | `2023+` | **Não** | `126.650` | Nenhuma |

### Regras territoriais obrigatórias
1. **Não equivalência entre `7` e `8` municípios:** o histórico mencionado para o IARA (`63` registros = `7` municípios $\times$ `9` anos `2017–2025`) corresponde numericamente ao perímetro pré-2023 **sem Barcarena** (`1501303`), mas **não se deve assumir** automaticamente quais foram os 7 municípios sem o arquivo original.
2. **Coorte fixa vs. perímetro legal variável:** em qualquer análise longitudinal (`2017–2025`), é obrigatório distinguir a **coorte fixa de 8 municípios** (`72` linhas, acompanhando Barcarena retrospectivamente como controle geográfico contínuo) da **coorte de 7 municípios pré-2023** (`63` linhas). Nunca somar totais agregados da RMB mudando de 7 para 8 municípios em `2023` sem estratificação.
3. **Chaves `6` vs. `7` dígitos:** mapeamento determinístico `cod_ibge_6 = cod_ibge_7[:6]`, sem remoção de dígito verificador por aproximação nominal.

---

## 2. Ruptura Demográfica IBGE (`2021` $\rightarrow$ `2022` $\rightarrow$ `2024`)

Os dados empíricos extraídos de `SIDRA 6579` e `SIDRA 4714` demonstram duas incompatibilidades graves que inviabilizam o uso ingênuo da tabela `6579`:
1. **Anos ausentes em `SIDRA 6579`:** `2022` e `2023` simplesmente não existem na API `6579` para nenhum dos 8 municípios.
2. **Descontinuidade intercensitária (`2021` $\rightarrow$ `Censo 2022` $\rightarrow$ `2024`):** em comparação à estimativa `2021`, o Censo `2022` revisou fortemente para baixo **Marituba (`-17,69%`)**, **Belém (`-13,48%`)**, **Ananindeua (`-11,40%`)** e **Castanhal (`-6,52%`)**, enquanto **Santa Izabel do Pará (`+0,22%`)** praticamente manteve o nível (`+7,50%` até `2024`). Como resultado, calcular taxas brutas de internação concatenando `SIDRA 6579` (`2017–2021`), `SIDRA 4714` (`2022`) e `SIDRA 6579` (`2024–2025`) distorceria o denominador de 5 dos 8 municípios.

---

## 3. Auditoria de Comparabilidade `SNIS` $\leftrightarrow$ `SINISA` (Verificada em PDF Oficial)

A leitura direta via `pypdf` dos documentos oficiais publicados pelo Ministério das Cidades (`sinisa_indicadores_agua_2024_v2.pdf`, `sinisa_indicadores_esgoto_2024_v2.pdf` e respectivos glossários `2024`) atualiza e corrige o mapeamento provisório proveniente de buscas web na KW-03:

| Indicador SNIS (legado até ref. `2022`) | Código SINISA oficial verificado no PDF (`ref. 2023+`) | Fórmula oficial no SINISA | Diagnóstico de compatibilidade |
| :--- | :--- | :--- | :--- |
| **`IN055`** (Atend. total de água) | **`IAG0001`** | `[(GTA0001 + GTA0002) / DFE0001] × 100` | **Parcial:** alteração de denominador demográfico (`DFE0001` pós-Censo 2022). |
| **`IN023`** (Atend. urbano de água) | **`IAG0002`** | `(GTA0001 / DFE0002) × 100` | **Parcial:** padronização do recorte urbano (`DFE0002`). |
| **`IN049`** (Perdas na distribuição) | **`IAG2013`** | `[(GTA1001 + GTA1009 - GTA1207 - GTA1211 - GTA1203) / (GTA1001 + GTA1009)] × 100` | **Parcial:** conceito operacional preservado; sujeito a critérios do Projeto ACERTAR. |
| **`IN056`** (Atend. total de esgoto *nos municípios com água*) | **`IES0001`** (Atend. total *da população residente*) | `[(GTE0001 + GTE0002) / DFE0001] × 100` | **Incompatível sem recálculo:** mudança de universo explicitada no próprio nome do similar SNIS no PDF (`"referido aos municípios atendidos com água"`). **Proibida concatenação direta.** |
| **`IN046`** (Esgoto tratado ref. água consumida) | **`IES2003`** *(corrige `IES1008` da KW-03)* | `[(GTE1014 + GTE1013) / GTA1211] × 100` | **Parcial:** requer confirmação de elegibilidade e medição direta nas ETEs. |
| **`IN016`** (Índice de tratamento de esgoto) | **`IES2004`** *(corrige `IES1009` da KW-03)* | `[(GTE1014 + GTE1015 + GTE1013) / (GTE1002 + GTE1009)] × 100` | **Parcial:** inclui exportação/importação explícita de esgoto bruto (`GTE1013`, `GTE1015`). |

---

## 4. Compatibilidade Temporal entre Domínios (`Saneamento`, `Demografia`, `Saúde`, `Clima`)

- **Escala anual (`município × ano`):** única escala com suporte nativo simultâneo de `SNIS/SINISA`, `IBGE`, `SIH/SUS` e métricas anuais do `INMET`, mas limitada a **`N = 72`** (`8 × 9` anos `2017–2025`), com **lacuna pendente nos valores municipais de `SNIS/SINISA`** e **`2023` ausente no `SIDRA 6579`**.
- **Escala mensal (`município × mês`):** suportada apenas pelo cruzamento **`INMET` (`A201`/`A202`) $\leftrightarrow$ `SIH/SUS` (`Ano/mês_atendimento`)** (`N = 66` meses consolidados `Jan/2021–Jun/2026` por município após corte mínimo de `3` meses excluindo `Jul–Set/2026`, com sensibilidade `68` meses até `Ago/2026` sob ressalva de atraso), sendo **estritamente proibido mensalizar saneamento anual**. Além disso, a defasagem de processamento do SIH/SUS exige corte dos últimos `3–6` meses (comprovado pelos `46,34%` de atraso em `2023/Dez` e `-54,42%` em `2026/Set`).
- **Escala censitária transversal (`2022`):** plenamente compatível e completa nos `8/8` municípios entre `SIDRA 6803` (água), `SIDRA 6805` (esgoto), `SIDRA 4714` (população) e médias plurianuais `SIH/SUS` (`2021–2023`), mas com **`M = 8` observações transversais** (insuficiente para regressão multivariada transversal).
