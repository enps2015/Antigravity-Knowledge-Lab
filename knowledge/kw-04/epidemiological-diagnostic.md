# Diagnóstico Epidemiológico Empírico (CID-10 `A00–A09`) — Missão KW-04 (Bloco 4)

Este relatório avalia empiricamente os registros hospitalares do **SIH/SUS (DATASUS TabNet)** para os `8` municípios da Região Metropolitana de Belém (`2016–Set/2026`, foco principal `2017–2025`), testando os pressupostos epidemiológicos definidos no plano da KW-04.

> **Regra epistemológica inviolável:** todos os dados abaixo representam **Autorizações de Internação Hospitalar (AIHs) aprovadas na rede SUS** (excluindo AIHs de prorrogação de longa permanência na métrica `Internações`, mas **incluindo reinternações e transferências**, conforme `datasus_nota_tecnica_sih_2008.pdf`, pág. 3). **Internação hospitalar não equivale a incidência populacional.**

---

## 1. Distribuição por Subgrupos CID-10 (`A00–A09`) e Ressalva de Veiculação Hídrica

No recorte completo extraído do TabNet `nrpa.def` (`2016–Set/2026`, `N = 30.280` AIHs na RMB; `28.982` em `2017–2025`):

| Categoria `Lista_Morb__CID-10` (TabNet) | Códigos CID-10 correspondentes | AIHs (`2016–Set/2026`) | Participação (%) | Implicação metodológica |
| :--- | :--- | :---: | :---: | :--- |
| `Diarréia e gastroenterite origem infecc presum` | `A09` | `21.181` | **`69,95%`** | Categoria residual inespecífica dominante; mistura etiologias virais, bacterianas e parasitárias. |
| `Outras doenças infecciosas intestinais` | `A02`, `A04`, `A05`, `A07`, `A08` (agregados) | `8.947` | **`29,55%`** | **Limitação crítica do TabNet:** agrega **intoxicações alimentares bacterianas (`A05`)** e infecções hospitalares (`A04.7` *C. difficile*) junto a protozoários/vírus, impedindo tratar todo `A00–A09` automaticamente como doença de transmissão hídrica. |
| `Amebíase` | `A06` | `60` | `0,20%` | Veiculação hídrica/alimentar específica. |
| `Cólera` | `A00` | `58` | `0,19%` | Nota: `58` AIHs codificadas como `A00` em `2017–2026` requerem auditoria nos microdados (`SIH-RD`) contra possível erro de codificação ou casos suspeitos/notificados no SINAN, dada ausência de circulação epidêmica confirmada recente no país. |
| `Febres tifóide e paratifóide` | `A01` | `30` | `0,10%` | Endêmica na Amazônia; sub-representada no SIH/SUS frente à vigilância. |
| `Shiguelose` | `A03` | `4` | `0,01%` | Rara em internação codificada especificamente. |
| **Total RMB (`A00–A09`)** | **`A00–A09`** | **`30.280`** | **`100,00%`** | Necessária cautela ao interpretar `A00–A09` como marcador puro de água/esgoto sem sensibilidade. |

---

## 2. Residência (`nrpa`) vs. Local de Internação (`nipa`) — Viés Hospitalocêntrico

A comparação direta entre `datasus_tabnet_nrpa_a00_a09_anual.csv` (`MUNIC_RES`) e `nipa` (`MUNIC_MOV`) no período completo `2017–2025` comprova a necessidade absoluta de filtrar por **residência (`nrpa`)**:

| Município | Internações por Residência (`nrpa`, `2017–2025`) | Internações por Local (`nipa`, `2017–2025`) | Razão `Local / Residência` | Achado empírico |
| :--- | :---: | :---: | :---: | :--- |
| **Benevides** | `185` | **`0`** | `0,000` | **100% dos residentes** internados fora do município; usar `nipa` zeraria falsamente o desfecho. |
| **Santa Bárbara do Pará** | `38` | **`0`** | `0,000` | Sem internações registradas localmente no SUS para `A00–A09`. |
| **Ananindeua** | `7.487` | `8.488` | **`1,134`** | Receptor líquido de internações de municípios vizinhos (`+13,4%`). |
| **Castanhal** | `1.491` | `1.790` | **`1,201`** | Polo regional receptor (`+20,1%` acima dos residentes). |
| **Belém** | `17.409` | `17.030` | `0,978` | Leve déficit líquido dentro da RMB no recorte `2017–2025` (residentes também internados em Ananindeua/outros polos). |
| **Marituba** | `988` | `919` | `0,930` | Evasão parcial de residentes (`-7,0%`). |
| **Barcarena** | `743` | `719` | `0,968` | Quase equilibrado (`-3,2%`). |
| **Santa Izabel do Pará** | `641` | `610` | `0,952` | Leve evasão líquida (`-4,8%`). |

---

## 3. Estrutura Etária, Sexo e Estabilidade de Taxas

- **Disponibilidade demográfica no SIH/SUS:** sexo (`14.806` masculino / `48,9%`; `15.474` feminino / `51,1%`; `0` ignorado) e idade (`12` faixas na `Faixa_Etária_1`, `0` ignorado) estão **100% disponíveis**.
- **Concentração infantil heterogênea:** menores de 5 anos (`<1` + `1–4` anos) correspondem a **`56,58%`** das AIHs da RMB (`17.132 / 30.280`), mas com forte contraste interno: **`74,46%` em Belém** contra **`21,14%` em Ananindeua** (indicando diferenças etárias de perfil assistencial/hospitalar que exigem análise estratificada por `<5 anos` vs. `>=5 anos`).
- **Inviabilidade de padronização direta em `12` faixas etárias anuais:** na tabela `datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv` (construída sobre os arquivos de **ano de processamento `2024`**, `N = 1.627` AIHs, distinto do recorte por **ano de atendimento `2024`**, que soma `1.795` AIHs — diferença de `-168` AIHs / `-9,36%` por competências tardias processadas em `2025+`; `8 municípios × 12 faixas = 96 células`), **`45/96` células (`46,88%`) possuem contagem `< 5`** e **`21/96` (`21,88%`) são exatamente zero (`0`)** — em Santa Bárbara do Pará (`n=2` no processamento `2024`), `10` das `12` faixas estão zeradas. Mesmo considerando as `168` AIHs adicionais de atendimento `2024`, a esparsidade nas faixas específicas inviabiliza taxas padronizadas diretas em 12 faixas anuais; **alternativa viável:** taxas específicas para **`<5 anos` vs. `>=5 anos`** ou **padronização indireta (`SIR`)** apenas com denominadores IBGE pós-Censo reconciliados.

---

## 4. Concentração de Zeros, Sobredispersão e Quebras Estruturais

1. **Concentração de zeros na escala mensal consolidada (janela com corte de `3` meses de atraso: `66` meses `Jan/2021–Jun/2026`, excluindo `Jul–Set/2026`):**
   - **Santa Bárbara do Pará:** **`86,36%` de meses com zero (`57/66`)**, média = `0,18` AIHs/mês (máx. = `3`). *(Na janela de sensibilidade até `Ago/2026` [`68` meses]: `85,29%` [`58/68`], mantendo alerta de atraso em `Jul–Ago/2026`.)*
   - **Benevides:** **`53,03%` de meses com zero (`35/66`)**, média = `0,80` AIHs/mês (máx. = `4`). *(Sensibilidade `68` meses: `54,41%` [`37/68`].)*
   - **Marituba / Santa Izabel:** `4,55%` zeros (`3/66` cada); **Barcarena:** `1,52%` (`1/66`); **Belém, Ananindeua e Castanhal:** `0,0%` zeros.
2. **Sobredispersão severa vs. Poisson simples:** na série anual `2017–2025`, a razão $\text{Var}/\text{Média}$ atinge **`930,60` em Ananindeua**, **`459,32` em Belém**, **`71,21` em Marituba** e **`2,47` a `15,58`** nos demais municípios. Na série mensal consolidada (`66` meses `Jan/2021–Jun/2026`), $\text{Var}/\text{Média}$ permanece elevada (**`39,00` em Belém**, **`5,95` em Santa Izabel**, **`2,63` em Marituba**, **`2,54` em Castanhal**, **`2,45` em Ananindeua**, **`1,64` em Barcarena**, `1,51` em Santa Bárbara e `1,31` em Benevides; na sensibilidade `68` meses: `38,01` em Belém, `5,78` em Santa Izabel, `2,80` em Castanhal). **Conclusão:** modelos **Poisson equidispersos são inadequados**; exige-se **Binomial Negativa** (ou Quasi-Poisson / Zero-Inflated para séries mensais de municípios pequenos).
3. **Quebra estrutural não climática (`2020–2021`):** Ananindeua caiu de `2.032` (`2019`) e `1.040` (`2020`) para **`139` (`2021`)**, `86` (`2022`) e `126–156` (`2023–2025`), coincidindo com a queda estadual na categoria `"Outras doenças infecciosas intestinais"` (`2.057` $\rightarrow$ `259` na RMB). Atribuir essa queda de `-93%` a saneamento ou chuva configuraria erro analítico grave caso o choque pandêmico/codificação hospitalar não seja controlado e investigado.

---

## 5. Variáveis Confundidoras Críticas Não Cobertas no Painel Bruto Atual

Para qualquer análise associativa além da descrição exploratória na **KW-05**, quatro confundidores estruturais precisam ser explicitamente tratados ou coletados:
1. **Saúde suplementar / rede privada (ANS):** o SIH/SUS registra apenas internações financiadas pelo SUS; variações municipais ou temporais na cobertura de planos privados (mais alta em Belém e Ananindeua do que em Santa Bárbara ou Barcarena) alteram a fração da população em risco de internação no SUS.
2. **Vacinação contra rotavírus (`2006+`):** alteração secular pós-introdução vacinal modifica o componente viral das hospitalizações infantis (`<5 anos`) e interage com sazonalidade (conforme documentado na KW-03).
3. **Renda e condições socioeconômicas domiciliares (IBGE Censo/CadÚnico):** pobreza, densidade intradomiciliar e escolaridade confundem simultaneamente o acesso a saneamento e a gravidade/hospitalização por diarreia aguda.
4. **Choque assistencial `COVID-19` (`2020–2022`):** alteração abrupta de busca hospitalar, triagem e codificação observada empiricamente na queda de Ananindeua (`-93,16%`) e Belém.
