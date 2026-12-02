# Dossiê Técnico Consolidado do IARA Data Hub (KW-06)

Este é o documento técnico principal da **Missão KW-06 — Documentação Consolidada do IARA Data Hub**. Ele sintetiza o trabalho das missões **KW-01 a KW-05**, preservando integralmente proveniência, decisões arquiteturais, evidências estatísticas, limitações científicas e classificação epistêmica de 4 níveis conforme [AGENTS.md](../../AGENTS.md).

---

## 1. Visão geral e evolução auditada do projeto (Tópico 1)

O projeto **IARA Data Hub — Água, Saneamento & Saúde na Amazônia** foi conduzido no repositório `Antigravity-Knowledge-Lab` como ciclo incremental de engenharia de dados, estatística aplicada, avaliação de rigor (*evals*) e *Docs-as-Code* sobre a Região Metropolitana de Belém (**RMB**, Pará, Brasil).

| Missão | Escopo executado e entregue | Registro Git / Evidência principal | Nível Epistêmico |
| :--- | :--- | :--- | :---: |
| **KW-01** | Reconhecimento inicial do workspace vazio, SO (`openSUSE Tumbleweed`), restrição de RAM (`11 GiB`, `~1,8 GiB` disponíveis) e inventário de CLIs/bibliotecas globais | [evaluations/kw-01-baseline.md](../../evaluations/kw-01-baseline.md) | **Exercitado** |
| **KW-02** | Fundação do laboratório (`AGENTS.md`, `ADR-0001`, `rubric-v1.md`, estrutura plana de 5 diretórios, portão pré-commit) | Commit `28ee5a7c76b87e13a5edd2c2579f76e739191b69` | **Validado** |
| **KW-03 (Revisão e estrutura)** | Levantamento exploratório (`20` estudos revisados por pares `SCI-001..020`, `1` preprint `CIN-001` por metadados e `10` registros `ADM-001..010`) validado por Red-Team Rodada 2 (`17/18`) | Commit `5265445da87237ac5e89decd46b87ad167796bca`; [kw-03-research-dossier.md](../../knowledge/kw-03-research-dossier.md) | **Validado** |
| **KW-03 (Consultas externas)** | Execuções exploratórias iniciais às APIs IBGE e HTML DATASUS TabNet (`ADM-001`, `ADM-005`) anteriores ao arquivamento dos snapshots brutos | [sources/kw-03-search-log.md](../../sources/kw-03-search-log.md) | **Exercitado** |
| **KW-04** | Diagnóstico empírico multi-fonte, Política Híbrida Opção C (`24` artefatos versionados + `18` CSVs INMET via HTTP `Range`), reconciliação `7` vs `8` municípios, detecção de lacunas IBGE/SNIS/SINISA e matriz de viabilidade (`12/12` testes; Red-Team Rodada 3 `17/18`) | Commits `a81131db71dbc744b85cc6adb102d249a16defb2` e `165dc9d9900748c03bc7702fd4e3070ca21e2189` | **Validado** |
| **KW-05** | Aquisição controlada (`SINISA 2023`, `SNIS 2017–2022`, `IBGE SIDRA 9543/10295`, `ANS`, `DATASUS <5`), Painel Gold `8×9` (`72` linhas), recorte `7×9` (`63`), série mensal de Belém (`66` meses), baselines `SIR`/`NB`/`Quasi-Poisson`/validação temporal sem vazamento e `Evals` (`10/10` KW-05 + `12/12` KW-04) | Commit `dfb123e180a9bd3818ecb23d67694a40c8554c0d` (`31` arquivos) | **Validado** |
| **KW-06** | Consolidação documental completa cobrindo os 14 eixos técnicos, operacionais e científicos para continuidade do IARA Data Hub | `docs/kw-06/` e [checklist-kw06.md](../../evaluations/kw-06/checklist-kw06.md) | **Documentado** |

### Mapa de navegação da documentação consolidada (KW-06)

| Guia | Foco principal | Tópicos cobertos (Seção 2.2) |
| :--- | :--- | :--- |
| **Documento técnico principal** (este arquivo) | Objetivos, contexto amazônico, governança histórica e roadmap | Tópicos `1`, `2`, `14` |
| [architecture-and-pipeline-guide.md](architecture-and-pipeline-guide.md) | Fluxo lógico, política híbrida `uv` + HTTP `Range`, scripts e manutenção | Tópicos `3`, `6`, `13` |
| [data-and-provenance-guide.md](data-and-provenance-guide.md) | Fontes oficiais, hashes/manifestos, dicionário de `58` + `15` colunas, chaves `6/7d` e qualidade | Tópicos `4`, `5`, `7` |
| [results-and-limitations-report.md](results-and-limitations-report.md) | Baselines `SIR`/`NB`/mensal, achados anti-hype, limitações estruturais e matriz epistêmica | Tópicos `8`, `9`, `10` |
| [reproducibility-and-evals-guide.md](reproducibility-and-evals-guide.md) | Ambiente `uv`, comandos de reconstrução determinística, hashes SHA-256 e suítes de Evals | Tópicos `11`, `12` |
| [evaluations/kw-06/checklist-kw06.md](../../evaluations/kw-06/checklist-kw06.md) | Rastreamento dos entregáveis e critérios de qualidade da KW-06 | Governança de entrega |

---

## 2. Problema de pesquisa e contexto amazônico (Tópico 2)

A pergunta científica central do IARA Data Hub investiga como déficits de abastecimento de água e esgotamento sanitário, variabilidade climática estuarina (precipitação e temperatura), dinâmica demográfica e cobertura assistencial se relacionam com internações por doenças infecciosas intestinais (`CID-10 A00–A09`) na **Região Metropolitana de Belém** (`8` municípios atuais: **Belém, Ananindeua, Marituba, Benevides, Santa Bárbara do Pará, Santa Izabel do Pará, Castanhal e Barcarena**).

### Síntese crítica da evidência científica prévia (`KW-03`)

Com base exclusivamente nos registros auditados de [kw-03-research-dossier.md](../../knowledge/kw-03-research-dossier.md) e [kw-03-evidence-matrix.md](../../knowledge/kw-03-evidence-matrix.md):
- **Lacuna empírica na RMB (`Documentado`):** os estudos específicos identificados sobre Belém (`SCI-012`, `SCI-013`, avaliados por síntese/resumo, sem leitura de PDF completo) retratam vulnerabilidade sanitária de baixadas ribeirinhas sujeitas a marés e drenagem urbana, além de persistência histórica de DRSAI (`2007–2016`), porém sem série longitudinal integrada de todos os 8 municípios com dados meteorológicos de solo e modelos validados fora da amostra.
- **Limites de transposição amazônica (`Documentado`):** resultados obtidos em bacias de grandes rios da Amazônia Ocidental (como nível do Rio Acre em Rio Branco/AC, `SCI-016`, ou vigilância `SIVEP-DDA` em Santarém/PA, `SCI-014`) não podem ser transpostos diretamente à dinâmica estuarina, de marés e de macrodrenagem da RMB.
- **Mecanismos clima-saneamento (`Documentado` em texto completo):** a meta-análise `SCI-018` (`111` estudos) apoia a hipótese de concentração-diluição (`IRR = 1,26` para chuvas extremas após períodos secos, sem significância após períodos úmidos), enquanto `SCI-002`, `SCI-019` (baixa confiança AMSTAR-2) e `SCI-020` indicam modificação de efeito entre infraestrutura WASH e sazonalidade pluviométrica. Além disso, a vacinação contra rotavírus (`2006`, `SCI-007`) alterou a estrutura etária e sazonal, justificando a separação `< 5 anos` vs. `>= 5 anos`.
- **Cautela rigorosa contra sobreajuste em IA/ML (`Documentado` em texto completo):** a revisão sistemática `SCI-001` mostrou que `5/15` modelos individuais testados tiveram alto risco de viés (PROBAST) e apenas `3/19` estudos populacionais executaram validação temporal real *out-of-sample*. Trabalhos com `DLNM+GAM` ou `XGBoost+SHAP` (`SCI-005`, `SCI-006`) usaram amostras de alta densidade (ex.: `183` condados × `19` anos). Em um painel anual da RMB com apenas **`N = 72` linhas (`8 × 9`)** ou série mensal única de **`66` meses**, a complexidade de modelos deve ser controlada estritamente a partir de baselines simples e auditáveis.

---

## 3. Governança epistêmica consolidada (`AGENTS.md`)

Em toda a documentação KW-06, nenhuma capacidade técnica é promovida acima da sua evidência real:
- **Disponível:** ferramenta ou recurso identificado no ambiente ou citado por metadados, sem inspeção técnica profunda nem execução (ex.: `CIN-001` na KW-03; pacote `pypdf` antes de ser executado na KW-04).
- **Documentado:** comportamento descrito em fonte primária lida ou literatura inspecionada, sem execução empírica local sobre os dados do projeto (ex.: hipóteses de `SCI-001..020`, glossários `SINISA` lidos antes da extração).
- **Exercitado:** código, consulta HTTP ou rotina executada em ambiente real com saída observada (ex.: sondas HTTP/FTP na KW-04/KW-05).
- **Validado:** resultado conferido por verificação independente, reexecução determinística por `SHA-256` ou suíte programática de testes sem falhas (ex.: Painel Gold `72`/`63`/`66` e suítes `12/12` KW-04 e `10/10` KW-05).

---

## 4. Roadmap técnico e científico (Tópico 14)

As próximas evoluções do IARA Data Hub estão condicionadas estritamente à disponibilidade de novos dados oficiais e ganhos empíricos mensuráveis, nunca a complexidade especulativa:

| Horizonte | Frente de trabalho | Pré-condição empírica objetiva | Benefício esperado |
| :--- | :--- | :--- | :--- |
| **Curto prazo** | Incorporação dos boletins consolidados `SIH 2026` e `INMET A201 2026` | Fechamento do calendário `2026` e janela mínima de defasagem de processamento do DATASUS (`>= 6` meses) | Estender a série mensal consolidada de Belém de `60` para `72` meses sem viés de cauda provisória |
| **Curto / Médio prazo** | Monitoramento de publicação `SINISA 2024+` e eventual série intercensitária oficial `IBGE` | Publicação oficial nas páginas sondadas em [sinisa_2024_availability_probe.json](../../sources/kw-05/sinisa_2024_availability_probe.json) e `ftp.ibge.gov.br` | Eliminar a lacuna `2024–2025` de saneamento e eventual denominador `2023` caso o IBGE publique retroprojeção municipal |
| **Médio prazo** | Avaliação custo-benefício de microdados `SIH-RD .dbc` (`DT_INTER`, CID-10 4º caractere, faixa `<1 ano`) e desfechos de controle negativo (ex.: causas externas, como em `SCI-010`) | Infraestrutura com espaço/tempo para `~1,8–3,0 GB` de `.dbc` estaduais e justificativa analítica para janela semanal/diária | Permitir modelos *distributed lag* em resolução semanal e detecção de artefatos hospitalares locais (ex.: quebra de Ananindeua) |
| **Longo prazo** | Desagregação intraurbana em Belém (bairros/setores censitários) e avaliação rigorosa de modelagem avançada | Dados geocodificados válidos no SIH/SINISA e demonstração empírica de ganho fora da amostra sobre `LastValueNaive` / `SeasonalNB` | Ultrapassar o teto informativo de agregados municipais anuais (`N=72`) |
