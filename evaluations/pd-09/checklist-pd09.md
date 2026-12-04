# Checklist da Missão PD-09 e Lançamento do MVP Público (`RC-MVP`)

> **Rastreabilidade ([AGENTS.md](../../AGENTS.md)):** As capturas históricas pré-redesign da versão `RC-H01` (`01`–`28`) e seu manifesto ([rc-h01-manifest.md](../../product/homologation/rc-h01-manifest.md)) permanecem preservados integralmente. As alterações subsequentes em `apps/web/` ocorreram mediante autorização explícita do proprietário e estão seladas no manifesto [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md).
>
> **Nota Pós-PD-09 (`RELEASE-01`):** A consolidação final de acentuação UI (`M1`–`M8`), as `14` capturas complementares de `M3`/`M4`/`M7` (`f14`–`f27`) e o versionamento/push na branch `main` são rastreados em [evaluations/release/checklist-release-01.md](../release/checklist-release-01.md) e [evaluations/release/release-01-report.md](../release/release-01-report.md).

---

## Fase I — Auditoria Pré-Redesign & Protótipos Comparativos

- [x] **Regra Zero inicial e captura forense da `RC-H01` (`28` PNGs):** [evaluations/pd-09/screenshots/current/INDEX.md](screenshots/current/INDEX.md). *(Nível: `Validado`)*
- [x] **Auditoria visual e matriz `VIS-01`–`VIS-16`:** [product/design/audit/current-visual-audit.md](../../product/design/audit/current-visual-audit.md) e [evaluations/pd-09/current-visual-audit.md](current-visual-audit.md). *(Nível: `Validado`)*
- [x] **Acervo vetorial original IARA (`10` SVGs) + Cartografia base IBGE (`2` SVGs):** [product/design/brand/](../../product/design/brand/) e [product/design/cartography/](../../product/design/cartography/). *(Nível: `Validado`)*
- [x] **Protótipos comparativos (`17` PNGs `p01`–`p17`):** [evaluations/pd-09/screenshots/proposals/INDEX.md](screenshots/proposals/INDEX.md). *(Nível: `Exercitado`)*

## Fase II — Aplicação Direta no Produto (`apps/web/`) Autorizada pelo Proprietário

- [x] **Sistema Cromático Dual Final (`Pedra Mineral Fosca` Claro + `Córtex Noturno` Escuro) e contraste WCAG `>= 6,12:1`:** `tokens.css` + [visual-identity-proposal.md](../../product/design/visual-identity-proposal.md). *(Nível: `Validado`)*
- [x] **Marca original, favicon, limpeza dos 2 selos redundantes e alternador só-ícone:** `GlobalHeader.tsx`, `index.html`, `src/assets/iara-{symbol,favicon}.svg`. *(Nível: `Validado`)*
- [x] **Rodapé contextual real + assinatura discreta e retrato recortado sem logos de terceiros:** `App.tsx`, `src/assets/avatar-author.png` + [brand-guidelines.md](../../product/design/brand-guidelines.md). *(Nível: `Validado`)*
- [x] **Gráficos ECharts reativos e cartografia IBGE unificada (`M2` + `M5`) com escala `20 km`, norte e anti-colisão:** `useResolvedTheme.ts`, `AccessibleChart.tsx`, `echartsMapCore.ts`, `TerritorialMap.tsx`, `ClimateCoverageMap.tsx`. *(Nível: `Validado`)*
- [x] **Polimento UI (dot semântico em badges/alertas, KPI cards alinhados, Drawer fluido, trilha móvel `<768px`):** `StateBadge.tsx`, `ConsolidatedAlerts.tsx`, `KpiCard.tsx`, `TransparencyDrawer.tsx`, `global.css`. *(Nível: `Validado`)*
- [x] **Storytelling + Panorama Territorial (`Paisagem Satélite` alinhada ↔ `Malha IBGE` + ranking Censo 2022 + Capítulos `1`–`8`):** `ProjectStoryHero.tsx`, `TerritoryPanorama.tsx`, `StoryTrail.tsx`. *(Nível: `Validado`)*

## Fase III — Evidências Finais, Documentação e Verificação (`RC-MVP`)

- [x] **Capturas reais em Chromium do MVP Final (`13` PNGs Claro & Escuro Desktop + Mobile):** [evaluations/pd-09/screenshots/final-mvp/INDEX.md](screenshots/final-mvp/INDEX.md). *(Nível: `Validado`)*
- [x] **Manifesto criptográfico da versão pública final:** [product/homologation/rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) (`102` arquivos inventariados + espelho `12/12` `dist/data/`). *(Nível: `Validado`)*
- [x] **Relatório Final Completo do MVP Público:** [evaluations/pd-09/pd09-final-report.md](pd09-final-report.md). *(Nível: `Validado`)*
- [x] **Verificações automatizadas pós-edição:** `npx tsc --noEmit`, Vitest (`14/14`), `npm run build`, `KW-04`+`KW-08` (`19/19`), `PD-05 SDC Gate` (`15/15`) e `git diff --check`. *(Nível: `Validado`)*
- [ ] **Homologação empírica externa (`H-02`) sobre a versão final pública e commit/deploy:** *(Pendente de agenda e autorização externa pelo proprietário)*. *(Nível: `Documentado`)*
