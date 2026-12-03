# Protocolo Científico Consolidado do IARA Data Hub (KW-08.4)

> **Status de Governança:** Documento normativo de protocolo metodológico do laboratório, alinhado à taxonomia epistêmica de 4 níveis (**Disponível**, **Documentado**, **Exercitado**, **Validado**) em [AGENTS.md](../../AGENTS.md). Este protocolo delimita estritamente os desenhos de pesquisa permitidos sobre a base atual (`IARA v2`, `2017–2026`).

---

## 1. Separação Explícita dos Quatro Desenhos do Programa

| Desenho | Escala e Unidade de Análise | Pergunta Central | Inferência Permitida | Proibição Metodológica |
| :--- | :--- | :--- | :--- | :--- |
| **A. Estudo Ecológico Municipal** | `8` municípios × `10` anos (`2017–2026*`, painel agregado) | Como evoluem saneamento, demografia e AIHs por município e quais lacunas existem? | Descrição longitudinal e vigilância de regimes (`SNIS` vs `SINISA`) | **Proibido** inferir causalidade ou ajustar regressões transversais multivariadas com `n = 8`. |
| **B. Caracterização Hospitalar SIH-RD** | `AIH` aprovada individual anonimizada (`2.248` RMB res.; `2.425` `interim`) | Qual o perfil clínico, etário, financeiro e de fluxo (`MUNIC_RES` vs `MUNIC_MOV`)? | Perfil assistencial, gravidade, custos SIH e estratificação CID-10 `A00–A09` | **Proibido** tratar AIH como pessoa única/incidência ou `MORTE` em AIH como letalidade populacional. |
| **C. Série Temporal Explicativa de Belém** | Município-mês (`n = 58..66` meses `2021-01..2026-06`, `INMET A201`) | Variações mensais de chuva explicam variações nas AIHs após controles temporais? | Associação temporal agregada intra-Belém com offsets e erros HAC | **Proibido** extrapolar para os `6` municípios sem estação INMET ou treinar previsão sem validação externa. |
| **D. Análise de Vulnerabilidade Territorial** | `8` municípios (indicadores transversais e de cobertura `2017–2026`) | Como variam prioridades conforme critérios sanitários, relativos, absolutos ou de lacuna? | Priorização multicenário transparente com sensibilidade de pesos/escalas | **Proibido** construir ranking único absoluto de risco ou imputar `IES0001` ausente. |

---

## 2. Componentes Normativos do Protocolo

1. **Perguntas de pesquisa:**
   - **Q1 (Série Belém/Castanhal):** Variações de precipitação mensal em estações INMET locais válidas (`A201`, `A202`, completude `>= 80%`) explicam variações nas AIHs `A00–A09` (e `A09` `<5` anos) além da tendência, quebra `2022/2023`, sazonalidade anual e dinâmica autorregressiva?
   - **Q2 (Assistencial SIH-RD):** Qual o impacto do fluxo inter-municipal (`MUNIC_RES` vs `MUNIC_MOV`), da sazonalidade de faturamento (`DT_INTER` vs `ANO_CMPT`, defasagem até `3` meses) e do perfil etário/CID-10 na carga hospitalar da RMB?
   - **Q3 (Territorial multicritério):** Quais municípios concentram simultaneamente déficit sanitário (`Censo 2022`), alta carga relativa (`2025`) ou cegueira informacional (`INMET`/`IES0001`)?
2. **População-alvo e unidade de análise:** População residente nos `8` municípios da Região Metropolitana de Belém (`Belém`, `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`, `Castanhal`, `Barcarena`), estratificada conforme tabela da Seção 1 (`município-ano`, `município-mês` ou registro `AIH`).
3. **Desfechos:**
   - Contagem mensal/anual de AIHs aprovadas `DIAG_PRINC A00–A09` por município de residência e data de internação (`DT_INTER`, janela mínima de maturação `>= 3` meses), mais subanálises para `A09` e `<5` anos.
   - Desfechos assistenciais por AIH: permanência (`DIAS_PERM`), caráter (`CAR_INT`), óbito registrado na AIH (`MORTE`) e repasse SIH aprovado (`VAL_TOT`).
4. **Exposições:** Precipitação observada localmente (`A201`/`A202`, lags `0..3` meses), cobertura censitária de saneamento (`Censo 2022`, `8/8` completo) e indicadores institucionais separados por regime (`SNIS 2017–2022` vs `SINISA 2023–2024`). Hidrologia fluvial (`ANA`) permanece omitida até obtenção credenciada.
5. **Variáveis de controle:** Índice temporal (`t_idx`), degrau pós-2022, harmônicos sazonais (`k = 1` ou `k = 1,2`), componente dinâmico `log(AIH_{t-1})` (quando diagnosticado), `offset = log(pop_ibge / 100.000)`, cobertura ANS (`SUS-dependente`) e proxy de oferta local (`MUNIC_MOV / MUNIC_RES`).
6. **Fontes oficiais e integridade:** IBGE (`SIDRA 4714/6579` e estimativas `.xls/.xlsx`), SNSA/MCID (`SNIS`, `SINISA 2023–2024`, `GM 2024`, `ACERTAR`), DATASUS (`TabNet` e `.dbc` `RDPA`), INMET (`A201`/`A202` e vizinhas `.csv.gz`) e ANS (`TabNet`). Todas catalogadas com `SHA-256` em [sources/kw-08/metadata-manifest.json](../../sources/kw-08/metadata-manifest.json).
7. **Limitações estruturais obrigatórias:**
   - Ausência oficial da população IBGE `2023` (nunca interpolar no painel principal; testar exclusão em sensibilidade).
   - Ausência de estação INMET em `6/8` municípios (`36,88%` da população) e bloqueio `ANA` (`401/404/500`).
   - Descontinuidade `IN056 -> IES0001` (`não equivalente`) e ausência de prestador formal de esgoto em `3` municípios (`GM 2024`).
   - Potência transversal insuficiente (`n = 8`, `22,1%` para `rho = 0,50`) e cobertura apenas estadual (`RDPA`) nos microdados `.dbc`.
8. **Estratégias estatísticas autorizadas:** Modelos explicativos `NB2` com offset populacional, erros `HAC (Newey-West)` e correção de **Holm–Bonferroni** para todos os `4` lags (`0..3`); análise LOO e multicenário sem ranking único para o nível territorial.
9. **Critérios de validação e condições para inferência:**
   - Reportar todos os lags, janelas e especificações testadas (inclusive exclusão de `2023` e exclusão de observações influentes `Cook D`).
   - Exigir verificação de `Ljung-Box` em **múltiplos lags** (`lag 6` e `lag 12`), reconhecendo explicitamente que `Ljung-Box p >= 0,05` em série curta (`n <= 64`) **é condição necessária, não suficiente**, para validar um modelo.
   - Declarar condição de inferência não causal até que exista desenho com maior resolução espacial/individual, séries climáticas expandidas (`Castanhal A202` + hidrologia) e confirmação diagnóstica além do `A09` sindrômico.
