# Registro de Decisões, Incertezas e Rastreabilidade — PD-01

> **Governança:** Este arquivo consolida (1) as decisões operacionais reversíveis tomadas durante o **PD-01**, (2) as questões abertas que dependem exclusivamente do **proprietário do produto** e (3) a matriz de rastreabilidade entre os `11` documentos de `product/discovery/` e o acervo científico/técnico **KW-01 a KW-08.7**.

---

## 1. Decisões Operacionais Reversíveis Tomadas no PD-01 (`DEC-PD01-01` a `DEC-PD01-12`)

| ID | Decisão Tomada | Alternativa Descartada | Justificativa e Base (`KW-01..KW-08`) | Reversibilidade |
| :--- | :--- | :--- | :--- | :--- |
| **`DEC-PD01-01`** | Registrar formalmente a ausência de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering` no workspace sem fabricar conteúdo. | Inferir ou inventar conteúdo presumido desses documentos. | Regra de proibição de fabricação em [AGENTS.md](../../AGENTS.md); busca integral no workspace confirmou inexistência. | Alta (reconciliável assim que os documentos forem fornecidos). |
| **`DEC-PD01-02`** | Criar a estrutura `product/discovery/` com os `11` documentos pedidos e `evaluations/pd-01/checklist-pd01.md`. | Dispersar entregáveis em `docs/` ou `knowledge/kw-08/`. | Autorização explícita do PD-01 (§8) mantendo `evaluations/pd-01/` alinhado ao padrão `evaluations/kw-04..08/`. | Alta (estrutura puramente documental antes de código). |
| **`DEC-PD01-03`** | Usar **arquétipos funcionais** (`ARQ-01..05`) com demanda marcada como `Hipótese`. | Criar personas fictícias com nomes, idades e biografias inventadas. | Requisito explícito PD-01 (§3.1) e rigor epistêmico (`AGENTS.md`). | Alta. |
| **`DEC-PD01-04`** | Incluir `ARQ-05` (Curador/Operador) como arquétipo transversal secundário além dos `4` públicos primários. | Omitir o operador das jornadas e requisitos de publicação. | Necessário para viabilizar a implantação híbrida (`Local + Web`) e o portão `SDC`/`Option C` (`KW-07`/`KW-08.6`). | Alta. |
| **`DEC-PD01-05`** | Definir a **Ficha Universal de Transparência (`11` campos)** como componente transversal obrigatório em `M1..M8`. | Exibir metadados apenas em uma página isolada de documentação. | Materializa literalmente o princípio orientador e mitiga `RUI-01..08`. | Média (exige disciplina no design UI). |
| **`DEC-PD01-06`** | Adotar **camada de leitura dual (`Editorial Guiado` vs `Analítico Completo`)** mantendo a mesma base factual. | Criar dois sites separados ou forçar nível técnico único para todos os `4` públicos. | Concilia `ARQ-04`/`ARQ-03` com `ARQ-01`/`ARQ-02` sem duplicar dados; hipótese `HIP-02` será testada em campo. | Alta (organização de conteúdo/UX). |
| **`DEC-PD01-07`** | Impedir visualmente ranking único universal em `M2`, obrigando contexto dos `4` cenários (`A–D`) + sensibilidade. | Exibir escore único consolidado da RMB. | Imposto pelo protocolo científico [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md). | Baixa (restrição científica estrutural; não é opção estética). |
| **`DEC-PD01-08`** | Adotar fronteira rígida **Local (`Option C` `34` arquivos) vs Web (`SDC k >= 5` `*_public.*`)** com portão automático (`RF-T-02`). | Permitir navegação Web direta de microdados `SIH-RD` ou percentuais reconstruíveis. | Auditoria cruzada `KW-08.5`/`KW-08.6` provou risco de reconstrução `< 5` sem supressão complementar. | Baixa (requisito inegociável de privacidade/SDC). |
| **`DEC-PD01-09`** | Tratar ausências (`IBGE 2023`, `3` sem `IES0001`, `6/8` sem `INMET`, `ANA`, `2026*` parcial) como **estados semânticos de primeira classe**, distintos de `zero real`. | Exibir células vazias genéricas, interpolar `2023` ou preencher `0%` em `IES0001`. | [kw08-1-missing-data-report.md](../../knowledge/kw-08/kw08-1-missing-data-report.md) e [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv). | Baixa (regra de integridade científica). |
| **`DEC-PD01-10`** | Recortar o **MVP** estritamente sobre a base validada `RMB 2017–2026*`, deixando `ANA/SNIRH`, semanal `SIH`, intraurbano e predição para `Fase 3 Experimental`. | Prometer hidrologia, previsão de surtos ou cobertura estadual no MVP. | `ANA` retornou `401/404/500`; `70/72` modelos `NB2` têm `p >= 0,05`; regra PD-01 (§6). | Média (novos dados oficiais podem desbloquear itens na `Fase 2/3`). |
| **`DEC-PD01-11`** | Estruturar a navegação pela **triangulação Território (`M2`) ↔ Ciência (`M3..M6`) ↔ Evidência (`M7..M8`)**. | Dispor os `8` módulos como lista plana sem vínculos de contextualização. | Evita leitura descontextualizada de gráficos epidemiológicos/climáticos sem suas limitações. | Alta (validável em UX/UI). |
| **`DEC-PD01-12`** | Manter o PD-01 **100% agnóstico de tecnologia** (sem escolher framework UI, banco de dados, biblioteca de gráficos ou nuvem). | Especificar stack React/Next/PostgreSQL/cloud já no Discovery. | Restrição explícita do PD-01 (§5 e §9) para não enviesar a fase de engenharia UX/UI e arquitetura. | Alta (decisão reservada às fases técnicas seguintes). |

---

## 2. Questões em Aberto que Dependem do Proprietário do Produto (`OPEN-01` a `OPEN-07`)

Nenhum item abaixo foi decidido unilateralmente nesta missão; todos exigem posicionamento explícito do responsável pelo produto:

| ID | Questão Aberta para o Proprietário do Produto | Opções Possíveis | Impacto na Próxima Fase |
| :--- | :--- | :--- | :--- |
| **`OPEN-01`** | **Fornecimento ou dispensa de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering`:** esses documentos existem externamente ou o `PD-01` passa a ser o documento-mãe para UX/UI? | (a) Fornecer os documentos para reconciliação com `PD-01`; (b) Formalizar `PD-01` como substituto/linha de base oficial. | Define se há restrições estratégicas ou de identidade visual/institucional ainda não refletidas aqui. |
| **`OPEN-02`** | **Priorização de lançamento entre os `4` públicos aprovados:** o MVP Web deve lançar otimizado primeiro para um par âncora (ex.: `Gestores + Pesquisadores`) ou igualmente para todos os `4` perfis? | (a) Foco inicial em `ARQ-01` + `ARQ-02` com leitura editorial acessível; (b) Lançamento simultâneo equitativo dos `4` perfis. | Orienta ordem de prototipagem e recrutamento na etapa `UX/UI` + validação. |
| **`OPEN-03`** | **Modelo operacional da publicação Web (`Modo Híbrido`):** após aprovação do MVP, a camada Web será gerada como publicação estática periódica a partir do `iara-hub` local ou haverá serviço de dados dedicado? | Decisão a ser tomada na fase de arquitetura técnica após UX/UI (avaliando custo, manutenção e zero exposição de `Option C`). | Define esforço de infraestrutura e fluxo operacional de `ARQ-05` (não precisa ser decidida antes do UX/UI). |
| **`OPEN-04`** | **Direção estratégica pós-MVP (aprofundar vs expandir):** o foco da `Fase 2/3` será aprofundar resolução intraurbana/hidrológica dentro da **RMB** ou replicar o padrão atual para outros municípios do **Pará/Amazônia**? | (a) Profundidade científica na RMB (`Belém/Castanhal/Barcarena`); (b) Expansão territorial para outras regiões amazônicas. | Direciona esforços de aquisição de dados (`INMET`, `ANA`, `.dbc` estadual) após o MVP. |
| **`OPEN-05`** | **Licenciamento aberto, autoria institucional e política editorial:** qual licença de dados/documentos (`CC BY`, licença de código) e qual chancela institucional acompanharão o gerador de citações e pacotes exportáveis (`M8`)? | Definir atribuição oficial, licença e termos de uso responsável. | Necessário antes da publicação externa da camada Web e dos downloads públicos. |
| **`OPEN-06`** | **Execução do Plano de Validação (`user-validation-plan.md`):** há rede institucional e disponibilidade para recrutar os `12–16` participantes (`ARQ-01..04`) antes da implementação frontend? | (a) Rodar entrevistas + testes de conceito antes de codificar o frontend; (b) Rodar piloto reduzido em paralelo ao protótipo de baixa fidelidade. | Determina quando `HIP-01..10` sairão de `Hipótese` para `Validado`. |
| **`OPEN-07`** | **Governança Git do repositório (`KW-08` e `PD-01`):** como deseja encaminhar as `2` pendências documentais da `KW-08` (`checklist-kw08.md` e `kw08-7-commit-and-closure-report.md`) e o futuro commit dos artefatos da `PD-01`? | Aprovar commits separados ou sequência nominal específica quando autorizado. | Mantém histórico Git limpo e auditável por missão (`AGENTS.md`). |

---

## 3. Matriz de Rastreabilidade Completa (`PD-01` ↔ `KW-01..KW-08`)

| Entregável `PD-01` | Foco Principal | Principais Fontes Científicas e Técnicas Referenciadas |
| :--- | :--- | :--- |
| [product-discovery-charter.md](product-discovery-charter.md) | Missão, escopo, lacuna `Brief/Plano`, guardrails | `AGENTS.md`, `docs/adr-0001-lab-architecture.md`, `docs/kw-06/iara-technical-dossier.md`, `projects/kw-07/README.md`, `knowledge/kw-08/*` |
| [user-segments-and-archetypes.md](user-segments-and-archetypes.md) | `5` arquétipos funcionais (`ARQ-01..05`), modo híbrido | Escopo PD-01 (§1 e §3.1), `projects/kw-07/README.md`, `knowledge/kw-08/kw08-6-final-disclosure-audit.md` |
| [jobs-to-be-done.md](jobs-to-be-done.md) | Catálogo `JTBD-01..16` (funcionais, epistêmicos, decisórios) | `knowledge/kw-08/kw08-2`, `kw08-3`, `kw08-4-iara-scientific-protocol.md`, `docs/kw-06/data-and-provenance-guide.md` |
| [problem-opportunity-map.md](problem-opportunity-map.md) | Fato/Inferência/Hipótese, `PROB-01..10`, `OPP-01..14`, `RUI-01..08` | `knowledge/kw-08/kw08-1`..`kw08-6`, `data/kw-08/processed/*` |
| [user-journeys.md](user-journeys.md) | `5` jornadas ponta a ponta (`JRN-01..05`) com `7` blocos | `data/kw-08/processed/*_public.*`, `projects/kw-07/config/pipeline.toml`, `sources/kw-08/metadata-manifest.json` |
| [functional-requirements.md](functional-requirements.md) | Contrato `11` campos, `8` módulos (`11` subseções cada) + Adm/Op | Todos os datasets versionados `data/kw-04/derived/`, `data/kw-08/{interim,processed}/`, `sources/kw-08/` |
| [information-architecture.md](information-architecture.md) | AI, navegação, blueprints, `8` estados de ausência/SDC, `WCAG` | `kw08_2_missing_data_taxonomy.csv`, `kw08_5_disclosure_control_log.json`, `ana_availability_probe.json` |
| [mvp-definition.md](mvp-definition.md) | Must/Should/Won't-Have, gates de entrada/saída | `kw08-final-closure-report.md`, `kw08-6-final-disclosure-audit.md`, `projects/kw-07/` |
| [product-roadmap.md](product-roadmap.md) | Matriz 6 dimensões (`OPP-01..14` + `EXP-01..05`), 3 fases, riscos | `docs/kw-06/iara-technical-dossier.md` (§4), `kw08-4-model-stability-report.md` |
| [user-validation-plan.md](user-validation-plan.md) | `HIP-01..10`, recrutamento, roteiros não indutivos, `4` tarefas | `AGENTS.md`, `problem-opportunity-map.md`, `functional-requirements.md` |
| [product-discovery-decisions.md](product-discovery-decisions.md) | `DEC-PD01-01..12`, `OPEN-01..07`, rastreabilidade | Todos os documentos anteriores + [checklist-pd01.md](../../evaluations/pd-01/checklist-pd01.md) |
