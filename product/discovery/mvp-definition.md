# Definição do MVP — IARA Data Hub

> **Critério Científico e Epistêmico:** O Produto Mínimo Viável (**MVP**) do IARA Data Hub é ancorado **exclusivamente** nos dados públicos já validados, conciliados e sanitizados por `SDC k >= 5` nas missões **KW-04 a KW-08.6**, somados à capacidade operacional local existente na **KW-07** (`iara-hub`). Nenhuma funcionalidade do MVP depende de fontes externas indisponíveis (`ANA/SNIRH`) ou de modelos estatísticos não validados.

---

## 1. Propósito e Tese do MVP

Entregar uma primeira versão funcional e editorial da camada Web integrada ao laboratório local (`iara-hub`) que permita aos quatro públicos aprovados:
1. **Explorar** com clareza os indicadores validados da Região Metropolitana de Belém (`8` municípios, `2017–2026*`);
2. **Compreender** exatamente como cada número e análise foram produzidos (`11` campos de transparência);
3. **Evitar** erros críticos de interpretação (`AIH != pessoa`, `SNIS != SINISA`, `2026* parcial`, `não ranking único`, `resultado inconclusivo` em Belém) e respeitar integralmente a privacidade hospitalar (`SDC k >= 5` e `Option C`).

---

## 2. Escopo Obrigatório do MVP (*Must-Have*)

| Eixo / Módulo | Capacidades Obrigatórias no MVP | Base Real de Dados (`KW-08`) |
| :--- | :--- | :--- |
| **Transversal — Transparência (`RF-TR-01..11`)** | Ficha "Como este resultado foi produzido" (`11` campos) acessível em toda tabela, indicador e visualização + selo de nível epistêmico (`4` níveis). | Manifestos e guias `KW-04..KW-08.6` |
| **1. Visão Geral (`M1`)** | Resumo da RMB (`8` municípios), quadros **"O que os dados permitem afirmar / O que não permitem afirmar"**, alertas globais de cobertura (`IBGE 2023`, `2026*`, `ANA` ausente) e seletor persistente de município. | `iara_panel_v2_rmb_2017_2026.csv`, `kw08_coverage_matrix.csv` |
| **2. Inteligência Territorial (`M2`)** | Comparador obrigatório dos **`4` cenários explícitos (`A–D`)**, matriz de sensibilidade entre cenários (`kw08_4_territorial_sensitivity_matrix.csv`), alternância `Censo 2022 (n=8)` vs `SINISA 2024 (n=5)` e ficha individual do município. | `kw08_3_territorial_vulnerability_matrix.csv`, `kw08_3_prioritization_scenarios.csv`, `kw08_4_territorial_sensitivity_matrix.csv` |
| **3. Saúde (`M3`)** | Séries anuais (`2017–2025` + `2026*` parcial isolado) e mensais de `AIH A00–A09`, alternância `MUNIC_RES` vs `MUNIC_MOV` (`2.425 = 2.248 + 177`), caracterização epidemiológica e subgrupos CID públicos sob `SDC k >= 5`, mais avisos semânticos obrigatórios. | `kw08_5_sih_*_public.csv`, `kw08_5_*_public.json`, `iara_panel_v2_rmb_2017_2026.csv` |
| **4. Saneamento (`M4`)** | Visualização separada `SNIS (2017–2022)` vs `SINISA (2023–2024)` + base estrutural `Censo 2022` (`8/8`), tabela `De-Para ACERTAR` e destaque aos `3` municípios com `IES0001` ausente (`GM 2024 = Não`, jamais `0%`). | `kw08_1_snis_sinisa_comparability_matrix.csv`, `sinisa_2024_rmb_consolidado.csv`, `snis_sinisa_correspondencia_oficial.csv` |
| **5. Clima (`M5`)** | Cobertura real das estações `A201` (Belém) e `A202` (Castanhal), marcação explícita dos `6/8` municípios sem estação local, tabela de completude/distâncias (`A213`, `A227`, `A236`), alerta da anomalia `A201/2020` e cartão `ANA/SNIRH Indisponível`. | `climate_completeness_a201_a202.csv`, `inmet_pa_rmb_cobertura_distancias.csv`, `ana_availability_probe.json` |
| **6. Laboratório Científico (`M6`)** | Painel comparativo `Ingênuo vs Ajustado` em Belém (`58m` e `64m`) exibindo obrigatoriamente todos os `4` lags (`0..3`), `p_Holm`, grade resumida das `72` especificações `NB2` (`70/72 p >= 0,05`), `Ljung-Box lag 6 & 12`, `2023-01 Cook D = 0,9326` e tabela `LOO` (`n = 8`). | `kw08_2_belem_lag_robustness_comparison.csv`, `kw08_2_sanitation_sensitivity_loo.csv`, `kw08_3_explanatory_modeling_diagnostics.csv`, `kw08_4_nb2_stability_diagnostics.csv` |
| **7. Dados & Qualidade (`M7`)** | Matriz de cobertura `8 × 10`, taxonomia de dados ausentes (`4` categorias vs zeros observados reais), dicionário `80 × 31` / `640` linhas, catálogo de downloads públicos `*_public.*` com `SHA-256` e registro transparente de exclusão `Option C` / `SDC k >= 5`. | `kw08_coverage_matrix.csv`, `kw08_2_missing_data_taxonomy.csv`, `kw08_2_municipal_analytical_matrix_wide.csv`, `kw08_5_disclosure_control_log.json`, `metadata-manifest.json` |
| **8. Evidências & Métodos (`M8`)** | Matriz de evidências separando **integridade de dados** de **evidência epidemiológica**, protocolo científico (`4` desenhos e proibições), glossário interativo de termos técnicos e gerador de citação rastreável. | `kw08_3_evidence_review_separated.csv`, `kw08-4-iara-scientific-protocol.md`, `AGENTS.md` |
| **Transversal — Adm & Operação** | Preservação do pipeline `iara-hub` local (`status`, `verify`, `run`, `query`, `dashboard`) + **Portão Automático Pré-Publicação (`Option C` + `SDC k >= 5` + `SHA-256`)** para geração de pacotes Web seguros. | `projects/kw-07/` e suítes `pytest` `KW-04..08` |

---

## 3. Escopo Desejável (*Should-Have* Pós-MVP Imediato)

Capacidades construídas sobre os mesmos dados já validados que melhoram a ergonomia caso o esforço caiba após garantir o núcleo obrigatório ou no primeiro incremento pós-MVP:

1. **Comparador lado a lado personalizado de 2 a 4 municípios** na camada Web (mantendo avisos de lacunas e unidades).
2. **Gerador de pacote editorial multiperfil** com modelos prontos ("Resumo para Nota Técnica Municipal", "Ficha Didática PBL", "Verificação para Imprensa") exportando metadados embutidos.
3. **Camada de leitura guiada por perguntas frequentes (`FAQ` territorial)** respondendo diretamente às `6` questões-exemplo do `PD-01` com links diretos para os módulos.
4. **Modo de inspeção interativa ampliada dos `72` modelos NB2** com filtros por janela, termo dinâmico e sazonalidade em `M6` (mantendo o resumo global sempre visível).

---

## 4. Explicitamente Fora de Escopo no MVP (*Won't-Have*)

Qualquer solicitação abaixo deve ser recusada no MVP por incompatibilidade científica, ausência de dados validados ou risco de privacidade:

1. **Hidrologia Fluvial e Marés (`ANA/SNIRH HydroWeb`):** permanece fora do MVP por indisponibilidade externa (`HTTP 401/404/500`, `0` registros obtidos).
2. **Previsão Operacional de Surtos ou Alertas Climáticos Automatizados:** os modelos `NB2` em `n = 58..64` não demonstraram estabilidade nem poder preditivo fora da amostra.
3. **Motor de Inferência Causal ou Regressões Multivariadas em `n = 8`:** cientificamente inválido pela potência transversal (`22,1%`) e confundidores não observados.
4. **Ranking Único Universal de Municípios ("Índice IARA Único"):** proibido explicitamente pelo protocolo científico `KW-08.4`.
5. **Exploração ou Download de Microdados Individuais `SIH-RD` na Web:** proibido pela política `Option C` e proteção contra reidentificação (`SDC k >= 5`).
6. **Séries Climáticas Extrapoladas para os `6` Municípios sem Estação `INMET`:** proibido para evitar falsa precisão espacial.
7. **Desagregação Intraurbana (Bairros / Setores Censitários) ou Expansão Estadual/Amazônica Além da RMB:** não há base geocodificada e reconciliada para além dos `8` municípios atuais.
8. **Autenticação Complexa, Perfis Sociais ou Assistente Conversacional Livre:** não agregam validação ao MVP e aumentam risco de alucinação epistêmica fora dos `11` campos.

---

## 5. Dependências e Pré-Condições do MVP

| Dependência | Origem | Impacto se Não Atendida |
| :--- | :--- | :--- |
| **Alinhamento sobre lacuna documental (`OPEN-01`)** | Proprietário do produto (`Product Brief v1.0` e `Plano Diretor UX/UI`) | Risco de retrabalho se houver requisitos institucionais não contidos no workspace |
| **Aprovação da camada de UX/UI Engineering (próximo ciclo)** | Equipe de UX/UI usando `PD-01` | Sem arquitetura de tela validada, não iniciar código frontend |
| **Testes de conceito iniciais com representantes reais (`user-validation-plan.md`)** | Usuários `ARQ-01..04` na RMB/Amazônia | Risco de interface com alta carga cognitiva ou má compreensão dos guardrails |
| **Manutenção do portão `SDC k >= 5` e `Option C` (`test_kw08_integrity.py`)** | `iara-hub` + suítes `pytest` | Bloqueia qualquer publicação Web caso haja regressão de privacidade |

---

## 6. Critérios de Entrada e Saída do MVP

### 6.1 Critérios de Entrada (Para iniciar UX/UI e construção do MVP)
- Escopo do `MVP`, limitações científicas e lista `Fora de Escopo` revisados e aceitos pelo proprietário do produto.
- Decisões abertas críticas (`OPEN-01` e `OPEN-02` em [product-discovery-decisions.md](product-discovery-decisions.md)) resolvidas.
- Contrato da Ficha de Transparência (`11` campos) e matriz de estados de exceção ([information-architecture.md](information-architecture.md)) adotados como requisitos não negociáveis do design.

### 6.2 Critérios de Saída (Definition of Done Científico e de Produto do MVP)
- Todos os `8` módulos operacionais na camada definida (`Web` pública segura + `iara-hub` local sincronizado) com `100%` dos dados baseados em artefatos públicos versionados e conferidos por `SHA-256`.
- Portão automático pré-publicação aprovando `0` arquivos `Option C` e `0` células `< 5` reconstruíveis.
- Nenhuma violação de guardrail: `IBGE 2023` mantido nulo, `SNIS`/`SINISA` separados, `3` municípios `GM 2024` não imputados como `0%`, `2026*` sinalizado como parcial, `6/8` municípios sem `INMET` não extrapolados, `M2` sem ranking único e `M6` sem alegação causal/preditiva.
- Testes de acessibilidade básica (`WCAG 2.1 AA` estrutural) e testes de conceito com usuários reais atingindo os critérios mínimos de compreensão definidos em [user-validation-plan.md](user-validation-plan.md).
