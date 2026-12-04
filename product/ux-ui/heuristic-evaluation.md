# Revisão Heurística Integral dos Oito Módulos — IARA Data Hub (PD-03)

> **Distinção Epistêmica Obrigatória ([AGENTS.md](../../AGENTS.md) e PD-03 §3):** Este documento registra uma **avaliação heurística interna (inspeção especializada sobre a arquitetura, especificações, wireflows e modelo de estados da `PD-02` e `PD-03`)**, classificada como **`Exercitado` internamente sobre artefatos de design**. **Não substitui nem equivale à validação empírica com usuários reais**, que permanece **`Não Validado — pendente pesquisa autorizada`** ([concept-validation-kit.md](concept-validation-kit.md)).

---

## 1. Critérios e Escopo da Inspeção

Os `8` módulos (`M1` a `M8`) foram avaliados sistematicamente segundo `8` dimensões heurísticas integradas às heurísticas clássicas de usabilidade e rigor epistêmico do IARA:
1. **Consistência visual e funcional (`D1`)**
2. **Hierarquia da informação (`D2`)**
3. **Carga cognitiva (`D3`)**
4. **Prevenção de interpretações incorretas `RUI-01..08` (`D4`)**
5. **Acessibilidade `WCAG 2.1 AA` (`D5`)**
6. **Responsividade (`D6`)**
7. **Descoberta de funcionalidades (`D7`)**
8. **Coerência entre `Editorial Guiada` e `Analítica Completa` (`D8`)**

---

## 2. Matriz de Saúde Heurística por Módulo (`Pré-Correção → Pós-Correção PD-03`)

Legenda: `OK` = sem problema crítico; `M` = melhoria média aplicada; `A` = problema de alta severidade detectado e corrigido nas especificações `PD-03`.

| Módulo | `D1` Consist. | `D2` Hierarq. | `D3` Carga Cog. | `D4` Anti-Erro | `D5` Acessib. | `D6` Respons. | `D7` Descoberta | `D8` Dualidade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`M1` Visão Geral** | `OK` | `M` (`HEUR-05`) | `A` (`HEUR-01`) | `OK` | `OK` | `M` (`HEUR-02`) | `M` (`HEUR-05`) | `OK` |
| **`M2` Inteligência Territorial** | `OK` | `OK` | `A` (`HEUR-03`) | `OK` | `M` (`HEUR-09`) | `A` (`HEUR-10`) | `OK` | `M` (`HEUR-11`) |
| **`M3` Saúde** | `OK` | `OK` | `M` (`HEUR-01`) | `A` (`HEUR-06`) | `OK` | `M` (`HEUR-10`) | `OK` | `OK` |
| **`M4` Saneamento** | `OK` | `OK` | `OK` | `M` (`HEUR-07`) | `OK` | `OK` | `M` (`HEUR-08`) | `OK` |
| **`M5` Clima** | `OK` | `OK` | `M` (`HEUR-01`) | `OK` | `OK` | `OK` | `M` (`HEUR-12`) | `OK` |
| **`M6` Laboratório Científico** | `OK` | `A` (`HEUR-04`) | `A` (`HEUR-13`) | `OK` | `M` (`HEUR-09`) | `M` (`HEUR-10`) | `M` (`HEUR-04`) | `A` (`HEUR-11`) |
| **`M7` Dados & Qualidade** | `M` (`HEUR-14`) | `OK` | `M` (`HEUR-14`) | `OK` | `OK` | `M` (`HEUR-10`) | `A` (`HEUR-14`) | `OK` |
| **`M8` Evidências & Métodos** | `OK` | `OK` | `OK` | `OK` | `OK` | `OK` | `M` (`HEUR-08`) | `OK` |

---

## 3. Catálogo de Problemas Encontrados, Severidade e Correções Aplicadas (`HEUR-01` a `HEUR-14`)

| ID | Módulo(s) / Dimensão | Problema Detectado na Inspeção Interna | Severidade | Correção Prescrita e Incorporada na `PD-03` |
| :--- | :--- | :--- | :---: | :--- |
| **`HEUR-01`** | `M1`, `M3`, `M5` / `D3` Carga Cognitiva | Empilhar múltiplos banners inteiros de alerta na `Zona 3` empurra o conteúdo principal abaixo da primeira dobra em laptops (`768px` altura). | **Alta** | Criar o componente **`COMP-17` (Faixa Consolidada de Alertas Epistêmicos)**: mostra linha-resumo compacta de `1–3` avisos críticos sempre visível e expande texto completo sob clique sem perder prioridade visual. |
| **`HEUR-02`** | Todos / `D6` & `D7` Mobile | Em telas `< 768px`, recolher a barra utilitária junto ao menu principal escondia o alternador `Editorial Guiada / Analítica Completa` (`COMP-03`) e o seletor municipal. | **Alta** | Fixar **Seletor Territorial + Toggle Dual** sempre acessíveis logo abaixo do cabeçalho compacto no mobile (recolhendo apenas links dos `8` módulos no menu). |
| **`HEUR-03`** | `M2` / `D3` Carga Cognitiva | Mostrar simultaneamente `4` listas de `8` municípios + mapa + matriz ampla de sensibilidade gera poluição inicial para `ARQ-04` e `ARQ-02`. | **Alta** | No modo `Editorial Guiada`, exibir pódio comparativo resumido (`Top 3` de cada cenário `A–D` + variação de `Belém`/`Barcarena`) com expansão imediata para a matriz `8 × 6` completa. |
| **`HEUR-04`** | `M6` / `D2` & `D7` Escopo | Quando um usuário navega de outro município (ex.: `Barcarena`) até `M6`, não ficava claro antes das abas que a série temporal (`58m`/`64m`) só existe para **Belém (`A201`)**, enquanto `Barcarena` aparece apenas em `LOO (n=8)`. | **Alta** | Injetar **Banner de Transição de Escopo Automático** no topo de `M6` destacando: *"Série mensal restrita a Belém (A201); seu município selecionado permanece ativo na aba `LOO n = 8`."* |
| **`HEUR-05`** | `M1` / `D2` & `D7` Visão Geral | A mistura entre "Números-chave RMB" e "Atalhos JTBD" competia por atenção no primeiro olhar sem destacar o princípio dual (*explorar + como foi produzido*). | **Média** | Separar visualmente a faixa **"O que mostram / O que não afirmam"** logo acima dos KPIs e posicionar gatilhos `"Ver método (11)"` uniformemente alinhados na base dos cartões. |
| **`HEUR-06`** | `M3` / `D4` Prevenção `RUI-01` | Em gráficos de tendência anual/mensal (`M3`), um leitor rápido olha o eixo Y sem notar que `1.318` conta **AIHs**, não pessoas, mesmo havendo nota na Zona 3. | **Alta** | Obrigar o rótulo **`AIHs aprovadas A00–A09 (eventos SUS, ≠ pessoas)`** diretamente no título do gráfico e no título da coluna tabular (`COMP-11`, `COMP-12`). |
| **`HEUR-07`** | `M4` / `D4` & `D7` Saneamento | Em `SINISA 2024`, mostrar traço `-` ou vazio em `Benevides`, `Santa Bárbara` e `Santa Izabel` pode ainda sugerir "falta de coleta de tabela" em vez de **declaração negativa municipal `GM 2024 = Não`**. | **Média** | Padronizar célula textual explícita **`Sem prestador (GM24)`** pareada à coluna vizinha do **`Censo 2022`** na mesma tabela (`full-module-wireflows.md`). |
| **`HEUR-08`** | `M4`, `M8` / `D7` Descoberta | Fórmulas `ACERTAR` e definições do glossário podem parecer distantes se exigirem troca de página completa no meio da leitura de uma tabela. | **Média** | Manter abertura *in-loco* via `COMP-07` (popover de definição curta + fórmula) reservando `M8` para visão sistêmica, matriz e gerador de citações. |
| **`HEUR-09`** | `M2`, `M6` / `D5` Acessibilidade | Gráficos com hachuras e intervalos `IC95%` precisam de leitura estruturada equivalente caso o usuário utilize leitor de tela ou ampliação de texto. | **Média** | Tornar obrigatório em `design-system-v1.md` que todo `COMP-12` (Gráfico) e `COMP-13` (Mapa) tenha botão irmão **"Ver tabela acessível"** e resumo textual de 1 frase. |
| **`HEUR-10`** | `M2`, `M3`, `M6`, `M7` / `D6` Mobile | Tabelas com `6` a `8` colunas (`Matriz Sensibilidade`, `4 Lags`, `Cobertura 8×10`) quebram ou exigem zoom no celular se renderizadas apenas como tabela rígida. | **Alta** | Definir padrão de **Cartão Empilhado por Município/Lag** em `< 768px` para `M2`/`M3`/`M6` e rolagem horizontal com **primeira coluna congelada** e indicador de scroll em `M7`. |
| **`HEUR-11`** | `M2`, `M6` / `D8` Dualidade | No modo `Editorial Guiada`, havia risco de `M6` parecer "vazio" ou técnico demais em comparação com `M1`, causando quebra de tom. | **Alta** | Adicionar cartão de tradução editorial fixa no topo de cada aba de `M6` (*"Em linguagem direta: o que este teste mostra"*) mantendo os mesmos `4` lags e `IC95%` visíveis abaixo. |
| **`HEUR-12`** | `M5` / `D7` Estações Externas | Ao listar `A227 Soure`, `A213 Tomé-Açu` e `A236 Cametá`, usuários podem tentar usar `A213` (`99,95%`) para representar municípios da RMB. | **Média** | Rotular a seção como **`Referências externas de distância (NÃO aplicáveis aos municípios da RMB)`** com badge visual separado de `A201`/`A202`. |
| **`HEUR-13`** | `M6` / `D3` Grade `72 NB2` | Abrir diretamente uma tabela de `72` linhas de modelos `NB2` intimida `ARQ-02`/`ARQ-03` antes de entender o achado agregado. | **Alta** | Exibir primeiro o **Resumo de Estabilidade (`70/72 p >= 0,05` | `IRR 0,9138–1,1349` | `2023-01 Cook D = 0,9326`)** e oferecer expansão/filtro da grade completa de `72` linhas logo abaixo. |
| **`HEUR-14`** | `M7` / `D1` & `D7` Navegação | Usuários que clicam em um deep-link de lacuna a partir de `M3`/`M4` até `M7` perdem o caminho rápido de volta ao gráfico que estavam analisando. | **Alta** | Criar o componente **`COMP-18` (Breadcrumb de Retorno Contextual)**: barra fixa no topo de `M7`/`M8` quando acessados via deep-link (`"← Voltar para Saneamento (Benevides)"`). |

---

## 4. Limitações desta Revisão Heurística

1. Trata-se de **inspeção analítica interna** sobre wireflows e especificações textuais — **não captura erros reais de interpretação humana**, velocidade real de busca visual nem reações emocionais à ausência de ranking único.
2. Todas as correções acima (`COMP-17`, `COMP-18`, cards mobile, resumos pré-tabela) continuam dependendo de teste empírico futuro via [concept-validation-kit.md](concept-validation-kit.md) após autorização.
