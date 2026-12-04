# Registro de Decisões UX/UI e Rastreabilidade — PD-02

> **Governança:** Este documento consolida (1) a preservação das decisões da **PD-01**, (2) as decisões operacionais reversíveis de UX/UI adotadas na **PD-02** (`DEC-PD02-01..12`), (3) as pendências que exigem validação empírica ou autorização do proprietário do produto (`OPEN-UX-01..06`) e (4) a matriz de rastreabilidade `PD-01 <-> PD-02 <-> KW-01..KW-08`.

---

## 1. Consolidação das Decisões Herdadas da PD-01

Todas as diretrizes fechadas em [product-discovery-decisions.md](../discovery/product-discovery-decisions.md) permanecem invioláveis nesta fase:
- Público misto (`ARQ-01..04` + `ARQ-05` transversal), sem conversão em produto exclusivo para cientistas ou gestores.
- Implantação híbrida (`Laboratório Local iara-hub + Camada Web Pública SDC k >= 5`).
- Identidade científica, tecnológica e editorial.
- `8` módulos funcionais + capacidade transversal `Administração & Operação` + Ficha Universal de `11` campos.
- Experiência dual (`Editorial Guiada` e `Analítica Completa`) sobre os mesmos números e guardrails.
- Registro contínuo da ausência histórica de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering` no workspace sem fabricação.

---

## 2. Decisões Operacionais Reversíveis de UX/UI (`DEC-PD02-01` a `DEC-PD02-12`)

| ID | Decisão de UX/UI Adotada | Alternativa Descartada | Justificativa Baseada em PD-01 / KW-08 | Reversibilidade |
| :--- | :--- | :--- | :--- | :--- |
| **`DEC-PD02-01`** | Agrupar os `8` módulos na navegação global em **`3` clusters semânticos** (`Início`, `Território e Domínios`, `Rigor e Investigação`) + Barra Utilitária Persistente. | Lista plana de `8` itens sem hierarquia ou esconder `M7`/`M8` no rodapé. | Reduz atrito de navegação mantendo `M7` e `M8` em pé de igualdade na triangulação (`information-architecture.md`). | Alta (testável via protótipo). |
| **`DEC-PD02-02`** | Manter o seletor territorial e o toggle `Editorial Guiada / Analítica Completa` **persistentes entre telas** (`Regra NAV-01`). | Reiniciar filtros a cada mudança de módulo ou dividir o site em duas versões isoladas. | Preserva fluxo contínuo para os `4` arquétipos mantendo integridade científica idêntica (`DEC-PD01-06`). | Alta. |
| **`DEC-PD02-03`** | Adotar anatomia padrão de **`6` zonas** colocando alertas epistêmicos (`Zona 3`) **antes** dos gráficos e tabelas principais (`Zona 4`). | Colocar limitações apenas em rodapés colapsados. | Mitiga `RUI-01..08` na leitura inicial; impacto na atenção será medido em `TESTE-02`/`04`. | Alta (pode ser calibrada pós-teste). |
| **`DEC-PD02-04`** | Estruturar a Ficha de `11` campos (`COMP-04`) em **2 níveis**: `4` campos essenciais visíveis + gaveta/acordeão com os `11` completos e links para `M7`/`M8`. | Exibir os `11` campos abertos por padrão em todo cartão (poluição) ou escondê-los apenas em página separada. | Equilibra legibilidade de `ARQ-04`/`ARQ-02` e profundidade exigida por `ARQ-01` (`HIP-02`). | Alta. |
| **`DEC-PD02-05`** | Selecionar `M1` (`Visão Geral`), `M2` (`Inteligência Territorial`), `M6` (`Lab Científico`) e `M7` (`Dados & Qualidade`) como as **`4` Telas-Mestras** com wireflows completos nesta etapa, especificando `M3`, `M4`, `M5` e `M8` por fluxo funcional. | Desenhar `8` wireframes completos antes de validar o conceito central, ou omitir os outros `4` módulos. | Cumpre exatamente `PD-02 §4` e concentra esforço nas telas de maior risco cognitivo e arquitetural. | Alta (`M3/M4/M5/M8` ganharão wireframes antes do build). |
| **`DEC-PD02-06`** | Exibir os **`4` cenários (`A–D`) lado a lado** por padrão em `TELA-M2`, com hachura explícita para os `3` excluídos no modo `SINISA 2024`. | Tela iniciando por um único ranking selecionável sem mostrar os outros cenários. | Impede viés `RUI-02` e aplica o protocolo anti-ranking único de `KW-08.4`. | Baixa (trava científica obrigatória). |
| **`DEC-PD02-07`** | Em `TELA-M6`, travar a exibição **conjunta dos `4` lags (`0..3`)** e exibir sempre **`Ljung-Box lag 12`** junto a `lag 6`. | Permitir filtrar isoladamente apenas `p < 0,05` (`2/72`) ou mostrar apenas `lag 6`. | Evita seleção pós-hoc enganosa (`kw08-4-model-stability-report.md`). | Baixa (regra metodológica). |
| **`DEC-PD02-08`** | Usar **Design System puramente semântico e provisório** (`COMP-01..16`), focado em contraste `WCAG 2.1 AA`, `tabular-nums` e codificação tripla (`cor + símbolo/hachura + texto`). | Definir paleta estética final, marca definitiva ou classes de biblioteca CSS específica. | Atende `PD-02 §5` e evita identidade visual definitiva antes de validar com usuários. | Alta. |
| **`DEC-PD02-09`** | Tratar `EST-01..10` como estados explícitos de componente, diferenciando visual e numericamente **`0` real (`EST-03`)** de **`ausência` (`EST-04..09`)** e **`SDC` (`EST-10`)**. | Tratar lacunas como traço genérico `-` ou célula em branco padrão. | Garante aderência à taxonomia de `221` ausências vs zeros reais (`KW-08.2`). | Baixa (regra de integridade de dados). |
| **`DEC-PD02-10`** | Em `mobile (< 768px)`, converter tabelas científicas largas em **cartões comparativos empilhados** sem nunca remover badges `AIH != pessoa` ou `2026* parcial`, e substituir *hover* por toque/teclado. | Ocultar avisos em tooltips de mouse ou forçar tabelas microscópicas em telas pequenas. | Garante acesso efetivo de `ARQ-04` e `ARQ-02` em campo (`accessibility-and-responsive-guidelines.md`). | Alta. |
| **`DEC-PD02-11`** | Montar o **Concept Validation Kit (`TESTE-01..04`)** usando wireflows + dados públicos reais `kw08_5_*_public.*` e rubrica objetiva anti-indutiva. | Testar protótipos com números fictícios ("Lorem Ipsum" / dados inventados) ou perguntas indutivas. | Valida compreensão real das armadilhas verdadeiras da RMB sem vazar dados `Option C`. | Alta. |
| **`DEC-PD02-12`** | Manter neutralidade tecnológica total (zero código frontend, zero framework, zero banco, zero cloud). | Iniciar prototipagem codificada em framework web específico já na PD-02. | Cumpre `PD-02 §8` e preserva independência para decisão arquitetural pós-validação. | Alta (decisão futura intencional). |

---

## 3. Questões em Aberto para o Proprietário do Produto (`OPEN-UX-01` a `OPEN-UX-06`)

| ID | Questão Pendente | Relação com `PD-01` | Impacto Antes do Build Frontend |
| :--- | :--- | :--- | :--- |
| **`OPEN-UX-01`** | Confirmar dispensa ou reconciliação tardia de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering`. | `OPEN-01` | Garante que não existam requisitos visuais/institucionais externos fora do repositório. |
| **`OPEN-UX-02`** | Autorizar recrutamento (`12–16` participantes `ARQ-01..04`) e execução em campo do `concept-validation-kit.md`. | `OPEN-06` | Único caminho legítimo para promover `HIP-01..10` de `Hipótese` para `Exercitado`/`Validado`. |
| **`OPEN-UX-03`** | Definir formato dos estímulos de validação antes do campo: wireflows estáticos comentados vs protótipo clicável de baixa fidelidade (sem backend). | — | Ajusta esforço preparatório antes das sessões de teste. |
| **`OPEN-UX-04`** | Aprovar ou ajustar a direção visual definitiva (*branding*, tipografia final, paleta institucional) **somente após** rodar os `4` testes de conceito. | `OPEN-05` | Evita retrabalho estético sobre estrutura ainda não validada com usuários. |
| **`OPEN-UX-05`** | Priorizar a ordem dos `4` módulos restantes (`M3`, `M4`, `M5`, `M8`) que receberão wireframes detalhados no próximo ciclo pós-validação. | `OPEN-02` | Orienta sequência do próximo bloco (`PD-03`). |
| **`OPEN-UX-06`** | Decidir em fase técnica futura (pós-PD-02) o modelo de hospedagem/stack para a camada híbrida Web + `iara-hub`. | `OPEN-03` | Mantém arquitetura de software desacoplada até validação UX completa. |

---

## 4. Matriz de Rastreabilidade Cruzada (`PD-01 <-> PD-02 <-> KW-08`)

| Entregável `PD-02` | Entregáveis `PD-01` que Consome | Evidências Técnicas / Dados `KW-04..KW-08.6` |
| :--- | :--- | :--- |
| [ux-ui-architecture.md](ux-ui-architecture.md) | `product-discovery-charter.md`, `user-segments-and-archetypes.md`, `information-architecture.md` | `AGENTS.md`, `kw08-6-final-disclosure-audit.md`, `projects/kw-07/README.md` |
| [navigation-model.md](navigation-model.md) | `information-architecture.md`, `user-journeys.md`, `functional-requirements.md` | `kw08_coverage_matrix.csv`, `kw08-4-iara-scientific-protocol.md` |
| [master-screen-specifications.md](master-screen-specifications.md) | `functional-requirements.md`, `jobs-to-be-done.md`, `mvp-definition.md` | `iara_panel_v2_rmb_2017_2026.csv`, `kw08_3_*`, `kw08_4_*`, `kw08_5_*_public.*`, `ana_availability_probe.json` |
| [wireflows.md](wireflows.md) | `user-journeys.md`, `information-architecture.md`, `problem-opportunity-map.md` | `kw08_3_prioritization_scenarios.csv`, `kw08_4_nb2_stability_diagnostics.csv`, `kw08_2_missing_data_taxonomy.csv` |
| [design-system-foundation.md](design-system-foundation.md) | `product-discovery-charter.md`, `information-architecture.md` | `kw08_5_disclosure_control_log.json`, `kw08_1_snis_sinisa_comparability_matrix.csv`, `fig01..fig11` |
| [interaction-and-state-model.md](interaction-and-state-model.md) | `problem-opportunity-map.md` (`RUI-01..08`), `information-architecture.md` (`§5`) | `kw08-1-missing-data-report.md`, `kw08-6-final-disclosure-audit.md` |
| [accessibility-and-responsive-guidelines.md](accessibility-and-responsive-guidelines.md) | `user-segments-and-archetypes.md`, `information-architecture.md` (`§6`) | `projects/kw-07/README.md`, `sources/kw-08/metadata-manifest.json` |
| [concept-validation-kit.md](concept-validation-kit.md) | `user-validation-plan.md`, `problem-opportunity-map.md` (`HIP-01..10`, `RUI-01..08`) | Dados públicos `kw08_5_*_public.csv`, `kw08_3_*`, `kw08_4_*` |
| [ux-ui-decisions.md](ux-ui-decisions.md) | `product-discovery-decisions.md`, `mvp-definition.md`, `product-roadmap.md` | [checklist-pd02.md](../../evaluations/pd-02/checklist-pd02.md) |
