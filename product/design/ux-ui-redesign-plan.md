# Registro de Implantação do Redesign UX/UI — Versão Pública (`PD-09` → `RC-MVP`)

> **Status:** **Implantado e verificado em `apps/web/` por autorização explícita do proprietário.** Em substituição à ideia inicial de refazer toda a malha de tela em maquete estática separada, o proprietário optou por preservar integralmente a arquitetura funcional dos `8` módulos existentes e aplicar as melhorias diretamente em `apps/web/` de forma cirúrgica e verificável.

---

## 1. Resumo das Entregas Executadas em Produção (`apps/web/`)

| Frente | Escopo Realizado | Arquivos Principais | Verificação |
| :--- | :--- | :--- | :--- |
| **Sistema Dual Claro/Escuro** | Escuro índigo em degraus (*Córtex Noturno*) + Claro mineral fosco sem branco estourado (*Pedra Mineral Fosca*) + alternador circular só-ícone sol/lua | `tokens.css`, `global.css`, `main.tsx`, `GlobalHeader.tsx` | Contraste WCAG `6,12:1`–`15,29:1`; capturas `f01`–`f13` |
| **Marca, Favicon & Rodapé** | Símbolo vetorial IARA no header, `<link rel="icon">`, remoção dos 2 selos redundantes na barra superior, rodapé descritivo real e assinatura discreta com retrato recortado sem logos de terceiros | `GlobalHeader.tsx`, `App.tsx`, `index.html`, `src/assets/*` | Renderização visual confirmada em `f01`–`f13`; zero logos Google |
| **Gráficos & Cartografia Unificada** | Hook reativo `useResolvedTheme()` + `adaptChartOptionForTheme()` para ECharts; registro de `GraphicComponent` e `LabelLayout`; projeção equatorial, escala `20 km` e norte em `M2` e `M5` | `useResolvedTheme.ts`, `AccessibleChart.tsx`, `echartsMapCore.ts`, `TerritorialMap.tsx`, `ClimateCoverageMap.tsx` | Capturas `f05`–`f10` (claro & escuro sem erros) |
| **Polimento UI sem Mudar Conteúdo** | Dot semântico substituindo `[OK]`/`[!]` em badges/alertas, KPI cards alinhados com `margin-top: auto`, `tabs` em segmented control, Drawer fluido com `<kbd>Esc</kbd>` e trilha horizontal mobile `<768px` | `StateBadge.tsx`, `ConsolidatedAlerts.tsx`, `KpiCard.tsx`, `TransparencyDrawer.tsx`, `global.css` | `14/14` Vitest + captura móvel `f12`/`f13` |
| **Storytelling & Panorama Territorial** | Cartão de abertura recolhível `ProjectStoryHero`, painel interativo `TerritoryPanorama` (Paisagem Satélite alinhada + alternância Malha IBGE + ranking Censo 2022) e fio condutor `StoryTrail` (Capítulos `1`–`8`) | `ProjectStoryHero.tsx`, `TerritoryPanorama.tsx`, `StoryTrail.tsx`, `M1Overview.tsx`..`M8EvidenceMethods.tsx` | `storytelling.test.tsx` (`4` testes) + `f01`–`f05`, `f11` |

---

## 2. Preservação Científica e de Governança

- **Zero alteração no bundle científico `2026-12-kw08-6`:** `12` arquivos idênticos em `apps/web/public/data/` e `apps/web/dist/data/`, Portão SDC `APPROVED` (`k >= 5`), zero arquivos `Option C`.
- **Integridade de dados e suítes históricas:** `test_kw04_integrity.py` + `test_kw08_integrity.py` (`19/19`) e `test_pd05_sdc_gate_and_bundle.py` (`15/15`) aprovados após todas as modificações.

---

## 3. Pontos Conhecidos Mantidos Conscientemente para Ciclos Futuros (`Onda Pós-MVP`)

Para manter foco no MVP sem introduzir risco nas rotas e suítes existentes, os pontos residuais documentados em [audit/current-visual-audit.md](audit/current-visual-audit.md) e observados nas capturas finais ficam catalogados para evolução posterior se desejado:
1. **Normalização integral de acentuação em textos internos legados (`VIS-05`):** alguns títulos/rótulos herdados da `Onda 5A..5C` (`Visao Geral`, `Saude`, `Saneamento` nos seletores/headings antigos) foram mantidos sem reescrita em massa para preservar estabilidade literal dos seletores existentes em `app.test.tsx`, `wave5b.test.tsx` e `wave5c.test.tsx`.
2. **Mapeamento de rótulo `descricao_estrutural` (`VIS-07` parcial) e remoção de `ModulePlaceholder.tsx` (`VIS-16`):** limpezas menores sem impacto na navegação pública atual.
3. **Sessões formais de homologação com usuários externos (`H-02`):** as capturas e testes automatizados não substituem avaliação presencial com gestores, pesquisadores e cidadãos sobre a versão final.
