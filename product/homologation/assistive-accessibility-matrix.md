# Matriz de Acessibilidade Assistiva (`Bloco 5`) — IARA Data Hub (`H-01`)

> **Aviso Epistêmico Obrigatório (`AGENTS.md` & H-01 §Bloco 5):** **Nenhum teste real com `NVDA`, `ORCA` ou `VoiceOver` foi executado até o momento.** No ambiente local atual (`Linux`), binários de `orca` e `nvda` não estão instalados/disponíveis (`which orca nvda` vazio) e o sistema não executou `VoiceOver`. Portanto, **toda esta matriz encontra-se estritamente no nível `Documentado` (`Pendente de Validação`)**. Nenhuma validação assistiva está declarada como concluída.

---

## 1. Perfis de Ambiente Obrigatórios para Execução Real

| Perfil | Tecnologia Assistiva & Versão | Sistema Operacional & Versão | Navegador & Versão | Status Atual |
| :---: | :--- | :--- | :--- | :---: |
| **`AT-01`** | **NVDA** *(anotar versão exata ex.: `2024.x`)* | Windows `10` / `11` *(anotar build)* | Mozilla Firefox ou Google Chrome *(anotar versão)* | **`Documentado` — Pendente** |
| **`AT-02`** | **ORCA** *(anotar versão exata)* | Linux Desktop GNOME/AT-SPI2 *(anotar distro/versão)* | Firefox ou Chromium *(anotar versão)* | **`Documentado` — Pendente** |
| **`AT-03`** | **VoiceOver** *(anotar versão macOS/iOS)* | macOS *(Safari Desktop)* e opcional iOS Safari (`390px`) | Safari *(anotar versão)* | **`Documentado` — Pendente** |

---

## 2. Matriz de Verificação Passo a Passo (Teclado + Leitor de Tela)

Cada combinação `AT-01`, `AT-02` e `AT-03` deve executar todos os `12` checkpoints abaixo com monitor/visão assistiva real e registrar o anúncio literal ouvido:

| ID | Alvo / Fluxo (`M1..M8`) | Ação de Teste (100% Teclado) | Comportamento Esperado Anunciado pelo Leitor | `NVDA` (`Status`) | `ORCA` (`Status`) | `VoiceOver` (`Status`) | Notas / Anúncio Literal Observado |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`A11Y-01`** | `.skip-link` e Cabeçalho (`M1`) | Pressionar `Tab` ao abrir `/` -> `Enter` em *Pular para conteudo* -> `Tab` pela nav `M1..M8` | Skip link fica visível e focalizável; cada item `1. Visao Geral .. 8. Evidencias & Metodos` anuncia papel de link e estado `aria-current="page"` no ativo | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-02`** | Barra de Contexto Global | Alterar `#global-territory-select` (`Belém`, `Ananindeua`), `#global-period-select` (`2025`) e alternar *Editorial* / *Analítica* via teclado | Rótulos `Territorio:` e `Periodo:` associados; botões `.dual-toggle` anunciam `aria-pressed="true/false"` e mudança é compreensível | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-03`** | `TransparencyDrawer` (`COMP-04`) | Acionar `Ficha Universal de Transparencia (11 campos)` via `Enter` -> percorrer `<dl>` -> fechar com `Esc` | Anuncia diálogo modal (`role="dialog"`, `aria-modal="true"`), lê os `11` pares `dt`/`dd` e fecha com `Esc` devolvendo foco previsivelmente (verificar risco de perda de foco pós-`Esc`) | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-04`** | `ConsolidatedAlerts` (`COMP-17`) | Navegar até o banner de alertas e expandir/recolher quando aplicável | Anuncia `Alerta(s) Epistemico(s)` sem silenciar avisos críticos de cobertura ou `2026*` parcial | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-05`** | Badges de Estado (`StateBadge`) | Ler KPIs em `M1`, `M3`, `M4`, `M5` com dados `VALID`, `PARTIAL_PERIOD`, `ZERO_REAL`, `MISSING_DECLARATION_NEG`, `MISSING_NO_STATION`, `SUPPRESSED_SDC` | Usuário entende textualmente que `[Ausente: ...]` ou `[Suprimido SDC k>=5]` **não equivale a `0`** mesmo sem ver hachura visual | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-06`** | Gráficos `AccessibleChart` + Tabela Alternativa | Ler resumo textual do gráfico (`role="img"` / `aria-label`) -> acionar `Ver tabela acessivel` -> ler `table.sci-table` | Resumo contextual inteligível; tabela expande vinculada por `aria-controls`; cabeçalhos `<th scope="col">` são anunciados ao navegar células com setas do leitor | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-07`** | Mapas `M2` e `M5` (`TerritorialMap`, `ClimateCoverageMap`) | Percorrer visão espacial (`8` municípios / `2/8` estações) e tabelas/botões municipais equivalentes | Usuário cego ou de baixa visão consegue selecionar municípios pelos controles tabulares sem depender de clique no canvas/SVG do mapa | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-08`** | `M3` & `M4` (Separação `RES/MOV` e `SNIS\|SINISA`) | Navegar abas (`role="tab"`, `aria-selected`) e ler os `2` blocos separados de `Regime 1 — SNIS` vs `Regime 2 — SINISA` | Anuncia troca de aba selecionada; distinção entre os dois regimes temporais é audível sem confusão | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-09`** | `M5` Bloqueio Espacial (`Ananindeua`) | Selecionar `Ananindeua` no combo global estando em `M5` | Anuncia claramente ausência de estação local e proibição de extrapolação espacial | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-10`** | `M6` (`9` blocos, Lags, `NB2`, `LOO`) | Percorrer enquadramento `9` blocos, trocar janela `58m`/`64m`, alternar abas e trocar par LOO no `<select>` | Título e aviso de potência prospectiva (`22,1%`/`17,9%`) são lidos antes do gráfico/tabela LOO; tabelas `24`/`72` linhas navegáveis por cabeçalho | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-11`** | `M8` (Glossário pesquisável & Citações) | Digitar em busca do glossário, selecionar `ans-tabnet` e acionar `Copiar referencia` | Resultados filtrados são encontráveis sequencialmente; estado copiado e lacuna `Nao disponivel` perceptíveis sem depender apenas de cor | `Pendente` | `Pendente` | `Pendente` | |
| **`A11Y-12`** | `ReturnBreadcrumb` (`COMP-18`) | Navegar contextualmente `M6 -> M8?aba=protocolos` e retornar pelo breadcrumb | Usuário compreende que mudou de módulo e localiza facilmente link contextual de retorno sem perder contexto | `Pendente` | `Pendente` | `Pendente` | |

---

## 3. Pontos de Atenção Conhecidos para Investigação na Execução Assistiva Real
1. **Gerenciamento de foco após fechar `TransparencyDrawer` (`Esc`):** confirmar nos `3` leitores se o foco retorna exatamente ao botão que abriu a ficha (atualmente `TransparencyDrawer` fecha no `Esc`, mas não salva explicitamente `document.activeElement` anterior para restaurar foco programaticamente — verificar se causa desorientação classificada como `S2`).
2. **Regiões vivas (`aria-live`) em filtros e feedback de cópia (`M8`):** verificar se a troca do filtro global ou o estado `"Referencia copiada"` requerem `aria-live="polite"` para usuários cegos.
3. **SVG do ECharts dentro de `role="img"`:** verificar no `VoiceOver`/`Safari` se elementos `<svg>` internos do ECharts roubam navegação de cursor virtual mesmo com `aria-label` no container pai.
