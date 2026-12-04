# Auditoria Forense UX/UI da Aplicação Atual (`RC-H01` — Bloco 2 PD-09)

> **Governança (`AGENTS.md` & Regra Zero):** Toda avaliação abaixo baseia-se exclusivamente nas **`28` capturas reais em navegador Chromium** indexadas em [evaluations/pd-09/screenshots/current/INDEX.md](../../../evaluations/pd-09/screenshots/current/INDEX.md) e na inspeção direta de `apps/web/src/styles/tokens.css`, `global.css`, `components/` e `modules/`. Nenhuma alteração foi aplicada à versão congelada `RC-H01`.

---

## 1. Avaliação Sistemática nos 10 Critérios Obrigatórios

### 1.1 Identidade Visual e Diferenciação (`Severidade: S1 / Crítico`)
- A interface atual apresenta estética padronizada de **dashboard administrativo genérico** (paleta Slate `#F8FAFC` / `#FFFFFF` / `#CBD5E1` / `#0F4C5C`, cantos arredondados uniformes `8px`, bordas `1px solid`, botões sólidos retangulares).
- **Ausência total de marca própria:** não há símbolo vetorial, logotipo nem assinatura visual amazônica/científica no cabeçalho (`GlobalHeader`), apenas texto plano *"IARA Data Hub"*.
- **Vazamento de estética técnica de engenharia:** colchetes ASCII (`[VALIDADO]`, `[!]`, `[EXT]`, `[OK]`), strings internas (`descricao_estrutural` visível em `03-m1-desktop-1440x900-drawer.png`, `EXCLUIDO_IES0001_AUSENTE`, `MISSING_NO_STATION`) e omissão sistemática de diacríticos em português (`Agua`, `Saude`, `Visao`, `Analitica`, `Nao`, `Belem`, `Cenario`) reforçam a percepção de protótipo automatizado sem curadoria editorial.

### 1.2 Hierarquia Tipográfica (`Severidade: S2 / Alto`)
- Uso único de pilha do sistema (`system-ui`, sem contraste tipográfico entre **voz editorial/científica**, **interface operacional** e **notação numérica/tabular**).
- Escala comprimida: título `<h1>` (`1.875rem`), cartões `<h2>`, metadados em `0.875rem` e textos em negrito concorrem com pesos semelhantes, tornando difícil distinguir rapidamente resumo executivo de nota de rodapé técnica.
- Omissão de acentuação gráfica na maioria dos rótulos compromete credibilidade científica perante pesquisadores, gestores públicos e imprensa.

### 1.3 Paleta e Contraste (`Severidade: S3 / Médio`)
- **Ponto forte preservado:** contraste matemático entre texto (`#0F172A`, `#475569`) e superfícies claras (`#FFFFFF`, `#F8FAFC`) atende `WCAG 2.1 AA` (`6,70:1` a `17,85:1`).
- **Fragilidade visual:** paleta fria genérica (inspirada em tokens padrão Tailwind Slate/Emerald/Amber/Blue) sem vínculo cromático com a Amazônia fluvial, terra firme, sedimento de água barrenta ou cartografia impressa. Todos os `8` módulos possuem a mesma temperatura neutra sem assinatura visual contextual.

### 1.4 Densidade e Organização da Informação (`Severidade: S1 / Crítico`)
- **Colapso da primeira dobra (`above-the-fold`):** em `01-m1-desktop-1440x900-editorial.png` (`1440×900`), os `100%` dos primeiros `860 px` verticais são consumidos por: Cabeçalho -> Barra de Contexto -> Pills de Estado -> Título `<h1>` -> Subtítulo -> Faixa Amarela de Alertas -> Quadro Dual Verde/Laranja -> Nota Metodológica -> Título de Seção. **Nenhum KPI completo e nenhum gráfico aparece na primeira tela sem rolagem.**
- **Repetição homogênea:** empilhamento vertical de `.card` com bordas e sombras equivalentes gera páginas de `2.900` a `4.400+ px` de altura (`M3`, `M4`, `M6`, `M7`) sem ritmo editorial (abertura -> evidência principal -> detalhamento progressivo).
- Em `01` e `12`, dentro dos `KpiCard`, o badge `[OK] Dado valido` sofre quebra forçada para duas colunas estreitas ao lado do rótulo, espremendo o cabeçalho do cartão.

### 1.5 Navegação e Orientação Espacial (`Severidade: S2 / Alto`)
- Em `1440×900` (`01`, `04`, `12`), os `8` links principais (`1. Visao Geral` a `8. Evidencias & Metodos`) ainda cabem em 1 linha, mas em `1024–1280px` (`step_2_media_0`) quebram gerando item órfão (`8. Evidencias & Metodos`) em segunda linha e empurrando a barra de filtros.
- A barra de contexto repete pílulas estáticas (`Web Publica SDC k>=5`, `2026-12-kw08-6`) em destaque semelhante a botões clicáveis, gerando ruído cognitivo.
- **Ponto positivo a preservar:** o `ReturnBreadcrumb` contextual (`19-m8-desktop-1440x900-breadcrumb-citations.png`) é funcional e claro, devendo apenas ganhar tratamento editorial integrado.

### 1.6 Consistência de Componentes (`Severidade: S3 / Médio`)
- Mistura de botões de aba com classes `.tab-btn` (em `M3`, `M4`, `M7`) vs `.btn` (em `M6`, `M8`), variação de espaçamento entre `grid-2`/`grid-3`/`grid-4` e repetição do botão `Ver metodo (11)` em todos os `4` KPIs idênticos da mesma página.

### 1.7 Experiência em Desktop e Mobile (`Severidade: S2 / Alto`)
- **Mobile (`390×844` — `20-m1-mobile-390x844.png`):** o cabeçalho somado às `8` pílulas de navegação + barra de contexto ocupa **`~540 px` (`> 64%` da altura do celular)** antes de o título principal do módulo terminar, expulsando totalmente os dados da primeira tela. É indispensável colapsar a navegação primária em gaveta/menu compacto ou seletor segmentado no mobile.
- Embora `D-11` tenha eliminado overflow horizontal (`scrollWidth 375 <= 390` confirmado em `26-m6-mobile-390x844-table.png`), o alinhamento visual dos botões e seletores empilhados em `M6` mobile gera excesso de bordas competitivas antes do gráfico.

### 1.8 Gráficos, Mapas e Tabelas (`Severidade: S1 / Crítico em Cartografia e Gráficos Vazios`)
- **Colisão de rótulos nos mapas (`05-m2-desktop-full-sinisa-table.png`, `10-m5-desktop-full-belem.png`):** na região nuclear (`Belém`, `Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara`), os nomes dos municípios se sobrepõem uns aos outros em massa ilegível.
- **Distorção cartográfica equatorial & ausência de elementos de atlas:** ausência de escala gráfica (`km`), seta norte, graticula de coordenadas `SIRGAS 2000 / WGS84`, limite metropolitano composto e contexto estuarino (`Baía do Guajará / Rio Guamá`), além de razão padrão genérica do ECharts map em vez de projeção fiel à latitude `-1,3°`.
- **Sobreposição em gráfico ECharts (`13-m6-desktop-full-lags-table.png` e `26-m6-mobile-390x844-table.png`):** título do eixo Y (`"Spearman rho"`) colide diretamente sobre a legenda superior esquerda em mobile e fica muito próximo do topo em desktop.
- **Gráficos vazios em declaração negativa (`09-m4-desktop-full-snis-sinisa.png`):** para `Benevides`, `Regime 1 — SNIS` e `Regime 2 — SINISA` renderizam duas caixas brancas gigantes e vazias com apenas um eixo X sem dados, passando falsa impressão de defeito visual.

### 1.9 Acessibilidade Visual (`Severidade: S3 / Médio`)
- **Pontos fortes preservados:** contraste `AA`, hachuras `decal` em barras/mapas e tabela alternativa via `"Ver tabela acessivel"`.
- **Pontos a aprimorar:** foco visual mais distinto nos dois novos temas (especialmente no Tema Escuro), remoção de `100%` dos prefixos `[!]`/`[OK]` lidos literalmente por leitores de tela, e espaçamento adequado de legenda/eixo em ECharts.

### 1.10 Sensação Editorial e Confiança Científica (`Severidade: S1 / Crítico`)
- Hoje a tela parece um **painel técnico provisório gerado por template**, não uma **publicação científica amazônica autoral**. Apesar do rigor excepcional dos dados por trás, a apresentação transmite improviso tipográfico, textos sem acentuação e caixas homogêneas que cansam a leitura e reduzem a autoridade institucional diante de pesquisadores, imprensa e gestores.

---

## 2. Inventário Completo dos Tokens e Componentes Atuais (`RC-H01`)

### 2.1 Tokens CSS Existentes (`apps/web/src/styles/tokens.css`)
- **Superfícies:** `--surface-canvas` (`#F8FAFC`), `--surface-card` (`#FFFFFF`), `--surface-subtle` (`#F1F5F9`), `--surface-drawer` (`#FFFFFF`).
- **Texto e Bordas:** `--text-primary` (`#0F172A`), `--text-secondary` (`#475569`), `--text-inverse` (`#FFFFFF`), `--border-subtle` (`#CBD5E1`), `--border-strong` (`#64748B`), `--border-regime-break` (`#0F4C5C`).
- **Ações e Destaques:** `--action-primary` (`#0F4C5C`), `--action-primary-hover` (`#0B3945`), `--action-secondary` (`#1D4ED8`), `--focus-ring` (`#0284C7`), `--accent-missing` (`#475569`), `--accent-partial` (`#B45309`), `--accent-sdc` (`#0F4C5C`).
- **Estados Epistêmicos & Integridade:** `--epistemic-{validado,exercitado,documentado,disponivel}-{bg,fg,border}`, `--integrity-{missing,partial,zero,sdc}-{bg,fg}`, `--system-error-{bg,fg,border}`.
- **Séries de Dados:** `--data-series-1` (`#0072B2`), `--data-series-2` (`#E69F00`), `--data-series-3` (`#009E73`), `--data-series-4` (`#CC79A7`).
- **Espaçamento, Raios e Fontes:** `--space-1..7` (`4px`..`48px`), `--radius-sm/md/lg` (`4/8/12px`), `--font-sans` (`system-ui`), `--font-mono`.

### 2.2 Componentes React Existentes (`apps/web/src/components/`)
| Componente | Função Atual | Situação para Redesign |
| :--- | :--- | :--- |
| `GlobalHeader.tsx` | Cabeçalho, `8` links, filtros de contexto, pills estáticas | **Redesenho completo** (marca IARA + menu mobile colapsável + barra editorial limpa) |
| `EditorialContrastBox.tsx` | Caixa 2 colunas *"O que mostra / O que não prova"* | **Reestruturar** em faixa editorial compacta/expansível sem bloquear primeira dobra |
| `ConsolidatedAlerts.tsx` | Banner amarelo expansível `Alertas Epistemicos` | **Refinar** com tipografia editorial e zero `[!]` ASCII |
| `KpiCard.tsx` | Cartão padrão de métrica + badge + `Ver metodo (11)` | **Redesenhar** para evitar quebra do badge e repetição do CTA |
| `StateBadge.tsx` | Renderiza estados tipados com hachura/ícone texto | **Manter semântica rigorosa**, removendo `[OK]`/`[!]`/`[VALIDADO]` em ASCII |
| `TerritorialMap.tsx` | ECharts map TopoJSON + botões rápidos + tabela | **Substituir projeção/camadas** conforme `Bloco 6` (escala, norte, graticula, callouts sem colisão) |
| `ClimateCoverageMap.tsx` | Mapa de cobertura `2/8` INMET (`M5`) | **Atualizar** com mesma cartografia oficial IBGE `Bloco 6` |
| `AccessibleChart.tsx` | Wrapper ECharts SVG + `decal` + tabela alternativa | **Corrigir padding/grid ECharts** (legenda vs eixo Y) e tema dual A/B |
| `TransparencyDrawer.tsx` | Drawer direito com `11` campos | **Corrigir** vazamento `descricao_estrutural`, adicionar foco acessível no fechamento |
| `ReturnBreadcrumb.tsx` | Faixa azul de retorno contextual (`from=M*`) | **Estilizar** como fio editorial de navegação |
| `echartsCore.ts` / `echartsMapCore.ts` | Registro modular `echarts/core` | **Preservar** arquitetura de chunks sob demanda |
| `ModulePlaceholder.tsx` | Componente órfão pós-`PD-07` | **Arquivar/remover** na fase de implantação |

---

## 3. Matriz Classificada de Problemas (`VIS-01` a `VIS-16`)

| ID | Problema Observado (com Evidência em Captura) | Severidade | Impacto | Abrangência | Esforço |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **`VIS-01`** | Estética genérica de template SaaS sem marca própria nem personalidade amazônica (`01`..`28`) | **Crítico** | Rejeição institucional e baixa autoridade editorial | Global (`8/8`) | Alto |
| **`VIS-02`** | Primeira dobra desktop bloqueada sem KPI/gráfico visível (`01`, `12`, `18`) | **Crítico** | Usuário precisa rolar para ver qualquer dado primário | `M1`, `M3`..`M8` | Médio |
| **`VIS-03`** | Cabeçalho + nav ocupa `>64%` do mobile `390×844` (`20`, `22`..`28`) | **Crítico** | Quase zero conteúdo visível ao abrir no celular | Global mobile | Médio |
| **`VIS-04`** | Colisão grave de rótulos municipais nos mapas RMB e ausência de escala/norte/graticula (`04`, `05`, `10`) | **Crítico** | Mapa ilegível no núcleo `Ananindeua`/`Marituba`/`Benevides` | `M2`, `M5` | Alto |
| **`VIS-05`** | Omissão sistemática de diacríticos em português em rótulos e mensagens (`01`..`28`) | **Alto** | Reduz credibilidade científica e jornalística | Global (`8/8`) | Médio |
| **`VIS-06`** | Sobreposição entre legenda superior e título do eixo Y `"Spearman rho"` em gráficos ECharts (`13`, `26`) | **Alto** | Texto cortado/ilegível no eixo do gráfico | `M6` (e gráficos curtos) | Baixo |
| **`VIS-07`** | Prefixos ASCII `[VALIDADO]`, `[OK]`, `[!]` e identificador cru `descricao_estrutural` expostos ao usuário (`01`, `03`, `17`) | **Alto** | Aspecto técnico cru e anúncio estranho em leitores de tela | Global + Drawer | Baixo |
| **`VIS-08`** | Gráficos vazios em branco quando `Benevides` possui declaração negativa `GM 2024 = Não` (`09`) | **Alto** | Simula gráfico quebrado em vez de estado declarado ausente | `M4` (`3` mun.) | Baixo |
| **`VIS-09`** | Ausência de contraste tipográfico editorial (toda UI usa mesma sans-serif genérica) | **Alto** | Falta hierarquia de publicação científica / atlas | Global (`8/8`) | Médio |
| **`VIS-10`** | Monotonia estrutural: excesso de `.card` idênticos empilhados até `4.400 px` (`07`, `13`, `17`) | **Médio** | Fadiga visual e perda de foco nos achados-chave | `M3`, `M4`, `M6`, `M7` | Médio |
| **`VIS-11`** | Quebra interna de badges `[OK] Dado valido` dentro do cabeçalho estreito dos `KpiCard` (`01`, `12`) | **Médio** | Aspecto desalinhado nos cartões principais | `M1`, `M4`, `M5`, `M6` | Baixo |
| **`VIS-12`** | Quebra de item órfão na barra de 8 links em resoluções `1024–1280px` (`step_2_media_0`) | **Médio** | Desequilíbrio visual na navegação superior | Desktop intermediário | Baixo |
| **`VIS-13`** | Repetição de 4 botões idênticos `"Ver metodo (11)"` lado a lado nos KPIs (`01`, `10`, `12`) | **Médio** | Poluição visual competitiva | `M1`, `M3`..`M6` | Baixo |
| **`VIS-14`** | Contraste entre botões `.tab-btn` e `.btn` divergindo entre módulos (`M4` vs `M6`) | **Baixo** | Inconsistência secundária de estilo de abas | `M3`..`M8` | Baixo |
| **`VIS-15`** | Ausência de assinatura discreta de autoria e contexto institucional em rodapé (`02`, `10`) | **Baixo** | Lacuna de autoria definida no `Bloco 5` | Rodapé global | Baixo |
| **`VIS-16`** | Presença de `ModulePlaceholder.tsx` sem uso ativo após `Onda 5C` | **Baixo** | Débito técnico residual sem impacto ao usuário | Código-fonte | Baixo |
