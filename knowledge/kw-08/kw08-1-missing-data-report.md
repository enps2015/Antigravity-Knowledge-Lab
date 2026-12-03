# Relatório de Dados Ausentes e Auditoria de Vieses — KW-08.1

> **Base auditada:** [kw08_1_missing_data_audit.csv](../../data/kw-08/processed/kw08_1_missing_data_audit.csv) e [ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json), em conformidade com [AGENTS.md](../../AGENTS.md). Nenhuma lacuna foi preenchida por interpolação ou inferência silenciosa.

---

## 1. Inventário Estruturado de Lacunas na RMB (`2017–2026`)

| Domínio / Variável | Período Afetado | Abrangência Afetada | Natureza da Ausência | Risco de Viés e Regra de Mitigação |
| :--- | :--- | :---: | :--- | :--- |
| **IBGE População** (`populacao`) | `2023` | `8/8` municípios | **Estrutural oficial:** IBGE não publicou `Estimativas_2023` em razão do Censo 2022 (`Estimativas_2023/` inexistente no FTP). | Interpolar `2023` entre `2022` e `2024` mascararia a revisão da base censitária. **Regra:** manter `2023` nulo; para taxas de 2023 usar Censo 2022 apenas em análises explícitas de sensibilidade. |
| **SNIS Água/Esgoto** (`IN055`, `IN056`, `IN046`) | `2017–2022` | `4/8` a `6/8` municípios variando por ano (ex.: Benevides, Sta Bárbara, Sta Izabel, Barcarena) | **Não resposta / formulário simplificado** no SNIS histórico (`SNIS_AUSENTE_MUNICIPIO` ou `SNIS_SIMPLIFICADA`). | Municípios menores ou sem autarquia/prestador regional concentram ausência; correlações no SNIS têm viés de seleção urbana (`Belém`, `Ananindeua`, `Marituba`, `Castanhal`). |
| **SINISA Esgoto** (`IES0001`, `IES2003`) | `2023` e `2024` | `3/8` municípios (`Benevides`, `Santa Bárbara`, `Santa Izabel`) | **Declaração negativa institucional:** na aba `Detalhamento Prestadores Serv` de `GM 2024`, os 3 declararam `Existe a prestação do serviço no município? = Não`. | **Proibido imputar `0%`** automaticamente, pois Censo 2022 mostra presença domiciliar de soluções (`rede/fossa ligada` e `fossas rudimentares`). |
| **SINISA Série Completa** | `2025` e `2026` | `8/8` municípios | **Publicação futura:** SINISA 2025 divulgou ano-ref `2024`; bases `2025` e `2026` ainda não existem. | Evitar projetar `2024` para `2025–2026` como dado observado em painéis longitudinais. |
| **DATASUS SIH-RD** (`internacoes_*`) | `2026` (parcial) | `8/8` municípios | **Ano em curso (`RDPA2601..2609`):** `9` competências disponíveis; soma `2026-10..12` indisponível e faturamentos tardios de `DT_INTER 2026` ainda podem entrar após `2026-09`. | **Proibido comparar totais de `2026` (`9m`) com anos de `12m`** sem normalização por competências/meses e sinalização `ano_incompleto=True`. Adicionalmente, `RDPA` restringe-se a estabelecimentos no Pará (hipótese dos `-4` casos de Belém em 2025). |
| **INMET Precipitação** (`precipitacao`) | `2017–2026` (e `2026` Jan–Out parcial) | `6/8` municípios sem estação; `A201`/`A202` com falhas horárias pontuais | **Cobertura espacial restrita:** apenas Belém (`A201`) e Castanhal (`A202`) têm estação INMET oficial no território. Entre as 3 externas mais próximas (`A227` Soure, `A213` Tomé-Açu, `A236` Cametá), apenas `A213` (`127 km`) operou com `>99%` em `2025–2026`. | **Proibido extrapolar `A201`/`A202` para os outros 6 municípios** ou tratar Jan–Out `2026` (`3.263,2 mm` em `A201`) como total anual de `12` meses. |
| **ANA / SNIRH HydroWeb** (`ana_hidrologia_vazao_cota`) | `2017–2026` | `8/8` municípios | **Bloqueio de acesso automatizado sem credenciais:** APIs REST retornaram `HTTP 401`, CKAN `HTTP 404` e `ServiceANA.asmx/HidroInventario` `HTTP 500` (`Missing parameter: nmMunicipio`). | Variável hidrológica (cotas de rios/marés e vazão) ausente do painel v2; deve constar como **variável omitida** nas limitações de qualquer modelo futuro. |

---

## 2. Recomendações Metodológicas para a Fase Analítica Seguinte

1. **Separar regimes antes de modelar:** qualquer análise multivariada pós-KW-08.1 deve modelar `SNIS (2017–2022)` e `SINISA (2023–2024)` separadamente ou utilizar o **Censo 2022** como covariável estrutural transversal com cobertura `8/8`.
2. **Alinhamento temporal no SIH:** séries mensais baseadas em `.dbc` devem agrupar eventos por **`DT_INTER`** (com janela de maturação mínima de `3` meses após o mês de referência, dado que `92,6%` das AIHs tardias de Belém `2024->2025` fecharam até `lag = 3` meses).
3. **Resolução futura de lacunas externas:** (a) credenciamento formal no SNIRH/ANA ou parametrização SOAP validada pelo WSDL para séries fluviométricas; (b) obtenção dos arquivos `RD*.dbc` nacionais caso se deseje auditar evasão interestadual de residentes de Belém (`-4` AIHs em 2025).
