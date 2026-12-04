# Especificações de Protótipos Conceituais de Alta Fidelidade (`4` Telas Prioritárias) — PD-03

> **Escopo e Restrições (PD-03 §5 e §8):** Estas especificações definem comportamento de alta fidelidade, *payloads* reais públicos (`SDC k >= 5`), transições de estado, *microcopy* dual e contratos de acessibilidade para orientar a futura arquitetura técnica e protótipos clicáveis — **sem implementar backend, sem escolher framework/banco e sem usar dados fictícios**. Todos os números abaixo correspondem exatamente aos arquivos versionados em `data/kw-08/processed/` e `data/kw-08/interim/`.

---

## 1. Arquitetura Comum aos Protótipos Prioritários

- **Estrutura compartilhada (`design-system-v1.md`):** `COMP-01` (Cabeçalho `3` grupos), `COMP-02` (Barra Persistente sempre visível no mobile — `HEUR-02`), `COMP-03` (Toggle Dual `Editorial Guiada / Analítica Completa`), `COMP-17` (Faixa Consolidada de Alertas — `HEUR-01`) e `COMP-04` (Ficha Universal `11` campos em gaveta `420px` no desktop, folha inferior no tablet e acordeão no mobile).
- **Regra de Dados:** nenhuma consulta de protótipo toca os `34` arquivos locais `Option C` (`git_tracked: false`); toda visualização consome exclusivamente agregados `*_public.*` e matrizes públicas manifestadas.

---

## 2. `PROTO-M1` — Visão Geral (`TELA-M1`)

### 2.1 Payload de Dados Públicos Reais (`RMB 8 municípios`)
- **Fonte:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_coverage_matrix.csv](../../data/kw-08/processed/kw08_coverage_matrix.csv), [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json), [kw08_5_strategy_summary_public.json](../../data/kw-08/processed/kw08_5_strategy_summary_public.json).
- **Valores exatos no estado padrão (`RMB Completa`):**
  - População `Censo 2022`: `2.370.545` hab. (`8` municípios; `Est. IBGE 2025`: `2.544.868` somando os `8` municípios).
  - Internações SUS `2025` (`12m`, residência): **`1.318` AIHs** (`<5` anos `52,73%`; `1.378` por local de atendimento).
  - Internações SUS `2026*` (`9m` parcial `RDPA2601..2609`, residência): **`930*` AIHs parciais** (`<5` anos `48,28%`; `1.003*` por local de atendimento).
  - Cobertura climática local `INMET`: **`2/8` municípios** (`Belém A201`, `Castanhal A202` = `63,12%` da população no Censo 2022; `36,88%` sem estação local).
  - Hidrologia `ANA/SNIRH`: **`Indisponível (Exercitado — HTTP 401/404/500)`**.

### 2.2 Diferença de Microcopy na Experiência Dual (`COMP-03`)
| Elemento | Modo `Editorial Guiada` | Modo `Analítica Completa` |
| :--- | :--- | :--- |
| **Quadro `COMP-10`** | *"O IARA reúne dados oficiais de 2017 a 2026* nos 8 municípios da Grande Belém. Já é possível mapear desigualdades de água/esgoto e fluxo hospitalar, mas ainda não é possível afirmar causa entre chuva e internação nem criar um ranking único."* | *"Base harmonizada `v2` (`8×10`, `n=8`). Reconciliação `SIH-RD` (`2.425 = 2.248 + 177`) e ruptura `SNIS -> SINISA` validadas; modelos `NB2-HAC` em Belém inconclusivos (`70/72 p >= 0,05`, `Ljung-Box lag 12 p = 0,0168`)."* |
| **Subtítulo KPI AIH** | *"Internações SUS aprovadas (não equivale a pessoas diferentes)"* | *"AIHs `CID-10 A00–A09` (`MUNIC_RES`), competências fechadas vs `2026*` (`9m`)"* |

### 2.3 Transições de Interação de Alta Fidelidade
| Gatilho | Condição | Estado Resultante & Feedback |
| :--- | :--- | :--- |
| Seleciona `Benevides` em `COMP-02` | Território = `1501501` | KPIs recalculam para Benevides; faixa `COMP-17` adiciona badge `"Sem prestador esgoto GM 2024 & Sem INMET local"`; `COMP-09` destaca polígono e foca item na lista acessível. |
| Clica `"Expandir avisos"` em `COMP-17` | Recolhido → Expandido | Abre detalhes de `IBGE 2023 nulo`, `2026* parcial` e `ANA omitida` com link direto `"Auditar em M7"`. |
| Clica `"Ver método (11)"` em KPI `AIH 2025` | Ficha fechada → Aberta (`COMP-04`) | Abre gaveta/acordeão com os `11` campos (`Fonte: DATASUS SIH-RD RDPA2501..2512`, `Unidade: AIH aprovada`, `Transformações: filtro MUNIC_RES RMB + A00–A09`). Foco vai para título da gaveta. |

### 2.4 Ficha Universal de `11` Campos Preenchida (`Cartão KPI AIH 2025 RMB`)
- `Fonte`: DATASUS SIH-RD (`RDPA2501..RDPA2512`) e TabNet/IBGE | `Período`: Jan–Dez `2025` (`12` competências) | `Território`: `8` municípios da RMB (`MUNIC_RES`) | `Unidade`: AIH aprovada SUS (não equivale a paciente único) | `Denominador`: Não aplicado na contagem absoluta (em taxas usa `IBGE Est. 2025` / `Censo 2022 <5`) | `Fórmula`: Soma direta de AIHs `DIAG_PRINC A00–A09` com residência RMB | `Cobertura`: `8/8` municípios (`RDPA` estadual) | `Dados ausentes`: `0` nulos neste agregado (`-4` hipótese interestadual fora de `RDPA`) | `Transformações`: Decomposto em `1.077` `DT_INTER=2025` + `241` tardias `2024`; preservada privacidade `SDC k >= 5` | `Versão`: `IARA Panel v2 / KW-08.6` | `Limitações`: `80,65%` é `A09` sindrômico; não mede incidência leve sem internação.

---

## 3. `PROTO-M2` — Inteligência Territorial (`TELA-M2`)

### 3.1 Payload de Dados Públicos Reais
- **Fonte:** [kw08_3_territorial_vulnerability_matrix.csv](../../data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv), [kw08_3_prioritization_scenarios.csv](../../data/kw-08/processed/kw08_3_prioritization_scenarios.csv), [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv).
- **Exemplos exatos na matriz inicial (`Censo 2022` `8/8` + `Cenários A–D`):**
  - **Cenário A (Déficit Sanitário `Censo 2022`, pesos `1/3, 1/3, 1/3`):** `1º Barcarena (0,9184)`, `2º Santa Izabel (0,6792)`, `3º Castanhal (0,6148)` ... `8º Belém`.
  - **Cenário B (Carga Relativa `AIH 2025`, `taxa_sus_dep` + `taxa_lt5`):** `1º Santa Izabel (0,8736)`, `2º Barcarena (0,8503)`, `3º Belém (0,8095)`.
  - **Cenário C (Volume Absoluto `2025`):** `1º Belém (1,0000)`, `2º Ananindeua (0,2788)`, `3º Castanhal (0,1818)`.
  - **Cenário D (Lacunas Informacionais e de Serviço):** `1º Benevides (1,0000)`, `1º Santa Bárbara (1,0000)`, `3º Santa Izabel (0,8333)`.
  - **Sensibilidade entre cenários:** `Belém` amplitude `7` (`1º` em C ↔ `8º` em A/D); `Benevides` amplitude `4` intra-A (`2º–6º`) e `6` entre `A–D`.

### 3.2 Transições Críticas e Guardrails (`PROTO-M2`)
| Gatilho | Condição | Estado Resultante & Guardrail |
| :--- | :--- | :--- |
| Alterna Fonte: `Censo 2022 (8/8)` → `SINISA 2024 (n=5)` | Sempre permitido | Mapa `COMP-13` aplica **hachura diagonal cinza** (`EST-05`) em `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` com texto `EXCLUIDO_IES0001_AUSENTE`; tabela reordena os `5` restantes mostrando **`Castanhal (1º)`**, `Marituba (2º)`, `Ananindeua (3º)`, `Barcarena (4º)`, `Belém (5º)`. Banner exibe botão `"Por que 3 saíram? Ver em M4"`. |
| Alterna Escala: `min-max` → `rank ordinal` | Em Cenário A | Atualiza `Benevides` mostrando variação intra-cenário (`4` posições), sem ocultar coluna de amplitude `min–max`. |
| Tenta exportar tabela multicenário (`COMP-16`) | Qualquer recorte | Inclui obrigatoriamente todas as `4` colunas `A–D` no arquivo + linha de nota *"Não representa ranking único universal (`n = 8`); `Barcarena vigencia_legal_inicio = 2023`"*. |

### 3.3 Adaptação por Breakpoint (`HEUR-03` + `HEUR-10`)
- **Desktop (`>= 1280px`):** `4` cartões de cenário em linha + mapa `COMP-13` ao lado da matriz completa `8 × 6`.
- **Mobile (`< 768px`):** No modo `Editorial Guiada`, exibe resumo comparativo `Top 3` de cada cenário (`A–D`) com botão `"Ver todos os 8 municípios"` que abre cartões empilhados por município contendo `A`, `B`, `C`, `D` e status `SINISA`.

---

## 4. `PROTO-M6` — Laboratório Científico (`TELA-M6`)

### 4.1 Payload de Dados Públicos Reais
- **Fonte:** [kw08_2_belem_lag_robustness_comparison.csv](../../data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv), [kw08_3_explanatory_modeling_diagnostics.csv](../../data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv), [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv), [kw08_2_sanitation_sensitivity_loo.csv](../../data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv).
- **Valores exatos:**
  - `58m` (`KW-05`) lag `0` original: `rho = 0,3480 (p = 0,0074)` → Ajustado resíduos `MBB rho = -0,0429 [-0,2794; 0,2002] p = 0,7746`; `OLS HAC -2,62% p = 0,6099`; `GLSAR(2) -5,05% p = 0,4173`; `p_Holm = 1,0`. Lags `1`, `2` e `3` permanecem exibidos juntos (`p_Holm` entre `0,3692` e `1,0`).
  - `64m` (`KW-08`) lag `0` `NB2 Dinâmico`: `IRR = 0,9638 [0,8927; 1,0405] p = 0,3447`, `Ljung-Box lag 6 p = 0,0671`, **`Ljung-Box lag 12 p = 0,0168`**.
  - Grade `72` especificações `NB2`: **`70/72 p >= 0,05`**, `IRR [0,9138; 1,1349]`; `2/72` isolados sem correção (`JANELA_POS2022_40M lag 1 p = 0,0005` e `SENS_SEM_TOP2_INFLUENTES lag 0 p = 0,0459`); influência máxima em **`2023-01` (`Cook D = 0,9326`, `hat = 0,4523`)**.
  - Bancada `LOO (n = 8)`: potência para `rho = 0,50` = **`22,1%`** (`n = 5 IES0001`: **`17,9%`**); `Censo Esgoto Ligado` vs `Taxa Bruta 2025` `rho = +0,2857` (oscila `[-0,0714; +0,4643]`); `Fossa Rudimentar` vs `SUS-Dep` `rho = +0,5952` (`[+0,3929; +0,7500]`), caindo para `+0,0476` na taxa `<5`.

### 4.2 Transições Críticas e Guardrails (`PROTO-M6`)
| Gatilho | Condição | Estado Resultante & Guardrail |
| :--- | :--- | :--- |
| Usuário entra com `territorio = Ananindeua` em `COMP-02` | `territorio != Belém` | Banner automático (`HEUR-04`) informa que a série temporal mensal modela **exclusivamente Belém (`A201`)** e mantém `Ananindeua` destacado na aba `LOO (n = 8)`. |
| Alterna janela `58m` ↔ `64m` | Bancada 1 | Atualiza simultaneamente todos os `4` lags (`0..3`) e `p_Holm`; proíbe ocultar lags não significativos. |
| Abre aba `Grade 72 NB2` | Padrão (`HEUR-13`) | Mostra primeiro painel-resumo (`70/72 nulos`, `Cook D 0,9326`, `Nickell-Hurwicz`, `Ljung-Box lag 12`) + tabela filtrável logo abaixo sem ranquear por menor `p-valor`. |
| Alterna para `Editorial Guiada` | Qualquer aba (`HEUR-11`) | Mantém cartão `"O que isso significa na prática: resultado inconclusivo (não prova causa nem ausência absoluta de efeito)"` acima dos gráficos com `IC95%`. |

---

## 5. `PROTO-M7` — Dados & Qualidade (`TELA-M7`)

### 5.1 Payload de Dados Públicos Reais
- **Fonte:** [kw08_coverage_matrix.csv](../../data/kw-08/processed/kw08_coverage_matrix.csv), [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv), [kw08_2_municipal_matrix_wide_metadata.json](../../data/kw-08/processed/kw08_2_municipal_matrix_wide_metadata.json), [kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json).
- **Valores exatos:**
  - Taxonomia `221` ausências: `112` `ausencia_estrutural` (`IBGE 2023`, `SINISA 2025–2026`, `ANA`), `63` `indisponibilidade_de_estacao` (`6/8` `INMET`), `44` `ausencia_de_declaracao` (`SNIS` + `3` `GM 2024 = Não`), `2` `falha_de_coleta` (`A201` `2022-06` e `2025-12`).
  - Zeros reais preservados: `9` células de `0` AIHs locais + `46` (`2025`) e `59` (`2026*`) registros `DIAS_PERM == 0`.
  - Matriz long (`640` linhas) vs wide (`80 × 31`): aviso explícito *"640 linhas = 8 municípios × 10 anos × 8 variáveis (NÃO 640 observações independentes)"*.
  - Manifesto `KW-08.6`: **`73` artefatos versionados públicos (`14.639.562` bytes)** vs **`34` arquivos locais/pesados sob `.gitignore` (`Option C`, `72.257.161` bytes)**; `30/30` conferências epidemiológicas públicas `CONFERIDO_EXATO`.

### 5.2 Transições Críticas e Guardrails (`PROTO-M7`)
| Gatilho | Condição | Estado Resultante & Guardrail |
| :--- | :--- | :--- |
| Usuário chega via deep-link de `M4 (Benevides)` | Origem registrada | Renderiza `COMP-18` no topo (`"← Voltar para Saneamento (Benevides)"`) e pré-filtra aba `Ausências` para `Benevides / GM 2024`. |
| Clica em célula `[0]` vs célula `[!]` na matriz | Qualquer aba | Tooltip/painel contrasta `Zero observado real (EST-03)` vs `Ausência estrutural oficial (EST-04)`. |
| Acessa aba `Downloads Públicos & Lab Local` | Camada Web | Exibe apenas artefatos `git_tracked: true` com tamanho e `SHA-256`; os `34` itens `Option C` aparecem em tabela separada não clicável com status `Restrito ao Lab Local (iara-hub)` e comando de reidratação/reprodução documentado. |

---

## 6. Integração com os Demais Módulos Especificados (`M3`, `M4`, `M5`, `M8`)

Os protótipos prioritários conectam-se diretamente às telas especificadas em [full-module-wireflows.md](full-module-wireflows.md) mantendo `COMP-02`, `COMP-03`, `COMP-17` e `COMP-18` sincronizados:
- `PROTO-M1` / `PROTO-M2` → abrem `TELA-M3`, `TELA-M4` e `TELA-M5` preservando o código `cod_ibge_7` selecionado e o modo editorial/analítico.
- `PROTO-M6` ↔ `TELA-M3` e `TELA-M5` → compartilham a série mensal `A201` + `AIH` de Belém e ligam lacunas diretamente ao filtro exato de `PROTO-M7`.
- `PROTO-M1/M2/M6/M7` ↔ `TELA-M8` → qualquer clique em `COMP-05` (selo epistêmico), `COMP-07` (glossário) ou link de protocolo em `COMP-04` direciona para a âncora exata em `M8` com `COMP-18` garantindo retorno em `1` clique.
