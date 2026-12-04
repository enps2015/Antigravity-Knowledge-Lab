# Decisões UX/UI, Limitações e Rastreabilidade — PD-03

> **Governança:** Consolida as decisões operacionais reversíveis tomadas durante a **PD-03** (`DEC-PD03-01..12`), o balanço entre problemas resolvidos e limitações remanescentes, as pendências que exigem decisão externa (`OPEN-PD03-01..05`) e a rastreabilidade completa desde a fundação científica **KW-01..KW-08**.

---

## 1. Decisões Operacionais Reversíveis Tomadas na PD-03 (`DEC-PD03-01` a `DEC-PD03-12`)

| ID | Decisão Tomada | Alternativa Descartada | Vínculo (`HEUR` / `KW-08`) | Reversibilidade |
| :--- | :--- | :--- | :--- | :--- |
| **`DEC-PD03-01`** | Completar wireflows detalhados de `TELA-M3`, `TELA-M4`, `TELA-M5` e `TELA-M8` com os mesmos `9` blocos da PD-02. | Manter esses `4` módulos apenas como lista textual até a fase de código. | PD-03 §2; uniformiza todos os `8` módulos. | Alta. |
| **`DEC-PD03-02`** | Consolidar múltiplos avisos de topo no componente **`COMP-17` (Faixa Consolidada de Alertas Epistêmicos)** expansível. | Empilhar `3–4` banners inteiros na `Zona 3`, empurrando gráficos para fora da tela. | Corrige **`HEUR-01`** (Severidade Alta). | Alta. |
| **`DEC-PD03-03`** | Manter **`COMP-02` (Território)** e **`COMP-03` (Toggle Dual)** fixos e visíveis no mobile mesmo com menu recolhido. | Esconder seletor e alternador dual dentro do menu recolhível mobile. | Corrige **`HEUR-02`** (Severidade Alta). | Alta. |
| **`DEC-PD03-04`** | Inserir **`COMP-18` (Breadcrumb de Retorno Contextual)** sempre que o usuário entrar em `M7`/`M8` por deep-link. | Exigir uso do botão voltar do navegador ou reinício pelo menu superior. | Corrige **`HEUR-14`** (Severidade Alta). | Alta. |
| **`DEC-PD03-05`** | Em `TELA-M3` e `PROTO-M1..M7`, declarar `≠ pessoas` nos títulos dos eixos e colunas de `AIH`. | Confiar apenas no aviso geral no topo da tela. | Corrige **`HEUR-06`** (`RUI-01`, Severidade Alta). | Baixa (regra de rigor). |
| **`DEC-PD03-06`** | Em `TELA-M6`, injetar banner automático de escopo se `territorio != Belém`, exibir resumo pré-grade antes das `72` linhas `NB2` e manter cartão editorial traduzido acima das bancadas. | Abrir diretamente tabela densa de `72` linhas ou deixar `M6` sem tradução na visão `Editorial Guiada`. | Corrige **`HEUR-04`**, **`HEUR-11`** e **`HEUR-13`** (Severidade Alta). | Média/Alta. |
| **`DEC-PD03-07`** | Em `TELA-M4`, substituir qualquer célula vazia de `IES0001` nos `3` municípios `GM 2024 = Não` pelo rótulo literal **`Sem prestador (GM24)`** pareado ao `Censo 2022`. | Exibir `-` ou célula em branco que sugira falha de planilha. | Corrige **`HEUR-07`** (`RUI-04`). | Baixa (regra científica). |
| **`DEC-PD03-08`** | Em `TELA-M5`, separar e rotular estações vizinhas (`A213`, `A227`, `A236`) como **referências geográficas não aplicáveis à RMB**. | Listar junto a `A201`/`A202` sem aviso explícito de inaplicabilidade. | Corrige **`HEUR-12`**. | Baixa (regra científica). |
| **`DEC-PD03-09`** | Exigir botão irmão **"Ver tabela acessível"** + resumo de 1 frase em todo `COMP-12` (Gráfico) e `COMP-13` (Mapa), e cartões empilhados no mobile (`< 768px`). | Renderizar gráficos SVG sem tabela equivalente nem adaptação de tabelas largas para celular. | Corrige **`HEUR-09`** e **`HEUR-10`** (`WCAG 2.1 AA`). | Alta. |
| **`DEC-PD03-10`** | Propor paleta científica/tecnológica v1 baseada em papel neutro `#F8FAFC`, fluvial `#0F4C5C`, escala *Okabe-Ito* para séries e cinza hachurado para ausências/`SDC` (**não definitiva**). | Escolher identidade visual fechada ou usar verde/vermelho como única codificação territorial. | PD-03 §4 (`visual-direction.md`, `design-system-v1.md`). | Alta (sujeita a avaliação). |
| **`DEC-PD03-11`** | Alimentar `prototype-specifications.md` exclusivamente com números reais públicos sanitizados `KW-08.5`/`08.6` (`SDC k >= 5`). | Usar dados fictícios de preenchimento ou números de arquivos locais `Option C`. | PD-03 §5; `kw08-6-final-disclosure-audit.md`. | Baixa (requisito `SDC`). |
| **`DEC-PD03-12`** | Manter neutralidade tecnológica total (`0` backend, `0` framework JS/CSS, `0` banco de dados definidos nesta etapa). | Antecipar stack técnica antes da validação UX e revisão arquitetural. | PD-03 §8 e `DEC-PD01-12` / `DEC-PD02-12`. | Alta (próxima etapa). |

---

## 2. Problemas Encontrados vs. Limitações Remanescentes

- **Resolvidos nas especificações PD-03:** todos os `14` achados heurísticos internos (`HEUR-01..14`) — incluindo `7` problemas de severidade **Alta** relacionados a fadiga de banners, descoberta mobile do alternador dual, densidade inicial em `M2`/`M6`, microcopy anti-erro `AIH != pessoas`, tabelas no mobile e breadcrumb de retorno em `M7`/`M8`.
- **Limitações explicitamente mantidas em aberto:**
  1. Ausência persistente de `Product Brief v1.0` e `Plano Diretor UX/UI Engineering` no repositório (`OPEN-01`).
  2. **`HIP-01..10` permanecem sem validação empírica com usuários reais** — revisão heurística e walkthroughs internos não substituem testes humanos em campo.
  3. Identidade visual v1 ([visual-direction.md](visual-direction.md)) ainda é provisória; decisões finais de marca/estética e de arquitetura técnica de software permanecem abertas.
  4. Cobertura científica permanece restrita à base `KW-08.6` (`RMB`, `2017–2026*` parcial, sem `ANA/SNIRH` e sem modelos preditivos).

---

## 3. Questões em Aberto para a Próxima Fase (`OPEN-PD03-01` a `OPEN-PD03-05`)

| ID | Questão Pendente | Origem Anterior | Quando Decidir |
| :--- | :--- | :--- | :--- |
| **`OPEN-PD03-01`** | Avaliar e aprovar (ou ajustar) a **Direção Visual v1** e confirmar ausência/substituição de `Product Brief v1.0` e `Plano Diretor UX/UI`. | `OPEN-01`, `OPEN-UX-01/04` | Antes de congelar identidade visual definitiva. |
| **`OPEN-PD03-02`** | Autorizar recrutamento (`12–16` participantes `ARQ-01..04`) e execução real de [concept-validation-kit.md](concept-validation-kit.md). | `OPEN-06`, `OPEN-UX-02` | Idealmente **antes** da implementação de produção do frontend. |
| **`OPEN-PD03-03`** | Decidir o formato de estímulo de campo: protótipo clicável estático offline (sem backend, consumindo JSONs públicos `KW-08.5`) vs wireframes anotados. | `OPEN-UX-03` | Na abertura do próximo bloco de validação/prototipagem. |
| **`OPEN-PD03-04`** | Iniciar definição de **Arquitetura Técnica da Camada Web + Integração `iara-hub`** (escolha de stack, geração estática vs serviço, pipeline CI de portão `SDC k >= 5`). | `OPEN-03`, `OPEN-UX-06` | Próxima fase recomendada pós-PD-03. |
| **`OPEN-PD03-05`** | Encaminhamento Git ordenado das pendências acumuladas (`KW-08` docs pós-commit, `PD-01`, `PD-02`, `PD-03`) quando autorizado. | `OPEN-07` | Mediante revisão e autorização explícita do responsável. |

---

## 4. Matriz de Rastreabilidade End-to-End (`KW-08 <-> PD-01 <-> PD-02 <-> PD-03`)

| Eixo | `KW-04..KW-08` (Dados & Ciência) | `PD-01` (Discovery) | `PD-02` (Arquitetura & Wireflows Base) | `PD-03` (Refinamento, 8 Wireflows & Visual v1) |
| :--- | :--- | :--- | :--- | :--- |
| **Exploração Territorial (`M1`, `M2`)** | `kw08_3_territorial_*`, `kw08_4_territorial_sensitivity_*` | `JTBD-01/02`, `RF-M1/M2` | `TELA-M1`, `TELA-M2` (`wireflows.md`), `TESTE-01` | `HEUR-01..05/10`, `PROTO-M1`, `PROTO-M2`, mapa com hachura `n=5` |
| **Saúde, Saneamento, Clima (`M3`, `M4`, `M5`)** | `kw08_5_sih_*_public.*`, `sinisa_2024_*`, `inmet_*`, `ana_probe` | `RF-M3/M4/M5`, `RUI-01..08` | Fluxos funcionais (`master-screen-specifications.md`), `EST-03..10` | `TELA-M3`, `TELA-M4`, `TELA-M5` em [full-module-wireflows.md](full-module-wireflows.md) + `HEUR-06/07/12` |
| **Lab Científico (`M6`)** | `kw08_2_belem_*`, `kw08_4_nb2_*`, `kw08_2_sanitation_loo*` | `JTBD-03/04`, `RF-M6` | `TELA-M6` (`wireflows.md`), `TESTE-04` | `HEUR-04/11/13`, `PROTO-M6` com resumo `72 NB2` e banner de escopo |
| **Qualidade, SDC & Métodos (`M7`, `M8`)** | `kw08_2_missing_*`, `kw08_5_disclosure_*`, `kw08-4-iara-scientific-protocol.md` | `RF-M7/M8`, `RF-TR-01..11` | `TELA-M7` (`wireflows.md`), fluxo `M8`, `TESTE-02/03` | `TELA-M8` em `full-module-wireflows.md`, `PROTO-M7`, `COMP-18` retorno, walkthroughs `JTBD-01..16` |
| **Design System & Validação** | `AGENTS.md` (4 níveis) + `SDC k >= 5` | `user-validation-plan.md` (`HIP-01..10`) | `design-system-foundation.md`, `concept-validation-kit.md` | [visual-direction.md](visual-direction.md), [design-system-v1.md](design-system-v1.md), [ux-validation-results.md](ux-validation-results.md), [checklist-pd03.md](../../evaluations/pd-03/checklist-pd03.md) |
