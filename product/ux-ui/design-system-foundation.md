# Fundação Inicial do Design System — IARA Data Hub

> **Aviso de Maturidade e Escopo:** Este documento apresenta uma **proposta inicial de Design System semântico**, independente de framework ou tecnologia de estilização. **Não constitui identidade visual definitiva nem *branding* final** — decisões estéticas e ergonômicas dependem da validação de conceito ([concept-validation-kit.md](concept-validation-kit.md)) e do alinhamento futuro com o proprietário do produto (`OPEN-UX-01`).

---

## 1. Princípios Visuais Orientados à Evidência

1. **Clareza editorial antes do ornamento:** alinhado à identidade científica, tecnológica e editorial; nenhum elemento decorativo compete com dados, incertezas ou alertas metodológicos.
2. **Semântica não cromática obrigatória:** todo estado científico (`zero real`, `ausente`, `declaração negativa`, `parcial`, `inconclusivo`, `suprimido SDC`) usa **tripla codificação** (`rótulo textual` + `símbolo/padrão` + `papel cromático`), garantindo leitura acessível.
3. **Respeito visual às quebras:** descontinuidades reais (`SNIS | SINISA`, `IBGE 2023`, `2026* parcial`) são visualmente explícitas, nunca suavizadas.

---

## 2. Tokens Semânticos (Proposta Inicial Agnóstica de Stack)

| Família de Token | Nome Conceitual | Papel Funcional na Interface |
| :--- | :--- | :--- |
| **Superfície e Estrutura** | `surface.canvas`, `surface.card`, `surface.subtle`, `surface.drawer` | Hierarquia entre fundo neutro, cartões de métrica/tabela e gaveta da Ficha de `11` campos |
| **Tipografia e Contraste** | `text.primary`, `text.secondary`, `text.editorial`, `text.disabled` | Leitura prolongada sem fadiga visual (com alvo `>= 4,5:1` sobre `surface.*`) |
| **Bordas e Quebras** | `border.subtle`, `border.strong`, `border.regime_break` | Separação tabular limpa e divisor destacado entre `SNIS (2017–2022)` e `SINISA (2023–2024)` |
| **Foco e Interação** | `action.primary`, `action.secondary`, `focus.ring` | Contorno de foco de teclado de alto contraste (`>= 3:1`) em todos os controles |
| **Níveis Epistêmicos (`4` níveis)** | `epistemic.validado`, `epistemic.exercitado`, `epistemic.documentado`, `epistemic.disponivel` | Distinção imediata nos selos (`COMP-05`) em `M1..M8` |
| **Status Científico de Achado** | `finding.robust`, `finding.inconclusive`, `finding.not_evaluable` | Separa achado robusto de integridade vs resultado inconclusivo (`NB2` Belém) vs não avaliável |
| **Integridade de Dado & SDC** | `data.zero_real`, `data.missing_structural`, `data.missing_negative`, `data.partial_period`, `data.unavailable_ext`, `data.suppressed_sdc` | Diferencia `0` real de lacunas oficiais, anos incompletos (`2026*`) e células protegidas `k >= 5` |

---

## 3. Tipografia (Arquitetura Dual)

Sem travar nomes de fontes proprietárias antes do *branding* final, recomenda-se uma combinação de `3` papéis tipográficos:
1. **Papel Editorial (Títulos de seção e sínteze narrativa `M1`/`M8`):** família limpa de alta legibilidade, sustentando o tom científico-editorial sem aparência burocrática.
2. **Papel Funcional/Interface (Controles, rótulos, prosa analítica):** família sem serifa neutra, alta altura de-x e largura de linha contida (`60–75` caracteres na leitura editorial).
3. **Papel Tabular/Técnico (Números, `cod_ibge_7`, `CID-10`, fórmulas e `SHA-256`):** habilitação obrigatória de **algarismos tabulares (`tabular-nums`)** em todas as tabelas e KPIs para alinhamento vertical exato de casas decimais e períodos, além de monoespaçada para códigos e hashes.

| Nível Tipográfico | Uso Principal | Diretriz de Escala |
| :--- | :--- | :--- |
| `type.display` | Título principal de módulo (`M1..M8`) | Hierarquia clara em desktop e recolhida no mobile (`28–36px` ref.) |
| `type.heading` | Seções, cartões `"O que mostra / não prova"` e bancadas | Contraste nítido de peso sobre corpo (`20–24px` ref.) |
| `type.subheading` | Subtítulos de gráficos, tabelas e blocos da Ficha `11` | Acompanhado de espaço reservado para selo de unidade (`16–18px` ref.) |
| `type.body` | Texto editorial, definições de glossário e limitações | Legibilidade confortável (`16px` ref., entrelinha `~1,5`) |
| `type.caption_meta` | Fontes, notas de rodapé, fórmulas e legendas técnicas | Nunca inferior a `12–13px` ref. para avisos críticos |
| `type.numeric_tabular` | Células científicas, `IRR`, `IC95%`, `Cook D` e `SHA-256` | Alinhamento à direita em colunas numéricas; quebra segura em hashes |

---

## 4. Escala de Espaçamento e Grid

- **Escala rítmica base `4 / 8`:** unidades `4, 8, 12, 16, 24, 32, 48, 64` (proporcionais ao contexto) para garantir respiro entre alertas epistêmicos, títulos de gráficos e tabelas densas.
- **Grid conceitual responsivo:**
  - *Desktop (`>= 1280px`):* `12` colunas, largura máxima controlada (`~1280–1360px` com calha confortável) para acomodar comparações lado a lado (`4` cenários `M2`, `4` lags `M6`) + gaveta lateral opcional da Ficha `11` campos.
  - *Tablet (`768–1279px`):* `8` colunas, empilhando painéis de sensibilidade sem truncar legendas.
  - *Mobile (`< 768px`):* `4` colunas, fluxos verticais com cartões comparativos substituindo tabelas largas por padrão e acesso em acordeão aos detalhes analíticos.

---

## 5. Cores e Diretrizes de Contraste (Proposta Provisória)

- **Regra anti-viés e daltonismo:** evitar usar apenas "verde = bom / vermelho = ruim" em indicadores territoriais (onde alto déficit ou alta taxa de AIH é informação epidemiológica, não erro de sistema). Priorizar paletas sequenciais e divergentes seguras para deficiência de visão de cores (*Okabe-Ito* / *Viridis* como referência conceitual para gráficos e mapas).
- **Metas objetivas de contraste (`WCAG 2.1 AA`):**
  - Texto normal e texto em células de tabela/badges: mínimo **`4,5:1`**.
  - Elementos gráficos de dados, bordas ativas, eixos, ícones informativos e anéis de foco: mínimo **`3,0:1`**.
- **Diferenciação visual de estado (cor + textura):** séries parciais (`2026*`) usam cor atenuada + **linha tracejada/hachura**; municípios excluídos no `SINISA 2024` (`n = 5`) usam neutro claro + **hachura diagonal** no mapa.

---

## 6. Catálogo de Componentes Fundamentais (`COMP-01` a `COMP-16`)

### 6.1 Estrutura, Contexto e Transparência (`COMP-01` a `COMP-08`)
- **`COMP-01` Cabeçalho Global:** marca IARA + `3` grupos de navegação (`8` módulos) + menu compacto no mobile.
- **`COMP-02` Barra de Contexto Persistente:** Seletor Territorial RMB (`8` mun. + consolidado), status do snapshot (`IARA v2 / KW-08.6`) e selo `Web Pública SDC k >= 5`.
- **`COMP-03` Alternador de Experiência Dual:** toggle segmentado `Editorial Guiada` | `Analítica Completa` preservado na sessão.
- **`COMP-04` Ficha Universal de Transparência (`11` campos):** resumo de `4` campos (`Fonte`, `Período`, `Unidade`, `Limitações`) + gaveta expansível/fixável com todos os `11` campos (`RF-TR-01..11`) e links profundos para `M7`/`M8`.
- **`COMP-05` Selos Epistêmicos e de Status Científico:** badges estruturados para os `4` níveis (`Validado`, `Exercitado`, `Documentado`, `Disponível`) e classificação de evidência (`Robusto`, `Inconclusivo`, `Não avaliável`).
- **`COMP-06` Banners Contextuais de Limitação e Risco:** faixas de aviso pré-conteúdo (ex.: *"Não há ranking único"*, *"2026* parcial 9 meses"*, *"AIH != pessoa"*).
- **`COMP-07` Popover/Gaveta de Glossário:** definição rápida *inline* de siglas (`AIH`, `SINISA`, `SDC`, `NB2`, `Holm`) com link para o verbete completo em `M8`.
- **`COMP-08` Cartão KPI com Rótulo de Unidade e Proveniência:** exibe métrica principal, unidade explícita abaixo do número (jamais implícita), marcador de período e botão `"Ver método (11)"`.

### 6.2 Dados, Visualizações Científicas, Mapas e Filtros (`COMP-09` a `COMP-16`)
- **`COMP-09` Mapa Contextual Simplificado RMB (`M1`):** seletor geográfico interativo dos `8` municípios com feedback textual equivalente acessível por teclado.
- **`COMP-10` Quadro Editorial Dual ("O que mostra / O que não prova"):** bloco comparativo obrigatório no topo de `M1`, `M6` e visões editoriais.
- **`COMP-11` Tabelas Científicas:**
  - Cabeçalho fixo com **unidade declarada por coluna** (`AIH`, `taxa/100k`, `%`, `mm`).
  - Alinhamento tabular à direita para números; zero observado real exibido como **`0`** explicitamente estilizado (`data.zero_real`), distinto de **`Não publicado`**, **`Sem prestador (GM24)`** ou **`Suprimido (SDC k>=5)`**.
  - Em `M2` e `M6`, ordenação nunca oculta o cenário/especificação de origem nem isola um único `lag` com `p < 0,05`.
- **`COMP-12` Gráficos Científicos:**
  - **Séries temporais (`M3`, `M4`, `M5`):** interrupção física da linha em lacunas (`IBGE 2023`, `2022-06`/`2025-12` em `A201`); barra divisória explícita entre `SNIS (2017–2022)` e `SINISA (2023–2024)`; estilo tracejado/hachurado obrigatório para **`2026* parcial`**.
  - **Gráficos de efeito e incerteza (`M6`):** todos os `4` lags (`0..3`) em conjunto, barras explícitas de `IC95%`, linha de referência nula (`IRR = 1` ou `rho = 0`) e destaque anotado para `Cook D` (`2023-01`).
  - **Subgrupos clínicos (`M3`):** aceitam exclusivamente valores reagrupados aprovados em `kw08_5_*_public.*` (`SDC k >= 5`).
- **`COMP-13` Mapas Temáticos RMB (`M2`, `M5`):**
  - Polígonos dos `8` municípios da RMB sem suavização/interpolação artificial entre fronteiras municipais.
  - Hachura obrigatória para `6/8` municípios **`Sem estação INMET local`** (`M5`) e para **`EXCLUIDO_IES0001_AUSENTE`** no modo `SINISA 2024` (`M2`).
  - Legenda sempre declara fonte, ano-base, `n` efetivo (`n = 8` vs `n = 5`) e link para tabela equivalente acessível.
- **`COMP-14` Filtros com Prevenção de Erro:**
  - Filtros globais (`Território`, `Modo`) separados visualmente de filtros locais (`Cenário`, `Janela 58m/64m`, `RES/MOV`, `Fonte`).
  - Combinações cientificamente inválidas (ex.: comparar totais brutos `2026*` `9m` vs `2025` `12m`, ou gerar modelo climático fora de Belém) são desabilitadas/impedidas com explicação do porquê.
- **`COMP-15` Indicadores de Qualidade, Cobertura e Incerteza:**
  - Barra/badge de completude (com marcador de corte `>= 80%` para `INMET`); indicador de potência estatística (`22,1%` em `n = 8`); selos de proteção **`SDC k >= 5`** e **`Option C (Local Only)`**; marcador de resíduos (`Ljung-Box lag 6 & 12`).
- **`COMP-16` Exportador com Carimbo Epistêmico:**
  - Botão de download (`CSV`/`JSON` públicos manifestados) e cópia de resumo/citação que obrigatoriamente injeta `Fonte`, `Período`, `Unidade`, `Versão/SHA-256` e `Limitações` no pacote exportado.
