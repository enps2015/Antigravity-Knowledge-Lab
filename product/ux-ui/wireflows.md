# Wireflows de Baixa Fidelidade das Quatro Telas-Mestras — IARA Data Hub

> **Natureza do Artefato:** Estes wireflows representam **estrutura funcional, hierarquia de informação, fluxos de interação e desvios de estado** em baixa fidelidade. **Não** constituem layout visual definitivo, paleta final nem código frontend. Toda convenção de componentes e estados referencia [design-system-foundation.md](design-system-foundation.md) e [interaction-and-state-model.md](interaction-and-state-model.md).

---

## 1. Fluxo Consolidado Inter-Módulos (Telas-Mestras + Demais Módulos)

```mermaid
flowchart TD
    M1["TELA-M1: Visao Geral (Entrada Mista)"] -->|"Explorar territorios"| M2["TELA-M2: Inteligencia Territorial (A-D)"]
    M1 -->|"Investigar modelos"| M6["TELA-M6: Laboratorio Cientifico (Belém & LOO)"]
    M1 -->|"Auditar fontes e SDC"| M7["TELA-M7: Dados & Qualidade (8x10, 221 ausencias, SHA-256)"]
    M1 -->|"Fluxos Setoriais"| Setoriais["M3 Saude | M4 Saneamento | M5 Clima"]
    M2 <-->|"Detalhe RESxMOV / Censo vs SINISA"| Setoriais
    Setoriais -->|"Serie A201 + AIH Belem"| M6
    M2 -->|"Explicar exclusoes / lacunas"| M7
    M6 -->|"Protocolo e separacao de evidencias"| M8["M8 Evidencias & Metodos"]
    M7 -->|"Matriz 4 niveis e glossario"| M8
```

---

## 2. Wireflow 1 — `TELA-M1`: Visão Geral (`M1`)

### 2.1 Objetivo da tela
Entregar visão panorâmica imediata da RMB (`2017–2026*`), calibrar expectativas sobre o que os dados provam ou não provam e direcionar cada perfil sem segregar públicos.

### 2.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` (e `ARQ-05` para conferência de versão).
- **JTBDs:** `JTBD-05`, `JTBD-09`, `JTBD-12`, `JTBD-13`.

### 2.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [LOGO IARA]  Inicio | Territorio | Saude | Saneamento | Clima | Lab | Dados | Evid|
+----------------------------------------------------------------------------------+
| Territorio: [ RMB Completa (8 mun.) v ] | Modo: (x) Editorial ( ) Analitica       |
| Glossario [?] | Snapshot: IARA v2 / KW-08.6 (Web Publica SDC k>=5)               |
+----------------------------------------------------------------------------------+
| [!] AVISOS DO CICLO: IBGE 2023 ausente | 2026* parcial (Jan-Set) | ANA omitida   |
+----------------------------------------------------------------------------------+
| IARA DATA HUB — AGUA, SANEAMENTO & SAUDE NA RMB (8 municipios | 2017-2026*)      |
| Selo predominante: [DADOS VALIDADOS] / [MODELO EXPLICATIVO: INCONCLUSIVO]        |
+----------------------------------------------------------------------------------+
| +------------------------------+  +--------------------------------------------+ |
| | O QUE OS DADOS MOSTRAM HOJE  |  | O QUE NAO E POSSIVEL AFIRMAR AINDA         | |
| | - Desigualdade agua/esgoto   |  | - Que chuva mensal causa aumento de AIH    | |
| | - Ponte SIH: 2.248 res + 177 |  | - Ranking unico de risco municipal         | |
| | - Ruptura SNIS -> SINISA     |  | - Previsao de surtos ou clima em 6/8 mun.  | |
| +------------------------------+  +--------------------------------------------+ |
+----------------------------------------------------------------------------------+
| PANORAMA NUMEROS-CHAVE (Unidade explicita em cada cartao)                        |
| [ Pop. RMB 2022 ]  [ AIHs A00-A09 2025 ]  [ AIHs 2026* (9m) ]  [ Estacoes INMET ]|
|   2.370.545 hab.     1.318 AIHs (res)       930 AIHs* parcial    2/8 (Belem/Cast)|
|  [Ver metodo (11)]   [AIH != pessoa (11)]   [Parcial != 12m]     [36,88% sem est]|
+----------------------------------------------------------------------------------+
| [ MAPA CONTEXTUAL RMB (8 mun.) ]    POR ONDE VOCE QUER COMECAR? (Atalhos JTBD)   |
| (Clique destaca mun. e atualiza)    -> Identificar vulnerabilidades (M2)         |
|  Belem | Ananindeua | Marituba      -> Comparar agua, esgoto e saude (M3 / M4)   |
|  Benevides | Sta Barbara | Sta Iz.  -> Checar se chuva explica internacoes (M6)  |
|  Castanhal | Barcarena              -> Auditar origem, lacunas e SDC (M7 / M8)   |
+----------------------------------------------------------------------------------+
| [v] COMO ESTE RESULTADO FOI PRODUZIDO (Ficha 11 campos resumida | Expandir)     |
+----------------------------------------------------------------------------------+
```

### 2.4 Componentes
`COMP-01` Cabeçalho Global; `COMP-02` Barra Persistente; `COMP-03` Toggle Dual; `COMP-04` Ficha Universal `11` campos; `COMP-05` Selos Epistêmicos; `COMP-06` Faixa de Alertas do Ciclo; `COMP-07` Glossário Rápido; `COMP-08` Cartões KPI com gatilho metodológico; `COMP-09` Mapa Contextual Simplificado RMB.

### 2.5 Interações e Fluxo de Tela
```mermaid
flowchart LR
    Ent["Entrada em TELA-M1"] --> Sel["Selecionar Territorio ou Modo Dual"]
    Sel -->|"Muda municipio"| Recalc["Atualiza KPIs + destaque mapa (preserva RMB)"]
    Sel -->|"Muda Modo Dual"| Dens["Alterna resumo editorial vs estatisticas"]
    Recalc --> Acao{"Acao do usuario"}
    Acao -->|"Clica Ver metodo"| Ficha["Abre Ficha 11 campos (COMP-04)"]
    Acao -->|"Clica termo"| Gloss["Abre Popover Glossario (COMP-07)"]
    Acao -->|"Clica atalho/modulo"| Nav["Navega para M2..M8 mantendo territorio"]
```

### 2.6 Estados
`EST-01` (Carregamento), `EST-02` (Erro técnico), `EST-04` (`IBGE 2023`), `EST-06` (`2026* parcial`), `EST-07` (`6/8` sem INMET), `EST-09` (`ANA` omitida).

### 2.7 Navegação de entrada e saída
- **Entrada:** rota inicial `/visao-geral` ou clique em `Início`.
- **Saída:** qualquer dos `7` demais módulos preservando `territorio` e `modo`.

### 2.8 Regras científicas
Proibido rotular `AIHs` como pessoas doentes; proibido somar/comparar `2026*` (`9m`) com `2025` (`12m`) sem alerta; manter `ANA/SNIRH` explicitamente ausente.

### 2.9 Critérios de aceitação
1. Cartão de `2026*` exibe marcador `* parcial (9 meses)` e explica ausência dos meses `10..12`.
2. Todo cartão KPI abre a Ficha de `11` campos sem perder a posição da página.
3. Os `4` arquétipos encontram caminho claro na primeira tela sem segregação de perfis.

---

## 3. Wireflow 2 — `TELA-M2`: Inteligência Territorial (`M2`)

### 3.1 Objetivo da tela
Permitir avaliação territorial comparativa entre os `8` municípios através de **quatro cenários explícitos (`A–D`)** e matriz de sensibilidade, evitando ranking único universal e ocultação de municípios sem `IES0001`.

### 3.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-02`, `ARQ-01`, `ARQ-04`, `ARQ-03`.
- **JTBDs:** `JTBD-01`, `JTBD-02`, `JTBD-11`.

### 3.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio foco: [ Todos os 8 (RMB) v ] | Modo: ( ) Ed. (x) Analit.|
+----------------------------------------------------------------------------------+
| [!] REGRA METODOLOGICA: Nao ha ranking unico universal (n=8). Posicoes variam    |
|     conforme criterio (A-D) e fonte (Censo 2022 n=8 vs SINISA 2024 n=5).         |
+----------------------------------------------------------------------------------+
| CONTROLES: Fonte Saneam.: (x) Censo 2022 (8/8)  ( ) SINISA 2024 (n=5)            |
|            Escala ref.:   (x) min-max [0..1]   ( ) z-score   ( ) rank ordinal    |
|            Destaque mun.: [ Selecionar para comparar (ex: Belem, Barcarena) ]    |
+----------------------------------------------------------------------------------+
| COMPARACAO DOS 4 CENARIOS LADO A LADO (Sempre contextualizados em A, B, C e D)   |
| +-------------------+ +-------------------+ +-------------------+ +------------+ |
| | CENARIO A         | | CENARIO B         | | CENARIO C         | | CENARIO D  | |
| | Deficit Censo 22  | | Carga Rel. AIH 25 | | Volume Abs. 2025  | | Lacunas    | |
| | 1. Barcarena      | | 1. Sta Izabel     | | 1. Belem (1,00)   | | 1. Benev.  | |
| | 2. Sta Izabel     | | 2. Barcarena      | | 2. Ananindeua     | | 1. Sta Bar.| |
| | ... 8. Belem      | | 3. Belem          | | 3. Castanhal      | | 3. Sta Iz. | |
| +-------------------+ +-------------------+ +-------------------+ +------------+ |
+----------------------------------------------------------------------------------+
| [ MAPA MULTICENARIO RMB (8 mun.) ]   | MATRIZ DE SENSIBILIDADE (Tabela Cientif.) |
| - Mostra cenario selecionado         | Mun.       | A  | B  | C  | D  | Amp |SIN24|
| - Em SINISA 2024 aplica HACHURA nos  | Belem      | 8o | 3o | 1o | 8o |  7  | 5o  |
|   3 mun. EXCLUIDO_IES0001_AUSENTE    | Barcarena  | 1o | 2o | 4o | 4o |  3  | 4o  |
|   (nunca plota como 0%)              | Benevides  | 5o | 7o | 7o | 1o |  6  | EXCL|
|                                      | Castanhal  | 3o | 4o | 3o | 7o |  4  | 1o* |
+----------------------------------------------------------------------------------+
| FICHA DO MUNICIPIO SELECIONADO (Vigencia legal, Censo 22, AIH RES/MOV, INMET)    |
| [Explorar Saude M3] [Explorar Saneamento M4] [Auditar Lacunas M7] [Exportar CSV] |
+----------------------------------------------------------------------------------+
| [v] COMO ESTE RESULTADO FOI PRODUZIDO (Pesos, min-max, denominadores, 11 campos) |
+----------------------------------------------------------------------------------+
```

### 3.4 Componentes
`COMP-04` Ficha `11` campos; `COMP-05` Selos Epistêmicos; `COMP-06` Alerta Anti-Ranking Único; `COMP-11` Tabela Científica de Sensibilidade; `COMP-12` Cartões/Gráfico Paralelo dos `4` Cenários; `COMP-13` Mapa Municipal com hachura `EXCLUIDO_IES0001_AUSENTE`; `COMP-14` Filtros de Fonte/Escala; `COMP-16` Exportador Multicenário.

### 3.5 Interações e Fluxo de Tela
```mermaid
flowchart TD
    In["Entrada TELA-M2"] --> Alt{"Alternar Fonte Saneamento"}
    Alt -->|"Censo 2022 (8/8)"| Full["Exibe todos 8 mun. com pesos explicitos A-D"]
    Alt -->|"SINISA 2024 (n=5)"| Sub["Hachura 3 mun. EXCLUIDO_IES0001_AUSENTE + aviso GM 2024"]
    Full --> Esc{"Mudar Escala (min-max / z-score / rank)"}
    Esc --> Sens["Destaca amplitude de deslocamento (ex: Benevides 4 pos.)"]
    Sub --> JumpM4["Atalho: Ver motivo em M4 Saneamento"]
    Full --> ClickMun["Selecionar Municipio"]
    ClickMun --> Out["Abre ficha municipal -> Saltar para M3, M4 ou M7"]
```

### 3.6 Estados
`EST-01` (Carregamento), `EST-02` (Erro), `EST-05` (`3` municípios sem `IES0001` em `SINISA 2024`), `EST-07` (cobertura `INMET` no Cenário `D`), destaque de vigência legal `Barcarena` desde `2023`.

### 3.7 Navegação de entrada e saída
- **Entrada:** menu `Inteligência Territorial` ou atalho de `M1`.
- **Saída:** `M3` (fluxo `RES x MOV`), `M4` (`Censo 2022` vs `GM 2024`), `M7` (`kw08_coverage_matrix.csv`), `M8` (citação para nota técnica).

### 3.8 Regras científicas
Proibido renderizar ordenamento sem identificar a qual cenário (`A–D`) pertence e sem manter visível a sensibilidade entre cenários; proibido plotar `IES0001` ausente como `0%`; proibido ajustar regressão multivariada transversal com `n = 8`.

### 3.9 Critérios de aceitação
1. Troca para `SINISA 2024` exibe explicitamente `EXCLUIDO_IES0001_AUSENTE` para Benevides, Santa Bárbara do Pará e Santa Izabel do Pará.
2. Matriz de sensibilidade evidencia numericamente a amplitude de `Belém` (`7` posições entre Cenários A–D) e `Benevides` (`4` posições intra-A).

---

## 4. Wireflow 3 — `TELA-M6`: Laboratório Científico (`M6`)

### 4.1 Objetivo da tela
Permitir auditar as análises explicativas chuva–AIH em Belém (`58m` vs `64m`, `4` lags, `72` modelos `NB2`) e correlações ecológicas transversais (`n = 8`, `LOO`), demonstrando de forma honesta e reprodutível por que os achados atuais são **inconclusivos**.

### 4.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-01`, `ARQ-03`, `ARQ-02` (técnico), `ARQ-04` (camada editorial do veredito).
- **JTBDs:** `JTBD-03`, `JTBD-04`, `JTBD-09`.

### 4.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Contexto: Belem A201 (Serie Mensal) + RMB n=8 (LOO) | Modo: (x) An.|
+----------------------------------------------------------------------------------+
| [!] STATUS EPISTEMICO: EXPLORATORIO / INCONCLUSIVO (Nao causal | Nao preditivo) |
|     Aviso: Se territorio selecionado != Belem, exibe nota que serie mensal M6   |
|     e restrita a Belem (A201); demais 6/8 mun. nao possuem estacao INMET.        |
+----------------------------------------------------------------------------------+
| ABAS: (x) Chuva x AIH Belem (4 lags) | ( ) Grade 72 NB2 & Cook D | ( ) LOO n=8   |
+----------------------------------------------------------------------------------+
| QUADRO EDITORIAL DUAL: "Correlacao bruta (lag 0 rho=0,3480, p=0,0074) NAO        |
| resistiu a tendencia, sazonalidade, MBB, HAC e Holm-Bonferroni (70/72 p>=0,05)." |
+----------------------------------------------------------------------------------+
| CONTROLES: Janela: ( ) 58m KW-05  (x) 64m KW-08  | Sens.: [ ] Sem 2023 [ ] Sem T2|
+----------------------------------------------------------------------------------+
| PAINEL SINCRONIZADO DOS 4 LAGS (Proibido filtrar 1 lag isolado!)                 |
| +--------------------------------------+ +-------------------------------------+ |
| | GRAFICO: Original vs Ajustado (0..3) | | TABELA: 4 Lags + IC95% + p_Holm     | |
| | (Linha nula em 0 / IRR = 1)          | | Lag | Spec Orig | HAC IC95% | p_Holm| |
| | Lag 0: [----*----] cruza nulo        | |  0  | 0,348/0,19| [-12%,+5%]|  1,00 | |
| | Lag 1: [----*----] cruza nulo        | |  1  | 0,296/0,14| [-15%,+9%]|  1,00 | |
| | Lag 2: [----*----] cruza nulo        | |  2  | (58m)     | [-13%,+10]|  1,00 | |
| | Lag 3: [----*----] cruza nulo        | |  3  | (58m)     | [-21%,+2%]|  0,37 | |
| +--------------------------------------+ +-------------------------------------+ |
+----------------------------------------------------------------------------------+
| DIAGNOSTICOS DE RESIDUOS & INFLUENCIA (Obrigatorio mostrar Lag 6 E Lag 12)       |
| Ljung-Box Lag 6: p=0,0671 | Ljung-Box Lag 12: p=0,0168* (autocorr. sazonal)      |
| Ponto mais influente: 2023-01 (Cook D=0,9326) | Risco: vies Nickell-Hurwicz      |
+----------------------------------------------------------------------------------+
| PAINEL FIXO: DESENHOS NAO EXECUTADOS (n=8 transversal multivariado; 6 mun. s/est)|
| [v] COMO ESTE RESULTADO FOI PRODUZIDO (Offset, NB2, HAC, 11 campos + iara-hub)   |
+----------------------------------------------------------------------------------+
```

### 4.4 Componentes
`COMP-04` Ficha `11` campos; `COMP-05` Selo `Inconclusivo`; `COMP-06` Avisos Metodológicos; `COMP-11` Tabela Científica (`4` lags, `72` `NB2`, `LOO`); `COMP-12` Gráficos com `IC95%` e linha nula (`fig06`, `fig07`, `fig08`, `fig11`); `COMP-14` Seletores `58m`/`64m` e sensibilidades; `COMP-15` Indicadores de Incerteza (`Ljung-Box`, `Cook D`, potência `22,1%`).

### 4.5 Interações e Fluxo de Tela
```mermaid
flowchart LR
    Ent["Entrada TELA-M6"] --> Aba{"Escolher Bancada"}
    Aba -->|"4 Lags"| Jan["Alterna 58m vs 64m (mostra 4 lags juntos)"]
    Aba -->|"72 NB2"| Sens["Filtra cenarios + destaca 2023-01 Cook D = 0,9326"]
    Aba -->|"LOO n=8"| Taxa["Alterna Bruta / SUS-Dep / <5 anos + potencia 22,1%"]
    Jan --> Diag["Inspeciona Ljung-Box lag 6 e lag 12"]
    Sens --> Diag
    Diag --> Ver["Abre Ficha 11 campos ou Protocolo em M8"]
```

### 4.6 Estados
`EST-01`, `EST-02`, `EST-04` (sensibilidade removendo `2023` sem população oficial), `EST-07` (aviso se território trazido da barra global não for Belém na série temporal).

### 4.7 Navegação de entrada e saída
- **Entrada:** menu `Laboratório Científico` ou links de `M1`, `M3`, `M4`, `M5`.
- **Saída:** `M7` (auditoria `IBGE 2023` e falhas `A201`), `M8` (Protocolo `4` desenhos e Matriz de Evidências).

### 4.8 Regras científicas
Proibido isolar `2/72` casos com `p < 0,05` ocultando `70/72` nulos e `p_Holm`; proibido afirmar que tendência e sazonalidade "causaram" a correlação original (usar *"não resistiu aos ajustes empregados"*); exibir sempre `Ljung-Box lag 12`; bloquear qualquer fluxo de treinamento de modelo preditivo no usuário final.

### 4.9 Critérios de aceitação
1. Todos os `4` lags (`0..3`) e `p_Holm` são exibidos simultaneamente.
2. Aba `72 NB2` sinaliza explicitamente `2023-01` (`Cook D = 0,9326`) e `Ljung-Box lag 12` (`p = 0,0168`).
3. Aba `LOO n=8` exibe a curva/valor de potência (`22,1%` para `rho = 0,50`) antes das oscilações `LOO`.

---

## 5. Wireflow 4 — `TELA-M7`: Dados & Qualidade (`M7`)

### 5.1 Objetivo da tela
Permitir auditoria integral de cobertura, distinção rigorosa entre **ausências** (`221` eventos) e **zeros observados reais**, reconciliação hospitalar (`2.425 = 2.248 + 177`), hashes `SHA-256` e governança de privacidade (`SDC k >= 5` e `Option C`).

### 5.2 Usuários e `JTBD` relacionados
- **Usuários:** `ARQ-01`, `ARQ-05`, `ARQ-03`, `ARQ-02`, `ARQ-04` (checagem de fonte).
- **JTBDs:** `JTBD-05`, `JTBD-06`, `JTBD-14`, `JTBD-15`, `JTBD-16`.

### 5.3 Estrutura de conteúdo (Wireframe ASCII de baixa fidelidade)
```text
+----------------------------------------------------------------------------------+
| [NAV GLOBAL]  Territorio: [ RMB (8 mun.) v ] | Modo: ( ) Editorial (x) Analitica |
+----------------------------------------------------------------------------------+
| AUDITORIA DE INTEGRIDADE, LACUNAS E PRIVACIDADE (Manifesto KW-08.6: 73 Web / 34 Loc)|
+----------------------------------------------------------------------------------+
| ABAS: (x) Cobertura 8x10 | ( ) Ausencias vs Zeros | ( ) Dicionario | ( ) SDC |   |
|       ( ) Downloads Publicos & Reproducao iara-hub                               |
+----------------------------------------------------------------------------------+
| FILTROS: Fonte [ Todas v ] | Categoria [ Todas v ] | Ano [ 2017-2026* v ]        |
+----------------------------------------------------------------------------------+
| MATRIZ DE COBERTURA / TAXONOMIA (Legenda com padroes + texto, nao so cor!)       |
| Mun.         | 2017-2022 |  2023  |  2024  |  2025  | 2026* parcial | INMET      |
| Belem        | [OK] SNIS | [!]IBGE| [OK]SIN| [OK]   | [*] 9m (SIH)  | [OK] A201  |
| Benevides    | [~] Parcial|[!]IBGE| [-]GM24| [OK]SIH| [*] 9m (SIH)  | [X] S/ Est |
| Sta Barbara  | [~] Parcial|[!]IBGE| [-]GM24| [OK]SIH| [*] 9m (SIH)  | [X] S/ Est |
| LEGENDA: [OK] Valido | [0] Zero real | [!] Estrutural | [-] Decl. Neg. | [*] Parc|
+----------------------------------------------------------------------------------+
| RESUMO TAXONOMIA (221 eventos) vs ZEROS OBSERVADOS REAIS                         |
| - 112 Estrutural (IBGE 2023, SINISA 25-26, ANA)   | ZEROS REAIS PRESERVADOS:     |
| -  63 Estacao ausente (6/8 mun. INMET)            | - 9 celulas AIH_MOV = 0      |
| -  44 Nao declaracao / GM 2024 = Nao (3 mun.)     | - DIAS_PERM == 0 (46 / 59)   |
| -   2 Falha coleta horaria (<80% A201)            |   (Nunca tratados como nulo) |
+----------------------------------------------------------------------------------+
| PAINEL DE PRIVACIDADE SDC & FRONTEIRA HIBRIDA (Aba SDC / Downloads)              |
| - Web publica: 73 artefatos manifestados (*_public.* com SDC k>=5)               |
| - Lab local only (Option C): 34 arquivos (.dbc, INMET 26, microdados SIH-RD)     |
| [Ver protocolo em M8]            [Baixar CSV publico com SHA-256 e Ficha 11]     |
+----------------------------------------------------------------------------------+
```

### 5.4 Componentes
`COMP-04` Ficha `11` campos; `COMP-05` Selos Epistêmicos; `COMP-06` Avisos de Política `Option C` e não interpolação; `COMP-11` Tabela Matriz `8×10` e Catálogo `SHA-256`; `COMP-14` Filtros de Fonte/Ausência/Ano; `COMP-15` Legenda Multicanal (`Ausência vs Zero Real vs Supressão SDC`); `COMP-16` Download Seguro com `SHA-256`.

### 5.5 Interações e Fluxo de Tela
```mermaid
flowchart TD
    In["Entrada TELA-M7 (ou deep-link de M1..M6)"] --> Tab{"Selecionar Aba"}
    Tab -->|"Cobertura / Ausencias"| Cell["Clica celula com simbolo [!] [-] [*] [X] [0]"]
    Cell --> Det["Exibe categoria, regra de mitigacao e arquivo origem"]
    Tab -->|"Dicionario"| Warn["Exibe aviso: 640 linhas long = 8x10x8, NAO 640 indep."]
    Tab -->|"SDC / Reconciliacao"| SDC["Mostra ponte 2.425 = 2.248 + 177 e bloqueio Option C"]
    Tab -->|"Downloads & Lab"| DL["Baixa *_public.* com SHA-256 ou copia comando iara-hub"]
```

### 5.6 Estados
Suporta integralmente todos os estados `EST-01` a `EST-10`, sendo a tela de referência para explicá-los ao usuário.

### 5.7 Navegação de entrada e saída
- **Entrada:** menu `Dados & Qualidade` ou clique em qualquer badge de ausência/cobertura em `M1..M6`.
- **Saída:** `M8` (Protocolo Científico), retorno ao módulo de origem ou cópia de comando para execução no `iara-hub` local.

### 5.8 Regras científicas e de privacidade
Nenhum arquivo `Option C` (`LOCAL_ONLY_EXCLUSIONS`, `34` entradas `git_tracked: false`) pode ser exposto para download na camada Web; zero real (`0`) e ausência nunca compartilham símbolo visual; explicar explicitamente que `640` linhas long representam medidas repetidas longitudinais de `8` municípios.

### 5.9 Critérios de aceitação
1. Todas as `4` categorias de ausência e o estado `zero observado real` têm legendas textuais + símbolos distintos.
2. Catálogo público exibe apenas artefatos `git_tracked: true` com tamanho exato e `SHA-256` conferível.
3. Usuário vindo de um alerta em `M3`/`M4`/`M5` aterrissa diretamente na explicação filtrada daquela lacuna.
