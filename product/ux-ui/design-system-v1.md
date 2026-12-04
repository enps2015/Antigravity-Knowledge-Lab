# Design System v1 — Tokens Semânticos e Componentes (`COMP-01..18`)

> **Estágio do Artefato:** **Proposta v1 completa** (evolução direta de [design-system-foundation.md](design-system-foundation.md) com correções de [heuristic-evaluation.md](heuristic-evaluation.md)), agnóstica de tecnologia e sujeita à avaliação em campo (`OPEN-PD03-01`).

---

## 1. Dicionário de Tokens Semânticos v1

### 1.1 Tokens de Cor, Superfície e Padrão Visual
```text
color.surface.canvas          = #F8FAFC   | color.surface.card        = #FFFFFF
color.surface.subtle          = #F1F5F9   | color.surface.drawer      = #FFFFFF
color.text.primary            = #0F172A   | color.text.secondary      = #475569
color.text.inverse            = #FFFFFF   | color.border.subtle       = #CBD5E1
color.border.strong           = #64748B   | color.border.regime_break = #0F4C5C
color.action.primary          = #0F4C5C   | color.action.secondary    = #1D4ED8
color.focus.ring              = #0284C7   (espessura minima 2px + offset 2px)

color.epistemic.validado.bg   = #ECFDF5   | .fg = #065F46 | .border = #6EE7B7
color.epistemic.exercitado.bg = #FFFBEB   | .fg = #92400E | .border = #FCD34D
color.epistemic.documentado.bg= #EFF6FF   | .fg = #1E40AF | .border = #93C5FD
color.epistemic.disponivel.bg = #F1F5F9   | .fg = #334155 | .border = #CBD5E1

color.finding.inconclusive.bg = #FFFBEB   | .fg = #92400E | pattern.partial = hachura_45deg
color.integrity.missing.bg    = #E2E8F0   | .fg = #334155 | pattern.missing = pontilhado
color.integrity.sdc.bg        = #F1F5F9   | .fg = #1E293B | badge = "SDC k>=5"
color.system.error.bg         = #FEF2F2   | .fg = #991B1B | .border = #FCA5A5

color.data.series_1           = #0072B2   | color.data.series_2 = #E69F00
color.data.series_3           = #009E73   | color.data.series_4 = #CC79A7
```

### 1.2 Tokens de Tipografia, Espaçamento e Breakpoints
```text
typography.scale.display  = 32px/1.20 (mobile 24px/1.25) | weight 700
typography.scale.heading  = 22px/1.30 (mobile 18px/1.30) | weight 600
typography.scale.subhead  = 17px/1.35 | weight 600
typography.scale.body     = 16px/1.55 | weight 400 | max-width editorial 68ch
typography.scale.caption  = 13px/1.40 | weight 500 (avisos criticos >= 13px)
typography.numeric        = font-variant-numeric: tabular-nums; alinhamento direita
typography.code           = monoespacado para IBGE 6/7d, CID-10 e SHA-256

space.{1..8}              = 4px, 8px, 12px, 16px, 24px, 32px, 48px, 64px
radius.sm / md / lg       = 4px / 8px / 12px
breakpoint.desktop        = >= 1280px (12 cols) | laptop = 1024-1279px (12 cols)
breakpoint.tablet         = 768-1023px (8 cols) | mobile = < 768px (4 cols)
```

---

## 2. Catálogo Completo de Componentes v1 (`COMP-01` a `COMP-18`)

*(Evolui `COMP-01..16` da PD-02 e incorpora `COMP-17` e `COMP-18` criados pela revisão heurística `HEUR-01` e `HEUR-14`.)*

| ID | Componente | Anatomia & Variantes | Estados & Regras de Rigor (`EST` / `HEUR`) | Responsividade & `WCAG AA` |
| :--- | :--- | :--- | :--- | :--- |
| **`COMP-01`** | **Cabeçalho Global** | Logo IARA + `3` grupos (`Início`, `Território e Domínios`, `Rigor e Investigação`) | Destaca módulo ativo por contorno + texto (`aria-current`) | Recolhe links no mobile mantendo acesso em menu com `Esc` |
| **`COMP-02`** | **Barra de Contexto Persistente** | Seletor Territorial RMB (`8` mun. + consolidado) + Selo `IARA v2 / KW-08.6` + badge `SDC k>=5` | Preserva território ao trocar de módulo (`NAV-01`) | No mobile, **permanece sempre visível** abaixo do menu (`HEUR-02`) |
| **`COMP-03`** | **Alternador Dual** | Segmented control `Editorial Guiada` \| `Analítica Completa` | Altera densidade sem mudar números nem remover travas (`HEUR-11`) | Sempre visível no mobile (`HEUR-02`); opera via `Tab`/Setas |
| **`COMP-04`** | **Ficha Universal `11` Campos** | Resumo (`Fonte`, `Período`, `Unidade`, `Limitações`) + gaveta com todos `11` campos (`RF-TR-01..11`) + links `M7`/`M8` | Presente em todo KPI, gráfico e tabela; gerencia foco na abertura/fechamento | Gaveta lateral `420px` (desktop), folha inferior (tablet), acordeão (mobile) |
| **`COMP-05`** | **Selo Epistêmico / Evidência** | Pílulas para `4` níveis (`Validado`..`Disponível`) e status (`Robusto`, `Inconclusivo`, `Não avaliável`) | Ícone geométrico distinto + rótulo literal (zero dependência exclusiva de cor) | Tamanho mínimo `13px`, contraste `>= 4,5:1` |
| **`COMP-06`** | **Banner Contextual Individual** | Ícone + título curto + justificativa + link para `M7`/`M8` | Usado dentro de subseções específicas (ex.: transição de escopo `HEUR-04` em `M6`) | Largura total adaptada à coluna |
| **`COMP-07`** | **Popover de Glossário** | Gatilho sublinhado pontilhado em siglas (`AIH`, `SINISA`, `SDC`, `NB2`, `Holm`) → definição curta + exemplo RMB | Abre por clique/teclado (`Enter`/`Espaço`), nunca depende apenas de *hover* | Fecha com `Esc` e devolve foco ao termo |
| **`COMP-08`** | **Cartão KPI com Unidade** | Rótulo métrica + número `tabular-nums` + unidade explícita + período + botão `"Ver método (11)"` | Suporta `EST-03` (`0` real), `EST-04/05/07` e `EST-06` (`* parcial`) | Cartões em grade `4 -> 2 -> 1` coluna |
| **`COMP-09`** | **Mapa Contextual RMB (`M1`)** | Contorno dos `8` municípios clicável + legenda | Destaca seleção sincronizada com `COMP-02` | Lista textual equivalente logo abaixo para teclado/leitores |
| **`COMP-10`** | **Quadro Editorial Dual** | Duas colunas comparativas: `"O que os dados mostram"` vs `"O que não é possível afirmar"` | Obrigatório no topo de `M1`, `M3`, `M4`, `M5`, `M6`, `M8` (`HEUR-11`) | Empilha verticalmente em `< 1024px` |
| **`COMP-11`** | **Tabela Científica** | Cabeçalho fixo com unidade na coluna + corpo `tabular-nums` + legenda de estados + botão exportar | Distingue `0` real vs `Não publ.` vs `Sem prest. (GM24)` vs `Suprimido SDC`; título declara `≠ pessoas` (`HEUR-06`) | Em `< 768px`, vira **cartões empilhados** em `M2/M3/M6` ou scroll com 1ª coluna fixa em `M7` (`HEUR-10`) |
| **`COMP-12`** | **Gráfico Científico** | Título + subtítulo de unidade + área plotagem + legenda padrão/hachura + resumo acessível + botão `"Ver tabela"` (`HEUR-09`) | Quebra física `SNIS \| SINISA`; hachura `2026*`; barras `IC95%` + linha nula em `M6`; `4` lags sempre juntos | Redimensionamento fluido mantendo rótulos legíveis no mobile |
| **`COMP-13`** | **Mapa Temático RMB** | Polígonos `8` mun. + hachuras texturais + legenda com `n` efetivo (`n=8` / `n=5`) + tabela equivalente (`HEUR-09`) | Proibida interpolação; hachura para `EXCLUIDO_IES0001_AUSENTE` (`M2`) e `6/8` sem INMET (`M5`) | Legenda empilha abaixo do mapa em `< 1024px` |
| **`COMP-14`** | **Filtros Preventivos** | Grupos de radio/select claramente rotulados + opções bloqueadas com tooltip explicativo | Impede soma `2025 + 2026*`, emenda `IN056->IES0001` e seleção isolada de `1` lag com `p < 0,05` | Alvos de toque `>= 44px` no mobile |
| **`COMP-15`** | **Indicador de Qualidade/Incerteza** | Barra de completude (linha corte `80%`), pílula de potência (`22,1%`), indicador `Ljung-Box lag 6 & 12`, selo `SDC k>=5` | Mantém `lag 12` visível junto ao `lag 6` (`M6`) | Compacto em cartões no mobile |
| **`COMP-16`** | **Exportador com Carimbo Epistêmico** | Botão `Exportar CSV/Resumo/Citação` → injeta `Fonte`, `Período`, `Unidade`, `Versão/SHA-256` e `Limitações` | Bloqueia qualquer arquivo `Option C` na origem (`RF-T-02`) | Pré-visualização antes de copiar/baixar |
| **`COMP-17`** | **Faixa Consolidada de Alertas (`Novo HEUR-01`)** | Barra compacta no topo (`Zona 3`) mostrando contagem + títulos-chave de `1–3` avisos ativos + controle `"Expandir detalhes"` | Substitui banners longos empilhados mantendo avisos críticos visíveis acima da dobra | No mobile ocupa no máximo `2–3` linhas no estado recolhido |
| **`COMP-18`** | **Breadcrumb de Retorno (`Novo HEUR-14`)** | Barra discreta no topo de `M7`/`M8`: `"← Voltar para [Módulo e Filtros de Origem]"` | Aparece sempre que usuário entra via deep-link de `COMP-04` ou lacuna | Alvo clicável `>= 44px` de largura clara |
