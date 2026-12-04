# Resultados de Walkthroughs Internos e Prontidão de Validação — PD-03

> **Declaração Epistêmica Obrigatória ([AGENTS.md](../../AGENTS.md) e PD-03 §6):** Este documento registra **exclusivamente** os resultados de **walkthroughs cognitivos internos e testes de consistência documental** executados sobre os wireflows (`8` módulos) e especificações de protótipo (`PROTO-M1`, `PROTO-M2`, `PROTO-M6`, `PROTO-M7`). **Nenhuma sessão com participante real foi executada, nenhum participante foi recrutado e nenhum resultado empírico humano foi inventado.** O status da pesquisa com usuários reais ([concept-validation-kit.md](concept-validation-kit.md)) permanece **`Não Validado — pendente autorização`**.

---

## 1. Separação de Níveis Epistêmicos

| Tipo de Verificação | Escopo Avaliado | Nível Epistêmico Atual | O que Prova vs. O que Não Prova |
| :--- | :--- | :---: | :--- |
| **Walkthrough Interno + Revisão Heurística** | Percursos dos `16` JTBDs e `4` estímulos de teste nos `8` módulos (`PD-02` + `PD-03`) | **`Exercitado` (interno em especificações)** | Prova completude de fluxo, paridade de dados públicos `KW-08.5`/`08.6` e ausência de contradições entre telas. **Não prova compreensão real por usuários finais.** |
| **Verificação Automatizada de Artefatos** | Links relativos, UTF-8, higiene e preservação `KW-08`/`SDC k >= 5` (`pytest`) | **`Validado`** | Prova integridade estrutural e ausência de vazamento `Option C` nos documentos e matrizes públicas. |
| **Pesquisa com Usuários Reais (`HIP-01..10`)** | Execução do `concept-validation-kit.md` com `12–16` participantes reais (`ARQ-01..04`) | **`Não Validado` (aguarda campo)** | Só será promovido após autorização formal, recrutamento ético e sessões observadas reais (`OPEN-PD03-02`). |

---

## 2. Walkthrough Sistemático por Tarefa dos `16` JTBDs (`JTBD-01` a `JTBD-16`)

Cada JTBD definido em [jobs-to-be-done.md](../discovery/jobs-to-be-done.md) foi percorrido ponta a ponta nas especificações de [wireflows.md](wireflows.md), [full-module-wireflows.md](full-module-wireflows.md) e [prototype-specifications.md](prototype-specifications.md):

| JTBD | Percurso Verificado (`Telas`) | Dados Públicos Conferidos no Fluxo | Desvio Detectado no Walkthrough & Correção Aplicada | Status Interno / Dependência Externa |
| :--- | :--- | :--- | :--- | :--- |
| **`JTBD-01`** | `M1` → `M2` (`A–D`) | `kw08_3_prioritization_scenarios.csv` (`Barcarena 0,9184`, `Belém 1,0000` em C) | Excesso de densidade visual no mobile (`HEUR-03`/`HEUR-10`) → cartões empilhados + resumo `Top 3` | Fluxo completo; testa `HIP-01` em campo |
| **`JTBD-02`** | `M2` (`Censo` ↔ `SINISA`) → `M4` → `M7` | `kw08_4_territorial_sensitivity_matrix.csv` (`n=5`, `3` `EXCLUIDO_IES0001_AUSENTE`) | Falta de retorno rápido ao sair de `M2` para `M7` (`HEUR-14`) → adicionado `COMP-18` | Fluxo completo; testa `HIP-04` em campo |
| **`JTBD-03`** | `M1` → `M5` / `M3` → `M6` | `58m` vs `64m`, `4` lags + `p_Holm`, `70/72 p >= 0,05`, `Ljung-Box lag 12 p = 0,0168` | Faltava aviso automático quando usuário chegava com território `!= Belém` (`HEUR-04`) e resumo pré-grade `72` (`HEUR-13`) → corrigidos em `PROTO-M6` | Fluxo completo; testa `HIP-07` em campo |
| **`JTBD-04`** | `M6` (Bancada `LOO n=8`) → `M8` | Potência `22,1%` (`n=8`), `17,9%` (`n=5`); `LOO` `Fossa` vs `SUS-Dep` (`+0,5952` / `+0,0476 <5`) | Necessidade de tradução editorial direta (`HEUR-11`) → cartão `"O que isso significa"` adicionado em `M6` | Fluxo completo; testa `HIP-07` em campo |
| **`JTBD-05`** | Qualquer módulo → `COMP-04` → `M7`/`M8` | Todos os `11` campos preenchidos com fontes reais (`RF-TR-01..11`) | Risco de fade-out se usuário se perder no deep-link (`HEUR-14`) → `COMP-18` garante volta em `1` clique | Fluxo completo; testa `HIP-02` em campo |
| **`JTBD-06`** | `M3`/`M4`/`M5` → `M7` (Aba `Ausências vs Zeros`) | `221` ausências (`112/63/44/2`) vs `9` zeros `MOV` e `46`/`59` `DIAS_PERM == 0` | Risco de traço `-` parecer vazio (`HEUR-07`) → célula literal `Sem prestador (GM24)` e símbolo `[0]` distinto | Fluxo completo; testa `HIP-09` em campo |
| **`JTBD-07`** | `M1` → `M3` (`RES` ↔ `MOV` + `2026*`) | Ponte `2.425 = 2.248 + 177`; `1.318` (`2025`) vs `930*` (`9m`); `188` lag `2024->2025` | Eixo Y de gráficos precisava negar explicitamente "pessoas" (`HEUR-06`) → título obrigatório `≠ pessoas` | Fluxo completo; testa `HIP-03`, `HIP-08` |
| **`JTBD-08`** | `M1` → `M4` (`3` camadas + `ACERTAR`) | `SNIS 2017–2022` \| `SINISA 2023–2024`; `IAG0001` parcial; `IES0001 != IN056` | Nenhum conflito após incluir `Censo 2022 (8/8)` lado a lado na mesma tabela | Fluxo completo; testa `HIP-04` |
| **`JTBD-09`** | `M1` / `M6` / `M7` → `M8` (`Matriz Separada`) | `kw08_3_evidence_review_separated.csv` (`Integridade` vs `Epi` vs `Lacuna`) | Popover `COMP-07` evita troca de página só para ler conceito básico (`HEUR-08`) | Fluxo completo; testa `HIP-02`, `HIP-07` |
| **`JTBD-10`** | `M1` → `M5` (`A201`/`A202` + `ANA`) | `A201` (`91,27%`), `A202` (`53,87%..99,92%`), `6/8` hachura, `ANA` omitida (`401/404/500`) | Estações externas podiam induzir extrapolação (`HEUR-12`) → seção rotulada `NÃO aplicável à RMB` | Fluxo completo |
| **`JTBD-11`** | `M2` → `M4` → `M3` → `M8` (`Citação/Export`) | Pacote com cenários `A–D` + nota técnica e versão `KW-08.6` | Formatos exatos (`PDF`, `CSV`, texto) dependem de escolha real do usuário (`HIP-05`) | Fluxo completo; formato final a validar (`HIP-05`) |
| **`JTBD-12`** | `M1` → `M7` → `M4` → `M8` (`Editorial`) | `640` linhas long != `640` indep.; `4` categorias de ausência; `Censo` vs `SINISA` | Carga de alertas inicial (`HEUR-01`) reduzida com `COMP-17` consolidado | Fluxo completo; testa `HIP-10` em campo |
| **`JTBD-13`** | `M1 (Editorial)` → `M2` → `M4/M3` → `M8` | Quadros `"O que mostra / não afirma"` e citação pronta com ressalvas | Toggle Dual escondido em menu mobile (`HEUR-02`) corrigido mantendo-o fixo no topo mobile | Fluxo completo; testa `HIP-02`, `HIP-03` |
| **`JTBD-14`** | Lab Local `iara-hub` → `M7` (Aba `Downloads/Lab`) | `verify`/`run`, `SHA-256`, manifesto `73` Web / `34` `Option C` | Nenhuma inconsistência; paridade CLI ↔ Web preservada | Fluxo completo (`Validado` localmente `KW-07`/`08`) |
| **`JTBD-15`** | Portão `SDC` (`RF-T-02`) → `M3`/`M7` | `>99%` urgência `2026*`, `Outros 12/13`, `Marituba + Ananindeua 9` | Conferida ausência integral de células `< 5` e arquivos `Option C` nos payloads de `PROTO-M1..M7` | Fluxo completo (`Validado` em `test_kw08_integrity`) |
| **`JTBD-16`** | `M7` (`Cobertura 8×10`) → `M5` / `M8` | Marcadores `2026* parcial`, `SINISA 2025–2026 não publicado`, `ANA omitida` | Nenhuma inconsistência; gates condicionais claros no roadmap | Fluxo completo |

---

## 3. Dry-Run Interno de Consistência dos `4` Testes Conceituais (`TESTE-01..04`)

Conferência interna dos estímulos descritos em [concept-validation-kit.md](concept-validation-kit.md) contra os protótipos especificados em [prototype-specifications.md](prototype-specifications.md) e wireflows de `M1..M8`:
- **`TESTE-01` (Prioridade sem Ranking Único):** todos os números de `Cenários A–D` (`Barcarena 0,9184`, `Belém 1,0000`, `Santa Izabel 0,8736`, `Benevides 1,0000`), alternância `SINISA n=5` (`Castanhal 1º`) e hachura dos `3` excluídos estão presentes e consistentes em `PROTO-M2`.
- **`TESTE-02` (Lacuna vs Zero Real e Ano Parcial):** `Benevides` (`7,17%` esgoto ligado no `Censo 2022` vs `Sem prestador GM 2024`), `2025 (1.318)` vs `2026* (930* em 9m)` e `0` AIHs locais reais estão consistentes entre `TELA-M4`, `TELA-M3` e `PROTO-M7`.
- **`TESTE-03` (Auditoria pela Ficha `11` Campos):** botão `"Ver método (11)"` padronizado em `COMP-08`, `COMP-11` e `COMP-12`, com payload real completo da ponte `2.425 = 2.248 + 177` e `AIH != pessoa` visível na Camada 1.
- **`TESTE-04` (Resultado Inconclusivo):** contraste entre `rho = 0,3480 (p = 0,0074)` e ajuste `70/72 NB2 p >= 0,05` + `p_Holm = 1,0` + `Ljung-Box lag 12 p = 0,0168` + cartão editorial explícito (`HEUR-11`) integralmente refletido em `PROTO-M6` e `TELA-M8`.

---

## 4. Prontidão do Kit de Pesquisa com Usuários Reais

| Componente do Kit | Situação Atual | Pré-Requisito para Execução Real |
| :--- | :--- | :--- |
| Estímulos de baixa/alta especificação com dados `SDC k >= 5` | **Pronto** (`wireflows.md` + `full-module-wireflows.md` + `prototype-specifications.md`) | Montagem em protótipo clicável leve ou lâminas estáticas (`OPEN-UX-03`) |
| Roteiro não indutivo e `4` tarefas + rubrica `RUI-01..08` | **Pronto** ([concept-validation-kit.md](concept-validation-kit.md)) | Revisão institucional do TCLE/LGPD |
| Recrutamento (`12–16` participantes `ARQ-01..04`) e sessões | **Não iniciado (Zero participantes inventados)** | Autorização expressa do proprietário do produto (`OPEN-PD03-02`) |
