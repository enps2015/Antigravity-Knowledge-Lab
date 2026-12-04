# Direção Visual v1 — IARA Data Hub (Proposta Evolutiva)

> **Aviso de Governança Visual (PD-03 §4):** Esta direção visual representa uma **proposta v1 coerente e testável**, evoluída a partir de [design-system-foundation.md](design-system-foundation.md) e das correções de [heuristic-evaluation.md](heuristic-evaluation.md). **Não deve ser considerada identidade visual definitiva** antes de avaliação formal com usuários reais e aprovação do proprietário do produto (`OPEN-PD03-01`). Permanece 100% independente de frameworks visuais ou motores gráficos.

---

## 1. Personalidade Visual: Científica, Tecnológica e Editorial

O sistema visual do IARA Data Hub traduz visualmente o encontro entre **observatório científico amazônico** e **jornalismo/publicação editorial rigorosa**:
- **Editorial clara:** fundos claros neutros de baixa fadiga ocular ("papel científico"), espaçamento generoso entre blocos narrativos e largura de linha contida (`60–75` caracteres) na leitura guiada.
- **Instrumental e tecnológica:** alinhamento preciso com `tabular-nums`, grades estruturadas, selos rastreáveis de versão/SHA-256 e divisores objetivos onde há quebra metodológica.
- **Zero folclorização:** a referência à Amazônia e à água (`IARA`) manifesta-se na sobriedade fluvial e estuarina da paleta e na atenção rigorosa ao território da RMB — nunca em ornamentos que compitam com gráficos ou alertas.

---

## 2. Paleta Cromática Científica e Tecnológica (Proposta v1 com Contraste `WCAG AA`)

Todos os valores hexadecimais abaixo servem como **referência semântica v1** para validação de contraste (`>= 4,5:1` em texto; `>= 3,0:1` em elementos gráficos/UI) sobre o fundo principal `#F8FAFC` / `#FFFFFF`:

| Papel Semântico | Cor de Referência (Hex) | Uso Exclusivo na Interface | Par de Contraste & Regra Não Cromática |
| :--- | :--- | :--- | :--- |
| **Superfície Base / Papel Científico** | `#F8FAFC` (Canvas) / `#FFFFFF` (Card) / `#F1F5F9` (Sutil) | Fundo da plataforma, cartões analíticos e gaveta `COMP-04` | Mantém máxima legibilidade de tabelas densas e SVGs |
| **Texto Principal / Secundário** | `#0F172A` (Ardósia Escura) / `#475569` (Ardósia Média) | Prosa editorial, títulos, eixos e metadados | `#0F172A` sobre `#FFFFFF` > `15:1`; `#475569` sobre `#FFFFFF` > `7:1` |
| **Primária Fluvial (Ação & Navegação)** | `#0F4C5C` (Azul-Petróleo Fluvial Profundo) | Links ativos, botões primários, seleção territorial ativa | Contraste > `8,5:1` com `#FFFFFF`; foco externo em `#0284C7` (`>= 3:1`) |
| **Acento Tecnológico (Inspeção / Ficha)** | `#1D4ED8` (Azul Analítico) | Gatilhos `"Ver método (11)"`, links de protocolo e destaque tabular | Sempre acompanhado de ícone/sublinhado claro |
| **Série de Dados Seguros para Daltonismo** | `#0072B2` (Azul), `#E69F00` (Âmbar), `#009E73` (Verde-Azulado), `#CC79A7` (Magenta) | Comparação de até `4` cenários/séries (`Okabe-Ito` adaptada) | Nunca usar par vermelho-verde isolado para "bom vs ruim" territorial |
| **Validado / Robusto (`epistemic.validado`)** | Texto `#065F46` / Fundo `#ECFDF5` / Borda `#6EE7B7` | Selos `Validado` e status `Robusto` (`M8`) | Sempre acompanhado de texto explícito (`[VALIDADO]`) |
| **Inconclusivo / Atenção Metodológica** | Texto `#92400E` / Fundo `#FFFBEB` / Borda `#FCD34D` | Status `Inconclusivo` (`M6`), `2026* parcial` (`EST-06`), `Exercitado` | Sempre pareado a ícone de aviso e hachura diagonal em barras/séries |
| **Ausência / Restrição `SDC` / Bloqueio** | Texto `#334155` / Fundo `#E2E8F0` / Hachura `#94A3B8` (`EST-04/05/07/10`) | `IBGE 2023`, `GM 2024 = Não`, `Sem estação INMET`, `Suprimido SDC k>=5` | **Nunca** usa cor de erro vermelho; usa cinza hachurado + rótulo literal |
| **Erro Técnico de Sistema (`EST-02`)** | Texto `#991B1B` / Fundo `#FEF2F2` / Borda `#FCA5A5` | Exclusivo para falhas técnicas de carregamento / arquivo corrompido | Reservado a falha técnica real, separando erro de sistema de lacuna científica |

---

## 3. Hierarquia Editorial e Sistema Tipográfico

- **Camada Editorial (`ARQ-04`, `ARQ-03`, leitura executiva `ARQ-02`):** títulos com peso claro (`font-weight: 600–700`), parágrafos em coluna máxima de `68ch` e bloco destacado **"O que os dados mostram / O que não afirmam"** logo abaixo do cabeçalho do módulo.
- **Camada Analítica (`ARQ-01`, técnicos `ARQ-02`, `ARQ-05`):** tabelas e KPIs usam obrigatoriamente **`tabular-nums`**, alinhamento à direita para valores quantitativos, unidade explícita em subtítulo de coluna (`AIH`, `/100k`, `%`, `mm`) e fonte monoespaçada para `cod_ibge_7` (`1501402`), subcategorias `CID-10` e `SHA-256`.

---

## 4. Linguagem Visual para Mapas, Gráficos, Tabelas, Incerteza e Ausências

### 4.1 Visualizações Geográficas (`8` Municípios da RMB)
- **Fidelidade geométrica sem interpolação:** renderizar limites oficiais dos `8` municípios (`Belém`, `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`, `Castanhal`, `Barcarena`), identificando `Barcarena (1501303)` quando análises compararem histórico pré-2023 vs pós-2023.
- **Textura para exclusões e cegueira de estação:**
  - Em `M2` (`SINISA 2024`): hachura diagonal cinza sobre `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` + legenda `Excluído: IES0001 ausente (GM 2024)`.
  - Em `M5` (`Clima`): pontos destacados para `A201` (`Belém`) e `A202` (`Castanhal`) + preenchimento neutro hachurado nos outros `6` municípios (`Sem estação INMET local`).

### 4.2 Gráficos e Tabelas Científicas
- **Quebra física `SNIS | SINISA` (`M4`):** linha vertical contínua marcada `"Mudança de Regime (2022 -> 2023)"`, interrompendo todas as séries lineares.
- **Sinalização `2026* parcial` (`M1`, `M3`, `M5`):** barras hachuradas / linhas tracejadas + asterisco `*` + nota *"9 meses (Jan–Set)"*.
- **Incerteza em modelos (`M6`):** todo ponto estimado (`IRR` ou `rho`) é desenhado obrigatoriamente com barra de **`IC95%`**, linha de referência nula (`IRR = 1,0` ou `rho = 0,0`) e rótulo `p_Holm`. Pontos influentes (`2023-01 Cook D = 0,9326`) recebem marcador geométrico distinto (losango anotado).
- **Zero real vs Lacuna em Tabelas (`M3`, `M7`):** `0` aparece em negrito discreto com borda de pílula neutra clara e legenda `"Zero observado"`, enquanto ausências exibem texto curto claro (`Não publ.`, `Sem prest.`, `S/ Estação`, `Suprimido SDC`).

---

## 5. Coerência Visual Entre Desktop, Tablet e Mobile

| Dispositivo | Proposta Visual e Ergonomia | Garantia de Identidade Única |
| :--- | :--- | :--- |
| **Desktop (`>= 1280px`)** | Grid `12` colunas (`max-width 1320px`); `4` cenários lado a lado (`M2`), painel duplo gráfico + tabela de `4` lags (`M6`), gaveta lateral deslizante `420px` para a Ficha de `11` campos (`COMP-04`) sem cobrir a visualização central. | Mesma paleta `#F8FAFC` / `#0F4C5C`, mesmos selos epistêmicos e `COMP-17` no topo. |
| **Tablet (`768–1279px`)** | Grid `8` colunas; grade `2 × 2` para os `4` cenários (`M2`); gráfico empilhado sobre tabela com coluna-chave fixa; `COMP-04` em folha inferior (*bottom sheet*) ou painel inferior expansível. | Mantém `COMP-02` e `COMP-03` sempre visíveis acima da dobra. |
| **Mobile (`< 768px`)** | Grid `4` colunas; menu recolhido preservando **Seletor Territorial + Toggle Dual (`HEUR-02`)** visíveis; tabelas longas transformadas em **cartões empilhados por município/lag (`HEUR-10`)**; `COMP-17` compacto (`"2 avisos científicos [Ver]"`); mapa acompanhado imediatamente de lista ordenada acessível. | Mantém 100% dos guardrails (`AIH != pessoa`, `2026* parcial`, `Inconclusivo`) sem ocultar em hover. |
