# Arquitetura de Informação e Experiência — IARA Data Hub

> **Escopo Estrito (PD-01 §5 e §9):** Este documento define a arquitetura de informação, navegação global, hierarquia de conteúdo, blueprints estruturais de páginas, padrões de exploração, tratamento de estados de exceção/indisponibilidade, acessibilidade e responsividade. **Não** produz telas visuais finais, design system nem inicia implementação frontend, nem escolhe frameworks/bancos/provedores.

---

## 1. Arquitetura de Informação (AI) e Triangulação Central

A arquitetura do IARA Data Hub é estruturada ao redor de uma **triangulação obrigatória** que garante o cumprimento do princípio orientador:

1. **Exploração Territorial (`M2` Inteligência Territorial + `M1` Visão Geral):** responde *"Onde e em que contexto da RMB?"*
2. **Investigação Científica e Setorial (`M3` Saúde, `M4` Saneamento, `M5` Clima, `M6` Laboratório Científico):** responde *"O que acontece nos indicadores e o que os modelos mostram (ou não mostram)?"*
3. **Transparência de Evidências (`M7` Dados & Qualidade + `M8` Evidências & Métodos + Ficha de 11 Campos):** responde *"Como cada resultado foi produzido, com que lacunas e com qual nível de confiabilidade?"*

Nenhuma página analítica dos eixos `1` ou `2` pode existir isolada sem ligação contextual bidirecional ao eixo `3`.

```mermaid
flowchart TD
    Root["IARA Data Hub (Portal Híbrido)"] --> GlobalCtx["Barra de Contexto Persistente (Território RMB / Camada Editorial vs Técnica / Versão)"]
    Root --> M1["1. Visão Geral (Entrada Editorial & Panorama RMB)"]
    Root --> ExpTer["Eixo Territorial"]
    Root --> InvCie["Eixo Setorial e Científico"]
    Root --> Transp["Eixo Transparência e Rigor"]
    Root --> AdmOp["Transversal: Administração & Operação (Lab Local -> Portão SDC)"]

    ExpTer --> M2["2. Inteligência Territorial (Cenários A–D & Sensibilidade)"]
    InvCie --> M3["3. Saúde (SIH-RD / TABNET A00–A09 & Fluxo RES x MOV)"]
    InvCie --> M4["4. Saneamento (Censo 2022 + SNIS / SINISA Separados)"]
    InvCie --> M5["5. Clima (INMET A201/A202 & Status ANA Omitido)"]
    InvCie --> M6["6. Laboratório Científico (Séries Belém 72 NB2 & LOO n=8)"]
    Transp --> M7["7. Dados & Qualidade (Cobertura, Ausências, SDC k>=5 & SHA-256)"]
    Transp --> M8["8. Evidências & Métodos (Protocolo, 4 Níveis & Glossário)"]

    M2 <-->|"Triangulação Territorial-Setorial"| M3
    M2 <-->|"Triangulação Territorial-Setorial"| M4
    M3 <-->|"Série & Exposição"| M6
    M5 <-->|"Série & Exposição"| M6
    M2 -->|"Explica Lacunas & Exclusões"| M7
    M6 -->|"Classificação Epistêmica"| M8
    AdmOp -->|"Publica Agregados Seguros SDC k>=5"| M7
```

---

## 2. Hierarquia de Navegação Global e Secundária

### 2.1 Navegação Principal (Nível 1)
Organizada em grupos semânticos estáveis para evitar sobrecarga de `8` abas soltas sem relação explícita:
- **Início:** `1. Visão Geral` (`M1`)
- **Território e Domínios:** `2. Inteligência Territorial` (`M2`), `3. Saúde` (`M3`), `4. Saneamento` (`M4`), `5. Clima` (`M5`)
- **Rigor e Investigação:** `6. Laboratório Científico` (`M6`), `7. Dados & Qualidade` (`M7`), `8. Evidências & Métodos` (`M8`)
- **Utilitário Global de Cabeçalho:** Seletor de Território (`RMB Completa` ou um dos `8` municípios), Seletor de Densidade de Leitura (`Editorial Guiado` vs `Analítico Completo`), Acesso rápido ao `Glossário` e indicador de `Versão do Snapshot` (`IARA v2 / KW-08.6`).

### 2.2 Navegação Contextual Cruzada (Nível 2 e Links Laterais)
- **Persistência de filtro territorial:** escolher `Barcarena` ou `Belém` em `M2` mantém esse município pré-selecionado ao saltar para `M3`, `M4`, `M5` ou `M7` (ou exibe estado explícito em `M6` informando que modelagem mensal é restrita a `Belém A201`).
- **Âncora permanente "Como este resultado foi produzido":** todo cartão de métrica, tabela ou gráfico traz ação uniforme que abre a Ficha de Transparência (`11` campos) no próprio contexto, com link profundo para a entrada correspondente em `M7` (qualidade/arquivo fonte) e `M8` (método/definição).
- **Modo Híbrido (Selo de Origem Local/Web):** na camada Web pública, links para scripts e reprodução apontam para documentação e comandos `iara-hub` do laboratório local (`M7`), deixando clara a fronteira `Option C` (o que roda apenas localmente vs o que é explorável na Web).

---

## 3. Hierarquia de Conteúdo e Blueprint Estrutural das Páginas

Todas as páginas dos módulos `M1..M8` seguem uma **anatomia em 6 camadas verticais consistentes** (blueprint estrutural, independente de layout visual final):

| Camada | Função na Experiência | Regra Editorial e Epistêmica |
| :--- | :--- | :--- |
| **1. Cabeçalho de Módulo & Escopo** | Título, pergunta central que a página responde, classificação epistêmica predominante e data/versão da base | Deixa claro imediatamente o que é `Validado`, `Inconclusivo` ou `Não avaliável`. |
| **2. Barra de Contexto & Controles** | Filtros específicos (município, período, perspectiva `RES/MOV`, cenário `A–D`, fonte `Censo/SNIS/SINISA`) | Impede combinações inválidas (ex.: desabilita soma direta `2025 + 2026*` parcial). |
| **3. Faixa de Alertas Epistêmicos & Cobertura** | Avisos contextuais dinâmicos acionados pelo filtro atual (`IBGE 2023 nulo`, `IES0001 ausente`, `sem estação INMET`, `SDC aplicado`) | Nunca escondidos em rodapé minúsculo; proporcionais ao risco da leitura atual. |
| **4. Bloco Principal (Editorial + Visualização/Matriz)** | Síntese curta **"O que os dados mostram / O que não provam"** seguida do gráfico, mapa ou matriz comparativa | Camada `Editorial Guiado` destaca síntese e glossário; `Analítico Completo` expande parâmetros e intervalos. |
| **5. Inspetor "Como Este Resultado Foi Produzido" (`11` campos)** | Gaveta ou bloco estruturado exibindo `Fonte`, `Período`, `Território`, `Unidade`, `Denominador`, `Fórmula`, `Cobertura`, `Dados ausentes`, `Transformações`, `Versão` e `Limitações` | Obrigatório em todo bloco analítico (`RF-TR-01..11`), com botão de exportação com metadados. |
| **6. Rodapé de Triangulação** | Links diretos para módulos relacionados (ex.: "Ver explicação das lacunas em `M7`", "Ver protocolo em `M8`", "Explorar municípios em `M2`") | Mantém o usuário no ciclo Território ↔ Ciência ↔ Evidência. |

### 3.1 Arquitetura específica por tipo de página
- **Página Editorial/Síntese (`M1`, `M8`):** prioriza narrativa clara, cartões de evidência e navegação guiada; tabelas técnicas ficam em abas/acordeões secundários.
- **Página Territorial/Setorial (`M2`, `M3`, `M4`, `M5`):** prioriza contraste entre os `8` municípios, alternância de perspectivas (`Cenários A–D`, `RES x MOV`, `Censo x SNIS x SINISA`) e preservação de quebras/lacunas no eixo do tempo.
- **Página Científica (`M6`):** exibe obrigatoriamente **contraste lado a lado** (`Ingênuo vs Ajustado`, `4 lags juntos`, `IC95%` e diagnósticos residuais `Ljung-Box lag 6 & 12`, `Cook D`), evitando painéis que permitam selecionar apenas o resultado "mais significativo".
- **Página de Auditoria (`M7`):** prioriza matriz `município × ano × variável`, tabela de taxonomia de ausências, catálogo público `SHA-256` e log transparente de supressões `SDC k >= 5`.

---

## 4. Fluxos Principais e Padrões de Exploração

1. **Padrão "Exploração Segura por Comparação Múltipla" (`M2` / `M6`):** sempre que existir sensibilidade metodológica (`4` cenários em `M2`; `4` lags e `72` especificações em `M6`), a interface apresenta o **leque completo de comparação** antes do detalhe pontual, impedindo recorte oportunista.
2. **Padrão "Inspeção de Proveniência em Um Passo":** qualquer métrica possui um gatilho consistente ("Ver método e origem") que abre os `11` campos da Ficha de Transparência no contexto sem perder os filtros ativos.
3. **Padrão "Divulgação Progressiva Dual (`ARQ-04/02` ↔ `ARQ-01`):**
   - *Camada padrão visível:* unidade em linguagem simples, período, fonte e alerta principal (`AIH != pessoa`, `ano parcial`, `inconclusivo`).
   - *Camada expandida sob demanda:* fórmula literal, `IC95%`, `p_Holm`, código de variável (`IES0001`, `IAG0001`, `t_idx`), hash `SHA-256` e comando local `iara-hub`.
4. **Padrão "Quebra de Regime Explícita":** mudanças de definição oficial (`SNIS 2022 -> SINISA 2023–2024`, inclusão legal de `Barcarena` na RMB em `2023`, lacuna `IBGE 2023`) usam marcadores visuais e descontinuidade gráfica intencional em vez de linhas contínuas enganosas.
5. **Padrão "Exportação com Selo Epistêmico":** toda exportação (`CSV`, síntese copiável ou futura impressão/nota) embute obrigatoriamente período, versão e lista de limitações aplicáveis ao recorte escolhido.

---

## 5. Matriz de Estados Vazios, Erros, Dados Indisponíveis e Supressão SDC

Em um laboratório epistêmico como o IARA, **a ausência de dado é informação científica de primeira classe**, jamais um erro genérico de sistema. A interface deve distinguir claramente `8` estados específicos:

| Estado / Condição Real do IARA | Causa Documentada (`KW-08`) | Representação Exigida na Experiência | O que é Proibido Fazer |
| :--- | :--- | :--- | :--- |
| **`Zero observado real`** | Ocorrência efetiva igual a `0` (ex.: `DIAS_PERM == 0` em `46`/`59` AIHs; `0` AIHs em hospital de Benevides/Santa Bárbara) | Exibir **`0`** explícito com selo `"Zero observado real (evento ausente, dado existente)"` | Confundir com célula vazia, trocar por `—` ou ocultar como falta de coleta |
| **`Ausência estrutural oficial`** | `Estimativas_2023` inexistente no IBGE; `SINISA 2025–2026` não publicado | Exibir **`Não publicado (estrutural)`** + quebra no gráfico + atalho para sensibilidade em `M6`/`M7` | Interpolar ponto no gráfico principal ou preencher com média entre `2022` e `2024` |
| **`Declaração negativa institucional`** | `3` municípios (`Benevides`, `Santa Bárbara`, `Santa Izabel`) sem prestador formal de esgoto (`GM 2024 = Não`) | Exibir **`Sem prestador declarado (SINISA GM 2024)`** + botão direto para comparar com cobertura domiciliar do **`Censo 2022`** | Plotar como **`0%`** ou inferir ausência de fossas domiciliares |
| **`Ano em curso / parcial (`2026*`)`** | Competências `RDPA2601..2609` (`9` meses) + atraso de processamento até `3` meses; `INMET 2026` Jan–Out | Exibir sufixo **`2026* (parcial)`**, cor/estilo tracejado distinto e aviso de período incompleto | Comparar variação `%` direta contra `2025` (`12m`) como se fosse ano completo |
| **`Indisponibilidade de estação local`** | `6/8` municípios da RMB (`36,88%` da pop.) sem estação `INMET` dentro do território | Exibir **`Sem estação INMET local`** + exibir distância até `A201`/`A202`/`A213` apenas como referência geográfica | Copiar série de chuva de Belém (`A201`) para os outros `6` municípios |
| **`Falha de coleta horária`** | Meses `2022-06` e `2025-12` em `A201` (`< 80%` de horas válidas); `A202` `2021–2023` baixa completude | Exibir **`Excluído por baixa completude (< 80%)`** mantendo o registro auditável em `M5`/`M7` | Incluir mês incompleto na soma mensal como se chuva tivesse sido baixa |
| **`Fonte externa indisponível (`ANA`)`** | Bloqueio externo `HTTP 401/404/500` na `ANA/SNIRH HydroWeb` (`Exercitado`) | Exibir estado **`Fonte externa indisponível neste ciclo (variável omitida)`** com link para sonda `ana_availability_probe.json` | Exibir spinner eterno, erro genérico "falha de rede do usuário" ou série simulada |
| **`Suprimido por privacidade (`SDC k >= 5`)`** | Células clínicas `1..4` ou percentuais reconstruíveis em `SIH-RD` (`KW-08.5`/`08.6`) | Exibir **`Suprimido (SDC k >= 5)`** ou categoria reagrupada (`Outros CID-10`, `Marituba + Ananindeua`, `>99%`) com explicação breve da regra de privacidade | Exibir contagem `< 5` ou fornecer complementar exato em tooltip/download |

Para falhas técnicas genuínas de carregamento ou filtro sem interseção (ex.: buscar município inexistente fora da RMB), exibir mensagem clara orientando o escopo atual validado (`8` municípios da RMB) e ação de limpeza de filtros.

---

## 6. Diretrizes de Acessibilidade e Responsividade

### 6.1 Acessibilidade (Diretriz `WCAG 2.1 AA` na concepção de produto)
- **Independência de cor para significado:** estados críticos (`zero real` vs `ausente`, `SNIS` vs `SINISA`, `2026*` parcial, níveis epistêmicos) nunca podem depender apenas de cor; devem usar padrões/ícones/textos explícitos (atendendo usuários com daltonismo e leitores de tela).
- **Equivalência textual de visualizações:** todo gráfico, mapa ou matriz comparativa deve possuir resumo textual estruturado e acesso à tabela de dados subjacente (beneficiando tecnologias assistivas e leitura rápida).
- **Navegação por teclado e foco previsível:** todos os filtros, seletores de cenário, abas e gavetas da Ficha de Transparência devem operar integralmente via teclado com ordem lógica de leitura.
- **Clareza linguística e siglas expansíveis:** toda sigla institucional ou estatística (`AIH`, `RMB`, `SNIS`, `SINISA`, `INMET`, `SDC`, `NB2`, `HAC`, `LOO`) deve possuir expansão/definição imediata sem obrigar saída da tela atual.

### 6.2 Responsividade e Adequação ao Contexto Híbrido
- **Desktop Analítico (pesquisa, sala de aula e planejamento):** suporta visão comparativa lado a lado (`4` cenários, séries `58m/64m`, tabelas `8` municípios, painel lateral de transparência `11` campos).
- **Tablet / Reunião Técnica:** reorganiza painéis laterais em seções colapsáveis preservando legibilidade de gráficos comparativos e selos `2026*`/ausência sem perda de contexto.
- **Mobile (`ARQ-04` Sociedade / Consulta rápida):** prioriza fluxo vertical orientado à camada **Editorial Guiado** (Cartões Municipais → "O que os dados mostram / O que não provam" → Glossário e Citação), convertendo matrizes amplas em cartões comparáveis por município e mantendo os `11` campos acessíveis em acordeão.
- **Paridade conceitual Local ↔ Web:** os nomes dos indicadores, definições de unidades, códigos IBGE e classificações epistêmicas são 100% idênticos entre o CLI local (`iara-hub query` / dashboard offline) e a camada Web futura, variando apenas a permissão de acesso (`Option C` local vs `SDC k >= 5` Web).
