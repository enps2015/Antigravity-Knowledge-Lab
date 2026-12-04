# Relatório Final Completo — IARA Data Hub (Redesign Visual, Storytelling & MVP Público `RC-MVP`)

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Todas as afirmações técnicas neste relatório derivam diretamente de inspeção de arquivos, execução real de testes, medições de build e `58` capturas reais em navegador Chromium acumuladas ao longo da `PD-09` (`28` atuais pré-redesign + `17` protótipos + `13` finais do MVP em Claro e Escuro). **Nenhuma modificação foi feita nos resultados científicos históricos ou no bundle público `2026-12-kw08-6`.**
>
> **Nota de Continuidade Pós-PD-09 (`RELEASE-01`, `AGENTS.md` §2.5):** Este registro preserva integralmente o fechamento histórico da missão `PD-09`. Na etapa subsequente de publicação (`RELEASE-01`), o item `7.2` (acentuamento completo dos rótulos UI em `M1`–`M8`, cabeçalho e badges) foi concluído sem alterar o bundle científico, a cobertura visual final foi ampliada com `14` capturas (`f14`–`f27`) de `M3`, `M4` e `M7` (totalizando `27` PNGs em [screenshots/final-mvp/INDEX.md](screenshots/final-mvp/INDEX.md)), o manifesto [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) foi atualizado (`103` arquivos) e todo o estado final foi consolidado em [evaluations/release/release-01-report.md](../release/release-01-report.md).

---

## 1. Sumário Executivo (`Validado`)

A missão **PD-09** partiu da rejeição estética do proprietário à aparência genérica da aplicação congelada `RC-H01` e percorreu um ciclo completo e auditável até a entrega da **versão pública final de apresentação (`RC-MVP`)** em `apps/web/`:

1. **Integridade científica intacta:** todos os `8` módulos (`M1`–`M8`), contratos JSON Schema, supressão `k >= 5` do Portão SDC (`status = APPROVED`) e exclusão absoluta de microdados `Option C` permaneceram inalterados.
2. **Identidade própria nos modos Claro e Escuro:** implementação do tema escuro **Córtex Noturno** (`#0F1A33` / `#1A2A4F`, índigo em degraus) e do tema claro **Pedra Mineral Fosca** (`#DCE2E9` / `#ECF0F4`, sem branco puro `#FFFFFF`), ambos verificados acima de `6,12:1` até `15,29:1` de contraste WCAG 2.1.
3. **Cartografia e gráficos unificados:** mapas `M2` e `M5` com projeção equatorial corrigida (`cos(-1,3594°)`), escala métrica de `20 km`, seta norte, prevenção de colisão em rótulos (`LabelLayout`) e hachura para ausências; gráficos ECharts reativos em tempo real à troca de tema via `useResolvedTheme()`.
4. **Storytelling e Panorama Territorial:** inclusão de introdução narrativa recolhível (`ProjectStoryHero`), painel inicial combinando paisagem de satélite alinhada com alternador para `Malha Oficial IBGE` + ranking clicável Censo 2022 (`TerritoryPanorama`), e fio condutor pelos `8` capítulos culminando em orientações práticas para gestores, pesquisadores e controle social (`StoryTrail`).
5. **Evidência visual final:** `13` capturas reais em navegador Chromium (`f01`–`f13`) cobrindo desktop `1440×900`, página completa e mobile `390×844` em Claro e Escuro, com `0` erros de console e `0` requisições HTTP falhadas.

---

## 2. Linha Evolutiva e Rastreabilidade (`RC-H01` → `RC-MVP`)

| Etapa | Marco / Artefato | Resultado Principal |
| :--- | :--- | :--- |
| **Linha de base `RC-H01`** | [rc-h01-manifest.md](../../product/homologation/rc-h01-manifest.md) + [screenshots/current/INDEX.md](screenshots/current/INDEX.md) | `28` capturas forenses (`01`–`28`) confirmaram problemas `VIS-01`–`VIS-16` sem alterar `RC-H01`. |
| **Exploração & Marca** | [brand-guidelines.md](../../product/design/brand-guidelines.md) + `proposals/p01..p17` | `10` SVGs originais IARA (`Confluência + Meridiano`), `2` mapas IBGE SVG e `17` capturas comparáveis de protótipo. |
| **Decisão de Escopo** | Autorização direta do proprietário em `apps/web/` | Descartada a maquete estática separada; foco cirúrgico em **tema, marca, rodapé, gráficos/mapas, limpeza visual e storytelling** sobre a aplicação React real. |
| **Versão Pública Final (`RC-MVP`)** | [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) + [screenshots/final-mvp/INDEX.md](screenshots/final-mvp/INDEX.md) | `102` arquivos frontend/contratos/pipeline inventariados em SHA-256 + `12` arquivos idênticos em `public/data` e `dist/data`; `13` capturas reais Claro & Escuro verificadas. |

---

## 3. Estética Visual Implementada (`tokens.css` & `global.css`)

Consulte detalhes completos em [visual-identity-proposal.md](../../product/design/visual-identity-proposal.md) e [design-system-proposal.md](../../product/design/design-system-proposal.md):

- **Modo Claro — *Pedra Mineral Fosca* (`:root`):** abandona fundos estourados (`#F8FAFC`/`#FFFFFF`), usando canvas `#DCE2E9`, cartões `#ECF0F4`, superfícies sutis `#D2D9E3`, tinta carvão `#162033` (`14,23:1`) e acento estuário `#0E5A56` (`7,01:1`).
- **Modo Escuro — *Córtex Noturno* (`[data-theme="dark"]`):** utiliza índigo profundo em degraus (`#0F1A33` → `#1A2A4F` → `#223562`), tinta marfim `#F4F1E8` (`15,29:1` no canvas), turquesa `#4FE3D0` (`8,89:1`) e periwinkle `#9DB4FF` (`6,99:1`).
- **Acabamento contemporâneo:** cabeçalho translúcido com `backdrop-filter` (`sticky` restrito a viewports desktop amplos), navegação móvel em trilho horizontal deslizável (`<768px`, captura `f12`), remoção de prefixos ASCII (`[OK]`/`[!]`) substituídos por indicadores circulares coloridos, alinhamento uniforme de cartões KPI por `margin-top: auto`, abas em estilo segmented control e `TransparencyDrawer` animado com atalho visual `<kbd>Esc</kbd>`.

---

## 4. Marca, Limpeza do Cabeçalho, Rodapé e Autoria

- **Cabeçalho ([GlobalHeader.tsx](../../apps/web/src/components/GlobalHeader.tsx)):** exibe o símbolo geométrico original [iara-symbol.svg](../../apps/web/src/assets/iara-symbol.svg) (`36×36 px` em placa mineral adaptativa) ao lado de **IARA Data Hub** e do subtítulo real do território; remove os dois selos redundantes (`Web Publica SDC k>=5` e `2026-12-kw08-6`); posiciona no canto direito apenas o alternador circular minimalista só-ícone (sol/lua). O `<head>` registra [iara-favicon.svg](../../apps/web/src/assets/iara-favicon.svg).
- **Rodapé e Autoria ([App.tsx](../../apps/web/src/App.tsx)):** resume com clareza o objeto do observatório (água, saneamento, clima e internações CID-10 A00–A09 nos `8` municípios da RMB, fontes SUS/SIH-RD, SINISA, SNIS, IBGE 2022 e INMET, análise não causal e regra `k >= 5`). À direita, apresenta assinatura discreta de `E. Pimentel` (*nome completo exibido na interface React*, seguido de `Embaixador Estudantil Google Brasil 2026 · Belém–PA`) e retrato circular `28×28 px` ([avatar-author.png](../../apps/web/src/assets/avatar-author.png), `91.756 B`), recortado exclusivamente na face sem exibir logotipos de terceiros.

---

## 5. Storytelling e Panorama Territorial Integrado

- **Abertura Narrativa ([ProjectStoryHero.tsx](../../apps/web/src/components/ProjectStoryHero.tsx)):** no modo *Editorial Guiada*, abre `M1` com texto em largura completa alinhada (`max-width: none`, corrigido após inspeção do usuário), explicando **por que o projeto foi criado**, **o que tem de especial** (sem falsos zeros, resultados `70/72` inconclusivos explícitos, `k >= 5`), **o que mostra** e **o que espera do leitor**, além de percurso em `4` passos e recolhimento persistido em `localStorage["iara-story-collapsed"]`. No modo *Analítica Completa*, recolhe para barra única sob demanda.
- **Panorama Territorial ([TerritoryPanorama.tsx](../../apps/web/src/components/TerritoryPanorama.tsx)):** combina à esquerda o recorte alinhado da paisagem de satélite fornecida pelo autor ([rmb-satellite-ref.jpg](../../apps/web/src/assets/rmb-satellite-ref.jpg), `664×393 px`, `101.182 B`, SHA-256 `6726d7618fed`) com alternador imediato para a **Malha Oficial IBGE** (`f05`), e à direita o ranking interativo Censo 2022 (`Belém 1.303.403` até `Santa Bárbara 21.087`, soma `2,37 milhões de hab.`) com barras proporcionais e filtro territorial por clique.
- **Fio Condutor entre Capítulos ([StoryTrail.tsx](../../apps/web/src/components/StoryTrail.tsx)):** conecta `M1` a `M8` em `8` capítulos numerados e conclui `M8` (`f11`) com recomendações objetivas separadas por público (*gestores públicos*, *pesquisadores e imprensa*, *controle social*).

---

## 6. Cartografia e Gráficos em Tempo Real

- Consulte [cartography-specification.md](../../product/design/cartography-specification.md).
- **`echartsMapCore.ts` + `TerritorialMap.tsx` + `ClimateCoverageMap.tsx`:** registram `GraphicComponent` e `LabelLayout`, padronizam `aspectScale = cos(-1,3594°)`, barra de escala `20 km` dinâmica, seta de norte e contornos de rótulo (`textBorderWidth: 3`) em `M1` (modo IBGE), `M2` e `M5`.
- **`useResolvedTheme.ts` + `AccessibleChart.tsx`:** atualizam todos os gráficos ECharts (`M1`, `M3`, `M4`, `M5`, `M6`) na troca de tema sem modificar lógica nem dados científicos.

---

## 7. Evidências Reais em Chromium (`f01`–`f13`) e Limitações Visuais Anotadas

Índice completo com SHA-256 e dimensões exatas em [evaluations/pd-09/screenshots/final-mvp/INDEX.md](screenshots/final-mvp/INDEX.md):
- **Desktop Claro (`1440×900` e full-page):** `f01` (`M1` dobra inicial), `f02` (`M1` inteiro + rodapé), `f06` (`M2` mapa IBGE), `f08` (`M5` clima e mapa `2/8`), `f11` (`M8` fechamento).
- **Desktop Escuro (`1440×900` e full-page):** `f03` (`M1` dobra inicial), `f04` (`M1` inteiro), `f05` (`M1` alternado para Malha Oficial IBGE), `f07` (`M2` mapa IBGE), `f09` (`M5` clima), `f10` (`M6` laboratório estatístico).
- **Mobile (`390×844`):** `f12` (Claro) e `f13` (Escuro completo), validando barra horizontal deslizável de navegação e apresentação legível sem estouro horizontal.

**Observações honestas extraídas das próprias capturas finais:**
1. Em `f05` e `f06`, a ativação de `LabelLayout ({ hideOverlap: true })` mantém os mapas limpos no núcleo metropolitano ocultando alguns rótulos densos sobrepostos no SVG (`Marituba`/`Benevides`), compensados pelos botões inferiores com todos os `8` municípios e valores visíveis.
2. Em módulos internos legados (`M1`–`M8`), parte dos títulos históricos mantém forma sem acentuação (`Visao`, `Saude`, `Saneamento`), preservada intencionalmente para manter estabilidade literal das suítes de integração `app.test.tsx`, `wave5b.test.tsx` e `wave5c.test.tsx`.

---

## 8. Matriz Consolidada de Verificações Pós-Edição (`Validado`)

| Verificação | Escopo Executado | Resultado Observado | Referência |
| :--- | :--- | :--- | :--- |
| TypeScript (`npx tsc --noEmit`) | Todo o frontend `apps/web/` | `0` erros | Última edição + `npm run build` |
| Vitest (`npx vitest run`) | `4` arquivos (`app`, `wave5b`, `wave5c`, `storytelling`) | `14 passed` (`0` falhos, `0` pulados) | [storytelling.test.tsx](../../apps/web/src/__tests__/storytelling.test.tsx) |
| Production Build (`npm run build`) | `tsc -b && vite build` | Concluído em `4,15s` (`dist/` atualizado) | [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md) |
| Integridade Histórica (`KW-04` + `KW-08`) | Privacidade, `EOF`, preservação `KW-01..KW-04` e `KW-08` | `19 passed` | `projects/kw-04/tests/test_kw04_integrity.py` |
| Portão SDC & Bundle (`PD-05`) | Barreiras `B1`–`B4`, determinismo e zero `Option C` | `15 passed` | `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` |
| Captura Web Real (Chromium) | `13` visões Claro + Escuro + Mobile em `:5173` | `13/13` PNGs válidos, `0` erros console/HTTP | [screenshots/final-mvp/INDEX.md](screenshots/final-mvp/INDEX.md) |
| Higiene Git (`git diff --check`) | Arquivos versionados e modificados | Exit code `0`, `STAGING_EMPTY=True` | Workspace atual (sem commit/push automático) |

---

## 9. Lacunas Honestas e Próximos Passos Recomendados

1. **Validação com usuários finais (`H-02`):** testes automatizados, build e inspeção visual estão completos, porém **sessões formais com participantes externos** sobre o MVP final ainda estão pendentes antes de declarar homologação empírica plena.
2. **Versionamento Git / Deploy:** todas as entregas (`apps/`, `packages/`, `product/`, `evaluations/`, `projects/kw-07/iara_hub/release/`) permanecem sem staging/commit no workspace conforme política não destrutiva da missão. Quando autorizado, executar conferência pré-commit e publicar o build estático `apps/web/dist/`.
