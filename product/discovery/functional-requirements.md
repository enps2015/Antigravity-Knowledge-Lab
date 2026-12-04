# Especificação Funcional dos Oito Módulos e Capacidades Transversais — IARA Data Hub

> **Governança e Princípio Orientador:** Este documento especifica requisitos funcionais independentes de tecnologia (sem escolha prematura de frameworks, bancos de dados ou provedores). Todos os indicadores, dependências e restrições baseiam-se estritamente nas evidências validadas e documentadas de **KW-04 a KW-08.6** ([kw08-final-closure-report.md](../../knowledge/kw-08/kw08-final-closure-report.md) e [kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md)).

---

## 1. Contrato Transversal de Transparência Metodológica (`RF-TR-01` a `RF-TR-11`)

Em conformidade com o princípio *"O IARA deve permitir explorar os dados e também compreender como cada resultado foi produzido"*, todo indicador, gráfico, mapa, tabela ou síntese estatística exibido na camada Web ou local deve disponibilizar, quando aplicável, uma **Ficha de Transparência Metodológica** contendo os `11` campos canônicos abaixo:

| ID | Campo Obrigatório | Definição Funcional e Conteúdo Exigido | Exemplo Real no IARA (`KW-08`) |
| :--- | :--- | :--- | :--- |
| **`RF-TR-01`** | **Fonte** | Órgão produtor, sistema oficial, identificador da tabela/arquivo de origem e link ou registro no manifesto | `DATASUS SIH-RD (RDPA2501..2609) / TabNet` |
| **`RF-TR-02`** | **Período** | Intervalo temporal exato, base temporal (`DT_INTER` vs `ANO_CMPT`, ano civil vs `9` competências) e marcador de ano incompleto | `2025 (12m completos)` vs `2026* (Jan–Set, parcial)` |
| **`RF-TR-03`** | **Território** | Abrangência geográfica exata (`RMB 8 municípios`, subamostra `n = 5`, ou município único `Belém`), código IBGE e regra de recorte (`RES` vs `MOV`) | `RMB (8 municípios; Santa Bárbara e Castanhal; Barcarena desde 2023 na lei estadual)` |
| **`RF-TR-04`** | **Unidade** | O que exatamente está sendo contado ou medido, com negativa explícita de confusão comum | `AIH aprovada SUS (não equivale a pessoa única)` |
| **`RF-TR-05`** | **Denominador** | Base populacional ou assistencial usada em taxas/proporções, indicando eventuais diferenças de ano-base | `População IBGE 2025` (ou `Pop. 0–4 anos Censo 2022` para taxa `<5`) |
| **`RF-TR-06`** | **Fórmula** | Expressão matemática explícita, pesos de cenário ou especificação do modelo estatístico | `(AIHs_res / Pop_est) * 100.000`; Cenário A pesos `(1/3, 1/3, 1/3)` |
| **`RF-TR-07`** | **Cobertura** | Completude espacial, temporal ou institucional observada e universo coberto | `INMET A201+A202: 2/8 municípios (63,12% da população RMB)` |
| **`RF-TR-08`** | **Dados ausentes** | Inventário dos valores nulos no recorte e sua categoria na taxonomia (`estrutural`, `declaração negativa`, `estação ausente`, `falha coleta`, `SDC`) | `IBGE 2023 ausente oficial; 3 municípios sem IES0001 (GM 2024)` |
| **`RF-TR-09`** | **Transformações** | Filtros aplicados, agregações, supressão `SDC k >= 5`, janela de maturação ou termos de controle em modelo | `Filtro DIAG_PRINC A00–A09; maturação >= 3m; reagrupamento Outros CID` |
| **`RF-TR-10`** | **Versão** | Identificador da versão do painel/protocolo, data de geração do snapshot e referência ao manifesto `SHA-256` | `IARA Panel v2 / KW-08.6` |
| **`RF-TR-11`** | **Limitações** | Restrições científicas obrigatórias, proibições de inferência e ressalvas de leitura aplicáveis ao resultado específico | `Não causal; não preditivo; A09 não comprova etiologia hídrica` |

---

## 2. Especificação Funcional dos Oito Módulos

### Módulo 1 (`M1`) — Visão Geral

- **Objetivo:** Oferecer porta de entrada clara, contextual e editorial sobre o recorte **Água, Saneamento & Saúde na Região Metropolitana de Belém (`2017–2026*`)**, conectando síntese territorial, panorama dos dados validados e alertas epistêmicos antes do aprofundamento técnico.
- **Usuários principais:** Todos os arquétipos primários (`ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04`).
- **Problemas atendidos:** `PROB-01`, `PROB-02`, `PROB-07`, `PROB-09`, `PROB-10`; Jobs `JTBD-05`, `JTBD-09`, `JTBD-12`, `JTBD-13`.
- **Funcionalidades:**
  - `RF-M1-01`: Apresentar sumário executivo da RMB (`8` municípios, `2,37M` hab. no Censo 2022, períodos cobertos `2017–2026*` e versão do conjunto publicado).
  - `RF-M1-02`: Exibir painel editorial de **"O que os dados permitem afirmar hoje"** vs **"O que não é possível concluir ainda"** com links diretos para os módulos originais.
  - `RF-M1-03`: Disponibilizar cartões de atalho contextual por objetivo de investigação (territórios, saúde, saneamento, clima, robustez estatística, qualidade e métodos).
  - `RF-M1-04`: Exibir seletor rápido de município da RMB (`8` municípios + visão consolidada RMB) persistido na navegação.
  - `RF-M1-05`: Apresentar avisos de regime e corte temporal no topo (ex.: `2026* parcial Jan–Set`, ausência `IBGE 2023`, `ANA/SNIRH indisponível`).
- **Entradas e saídas:**
  - *Entradas:* seleção de município ou visão geral RMB; modo de leitura (`editorial guiado` vs `técnico`).
  - *Saídas:* cartões-resumo com carimbo de versão, mapa/quadro contextual da RMB, lista de ressalvas globais e encaminhamento para os demais módulos.
- **Indicadores e visualizações:** População por município (`Censo 2022` e `Estimativas 2024–2026`), totais de AIHs `A00–A09` (`2017–2025` e `2026*`), síntese visual de cobertura de fontes (`IBGE`, `SNIS`, `SINISA`, `SIH-RD`, `INMET`, `ANA`), quadro de maturidade epistêmica (`4` níveis).
- **Interações:** Filtrar município foco; alternar camada editorial/técnica; abrir Ficha de Transparência (`11` campos) de qualquer cartão-resumo; navegar para módulo especializado preservando o território selecionado.
- **Dependências de dados:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_coverage_matrix.csv](../../data/kw-08/processed/kw08_coverage_matrix.csv), [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json), [kw08_5_strategy_summary_public.json](../../data/kw-08/processed/kw08_5_strategy_summary_public.json).
- **Critérios de aceitação:**
  - Nenhum cartão exibe soma de `2026*` misturada sem destaque visual a anos de `12` meses.
  - Todo número exibido possui acesso em `1` ação à Ficha de Transparência (`RF-TR-01..11`).
  - Nenhum dado individual ou célula `< 5` suprimida é carregada ou exposta na camada Web.
- **Limitações científicas:** Síntese introdutória não substitui leitura de sensibilidade (`M2`/`M6`); ausência de `ANA/SNIRH` e `INMET` em `6/8` municípios permanece sinalizada desde a capa.
- **Integração com outros módulos:** Orquestra entrada e preserva contexto territorial para `M2`, `M3`, `M4`, `M5`, `M6`, `M7` e `M8`.

---

### Módulo 2 (`M2`) — Inteligência Territorial

- **Objetivo:** Permitir comparar os `8` municípios da RMB segundo múltiplos critérios de vulnerabilidade sanitária, carga hospitalar, volume de demanda e lacuna informacional, demonstrando explicitamente como prioridades mudam conforme fonte e pesos.
- **Usuários principais:** `ARQ-02` (Gestores Públicos), `ARQ-01` (Pesquisadores), `ARQ-04` (Sociedade Civil/Jornalismo).
- **Problemas atendidos:** `PROB-01`, `PROB-03`, `PROB-09`; Jobs `JTBD-01`, `JTBD-02`, `JTBD-11`.
- **Funcionalidades:**
  - `RF-M2-01`: Comparar os `8` municípios nos **`4` cenários explícitos (`A`, `B`, `C`, `D`)** lado a lado ou por alternância controlada (sem colapsar em score único universal).
  - `RF-M2-02`: Exibir matriz de sensibilidade intra-cenário e entre-cenários (`kw08_4_territorial_sensitivity_matrix.csv`), mostrando amplitude de variação de posição (ex.: `Belém` `1º` a `8º`; `Benevides` varia `4` posições intra-Cenário `A`).
  - `RF-M2-03`: Alternar visão **`Censo 2022` (`n = 8`)** versus **subamostra `SINISA 2024` (`n = 5`)**, destacando automaticamente `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` como `EXCLUIDO_IES0001_AUSENTE`.
  - `RF-M2-04`: Exibir ficha comparativa de território individual (perfil demográfico, saneamento, AIHs `RES x MOV`, cobertura climática e perfil nos `4` cenários).
  - `RF-M2-05`: Permitir exportar quadro comparativo multicenário com pesos explícitos e nota de não-universalidade.
- **Entradas e saídas:**
  - *Entradas:* seleção de cenários (`A`, `B`, `C`, `D`), escolha de normalização de referência (`min-max`, `z-score`, `rank`), seleção de municípios para contraste.
  - *Saídas:* matriz multicenário, gráfico comparativo de perfis territoriais (equivalente conceitual a `fig10`), tabela de estabilidade de posições e ficha municipal exportável.
- **Indicadores e visualizações:** Escores normalizados `[0, 1]` nos Cenários `A` (Déficit Sanitário `Censo 2022`), `B` (Carga Relativa `AIH 2025` SUS-dependente e `<5` anos), `C` (Volume Absoluto `2025`), `D` (Lacunas Informacionais e de Serviço); variação `min–max` de posição por município; marcador de vigência legal (`7` pré-2023 vs `8` desde 2023 com inclusão de Barcarena no recorte legal).
- **Interações:** Comparar 2 ou mais municípios; alternar esquema de normalização/pesos pré-auditados; clicar em qualquer célula de lacuna para inspecionar causa em `M7`.
- **Dependências de dados:** [kw08_3_territorial_vulnerability_matrix.csv](../../data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv), [kw08_3_prioritization_scenarios.csv](../../data/kw-08/processed/kw08_3_prioritization_scenarios.csv), [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv), [rmb_territorio_reconciliacao.csv](../../data/kw-04/derived/rmb_territorio_reconciliacao.csv).
- **Critérios de aceitação:**
  - É vedado exibir um único ordenamento sem explicitar seu cenário (`A`, `B`, `C` ou `D`) e sem oferecer visualização da sensibilidade entre cenários.
  - Na visão `SINISA 2024`, os `3` municípios sem `IES0001` nunca recebem nota `0` nem são imputados; exibem o status `EXCLUIDO_IES0001_AUSENTE`.
  - Reconciliação legal `7` vs `8` municípios explicita `Barcarena (1501303)` com `vigencia_legal_inicio = 2023`.
- **Limitações científicas:** Análise ecológica transversal com `n = 8` (baixa potência estatística); `Censo 2022` reflete infraestrutura domiciliar de `2022`; Cenário `B` usa denominador `<5` anos do Censo `2022`.
- **Integração com outros módulos:** Recebe contexto de `M1`; aciona perfis detalhados em `M3` (Saúde), `M4` (Saneamento) e `M5` (Clima); puxa explicação de exclusões de `M7` e regras não-ranking de `M8`.

---

### Módulo 3 (`M3`) — Saúde (Vigilância Hospitalar `CID-10 A00–A09`)

- **Objetivo:** Apresentar a dinâmica temporal, geográfica e clínica das internações hospitalares aprovadas no SUS por doenças infecciosas intestinais (`CID-10 A00–A09`) na RMB com separação estrita de unidade (`AIH`), residência vs atendimento, maturação de faturamento e privacidade (`SDC k >= 5`).
- **Usuários principais:** `ARQ-01` (Pesquisadores), `ARQ-02` (Gestores de Saúde), `ARQ-03` (Estudantes), `ARQ-04` (Jornalistas/Sociedade).
- **Problemas atendidos:** `PROB-04`, `PROB-05`, `PROB-08`; Jobs `JTBD-06`, `JTBD-07`, `JTBD-15`.
- **Funcionalidades:**
  - `RF-M3-01`: Explorar série anual (`2017–2025` completo e `2026*` parcial marcado) e mensal (`2021-01..2026-09`, com marcação da janela consolidada até `2026-06` vs cauda de atraso `2026-07..09`).
  - `RF-M3-02`: Alternar explicitamente entre perspectiva de **Residência (`MUNIC_RES`)** e **Local de Atendimento (`MUNIC_MOV`)**, exibindo a ponte pública `2.425 = 2.248 (RES RMB) + 177 (não residentes atendidos na RMB)` e fluxos `2.204` intra-RMB vs `44` atendidos em outros municípios do Pará.
  - `RF-M3-03`: Exibir caracterização epidemiológica pública (`2025` e `2026*`) por faixa etária (`<1`, `1–4`, `<5`, `5+`), sexo, caráter de atendimento (`Urgência`), permanência (`DIAS_PERM`, preservando zeros observados `46` e `59`), óbitos intra-hospitalares (`MORTE == 1`) e valor aprovado SUS (`VAL_TOT`), respeitando estritamente `SDC k >= 5`.
  - `RF-M3-04`: Detalhar distribuição diagnóstica CID-10 pública (`A09`, `A08`, `A04` e reagrupado `Outros CID-10 específicos A00–A03, A05–A07`), com aviso de que `A09` (`80,65%` em `2025`; `76,77%` em `2026*`) é sindrômico e não comprova transmissão hídrica.
  - `RF-M3-05`: Permitir consulta às taxas anuais padronizadas (`bruta/100k`, `SUS-dependente/100k` via ANS e `<5 anos/100k`), deixando explícito o intervalo ausente `IBGE 2023`.
  - `RF-M3-06`: Exibir demonstrador de atraso de processamento (`DT_INTER` vs `ANO_CMPT`), incluindo os `188` casos de `2024` faturados em `2025` (`92,6%` até `lag = 3` meses).
- **Entradas e saídas:**
  - *Entradas:* município(s), perspectiva (`MUNIC_RES` / `MUNIC_MOV`), métrica (`contagem AIH` / `taxa 100k`), estrato (`todos` / `<5 anos` / subgrupos CID públicos), período (`2017–2025`, `2026*` separado, série mensal).
  - *Saídas:* séries temporais, gráficos de fluxo `RES x MOV`, tabela epidemiológica pública `SDC k >= 5`, fichas semânticas de distinção (`AIH != pessoa`, `MORTE != letalidade`).
- **Indicadores e visualizações:** Volume de AIHs `A00–A09`, razão `MUNIC_MOV / MUNIC_RES` (identificando concentração hospitalar em Belém `>1` vs evasão assistencial em Ananindeua/Marituba), taxas `100k`, distribuição etária e por subgrupo CID público (`fig03`, `fig04`, `fig09_..._public.svg`), mediana e média de `DIAS_PERM` e `VAL_TOT`, proporção de urgência (com `>99%` suprimido em `2026*` por SDC complementar `<5`).
- **Interações:** Alternar `RES` vs `MOV`; destacar ou ocultar `2026*` parcial; comparar perfis `2025` vs `2026*` (somente proporções/médias, bloqueando comparação de totais brutos `12m` vs `9m`); abrir Ficha de Transparência (`11` campos).
- **Dependências de dados:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_5_sih_epi_characterization_public.csv](../../data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv), [kw08_5_sih_cid10_subgroups_public.csv](../../data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv), [kw08_5_sih_rd_reconciliation_bridge_public.csv](../../data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv), [kw08_5_sih_2024_in_2025_lag_summary_public.csv](../../data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv), [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json). *Exclusão rígida:* artefatos individuais `Option C` e não suprimidos ficam apenas no laboratório local.
- **Critérios de aceitação:**
  - Nenhuma tabela ou gráfico web exibe células clínicas `< 5` nem percentuais com complementar `< 5` reconstruível.
  - Em `2026*`, toda exibição traz badge `Parcial (9 meses)` e trava de comparação direta contra totais anuais de `12` meses.
  - Taxa bruta `2023` no painel principal aparece como ausente (`IBGE 2023` nulo), nunca interpolada silenciosamente.
- **Limitações científicas:** Unidade `AIH aprovada` (não pessoa única); cobertura apenas SUS hospitalar em estabelecimentos do Pará (`RDPA`, com hipótese de `-4` AIHs interestaduais); predomínio de `A09` inespecífico; variação artificial em `Ananindeua` na série anual (`Var/Mean = 930,6`).
- **Integração com outros módulos:** Alimenta `M2` (Cenários B e C) e `M6` (desfecho de Belém); consulta `M7` para explicar `IBGE 2023`, `DIAS_PERM == 0` e regras SDC.

---

### Módulo 4 (`M4`) — Saneamento (`Censo 2022`, `SNIS` e `SINISA`)

- **Objetivo:** Permitir explorar a infraestrutura e cobertura de abastecimento de água e esgotamento sanitário na RMB respeitando a **separação estrutural de regimes** (`SNIS 2017–2022`, `Censo 2022` e `SINISA 2023–2024`) e as declarações negativas municipais.
- **Usuários principais:** `ARQ-02` (Gestores Públicos), `ARQ-01` (Pesquisadores), `ARQ-04` (Sociedade Civil/Jornalismo), `ARQ-03` (Estudantes).
- **Problemas atendidos:** `PROB-01`, `PROB-05`, `PROB-09`; Jobs `JTBD-02`, `JTBD-04`, `JTBD-08`, `JTBD-13`.
- **Funcionalidades:**
  - `RF-M4-01`: Visualizar linha do tempo de saneamento em **blocos visuais separados** (`SNIS 2017–2022` | ruptura metodológica | `SINISA 2023–2024`), impedindo linha contínua entre `IN056` e `IES0001`.
  - `RF-M4-02`: Exibir painel estrutural completo `8/8` do **`Censo IBGE 2022`** (% rede de água, % esgoto ligado à rede/pluvial/fossa ligada, % fossa rudimentar/outros déficits).
  - `RF-M4-03`: Consultar tabela oficial de correspondência **`De-Para SNIS <-> SINISA (ACERTAR)`** (`kw08_1_snis_sinisa_comparability_matrix.csv`), mostrando grau de equivalência (`parcialmente equivalente` para `IAG0001/IN055`, `não equivalente` para `IES0001/IN056`) e fórmulas oficiais.
  - `RF-M4-04`: Destacar explicitamente os **`3` municípios com declaração negativa `GM 2024`** (`Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará` sem `IES0001`), exibindo simultaneamente sua cobertura domiciliar real medida no `Censo 2022`.
  - `RF-M4-05`: Indicar ausência estrutural de publicações `SINISA 2025–2026`.
- **Entradas e saídas:**
  - *Entradas:* município(s), eixo (`Água` / `Esgoto` / `Comparabilidade`), regime/fonte (`Censo 2022` / `SNIS` / `SINISA`).
  - *Saídas:* gráficos de barras/séries com quebra visual de regime, ficha institucional por município (`prestador declarado = Sim/Não`), tabela de equivalência de fórmulas SNSA.
- **Indicadores e visualizações:** `SNIS` (`IN055`, `IN056`, `IN046`, `IN023`, `IN049`), `SINISA 2023–2024` (`IAG0001`, `IAG0002`, `IAG2013`, `IES0001`, `IES2003`, `IES2004`), `Censo 2022` (água em rede, esgoto ligado, fossa rudimentar), status de declaração `GM 2024`, diagrama conceitual equivalente à `fig02`.
- **Interações:** Alternar indicador de água vs esgoto; clicar em indicador `SINISA` para abrir fórmula literal e equivalente `SNIS`; contrastar município sem prestador formal (`GM 2024`) com dados domiciliares do `Censo 2022`.
- **Dependências de dados:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_1_snis_sinisa_comparability_matrix.csv](../../data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv), [sinisa_2024_rmb_consolidado.csv](../../data/kw-08/interim/sinisa_2024_rmb_consolidado.csv), [snis_sinisa_correspondencia_oficial.csv](../../data/kw-08/interim/snis_sinisa_correspondencia_oficial.csv).
- **Critérios de aceitação:**
  - Nenhuma visualização concatena `IN056` e `IES0001` em uma única série contínua sem marcação de ruptura.
  - Nenhum município com `IES0001` ausente em `2024` é plotado com valor `0%`.
  - Todo indicador `SINISA`/`SNIS` exibe seu denominador e fórmula oficial na Ficha de Transparência.
- **Limitações científicas:** Viés de seleção urbana histórica no `SNIS` (municípios menores sub-representados); ausência de medição de qualidade físico-química/microbiológica da água (ex.: coliformes, cloro residual) e intermitência no painel atual; `Censo 2022` é retrato estático de `2022`.
- **Integração com outros módulos:** Alimenta `M2` (Cenário `A` e subamostra `n = 5`) e `M6` (covariáveis ecológicas); envia explicações de `ausência_de_declaracao` para `M7` e regras `ACERTAR` para `M8`.

---

### Módulo 5 (`M5`) — Clima (e Monitoramento Ambiental)

- **Objetivo:** Disponibilizar as séries pluviométricas e térmicas observadas do `INMET` nas estações válidas da RMB (`Belém A201` e `Castanhal A202`), evidenciando rigorosamente a cobertura espacial limitada, completude horária e ausência atual da camada hidrológica (`ANA/SNIRH`).
- **Usuários principais:** `ARQ-01` (Pesquisadores), `ARQ-05` (Curadores), `ARQ-02` (Gestores), `ARQ-04` (Sociedade Civil).
- **Problemas atendidos:** `PROB-06`, `PROB-05`, `PROB-03`; Jobs `JTBD-03`, `JTBD-10`, `JTBD-16`.
- **Funcionalidades:**
  - `RF-M5-01`: Exibir mapa/quadro de cobertura real de estações meteorológicas na RMB: `Belém (A201)` e `Castanhal (A202)` como estações locais; os outros `6` municípios marcados explicitamente como **`Sem estação INMET local`**.
  - `RF-M5-02`: Exibir as `3` estações externas monitoradas como referência de distância (`A227 Soure 81 km`, `A213 Tomé-Açu 127 km`, `A236 Cametá 141 km`) com suas taxas reais de validade pluviométrica (`A227` e `A236` = `0,0%` em `2026`; `A213` = `99,95%`).
  - `RF-M5-03`: Visualizar série mensal de precipitação (`mm`) e completude horária (`>= 80%` threshold) para `A201` e `A202`, marcando meses reprovados (`2022-06` e `2025-12` em `A201`), `2026*` parcial (Jan–Out) e a anomalia térmica documentada de `A201/2020` (`linhas 1682–1699`, temperaturas espúrias `< 15 °C`).
  - `RF-M5-04`: Exibir cartão transparente de **Status Hidrológico (`ANA / SNIRH HydroWeb`)**: `Indisponível no ciclo atual (nível Exercitado; HTTP 401/404/500; variável omitida)`.
- **Entradas e saídas:**
  - *Entradas:* seleção de estação (`A201` / `A202` / vizinhas) ou município RMB; recorte anual/mensal.
  - *Saídas:* séries de precipitação observada, tabela de completude horária por ano/estação, alertas de anomalia e indisponibilidade hidrológica.
- **Indicadores e visualizações:** Precipitação mensal/anual (`mm`), % de completude horária (`A202`: `53,87%` em `2021`, `57,31%` em `2022`, `78,96%` em `2023`), % da população RMB coberta por estação local (`63,12%` vs `36,88%` descoberta), distância em `km` às estações vizinhas, registro de anomalia térmica `A201/2020`.
- **Interações:** Selecionar estação válida; tentar selecionar um dos `6` municípios sem estação e visualizar bloqueio explicativo com distância até a estação mais próxima; inspecionar `11` campos da Ficha de Transparência.
- **Dependências de dados:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [climate_completeness_a201_a202.csv](../../data/kw-04/derived/climate_completeness_a201_a202.csv), [inmet_pa_rmb_cobertura_distancias.csv](../../data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv), [ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json). *(CSVs horários completos permanecem sob `Option C` no laboratório local).*
- **Critérios de aceitação:**
  - É proibido atribuir valores numéricos climáticos aos `6` municípios sem estação por interpolação automática na interface.
  - Nenhum total parcial de `2026` (`Jan–Out`) pode ser comparado a totais fechados de `12` meses sem marcador `ano_incompleto`.
  - A seção hidrológica (`ANA`) aparece explicitamente como `Indisponível / Omitida` e nunca com gráficos fictícios.
- **Limitações científicas:** Cobertura pontual de apenas `2/8` municípios; `A202` possui baixa completude em `2021–2023`; ausência de dados de cota fluvial, maré e drenagem estuarina (`ANA/SNIRH` ausente), crítica para a dinâmica de Belém (`SCI-012`).
- **Integração com outros módulos:** Fornece a exposição climática validada (`A201`) para `M6` (Belém); reporta métricas de cobertura e falhas para `M7` e omissão hidrológica para `M8`.

---

### Módulo 6 (`M6`) — Laboratório Científico

- **Objetivo:** Expor de maneira interativa, auditável e honesta os estudos explicativos executados no IARA — separando o que é descritivo/exploratório do que é inconclusivo — sem permitir sobreajuste pós-hoc ou inferência causal/preditiva indevida.
- **Usuários principais:** `ARQ-01` (Pesquisadores), `ARQ-03` (Estudantes avançados/Educadores), `ARQ-02` (Gestores em leitura técnica).
- **Problemas atendidos:** `PROB-02`, `PROB-03`, `PROB-09`, `PROB-10`; Jobs `JTBD-03`, `JTBD-04`, `JTBD-09`.
- **Funcionalidades:**
  - `RF-M6-01`: Apresentar o **Desenho C (Série Mensal de Belém)** comparando visualmente a correlação bruta original (`58m`, `lag 0` `rho = 0,3480, p = 0,0074`) com a série estendida (`64m`) e os modelos ajustados (`MBB`, `OLS HAC`, `GLSAR(2)`, `NB2-HAC`, `NB2 Dinâmico`) ao longo de todos os **`4` lags (`0..3`)** com `p_Holm-Bonferroni`.
  - `RF-M6-02`: Exibir os **Diagnósticos de Dependência Temporal e Influência**: `ACF`/`PACF`, decomposição tendência + quebra pós-2022 + harmônicos (`R² = 0,5852`), testes `ADF`, `Ljung-Box` em **`lag 6` E `lag 12`** (`p = 0,0168` em `64m`), e `Distância de Cook` destacando **`2023-01` (`Cook D = 0,9326`)**.
  - `RF-M6-03`: Explorar a **Grade Completa das `72` Especificações `NB2`** (`9` cenários × `2` modelos × `4` lags), destacando `70/72` com `p >= 0,05`, os `2/72` isolados sem correção (`JANELA_POS2022_40M lag 1` e `SENS_SEM_TOP2_INFLUENTES lag 0`) e o risco de **viés de Nickell–Hurwicz**.
  - `RF-M6-04`: Exibir a **Bancada Ecológica Transversal (`n = 8` / `n = 5`)** com curva de potência estatística (`22,1%` para `rho = 0,50`) e variações **`Leave-One-Out (LOO)`** por taxa (`Bruta`, `SUS-Dep`, `<5 anos`).
  - `RF-M6-05`: Exibir explicitamente os **Desenhos Proibidos / Não Ajustados** (sem regressão multivariada transversal em `n = 8`; sem modelos climáticos nos `6` municípios sem estação; sem previsão de surtos).
- **Entradas e saídas:**
  - *Entradas:* seleção de série (`58m` vs `64m`), especificação (`Original` / `HAC` / `GLSAR(2)` / `NB2` / `NB2 Dinâmico`), sensibilidade (`com 2023` vs `sem 2023`, `harmônicos` vs `dummies`, `sem top-2 influentes`), escolha de par saneamento × taxa para `LOO`.
  - *Saídas:* gráficos diagnósticos equivalentes a `fig06`, `fig07`, `fig08`, `fig11`, tabela de todos os `4` lags com `IC95%` e `p_Holm`, grade filtrável das `72` especificações, síntese de status `Inconclusivo`.
- **Indicadores e visualizações:** `Spearman rho`, `IRR por +100 mm` + `IC95%`, `p_valor_hac`, `p_Holm`, `alpha` de superdispersão (`0,1220` / `0,1148`), razão de dispersão Poisson (`12,564`), `Ljung-Box` (`lag 6` e `lag 12`), `Cook D`, `hat`, poder estatístico simulado, intervalos `LOO`.
- **Interações:** Comparar especificação ingênua vs ajustada mantendo sempre os `4` lags visíveis simultaneamente; inspecionar impacto de remover `2023-01`; expandir Ficha de Transparência (`11` campos) de cada modelo.
- **Dependências de dados:** [kw08_2_belem_lag_robustness_comparison.csv](../../data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv), [kw08_2_sanitation_sensitivity_loo.csv](../../data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv), [kw08_3_explanatory_modeling_diagnostics.csv](../../data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv), [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv), [kw08_2_robustness_summary.json](../../data/kw-08/processed/kw08_2_robustness_summary.json), [kw08_5_validation_summary_public.json](../../data/kw-08/processed/kw08_5_validation_summary_public.json).
- **Critérios de aceitação:**
  - Nunca é possível exibir apenas um `lag` com `p < 0,05` isolado sem mostrar os outros `3` lags e o `p_Holm`.
  - Sempre que `NB2 Dinâmico` mostrar `Ljung-Box lag 6 p >= 0,05`, `Ljung-Box lag 12 p = 0,0168` deve aparecer junto com o aviso de que `p >= 0,05` em série curta é condição necessária, não suficiente.
  - Nenhum botão ou rótulo promete "previsão de surtos" ou "causa".
- **Limitações científicas:** Série mensal curta (`n = 40..64`), risco de viés de `Nickell-Hurwicz`, ausência de `ANA/SNIRH`, `A09` sindrômico inespecífico, poder transversal insuficiente (`n = 8`).
- **Integração com outros módulos:** Consome séries de `M3` (Belém) e `M5` (`A201`); envia classificações (`inconclusivo`, `não avaliável`) para `M8` e sinaliza lacunas bloqueantes para `M7`.

---

### Módulo 7 (`M7`) — Dados & Qualidade

- **Objetivo:** Tornar integralmente auditáveis a cobertura, as lacunas, os regimes de fontes, as reconciliações, os hashes de integridade e os controles de privacidade (`Option C` e `SDC k >= 5`) de todo o ecossistema IARA.
- **Usuários principais:** `ARQ-01` (Pesquisadores), `ARQ-05` (Curadores/Operadores), `ARQ-03` (Estudantes/Educadores), `ARQ-02` (Gestores).
- **Problemas atendidos:** `PROB-01`, `PROB-02`, `PROB-05`, `PROB-08`; Jobs `JTBD-05`, `JTBD-06`, `JTBD-14`, `JTBD-15`, `JTBD-16`.
- **Funcionalidades:**
  - `RF-M7-01`: Exibir a **Matriz de Cobertura Completa (`8` municípios × `10` anos × domínio)** distinguindo cobertura plena, parcial (`2026*`), ausente e excluída.
  - `RF-M7-02`: Apresentar o **Raio-X da Taxonomia de Dados Ausentes (`221` eventos)** separado claramente de **zeros observados reais** (`9` células de `0` AIHs locais e `46`/`59` ocorrências `DIAS_PERM == 0`), com regra explícita de não interpolação (`IBGE 2023`).
  - `RF-M7-03`: Disponibilizar o **Dicionário de Variáveis e Metadados** da matriz wide (`80 × 31`) e long (`640` linhas, explicando por que não são `640` observações independentes).
  - `RF-M7-04`: Exibir trilha de **Reconciliação SIH-RD e Lag de Faturamento** (ponte pública `2.425 = 2.248 + 177`, `30/30` conferências públicas `CONFERIDO_EXATO`).
  - `RF-M7-05`: Apresentar o **Painel de Governança `Option C` e Auditoria `SDC k >= 5`**, listando quais artefatos estão disponíveis para download público Web (`*_public.*`) e quais permanecem estritamente locais (`34` arquivos locais/pesados no `.gitignore`), além do log de supressões aplicadas (`KW-08.5` / `KW-08.6`).
  - `RF-M7-06`: Exibir registro de proveniência (`URL`, `SHA-256`, data de extração, comandos de reidratação) via manifesto público.
- **Entradas e saídas:**
  - *Entradas:* filtro por fonte (`IBGE`, `SNIS`, `SINISA`, `DATASUS`, `INMET`, `ANA`), município, ano ou tipo de ausência.
  - *Saídas:* mapa de calor de cobertura/lacunas, catálogo de downloads públicos seguros com `SHA-256`, log de controle de divulgação e tabelas de auditoria.
- **Indicadores e visualizações:** % de células ausentes por município/variável (`211` vazias na matriz long), distribuição das `4` categorias de ausência (`112` estruturais, `63` estação, `44` declaração, `2` falha coleta), status de `30/30` checks epidemiológicos públicos, contagem `73` versionados vs `34` locais `Option C`.
- **Interações:** Inspecionar motivo de qualquer lacuna clicada em `M1..M6`; baixar pacotes públicos aprovados (`CSV`/`JSON`) acompanhados de metadados; copiar comando de reprodução local para `iara-hub`.
- **Dependências de dados:** [kw08_coverage_matrix.csv](../../data/kw-08/processed/kw08_coverage_matrix.csv), [kw08_1_missing_data_audit.csv](../../data/kw-08/processed/kw08_1_missing_data_audit.csv), [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv), [kw08_2_municipal_analytical_matrix_wide.csv](../../data/kw-08/processed/kw08_2_municipal_analytical_matrix_wide.csv), [kw08_2_municipal_matrix_wide_metadata.json](../../data/kw-08/processed/kw08_2_municipal_matrix_wide_metadata.json), [kw08_5_epi_audit_check_public.csv](../../data/kw-08/processed/kw08_5_epi_audit_check_public.csv), [kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json).
- **Critérios de aceitação:**
  - Nenhum download na camada Web expõe arquivos listados em `LOCAL_ONLY_EXCLUSIONS` (`git_tracked: false`).
  - Zeros observados e células vazias usam códigos e representações visualmente incompatíveis com confusão.
  - Todos os artefatos públicos exibem tamanho e assinatura `SHA-256` idênticos ao manifesto ativo.
- **Limitações científicas:** Atualização cadastral depende da periodicidade dos órgãos externos (`IBGE`, `SNSA`, `DATASUS`, `INMET`, `ANA`); sem reidratação local dos `.dbc`/CSVs horários, a reconstrução integral do zero exige acesso à rede e às fontes oficiais.
- **Integração com outros módulos:** Serve como camada de diagnóstico e explicação para `M1..M6` e alimenta a separação "integridade de dados" em `M8`.

---

### Módulo 8 (`M8`) — Evidências & Métodos

- **Objetivo:** Consolidar o protocolo científico do IARA, a classificação epistêmica de 4 níveis (`Disponível`, `Documentado`, `Exercitado`, `Validado`), a separação entre **integridade de dados** e **evidência epidemiológica**, e a tradução metodológica clara para todos os públicos.
- **Usuários principais:** Todos os públicos (`ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04`, `ARQ-05`).
- **Problemas atendidos:** `PROB-02`, `PROB-03`, `PROB-09`, `PROB-10`; Jobs `JTBD-05`, `JTBD-09`, `JTBD-11`, `JTBD-12`, `JTBD-13`.
- **Funcionalidades:**
  - `RF-M8-01`: Exibir a **Matriz de Evidências Separada (`kw08_3_evidence_review_separated.csv`)**, diferenciando explicitamente eixos de **integridade de dados** (`robustos`), **estrutura descritiva** (`robusta`), **evidência epidemiológica** (`inconclusiva`) e **lacunas externas** (`não avaliável`).
  - `RF-M8-02`: Publicar o **Protocolo Científico (`4` Desenhos Permitidos vs Proibições Metodológicas)** de [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md) de forma navegável.
  - `RF-M8-03`: Oferecer **Glossário Epistêmico e Conceitual Interativo** (4 níveis de [AGENTS.md](../../AGENTS.md); `Fato` vs `Inferência` vs `Hipótese`; `AIH` vs pessoa; `DT_INTER` vs `ANO_CMPT`; `A09`; `SNIS` vs `SINISA`; `SDC k >= 5`; `Nickell-Hurwicz`; `Holm-Bonferroni`).
  - `RF-M8-04`: Disponibilizar **Gerador de Citação e Pacotes de Síntese Auditável** (exportação de resumo de método, limitações e referência bibliográfica/repositório para notas técnicas, aulas e reportagens).
  - `RF-M8-05`: Apresentar síntese da revisão de literatura prévia (`KW-03`: `20` estudos `SCI-001..020`) explicitando o contraste entre achados externos e os limites específicos da RMB estuarina.
- **Entradas e saídas:**
  - *Entradas:* busca por termo/conceito, filtro por tipo de evidência (`robusta` / `inconclusiva` / `não avaliável`) ou desenho de estudo (`A..D`), seleção de formato de síntese (`científico`, `gestão`, `didático/imprensa`).
  - *Saídas:* ficha do protocolo científico, tabela de evidências separadas, definições de glossário com exemplos reais do projeto e texto/pacote de citação rastreável.
- **Indicadores e visualizações:** Matriz de `8` eixos analíticos com classificação epistêmica, mapa dos `4` desenhos (`A` Ecológico, `B` Hospitalar `SIH-RD`, `C` Série Temporal Belém, `D` Vulnerabilidade Territorial), linha do tempo metodológica `KW-01..KW-08.7`.
- **Interações:** Saltar diretamente de qualquer alerta ou Ficha de Transparência (`11` campos) para o verbete exato em `M8`; filtrar evidências por maturidade; copiar citação metodológica.
- **Dependências de dados:** [kw08_2_evidence_matrix.csv](../../data/kw-08/processed/kw08_2_evidence_matrix.csv), [kw08_3_evidence_review_separated.csv](../../data/kw-08/processed/kw08_3_evidence_review_separated.csv), [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md), [kw-03-research-dossier.md](../../knowledge/kw-03-research-dossier.md), [AGENTS.md](../../AGENTS.md).
- **Critérios de aceitação:**
  - Toda afirmação científica apresentada no portal aponta para sua classificação exata na matriz de evidências.
  - A distinção entre achados de integridade de dados e evidência epidemiológica é explícita e verificável.
  - Nenhum termo técnico usado em `M1..M7` carece de definição correspondente em `M8`.
- **Limitações científicas:** Evidências literárias `KW-03` contêm estudos em bacias distintas da Amazônia estuarina (ex.: Rio Branco, Santarém), não transponíveis automaticamente à RMB sem validação local.
- **Integração com outros módulos:** É a espinha dorsal semântica e normativa de `M1..M7`, recebendo links de todas as Fichas de Transparência (`RF-TR-01..11`).

---

## 3. Capacidades Transversais: Administração & Operação (`RF-T-01` a `RF-T-08`)

A administração e operação sustentam o **modelo híbrido (Laboratório Local + Web)** sem expor operações destrutivas ou dados sensíveis ao público externo (`ARQ-05` como operador principal):

| ID | Capacidade Transversal | Escopo | Requisito Funcional |
| :--- | :--- | :--- | :--- |
| **`RF-T-01`** | **Orquestração e Diagnóstico Local (`iara-hub`)** | Local | Preservar e evoluir a capacidade operacional existente (`status`, `verify`, `run --dry-run`, `run`, `query`, `dashboard`) respeitando modo offline por padrão e preservação de snapshots históricos. |
| **`RF-T-02`** | **Portão Automático Pré-Publicação (`SDC + Option C`)** | Local → Web | Antes de gerar ou atualizar qualquer pacote destinado à camada Web, verificar automaticamente: (i) zero arquivos `git_tracked: false` (`LOCAL_ONLY_EXCLUSIONS`); (ii) zero células `< 5` ou reconstruíveis via percentuais/complementares; (iii) conformidade `SHA-256` contra o manifesto. Falha no portão bloqueia a publicação. |
| **`RF-T-03`** | **Versionamento e Imutabilidade de Snapshots** | Local + Web | Cada atualização publicada recebe identificador de versão explícito, timestamp UTC, hash de manifesto e registro de alterações (`changelog`) visível em `M7`/`M8`. |
| **`RF-T-04`** | **Sanitização e Privacidade de Artefatos** | Local + Web | Garantir ausência de identificadores de máquina, caminhos pessoais absolutos, credenciais ou identificadores individuais hospitalares (`N_AIH`, combinação `dt_inter + dt_saida`) em todos os pacotes publicados. |
| **`RF-T-05`** | **Gestão de Atualizações de Fontes Oficiais** | Local | Monitorar e incorporar novas competências (`SIH 2026` fechado, `SINISA 2025+`, possível credenciamento `ANA/SNIRH`) via comandos declarativos auditáveis e registro de proveniência (`ingestion-log.json`). |
| **`RF-T-06`** | **Gestão de Notas Editoriais e Limitações** | Local → Web | Permitir atualizar avisos contextuais e ressalvas científicas vinculadas a cada versão sem alterar dados históricos já consolidados. |
| **`RF-T-07`** | **Exportação Auditada Universal** | Web + Local | Todo download ou síntese exportada pela camada Web inclui automaticamente cabeçalho/metadado mínimo com `Fonte`, `Período`, `Unidade`, `Versão` e `Limitações` (prevenindo circulação de números fora de contexto). |
| **`RF-T-08`** | **Telemetria de Saúde Operacional (sem rastreamento invasivo)** | Adm/Op | Registrar status de integridade das execuções do pipeline, hashes e verificações de testes automatizados para auditoria contínua de reprodutibilidade. |
