# Identidade Visual Implementada — IARA Data Hub (Versão Pública Final)

> **Status:** **Implementado e aprovado pelo proprietário em `apps/web/`** (`RC-MVP`, [product/homologation/rc-mvp-manifest.md](../homologation/rc-mvp-manifest.md)). Os protótipos iniciais (`p01`–`p17`) permanecem arquivados apenas como referência histórica da escolha estética; a entrega pública final operante em claro e escuro está documentada nas `27` capturas reais (`f01`–`f27`) em [evaluations/pd-09/screenshots/final-mvp/INDEX.md](../../evaluations/pd-09/screenshots/final-mvp/INDEX.md).

---

## 1. Diagnóstico Inicial Resolvido (`RC-H01` → Versão Final)

A auditoria forense pré-redesign ([product/design/audit/current-visual-audit.md](audit/current-visual-audit.md), `28` capturas `01`–`28`) identificou estética genérica branco-SaaS, ausência de contraste e identidade no modo escuro, colisão de rótulos cartográficos, falta de escala/norte nos mapas `M2` e `M5`, ruído de prefixos ASCII (`[OK]`/`[!]`), ausência de marca/assinatura e falta de contextualização narrativa ao entrar na aplicação.

Na evolução direta em `apps/web/`, em comum acordo com o proprietário, foram preservados integralmente todos os componentes funcionais, contratos de dados e conteúdos científicos (`release_id = 2026-12-kw08-6`), concentrando a transformação na **identidade visual, cartografia, storytelling de entrada e higiene da barra superior/rodapé**.

---

## 2. Sistema Cromático Dual Final (`tokens.css`)

Em resposta direta aos ciclos de validação visual do proprietário:
- **Modo Escuro ("Córtex Noturno", `[data-theme="dark"]`):** evitou-se o fundo quase preto chapado adotando **índigo profundo em degraus claros de luminosidade** (`#0F1A33` canvas → `#1A2A4F` cartões → `#223562` superfícies sutis), tinta marfim `#F4F1E8`, turquesa fluvial `#4FE3D0`, cobalto periwinkle `#9DB4FF` e âmbar `#FFC15E`.
- **Modo Claro ("Pedra Mineral Fosca", `:root`):** eliminou-se integralmente o branco puro `#FFFFFF` e `#F8FAFC` que causavam excesso de brilho, substituindo por **ardósia-mineral suave** (`#DCE2E9` canvas → `#ECF0F4` cartões → `#D2D9E3` superfícies sutis), tinta carvão índigo `#162033`, verde-estuário `#0E5A56` e cobalto `#284B9E`.

### Razões de Contraste WCAG 2.1 Verificadas (Cálculo Direto sobre os Tokens Finais)

| Par Cromático (Versão Final Implementada) | Tema | Foreground / Background | Razão Calculada | Nível |
| :--- | :---: | :--- | :---: | :---: |
| Texto principal / Canvas mineral | **Claro** | `#162033` sobre `#DCE2E9` | `12,49 : 1` | `AAA` |
| Texto principal / Cartão fosco | **Claro** | `#162033` sobre `#ECF0F4` | `14,23 : 1` | `AAA` |
| Texto secundário / Cartão fosco | **Claro** | `#3D4C63` sobre `#ECF0F4` | `7,60 : 1` | `AAA` |
| Texto secundário / Superfície sutil | **Claro** | `#3D4C63` sobre `#D2D9E3` | `6,12 : 1` | `AA` |
| Ação primária / Cartão fosco | **Claro** | `#0E5A56` sobre `#ECF0F4` | `7,01 : 1` | `AAA` |
| Ação secundária / Cartão fosco | **Claro** | `#284B9E` sobre `#ECF0F4` | `7,08 : 1` | `AAA` |
| Alerta parcial / Cartão fosco | **Claro** | `#92400E` sobre `#ECF0F4` | `6,19 : 1` | `AA` |
| Texto principal / Canvas índigo | **Escuro** | `#F4F1E8` sobre `#0F1A33` | `15,29 : 1` | `AAA` |
| Texto principal / Cartão índigo | **Escuro** | `#F4F1E8` sobre `#1A2A4F` | `12,50 : 1` | `AAA` |
| Texto secundário / Cartão índigo | **Escuro** | `#C3CDE3` sobre `#1A2A4F` | `8,85 : 1` | `AAA` |
| Ação primária / Cartão índigo | **Escuro** | `#4FE3D0` sobre `#1A2A4F` | `8,89 : 1` | `AAA` |
| Ação secundária / Cartão índigo | **Escuro** | `#9DB4FF` sobre `#1A2A4F` | `6,99 : 1` | `AA` |

---

## 3. Evidências Visuais Comparativas em Chromium Real (`f01`–`f13`)

As `13` capturas reais da versão pública final demonstram o comportamento integrado em Claro e Escuro com `0` erros de console e `0` requisições falhadas:
- **Abertura narrativa + Paisagem (`f01` Claro / `f03` Escuro):** cartão de apresentação (`ProjectStoryHero`) preenchendo toda a largura útil, seguido pelo painel `Região Metropolitana de Belém — 8 municípios em uma só paisagem` (`TerritoryPanorama`) com recorte limpo de satélite e ranking Censo 2022 clicável.
- **Alternância para Malha IBGE (`f05`):** um clique muda a janela territorial para o mapa vetorial oficial IBGE (`rmb-8mun.topojson`) adaptado ao tema escuro com escala `20 km` e seta norte.
- **Cartografia unificada (`f06`–`f09`):** módulos `M2` e `M5` exibindo projeção equatorial corrigida, hachuras nos municípios sem prestador (`SINISA n=5`) ou sem estação (`INMET 6/8`), legenda temática, barra métrica `20 km` e orientação norte em ambos os temas.
- **Reatividade de gráficos e fechamento narrativo (`f10`–`f11`):** séries, eixos, grades e tooltips em `M6` adaptados nativamente ao tema escuro (`useResolvedTheme.ts`), fechamento prático para públicos em `M8` e rodapé institucional discreto com autoria e avatar em `f02`–`f11`.
- **Responsividade móvel (`f12`–`f13`, `390×844`):** faixa de capítulos horizontal deslizável sem quebra de tela nem sobreposição.

*Classificação epistêmica:* estética, legibilidade, alternância de tema e navegação foram **`Exercitadas`** e **`Validadas`** em ambiente Chromium real + `14` testes Vitest; avaliação empírica com público externo nesta interface final (`H-02`) permanece **`Documentada / Pendente`**.
