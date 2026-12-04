# Wireflows Completos dos Oito Módulos (`M3`, `M4`, `M5`, `M8` e Integração Global) — PD-03

> **Escopo e Rigor:** Este documento completa a cobertura visual de baixa fidelidade dos `8` módulos do IARA Data Hub produzindo os wireflows detalhados de **`TELA-M3` (Saúde)**, **`TELA-M4` (Saneamento)**, **`TELA-M5` (Clima)** e **`TELA-M8` (Evidências & Métodos)**, integrando-os aos `4` wireflows existentes em [wireflows.md](wireflows.md) (`TELA-M1`, `TELA-M2`, `TELA-M6`, `TELA-M7`). Todos os números exibidos provêm exclusivamente dos conjuntos públicos sanitizados `KW-08.5`/`KW-08.6` (`SDC k >= 5`).

---

## 1. Integração Arquitetural dos Oito Wireflows (`M1..M8`)

Todos os `8` módulos compartilham a mesma barra global persistente (`COMP-01` + `COMP-02`), o alternador `Editorial Guiada / Analítica Completa` (`COMP-03`), o breadcrumb contextual de retorno (`COMP-18`), a faixa consolidada de alertas epistêmicos (`COMP-17` incorporada pós-revisão heurística) e a Ficha Universal de `11` campos (`COMP-04`).

```mermaid
flowchart TD
    M1["TELA-M1: Visao Geral (wireflows.md)"] --> M2["TELA-M2: Inteligencia Territorial (wireflows.md)"]
    M1 --> M3["TELA-M3: Saude (este doc)"]
    M1 --> M4["TELA-M4: Saneamento (este doc)"]
    M1 --> M5["TELA-M5: Clima (este doc)"]
    M2 -->|"RES x MOV e Carga Relativa"| M3
    M2 -->|"Censo 2022 vs SINISA GM24"| M4
    M2 -->|"Cobertura INMET no Cenario D"| M5
    M3 -->|"AIH mensal Belem"| M6["TELA-M6: Lab Cientifico (wireflows.md)"]
    M4 -->|"Covariaveis n=8 LOO"| M6
    M5 -->|"Precipitacao A201"| M6
    M3 -->|"Ponte SDC & Lag"| M7["TELA-M7: Dados & Qualidade (wireflows.md)"]
    M4 -->|"Taxonomia GM24 & SNIS/SINISA"| M7
    M5 -->|"Falhas coleta & ANA 401/404/500"| M7
    M6 -->|"Protocolo & Status Inconclusivo"| M8["TELA-M8: Evidencias & Metodos (este doc)"]
    M7 -->|"4 Niveis & Glossario"| M8
```

### 1.1 Matriz de Paridade de Navegação, Filtros e Guardrails (`M1..M8`)

| Tela | Filtro Global Preservado | Controles Locais Principais | Guardrails Obrigatórios em Tela | Saídas Contextuais |
| :--- | :--- | :--- | :--- | :--- |
| `TELA-M1` | Território RMB + Modo | Atalhos por `JTBD` e cartões KPI | `AIH != pessoa`; `2026* parcial`; `ANA omitida` | `M2..M8` |
| `TELA-M2` | Território RMB + Modo | Fonte (`Censo 22`/`SINISA 24`), Escala | Sem ranking único; `3` excluídos em `SINISA 24` | `M3`, `M4`, `M5`, `M7`, `M8` |
| **`TELA-M3`** | Território RMB + Modo | `RES` vs `MOV`, Série Anual/Mensal, Perfil `SDC` | `AIH != pessoa`; `MORTE != letalidade`; `VAL_TOT != custo`; trava `2026*` vs `2025`; `SDC k >= 5` | `M2`, `M6`, `M7`, `M8` |
| **`TELA-M4`** | Território RMB + Modo | Eixo (`Água`/`Esgoto`/`De-Para`), Fonte | Separação física `SNIS | SINISA`; `3` `GM 24=Não` nunca `0%` | `M2`, `M6`, `M7`, `M8` |
| **`TELA-M5`** | Território RMB + Modo | Estação (`A201`/`A202`/`Vizinhas`), Completude | `6/8` sem estação (`sem extrapolação`); `ANA` omitida; `A201/2020` | `M6`, `M7`, `M8` |
| `TELA-M6` | Território + Modo (`aviso Belém`) | Bancada (`4 lags`/`72 NB2`/`LOO`), `58m`/`64m` | Sempre `4` lags + `p_Holm`; `Ljung-Box lag 12`; `Inconclusivo` | `M3`, `M5`, `M7`, `M8` |
| `TELA-M7` | Território + Modo + `Retorno` | `5` Abas (`Cobertura`/`Ausências`/`Dicionário`/`SDC`/`Lab`) | Zero arquivo `Option C`; `0` real != ausência | Módulo origem, `M8` |
| **`TELA-M8`** | Território + Modo | Matriz Separada, Protocolo `4` Desenhos, Glossário, Citação | `Integridade != Evidência Epi`; proibições por desenho | `M1..M7` |

---

## 2. Wireflow 5 — `TELA-M3`: Saúde (`SIH-RD / TABNET A00–A09`)

### 2.1 Objetivo da tela
Permitir explorar a carga hospitalar SUS por doenças infecciosas intestinais (`CID-10 A00–A09`) na RMB diferenciando residência vs local de atendimento, anos fechados vs `2026*` parcial, defasagem de processamento e perfil clínico sanitizado sob `SDC k >= 5`.

### 2.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04`.
- **JTBDs:** `JTBD-05`, `JTBD-06`, `JTBD-07`, `JTBD-15`.

### 2.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio: [ RMB Completa (8 mun.) v ] | Modo: (x) Ed. ( ) Anal.  |
+----------------------------------------------------------------------------------+
| [!] ALERTAS CONSOLIDADOS DE SAUDE (2 avisos ativos - [Expandir/Recolher])        |
|  1) UNIDADE: AIH aprovada SUS != pessoa unica != incidencia populacional.         |
|  2) PERIODO: 2026* tem apenas 9 meses (RDPA2601..2609); IBGE 2023 ausente.      |
+----------------------------------------------------------------------------------+
| CONTROLES: Perspectiva: (x) Residencia (MUNIC_RES)  ( ) Atendimento (MUNIC_MOV)  |
|            Visao: (x) Serie & Ponte | ( ) Perfil Clinico SDC | ( ) Lag DT_INTER  |
+----------------------------------------------------------------------------------+
| QUADRO EDITORIAL DUAL: "Em 2025 foram 1.318 AIHs de moradores da RMB (52,73% em  |
| menores de 5 anos). 2026* parcial registra 930 AIHs em 9 meses — nao compare     |
| volumes totais diretamente contra 2025 (12 meses)."                              |
+----------------------------------------------------------------------------------+
| PONTE PUBLICA SIH-RD 2025-2026* (SDC k>=5)  | SERIE ANUAL 2017-2026* (Com quebra)|
| +-----------------------------------------+ | 2017..2022: [========] (SNIS era)  |
| | 2.425 registros interim RDPA2501..2609  | | 2023 (Taxa s/ IBGE): [!] Nao publ. |
| |  |- 2.248 Residentes RMB (1.318 + 930*) | | 2024: [=======] 1.795 (atend.)     |
| |  |   |- 2.204 atendidos na propria RMB  | | 2025: [======]  1.318 AIHs (12m)   |
| |  |   `-    44 atendidos fora da RMB (PA)| | 2026*: [////]   930* parcial (9m)  |
| |  `-   177 Nao residentes atendidos RMB: | |  (Hachura = ano incompleto 9m)     |
| |       Belem 118 | Castanhal 44 | Barc. 6| |  [Comparacao % diretos bloqueada]  |
| |       Marituba + Ananindeua 9 (SDC)     | |                                    |
+----------------------------------------------------------------------------------+
| PERFIL CLINICO PUBLICO (SDC k>=5) — 2025 vs 2026* parcial                        |
| Categoria | 2025 (12m, n=1.318)           | 2026* (9m, n=930)                    |
| <5 anos   | 52,73% (13,66% <1; 39,07% 1-4)| 48,28% (14,84% <1; 33,44% 1-4)       |
| Urgencia  | 99,47% (1.311 AIHs)           | >99% [Suprimido SDC: complem. <5]    |
| CID A09*  | 1.063 (80,65%) - inespecifico | 714 (76,77%) - nao prova hidrica     |
| A08 / A04 | A08: 132 (10,0%) | A04: 111   | A08: 79 (8,49%) | A04: 124 (13,33%)  |
| Outros**  | 12 (0,91%) [A00-03, A05-07]   | 13 (1,40%) [Reagrupado SDC k>=5]     |
| Perman.   | Mediana 3,0d (46 zeros reais) | Mediana 3,0d (59 zeros reais)        |
| Obitos*** | 23 (1,75% hosp != letalidade) | 15 (1,61% hosp != letalidade)        |
| Repasse   | R$ 834.005,26 (!= custo total)| R$ 684.177,97 (!= custo total)       |
+----------------------------------------------------------------------------------+
| [Explorar serie Belem em M6] [Ver auditoria 30/30 e SDC em M7] [Ficha 11 campos] |
+----------------------------------------------------------------------------------+
```

### 2.4 Componentes
`COMP-01..04`, `COMP-05` (`Validado`), `COMP-07` (`AIH`, `MUNIC_RES`, `MUNIC_MOV`, `A09`, `SDC`), `COMP-10` Quadro Editorial, `COMP-11` Tabela Clínica `SDC`, `COMP-12` Gráfico Anual/Mensal com hachura `2026*` e interrupção taxa `2023`, `COMP-14` Toggle `RES/MOV` e trava `2026*`, `COMP-15` Badges `SDC k >= 5` e `Zero real`, `COMP-16` Exportador Seguro, `COMP-17` Alertas Consolidados, `COMP-18` Retorno Contextual.

### 2.5 Interações e Fluxo
```mermaid
flowchart LR
    In["Entrada TELA-M3"] --> Persp{"Alternar RES vs MOV"}
    Persp -->|"MUNIC_RES"| Res["Mostra 2.248 (1.318 + 930*) e 44 atendidos fora"]
    Persp -->|"MUNIC_MOV"| Mov["Mostra 1.378 (2025) / 1.003 (2026*) e atracao de 177 nao res."]
    In --> Aba{"Alternar Visao"}
    Aba -->|"Perfil SDC"| SDC["Exibe A09/A08/A04/Outros e >99% protegido k>=5"]
    Aba -->|"Lag DT_INTER"| Lag["Mostra 188 AIHs 2024->2025 (92,6% ate lag=3) e cauda 2026-07..09"]
```

### 2.6 Estados
`EST-01`, `EST-02`, `EST-03` (`46` e `59` zeros reais em `DIAS_PERM == 0`; `9` células de `0` AIHs locais), `EST-04` (taxa bruta `2023` sem população `IBGE 2023`), `EST-06` (`2026*` parcial `9m`), `EST-10` (`>99%` urgência `2026*`, `Outros CID-10`, `Marituba + Ananindeua 9`).

### 2.7 Navegação de entrada e saída
- **Entrada:** Menu `Saúde`, `TELA-M1` ou clique municipal em `TELA-M2`.
- **Saída:** `TELA-M6` (série mensal Belém), `TELA-M7` (auditoria `30/30` e `SDC`), `TELA-M8` (glossário).

### 2.8 Regras científicas e `SDC`
Nunca rotular `AIH` como pessoa única; nunca comparar contagem bruta `930` (`9m`) com `1.318` (`12m`) como redução; preservar `MORTE != letalidade populacional`, `VAL_TOT != custo total` e `A09` inespecífico; ingerir apenas `kw08_5_*_public.*`.

### 2.9 Critérios de aceitação
1. Alternar `RES` ↔ `MOV` atualiza contagens e explicação de fluxo (`177` não residentes).
2. Nenhuma célula `< 5` nem percentual complementar reconstruível aparece em `2025` ou `2026*`.
3. `DIAS_PERM == 0` aparece rotulado como zero real (`EST-03`), nunca ausente.

---

## 3. Wireflow 6 — `TELA-M4`: Saneamento (`Censo 2022`, `SNIS`, `SINISA`)

### 3.1 Objetivo da tela
Permitir investigar a cobertura de água e esgotamento sanitário nos `8` municípios da RMB respeitando a **descontinuidade estrutural `SNIS -> SINISA`**, a linha de base completa do `Censo 2022` e a declaração negativa de esgoto (`GM 2024 = Não`) em `3` municípios.

### 3.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-02`, `ARQ-01`, `ARQ-04`, `ARQ-03`.
- **JTBDs:** `JTBD-02`, `JTBD-05`, `JTBD-06`, `JTBD-08`, `JTBD-13`.

### 3.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio: [ Todos os 8 (RMB) v ] | Modo: (x) Ed. ( ) Analitica   |
+----------------------------------------------------------------------------------+
| [!] ALERTAS CONSOLIDADOS DE SANEAMENTO (2 avisos ativos)                         |
|  1) QUEBRA DE REGIME: SNIS (IN056, 2017-22) != SINISA (IES0001, 2023-24).        |
|  2) GM 2024: Benevides, Sta Barbara e Sta Izabel declararam AUSENCIA de prestador|
|     de esgoto (nunca ler como 0% domiciliar; confira Censo 2022 abaixo).         |
+----------------------------------------------------------------------------------+
| CONTROLES: Eixo: (x) Esgoto | ( ) Agua | ( ) Tabela De-Para ACERTAR              |
|            Contraste: [x] Exibir Censo 2022 (8/8) junto ao SINISA 2024           |
+----------------------------------------------------------------------------------+
| SERIE COM DIVISOR DE REGIME (Proibido unir IN056 -> IES0001 em linha continua)   |
|  SNIS (2017-2022)  ||  SINISA (2023-2024)         ||  2025-2026                  |
|  [Linha IN056]     ||  [Barras IES0001 isoladas]  ||  [!] Nao publicado ainda    |
|  (Com lacunas SNIS)||  (Quebra de formula oficial)||  (Ausencia estrutural)      |
+----------------------------------------------------------------------------------+
| CONTRASTE CRITICO: CENSO 2022 (Domiciliar 8/8) vs SINISA 2024 (Institucional)    |
| Municipio      | Agua Rede 22 | IAG0001 (24) | Esg. Lig. 22 | IES0001 (24) | GM24|
| Belem          |   67,13%     |    88,18%    |   59,91%     |    25,27%    | Sim |
| Ananindeua     |   37,33%     |    39,39%    |   31,48%     |    37,27%    | Sim |
| Marituba       |   51,07%     |    42,87%    |   22,20%     |    12,98%    | Sim |
| Castanhal      |   43,22%     |    25,53%    |   17,19%     |     0,72%    | Sim |
| Barcarena      |   31,07%     |    72,02%    |   15,15%     |    27,13%    | Sim |
| Benevides      |   70,65%     |    89,91%    |    7,17%     |[-] Sem prest.| Nao |
| Sta Barbara PA |   80,28%     |    72,92%    |    2,93%     |[-] Sem prest.| Nao |
| Sta Izabel PA  |   73,97%     |    60,01%    |    8,09%     |[-] Sem prest.| Nao |
+----------------------------------------------------------------------------------+
| MATRIZ DE-PARA ACERTAR: IAG0001~IN055 (Parcial) | IES0001!=IN056 (Nao equival.)  |
| [Comparar nos Cenarios M2] [Auditar Ausencia GM24 em M7] [Ver Ficha 11 campos]   |
+----------------------------------------------------------------------------------+
```

### 3.4 Componentes
`COMP-01..04`, `COMP-05` (`Validado`), `COMP-07` (`SNIS`, `SINISA`, `IAG0001`, `IES0001`, `GM 2024`), `COMP-10`, `COMP-11` Tabela comparativa 3 camadas + De-Para, `COMP-12` Gráfico com divisor físico de regime (`border.regime_break`), `COMP-14`, `COMP-15` Badges `Declaração negativa` e `Não equivalente`, `COMP-16`, `COMP-17`, `COMP-18`.

### 3.5 Interações e Fluxo
```mermaid
flowchart TD
    In["Entrada TELA-M4"] --> Eixo{"Selecionar Eixo"}
    Eixo -->|"Esgoto"| Check{"Contem mun. GM24 = Nao?"}
    Check -->|"Sim (Benev./Sta B./Sta I.)"| Highlight["Exibe EST-05 Sem prestador + destaca Censo 2022"]
    Check -->|"Nao"| Normal["Exibe SINISA + divisor vs SNIS"]
    Eixo -->|"Agua"| Agua["Exibe Censo 2022 + IAG0001/IAG0002/IAG2013"]
    Eixo -->|"De-Para ACERTAR"| Formulas["Exibe formulas literais SNSA e status equivalencia"]
```

### 3.6 Estados
`EST-01`, `EST-02`, `EST-04` (`SINISA 2025–2026` futuro + não resposta histórica `SNIS`), `EST-05` (`Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` com `IES0001` ausente em `GM 2024`).

### 3.7 Navegação de entrada e saída
- **Entrada:** Menu `Saneamento`, `TELA-M1`, ou salto de `TELA-M2` (ao ver `EXCLUIDO_IES0001_AUSENTE`).
- **Saída:** `TELA-M2` (impacto no Cenário `A` vs `SINISA n=5`), `TELA-M6` (covariável `LOO`), `TELA-M7` (taxonomia `44` declarações), `TELA-M8` (glossário).

### 3.8 Regras científicas
Proibido plotar linha contínua ligando `IN056` (`2022`) a `IES0001` (`2023/2024`); proibido exibir `0%` nos `3` municípios sem prestador formal; explicitar que o painel atual não mede qualidade microbiológica/físico-química da água nem intermitência.

### 3.9 Critérios de aceitação
1. Linha do tempo separa fisicamente `SNIS` de `SINISA` com marcador textual de mudança metodológica.
2. Os `3` municípios `GM 2024 = Não` exibem `Sem prestador declarado` lado a lado aos percentuais reais do `Censo 2022` (`7,17%`, `2,93%`, `8,09%` esgoto ligado).

---

## 4. Wireflow 7 — `TELA-M5`: Clima (e Monitoramento Ambiental)

### 4.1 Objetivo da tela
Apresentar os dados pluviométricos e de qualidade horária observados nas estações `INMET` válidas (`A201` Belém e `A202` Castanhal), bloquear qualquer extrapolação espacial para os `6` municípios sem estação e documentar transparentemente a indisponibilidade hidrológica (`ANA/SNIRH`).

### 4.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-01`, `ARQ-05`, `ARQ-02`, `ARQ-04`, `ARQ-03`.
- **JTBDs:** `JTBD-03`, `JTBD-05`, `JTBD-10`, `JTBD-16`.

### 4.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio: [ RMB Completa (ou Mun.) v ] | Modo: (x) Ed. ( ) Anal. |
+----------------------------------------------------------------------------------+
| [!] ALERTAS CONSOLIDADOS DE CLIMA (3 avisos ativos)                              |
|  1) COBERTURA: Apenas 2/8 mun. (Belem A201, Castanhal A202 = 63,12% pop.) tem    |
|     estacao INMET local. Proibida extrapolacao para os outros 6 mun. (36,88%).   |
|  2) QUALIDADE: A201 tem falha horaria (<80%) em 2022-06/2025-12 e anomalia       |
|     termica em 2020 (linhas 1682-1699). 2026* parcial (Jan-Out).                 |
|  3) HIDROLOGIA ANA/SNIRH: Indisponivel neste ciclo (HTTP 401/404/500 - omitida). |
+----------------------------------------------------------------------------------+
| CONTROLES: Estacao: (x) A201 Belem | ( ) A202 Castanhal | ( ) Referencias PA     |
+----------------------------------------------------------------------------------+
| MAPA DE COBERTURA REAL INMET RMB     | SERIE MENSAL / COMPLETUDE (A201 / A202)   |
| - Belem (A201): 2025 91,27% 3.090mm  | [Grafico precipitacao mm + linha >=80%]   |
|   2026* Jan-Out: 99,52% 3.263,2mm*   |  2022-06 & 2025-12: [X] Excluidos (<80%)  |
| - Castanhal (A202): 2025 99,9% 2778mm|  2026* Jan-Out: [////] Parcial != 12m     |
|   2021-23 baixa compl. (53,9%..79,0%)|                                           |
| - 6/8 mun. [HACHURA]: SEM ESTACAO    |                                           |
|   (Ananindeua, Marituba, Benevides,  |                                           |
|    Sta Barbara, Sta Izabel, Barcar.) |                                           |
+----------------------------------------------------------------------------------+
| ESTACOES EXTERNAS DE REFERENCIA (Somente distancia; nao substituem serie local)  |
| A227 Soure (80,96 km): 0,0% em 2026  | A213 Tome-Acu (127,40 km): 99,95% em 2026 |
| A236 Cameta (140,83 km): 0,0% em 2026                                            |
+----------------------------------------------------------------------------------+
| CARTAO FIXO HIDROLOGIA (EST-09): ANA HydroWeb = EXERCITADO / INDISPONIVEL (0 obs)|
| [Ver uso de A201 nos modelos M6] [Ver sonda ANA & logs A201 em M7] [Ficha 11]    |
+----------------------------------------------------------------------------------+
```

### 4.4 Componentes
`COMP-01..04`, `COMP-05` (`Validado` para `INMET` válido / `Exercitado` para sonda `ANA`), `COMP-06` / `COMP-17`, `COMP-10`, `COMP-11` Tabela completude e distâncias, `COMP-12` Gráfico chuva com exclusões `< 80%` e `2026*` parcial, `COMP-13` Mapa com hachura nos `6/8` municípios sem estação, `COMP-14`, `COMP-15` Barra corte `80%`, `COMP-18`.

### 4.5 Interações e Fluxo
```mermaid
flowchart LR
    In["Entrada TELA-M5"] --> CheckMun{"Territorio selecionado tem INMET?"}
    CheckMun -->|"Belem / Castanhal"| Load["Carrega serie A201 ou A202 + alerta 2020/completude"]
    CheckMun -->|"Um dos 6 sem estacao"| Block["Exibe EST-07 Sem estacao + mostra distancia A201/A202/A213"]
    Load --> Alt["Alternar aba Referencias Externas PA"]
    Alt --> Ext["Mostra A227/A236 com 0,0% chuva e A213 127 km"]
```

### 4.6 Estados
`EST-01`, `EST-02`, `EST-06` (`2026*` Jan–Out), `EST-07` (`6/8` municípios sem estação), `EST-08` (`2022-06`, `2025-12`, completude baixa `A202`, anomalia `A201/2020`), `EST-09` (`ANA/SNIRH HTTP 401/404/500`).

### 4.7 Navegação de entrada e saída
- **Entrada:** Menu `Clima`, `TELA-M1` ou salto de `TELA-M2` (Cenário `D`).
- **Saída:** `TELA-M6` (modelos de Belém), `TELA-M7` (auditoria `climate_completeness` e sonda `ANA`), `TELA-M8` (glossário).

### 4.8 Regras científicas
Proibido imputar ou copiar chuva de `A201`/`A202` para os `6` municípios sem estação; proibido usar meses `< 80%` na série mensal; manter `ANA/SNIRH` explicitamente como variável omitida.

### 4.9 Critérios de aceitação
1. Selecionar Ananindeua, Marituba, Benevides, Santa Bárbara, Santa Izabel ou Barcarena exibe imediatamente `EST-07` sem gráfico pluviométrico falso.
2. Cartão `ANA/SNIRH` aparece com status `Indisponível / Exercitado` em todas as visões.

---

## 5. Wireflow 8 — `TELA-M8`: Evidências & Métodos

### 5.1 Objetivo da tela
Consolidar a governança epistêmica do IARA (`4` níveis), a separação rígida entre **integridade de dados** e **evidência epidemiológica**, o protocolo científico dos `4` desenhos permitidos/proibidos, o glossário conceitual e o gerador de citações e pacotes auditáveis.

### 5.2 Usuários e `JTBD` relacionados
- **Usuários:** Todos os arquétipos (`ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04`, `ARQ-05`).
- **JTBDs:** `JTBD-05`, `JTBD-09`, `JTBD-11`, `JTBD-12`, `JTBD-13`.

### 5.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio: [ Contexto RMB v ] | Modo: (x) Editorial ( ) Analitica |
+----------------------------------------------------------------------------------+
| PROTOCOLO CIENTIFICO, NIVEIS EPISTEMICOS & TRADUCAO METODOLOGICA                 |
| Regra: Integridade de Dados (reconciliacao) != Evidencia Epidemiologica (causal) |
+----------------------------------------------------------------------------------+
| ABAS: (x) Matriz de Evidencias | ( ) 4 Desenhos | ( ) Glossario | ( ) Citacao    |
+----------------------------------------------------------------------------------+
| FILTROS: Natureza [ Todas v ] | Nivel Epist. [ Todos v ] | Busca Glossario [   ] |
+----------------------------------------------------------------------------------+
| MATRIZ SEPARADA DE EVIDENCIAS (kw08_3_evidence_review_separated.csv)             |
| Eixo Analitico            | Natureza        | Status / Nivel    | Sintese Factual|
| Reconciliacao SIH-RD      | Integr. Dados   | Robusta (Validado)| 2.425=2.248+177|
| Ruptura SNIS -> SINISA    | Integr. Dados   | Robusta (Validado)| IN056!=IES0001 |
| Tendencia/Saz. Belem      | Descr./Estrut.  | Robusta (Validado)| Ljung-Box p=0  |
| Chuva A201 x AIH (0..3)   | Evid. Epidem.   | Inconclusiva      | 70/72 p>=0,05  |
| Saneamento x AIH (n=8/5)  | Evid. Epidem.   | Inconclusiva      | Potencia 22,1% |
| 6 Mun. sem INMET / ANA    | Lacuna Externa  | Nao Avaliavel     | Sem est./401   |
+----------------------------------------------------------------------------------+
| PROTOCOLO: 4 DESENHOS PERMITIDOS vs PROIBICOES (A Ecol.| B SIH | C Belem | D Terr|
| Desenho C: Permite associacao intra-Belem HAC; PROIBE extrapolar p/ 6 mun/prever. |
+----------------------------------------------------------------------------------+
| GERADOR DE CITACAO & PACOTE RESUMO POR PERFIL (Sem alterar fatos!)               |
| Perfil: ( ) Cientifico  (x) Nota Tecnica Gestao  ( ) Didatico  ( ) Imprensa      |
| [Copiar bloco com Fonte, Periodo, Unidade, Versao KW-08.6 e Limitacoes]          |
+----------------------------------------------------------------------------------+
```

### 5.4 Componentes
`COMP-01..05`, `COMP-07` Glossário completo pesquisável, `COMP-10` Quadro `Integridade != Epidemiologia`, `COMP-11` Matriz de Evidências + Protocolo `4` Desenhos, `COMP-14`, `COMP-16` Gerador de Citação com Carimbo Epistêmico, `COMP-18` Retorno Contextual.

### 5.5 Interações e Fluxo
```mermaid
flowchart LR
    In["Entrada TELA-M8 (direto ou via COMP-04/Glossario)"] --> Aba{"Selecionar Aba"}
    Aba -->|"Matriz"| Filt["Filtrar Natureza (Integridade vs Epi vs Lacuna)"]
    Aba -->|"4 Desenhos"| Prot["Contrastar Inferencia Permitida vs Proibicao"]
    Aba -->|"Glossario"| Termo["Buscar sigla/conceito -> abre exemplo real RMB"]
    Aba -->|"Citacao"| Ger["Escolher tom editorial -> Copia texto com 11 campos-chave"]
```

### 5.6 Estados
`EST-01`, `EST-02`, estado de filtro sem correspondência no glossário (sugerindo termos próximos), destaque contextual caso usuário chegue via erro/alerta específico (`COMP-18`).

### 5.7 Navegação de entrada e saída
- **Entrada:** Menu `Evidências & Métodos`, link `"Ver protocolo"`, ou qualquer termo clicado em `COMP-07`.
- **Saída:** Retorno direto para o módulo de origem (`COMP-18`) ou navegação para `M1..M7`.

### 5.8 Regras científicas
Manter separação rigorosa entre `Integridade de Dados` e `Evidência Epidemiológica`; respeitar `4` níveis de `AGENTS.md`; nunca simplificar um achado `inconclusivo` como "sem risco" na tradução para nota de gestão ou imprensa.

### 5.9 Critérios de aceitação
1. Todo termo técnico presente em `M1..M7` possui entrada correspondente no glossário de `M8`.
2. Citação gerada inclui obrigatoriamente período, unidade, versão do manifesto e limitação principal do recorte.
