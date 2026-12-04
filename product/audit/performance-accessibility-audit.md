# Auditoria de Performance e Acessibilidade (`Bloco E`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Métricas medidas por compilação limpa (`rm -rf apps/web/dist && npm run build`) com comparação `sha256sum` em duplicata (`REPRODUCIBLE_BUILD=IDENTICAL`), cálculo matemático exato de contraste `WCAG 2.1 AA` sobre `tokens.css`, auditoria de CSS/DOM e inspeção no navegador ao vivo (`desktop 1280x800` e `mobile 390x844`). Nível epistêmico técnico: **`Validado`**; validação assistiva humana (leitores de tela reais com usuários): **`Documentado` / pendente**.

---

## 1. Métricas Reproduzíveis de Transferência e Chunks (`Vite Build`)

- **Total de assets compilados em `apps/web/dist/assets/` (`.js` + `.css`):** `953.539` bytes (`REPRODUCIBLE_BUILD=IDENTICAL` entre duas compilações limpas consecutivas).
- **Public Release Bundle consumido sob demanda (`v1/2026-12-kw08-6`):** `563.399` bytes totais (`11` arquivos, `< 1 MiB`), buscados módulo a módulo com cache em memória (`bundleClient.ts`).

| Artefato de Build (`dist/`) | Tamanho Minificado | Tamanho `gzip` | Papel no Carregamento |
| :--- | :---: | :---: | :--- |
| `index.html` | `0,53 kB` | `0,34 kB` | Documento inicial |
| `index-*.css` | `9,41 kB` | `2,47 kB` | Design System (`tokens.css` + `global.css`) |
| `index-*.js` (Shell + Router + Context) | `14,81 kB` | `5,59 kB` | Shell inicial sem `ECharts` |
| `vendor-react-*.js` | `164,52 kB` | `53,52 kB` | Runtime React + React Router |
| `echarts-core-*.js` | `594,04 kB` | `200,41 kB` | Motor `ECharts` modular carregado **apenas sob demanda** |
| `echarts-map-*.js` | `35,25 kB` | `11,72 kB` | Mapa coroplético carregado apenas em `M2` / `M5` |
| `M1Overview-*.js` ... `M8EvidenceMethods-*.js` | `8,93 kB` a `23,62 kB` | `2,97 kB` a `7,46 kB` | `8` chunks `React.lazy` independentes (`M6`: `23,62 kB` / `7,46 kB`; `M8`: `15,26 kB` / `4,28 kB`) |

**Leitura objetiva:** o carregamento inicial do shell sem dados de gráfico consome apenas **`~61,9 kB` gzip** (`html + css + shell + vendor-react`), evitando bloquear a renderização inicial pelo chunk `echarts-core` (`200,41 kB` gzip). Recomenda-se não remover séries ou tabelas para encurtar artificialmente o `echarts-core`, pois o carregamento já é diferido por rota.

---

## 2. Contraste `WCAG 2.1 AA`, Teclado, Alternativas Tabulares e Responsividade

### 2.1 Verificação Matemática de Contraste (`tokens.css`)
Todas as `12` combinações de primeiro plano e fundo usadas em texto normal, botões e badges atingiram razão superior ao piso `4,5:1` (`WCAG 2.1 AA`):
- `--text-primary` (`#0F172A`) / `--surface-card` (`#FFFFFF`): **`17,85:1`**
- `--text-secondary` (`#475569`) / `--surface-card` (`#FFFFFF`): **`7,58:1`** (e `7,24:1` sobre `--surface-canvas`, `6,92:1` sobre `--surface-subtle`)
- `--text-inverse` (`#FFFFFF`) / `--action-primary` (`#0F4C5C`): **`9,51:1`**
- `--action-secondary` (`#1D4ED8`) / `--surface-card` (`#FFFFFF`): **`6,70:1`**
- Badges epistêmicos e de integridade (`Validado 7,29:1`, `Exercitado 6,84:1`, `Documentado 8,01:1`, `Disponível 9,45:1`, `Ausente/Missing 8,40:1`, `Erro 7,60:1`): **100% `PASS AA`**.

### 2.2 Semântica, Teclado e Redundância Não-Cromática
- **Navegação por teclado e marcos semânticos:** presença de `.skip-link`, foco visível (`outline: 2px solid var(--focus-ring)`), `role="tablist"`/`aria-selected` nas abas de `M3`, `M4`, `M6`, `M8`, `role="dialog"` + `Esc` no `TransparencyDrawer`, e `<th scope="col">` nas tabelas.
- **Redundância visual para daltonismo e escala:** `ECharts` configurado com `aria: { enabled: true, decal: { show: true } }` em `AccessibleChart.tsx`; badges `.badge-missing` / `.badge-sdc` combinam padrão listrado em CSS com rótulos textuais explícitos; todo gráfico oferece alternância em texto via botão `"Ver tabela acessivel"`.

### 2.3 Defeitos CSS e Responsivos Corrigidos em `PD-08`
1. **`D-05` (`Médio` — `Defeito confirmado`, corrigido):** `M5Climate.tsx`, `M6ScientificLab.tsx` e `M8EvidenceMethods.tsx` referenciavam `--accent-missing`, `--accent-partial` e `--accent-sdc` inexistentes em `tokens.css`; definidos agora em `tokens.css` (`#475569`, `#B45309`, `#0F4C5C`).
2. **`D-07` (`Médio` — `Defeito confirmado`, corrigido):** `M6ScientificLab.tsx` utilizava `.grid-3` inexistente em `global.css`; implementada em `global.css` com quebra em `2` colunas (`<= 1023px`) e `1` coluna (`<= 767px`).
3. **`D-11` (`Médio` — `Defeito confirmado`, corrigido):** em viewport móvel `390x844` no `M6`, wrappers de aba em `display: grid` sem `minmax(0, 1fr)` permitiam que tabelas acessíveis largas (`540px`) expandissem o documento (`scrollWidth ~590px`). Corrigido via `.stack-grid`, `min-width: 0; max-width: 100%` e `overflow: hidden` no container gráfico; re-medição ao vivo em `390x844` confirmou **`scrollWidth = 375px <= innerWidth = 390px`** (`0px` de scroll horizontal na página) e container gráfico em `309px × 320px`.

---

## 3. Limitações de Acessibilidade Não Substituídas por Testes Automáticos
- **Tecnologia assistiva real (`NVDA` / `VoiceOver` / `ORCA`) e testes `axe-core` automatizados:** ainda não foram executados em rotina de CI nem em sessões com usuários com deficiência (`Dependência externa` / **`Validação pendente`**, `Risco: Médio`), devendo compor os critérios antes de declaração ampla de acessibilidade plena em produção aberta.
