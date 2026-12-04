# Especificação do Design System Implementado — IARA Data Hub (`RC-MVP`)

> **Fonte real em produção:** [apps/web/src/styles/tokens.css](../../apps/web/src/styles/tokens.css) e [apps/web/src/styles/global.css](../../apps/web/src/styles/global.css), sincronizados com os componentes em `apps/web/src/components/` e `apps/web/src/hooks/useResolvedTheme.ts`. Documenta a arquitetura visual definitiva da versão pública.

---

## 1. Contrato Dual de Tokens (`:root` Claro Fosco & `[data-theme="dark"]`)

| Token CSS | Papel Semântico | Claro (`Pedra Mineral Fosca`) | Escuro (`Córtex Noturno`) |
| :--- | :--- | :--- | :--- |
| `--surface-canvas` | Fundo global da janela | `#DCE2E9` | `#0F1A33` |
| `--surface-card` | Superfície de cartões e rodapé | `#ECF0F4` | `#1A2A4F` |
| `--surface-subtle` | Barras, cabeçalhos de tabela e destaques | `#D2D9E3` | `#223562` |
| `--surface-drawer` | Painel lateral de transparência | `#E8EDF2` | `#1A2A4F` |
| `--text-primary` | Títulos, métricas KPI e leitura base | `#162033` | `#F4F1E8` |
| `--text-secondary` | Subtítulos, eixos e notas metodológicas | `#3D4C63` | `#C3CDE3` |
| `--action-primary` | Controle ativo, links primários e destaque | `#0E5A56` | `#4FE3D0` |
| `--action-secondary` | Acentos e links secundários | `#284B9E` | `#9DB4FF` |
| `--border-subtle` | Divisores suaves (`1px`) | `#B8C3D1` | `#3A4E7D` |
| `--border-strong` | Borda de selects, trilhos e foco | `#7A8A9E` | `#7189C2` |
| `--header-glass` | Cabeçalho translúcido com `backdrop-filter` | `rgba(220, 226, 233, 0.86)` | `rgba(21, 34, 66, 0.78)` |
| `--chart-grid` | Linhas de grade tracejadas dos gráficos | `rgba(122, 138, 158, 0.28)` | `rgba(113, 137, 194, 0.22)` |
| `--tooltip-bg` | Fundo de tooltip flutuante ECharts | `rgba(236, 240, 244, 0.96)` | `rgba(15, 26, 51, 0.94)` |
| `--map-low` / `--map-mid` / `--map-high` | Gradiente coroplético dos mapas IBGE | `#D1E4E3` / `#3E9990` / `#0E5A56` | `#2A4A78` / `#3FB6C9` / `#BFFCEF` |
| `--map-excluded` | Polígonos hachurados sem dado/estação | `#C5CED9` | `#2D4170` |

**Geometria e elevação moderna:** raios suaves (`--radius-sm: 8px`, `--radius-md: 14px`, `--radius-lg: 20px`, `--radius-pill: 999px`) e sombras calibradas (`--shadow-card`), evitando tanto ângulos rígidos de template antigo quanto exageros decorativos.

---

## 2. Shell, Navegação Limpa e Alternador Minimalista

1. **Cabeçalho ([GlobalHeader.tsx](../../apps/web/src/components/GlobalHeader.tsx)):**
   - Exibe símbolo vetorial IARA + título `IARA Data Hub` + subtítulo real (*"Água, Saneamento & Saúde na Região Metropolitana de Belém"*), eliminando o texto interno anterior (*"Wave/Onda 5C"*).
   - Barra de contexto mantém os filtros globais (`Território`, `Período`), seletor dual em formato pílula (`Editorial Guiada` | `Analítica Completa`) e **apenas o botão circular minimalista `.theme-toggle` (`38×38 px`, ícone sol/lua sem texto)** com persistência em `localStorage["iara-theme"]` e leitura inicial de `prefers-color-scheme`. Os dois selos técnicos redundantes (`Web Publica SDC k>=5` e `2026-12-kw08-6`) foram removidos da barra superior.
   - Comportamento `sticky` ativado somente em telas amplas (`min-width: 1024px` e `min-height: 760px`); abaixo de `768 px`, `.nav-clusters` torna-se trilho horizontal deslizável (`white-space: nowrap`) preservando a dobra inicial móvel (`f12`).
2. **Rodapé útil ([App.tsx](../../apps/web/src/App.tsx)):**
   - Informa território (`8` municípios da RMB), bases públicas (`SUS/SIH-RD`, `SINISA`, `SNIS`, `Censo IBGE 2022`, `INMET`), limite não causal e proteção `k >= 5`, em paralelo à assinatura discreta de `E. Pimentel` + avatar circular `28×28 px`.

---

## 3. Componentes Visuais, Gráficos Reativos e Storytelling

- **Reatividade de gráficos ([useResolvedTheme.ts](../../apps/web/src/hooks/useResolvedTheme.ts) + [AccessibleChart.tsx](../../apps/web/src/components/AccessibleChart.tsx)):** `useResolvedTheme()` observa mutações em `data-theme` e `adaptChartOptionForTheme()` injeta cores de eixos, grades, legendas, tooltips e séries diretamente na opção ECharts, mantendo intactos todos os módulos `M1`–`M8`.
- **Indicadores limpos ([StateBadge.tsx](../../apps/web/src/components/StateBadge.tsx), [ConsolidatedAlerts.tsx](../../apps/web/src/components/ConsolidatedAlerts.tsx)):** removidos os prefixos `[OK]`, `[!]`, `[VALIDADO]` etc., substituídos por micro-pontos coloridos `.status-dot` (`6 px`) e `.alert-dot` (`8 px`), preservando rótulos textuais acessíveis.
- **Alinhamento de KPIs ([KpiCard.tsx](../../apps/web/src/components/KpiCard.tsx)):** cartões `.kpi-card` em `flex-direction: column` alinham o botão sutil `.kpi-action` (`Ver metodo (11)`) sempre na borda inferior.
- **Painel de Transparência ([TransparencyDrawer.tsx](../../apps/web/src/components/TransparencyDrawer.tsx)):** entrada animada + `backdrop-filter: blur(5px)`, atalho visual `<kbd>Esc</kbd>` e campos `<dl class="field-list">` separados por filetes finos (respeitando `prefers-reduced-motion`).
- **Camada de Storytelling ([ProjectStoryHero.tsx](../../apps/web/src/components/ProjectStoryHero.tsx), [StoryTrail.tsx](../../apps/web/src/components/StoryTrail.tsx)):** no modo *Editorial Guiada*, abre `M1` com cartão de apresentação de largura integral (recolhível via `localStorage["iara-story-collapsed"]`), conecta `M1`→`M8` por pontes contextuais de rodapé e encerra `M8` com diretrizes para gestores públicos, pesquisadores/imprensa e controle social. No modo *Analítica Completa*, recolhe automaticamente em barra de 1 linha.
