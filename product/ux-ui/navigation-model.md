# Modelo de Navegação e Rotas Conceituais — IARA Data Hub

> **Princípio de Navegação:** A navegação do IARA Data Hub preserva o **contexto territorial e de densidade** do usuário entre os `8` módulos, garantindo que qualquer exploração em Saúde, Saneamento, Clima ou Modelos leve a um passo até sua auditoria metodológica (`M7` / `M8`).

---

## 1. Estrutura da Navegação Global (Nível 1)

Para acomodar `8` módulos + utilitários sem gerar menu poluído nem isolar `M7`/`M8` como "rodapé escondido", a navegação principal organiza-se em **3 agrupamentos semânticos** na barra superior (e menu recolhível no mobile):

| Grupo Global | Itens de Navegação | Função |
| :--- | :--- | :--- |
| **Início** | `1. Visão Geral` (`M1`) | Porta de entrada unificada para o público misto |
| **Território e Domínios** | `2. Inteligência Territorial` (`M2`) · `3. Saúde` (`M3`) · `4. Saneamento` (`M4`) · `5. Clima` (`M5`) | Exploração espacial e setorial da RMB (`8` municípios) |
| **Rigor e Investigação** | `6. Laboratório Científico` (`M6`) · `7. Dados & Qualidade` (`M7`) · `8. Evidências & Métodos` (`M8`) | Auditoria estatística, cobertura, SDC e protocolo |

### 1.1 Barra Utilitária Global Persistente (`COMP-02` + `COMP-03`)
Visível de forma consistente em todas as telas:
1. **Seletor Territorial Global:** `RMB Completa (8 municípios)` ou qualquer município individual (`Belém`, `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`, `Castanhal`, `Barcarena`).
2. **Alternador de Experiência Dual:** `Editorial Guiada` | `Analítica Completa`.
3. **Acesso Rápido ao Glossário Conceitual (`M8`):** abre gaveta lateral sem tirar o usuário da página atual.
4. **Indicador de Snapshot e Fronteira Híbrida:** exibe versão ativa (`IARA v2 / KW-08.6`), período (`2017–2026* parcial`) e selo `Dados Públicos (SDC k >= 5)` com link para `M7` sobre execução local no `iara-hub`.

---

## 2. Navegação Contextual e Regras de Persistência (`Nível 2 e 3`)

### 2.1 Persistência de Território com Trava Científica (`Regra NAV-01`)
Quando o usuário altera o município na Barra Global ou clica em um município dentro de um módulo, o território é preservado ao navegar para qualquer outro módulo — aplicando automaticamente o tratamento correto de escopo:

| Destino | Comportamento ao Receber Município Específico |
| :--- | :--- |
| **`M1`, `M2`, `M3`, `M4`, `M7`** | Filtra/destaca o município selecionado preservando comparação com o contexto da RMB (`n = 8`). |
| **`M5` Clima** | Se `Belém` → carrega `A201`. Se `Castanhal` → carrega `A202` (com alerta de completude `2021–2023`). Se um dos **`6` outros municípios** → exibe estado `EST-07` (`Sem estação INMET local`, mostrando distâncias para `A201`/`A202`/`A213` e bloqueando série pluviométrica inventada). |
| **`M6` Laboratório Científico** | Mantém o município selecionado destacado na **Bancada Transversal `LOO (n = 8)`** e exibe aviso explícito na seção **Série Temporal Mensal** informando que a série modelada (`58m/64m`, `72 NB2`) refere-se exclusivamente a **Belém (`A201`)** (não extrapolável). |
| **`M8` Evidências & Métodos** | Mantém a barra global visível, mas exibe o protocolo e a matriz de evidências aplicáveis a toda a RMB (destacando regras específicas caso o município seja `Benevides`/`Santa Bárbara`/`Santa Izabel` em `IES0001` ou `Barcarena` pós-2022). |

### 2.2 Deep-Links de Transparência e Evidência (`Regra NAV-02`)
Todo componente analítico possui dois saltos contextuais de segundo nível:
1. **"Ver metodologia (`11` campos)"** → abre `COMP-04` (gaveta contextual *in-loco*, sem sair da página).
2. **"Auditar origem/lacuna em `M7`"** ou **"Ver protocolo/glossário em `M8`"** → salta diretamente à âncora da variável ou limitação específica (ex.: clicando em `IBGE 2023` em `M3` → abre `M7#taxonomia-ausencias?filtro=AUSENTE_IBGE_2023`).

### 2.3 Ações Transversais de Operação Híbrida (`ARQ-05` e `ARQ-01`)
Não há painel administrativo aberto ao público geral na navegação primária Web; em `M7` (`Dados & Qualidade`), usuários técnicos acessam a aba **"Reprodução Local & Portão SDC (`iara-hub`)"**, exibindo comandos verificáveis, estado do manifesto `SHA-256` e fronteira `Option C`.

---

## 3. Mapa de Rotas Conceituais (Agnóstico de Tecnologia)

As rotas abaixo descrevem a estrutura lógica de endereçamento e compartilhamento de estado (sem assumir framework de roteamento):

| Rota Lógica | Módulo / Visão | Parâmetros de Estado Compartilháveis |
| :--- | :--- | :--- |
| `/visao-geral` | `M1` Visão Geral (`TELA-M1`) | `territorio`, `modo` (`editorial` \| `analitico`) |
| `/territorio` | `M2` Inteligência Territorial (`TELA-M2`) | `territorio`, `cenarios` (`A,B,C,D`), `fonte_saneamento` (`censo2022` \| `sinisa2024`), `escala` (`minmax` \| `zscore` \| `rank`), `modo` |
| `/saude` | `M3` Saúde (`SIH-RD / TABNET`) | `territorio`, `perspectiva` (`res` \| `mov`), `recorte` (`anual` \| `mensal` \| `epi_publico`), `ano`, `modo` |
| `/saneamento` | `M4` Saneamento | `territorio`, `eixo` (`agua` \| `esgoto` \| `de_para`), `regime` (`censo2022` \| `snis` \| `sinisa`), `modo` |
| `/clima` | `M5` Clima e Monitoramento | `territorio`, `estacao` (`A201` \| `A202` \| `vizinhas`), `visao` (`precip` \| `completude` \| `ana_status`), `modo` |
| `/laboratorio` | `M6` Laboratório Científico (`TELA-M6`) | `secao` (`serie_belem` \| `nb2_72` \| `loo_n8`), `janela` (`58m` \| `64m`), `especificacao`, `territorio`, `modo` |
| `/dados-qualidade` | `M7` Dados & Qualidade (`TELA-M7`) | `aba` (`cobertura` \| `ausencias` \| `dicionario` \| `reconciliacao_sdc` \| `downloads`), `fonte`, `categoria_ausencia`, `territorio`, `modo` |
| `/evidencias-metodos` | `M8` Evidências & Métodos | `secao` (`matriz` \| `protocolo` \| `glossario` \| `citacao`), `eixo`, `termo`, `perfil_citacao`, `modo` |

---

## 4. Fluxograma de Navegação entre os 8 Módulos

```mermaid
flowchart LR
    M1["M1 Visao Geral"] -->|"Explorar prioridades RMB"| M2["M2 Inteligencia Territorial"]
    M1 -->|"Entender limites e glossario"| M8["M8 Evidencias & Metodos"]
    M1 -->|"Auditar cobertura e lacunas"| M7["M7 Dados & Qualidade"]

    M2 -->|"Detalhar internacoes RES x MOV"| M3["M3 Saude"]
    M2 -->|"Checar Censo/SINISA e GM 2024"| M4["M4 Saneamento"]
    M2 -->|"Checar estacao local ou 6/8 sem INMET"| M5["M5 Clima"]
    M2 -->|"Investigar por que 3 excluidos / n=8"| M7

    M3 -->|"Exposicao e serie de Belem"| M6["M6 Laboratorio Cientifico"]
    M5 -->|"Chuva A201 e lags 0..3"| M6
    M4 -->|"Covariaveis LOO n=8"| M6

    M6 -->|"Ljung-Box, Cook D e matriz de evidencias"| M8
    M6 -->|"Inspecionar IBGE 2023 e falhas A201"| M7
    M3 -->|"Ponte SDC k>=5 e lag 2024->2025"| M7
    M7 -->|"Protocolo e separacao Integridade vs Epi"| M8
```

---

## 5. Trilhas Sugeridas por Arquétipo (`Sem Segregação`)

Embora a navegação seja única e aberta para todos, atalhos contextuais na entrada de `M1` orientam os quatro arquétipos primários e o curador:
- **Trilha A (`ARQ-02` Gestor Público):** `M1` → `M2 (Cenários A–D)` → `M4 (Censo vs SINISA)` → `M3 (RES vs MOV)` → `M8 (Citação / Nota)`.
- **Trilha B (`ARQ-01` Pesquisador):** `M1` → `M6 (Série 58m/64m & 72 NB2)` → `M7 (Dicionário, SHA-256 & Reprodução iara-hub)` → `M8 (Protocolo)`.
- **Trilha C (`ARQ-03` Estudante / Educador):** `M1` → `M7 (Taxonomia de Ausências vs Zeros)` → `M4 (SNIS vs SINISA)` → `M8 (4 Níveis Epistêmicos)`.
- **Trilha D (`ARQ-04` Sociedade / Jornalismo):** `M1 (Modo Editorial Guiado)` → `M2 (Ficha do Município)` → `M3/M4` → `M8 ("O que mostra / O que não prova" & Citação)`.
- **Trilha E (`ARQ-05` Curador/Operador):** `iara-hub local (status/verify/run)` → `Portão SDC k >= 5` → `M7 (Auditoria pública pós-snapshot)`.
