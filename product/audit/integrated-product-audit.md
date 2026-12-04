# Auditoria Integrada de Produto e Funcionalidade (`Bloco A`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Avaliação baseada na inspeção direta do código-fonte em `apps/web/src/`, dos payloads em `apps/web/public/data/v1/2026-12-kw08-6/`, da execução automatizada `Vitest` e da navegação real em servidor local Vite (`desktop 1280x800` e `mobile 390x844`). Nível epistêmico de software para `M1`–`M8`: **`Validado`**; risco funcional residual: **`Baixo`** (após correção de `D-10` e `D-11`).

---

## 1. Resumo da Inspeção dos 8 Módulos (`M1` a `M8`)

| Módulo / Rota | Escopo Verificado | Filtros Globais & Dualidade | Ficha `11` Campos & Breadcrumb | Integridade & Consistência | Status (`Nível` / `Risco`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`M1`** `/` e `/visao-geral` | KPIs RMB (`2.370.545` hab., `1.318` AIHs `2025`, `930*` AIHs `2026*`, `63,12%` INMET), série `2017–2026*`, tabela de cobertura em modo Analítico e nota metodológica em tela | Território, período compatível e alternância `Editorial`/`Analítica` funcionais | Botão direto + via `KpiCard`; abre modal com todos os `11` campos (`Esc` fecha) | Valores batem 1:1 com `overview.json` e `M2`/`M3`/`M5`/`M7` | **`Validado`** / `Baixo` |
| **`M2`** `/territorio` | Malha oficial IBGE (`TopoJSON 8/8`), 4 cenários de sensibilidade (`A–D`) sem ranking único, amplitude `A–D` e alerta de falácia ecológica (`D-08`) | Sincroniza seleção por clique no município ou select global | `ReturnBreadcrumb` ativo; Ficha disponível nos KPIs e drawer | Subamostra `SINISA IES0001 n=5` marcada explicitamente com exclusão dos `3` mun. `GM = Não` | **`Validado`** / `Baixo` |
| **`M3`** `/saude` | Ponte pública `2.425 = 2.248 + 177`, `MUNIC_RES` vs `MUNIC_MOV`, série anual com supressão `SDC` (`Benevides` / `Sta Bárbara`), subgrupos CID-10 `A00–A09`, `DIAS_PERM == 0` (`46` / `59`) e lag `DT_INTER` (`188` AIHs `2024->2025`) | Filtro territorial recalcula série/quadro e exibe restrição `2026*` parcial | Contextual bidirecional para `M4`, `M5`, `M2`, `M7`, `M6`, `M8` | Nenhuma célula `< 5` nem `99,57` exposta; texto de origem `Option C` removido da justificativa (`D-03`) | **`Validado`** / `Baixo` |
| **`M4`** `/saneamento` | Censo 2022 (`8/8`) vs `SINISA 2024`, separação física `Regime 1 — SNIS (2017–2022)` vs `Regime 2 — SINISA (2023–2024)`, declarações negativas `GM 2024 = Não != 0%`, De-Para SNSA, investimentos `MISSING_STRUCTURAL` e alerta de falácia ecológica (`D-08`) | Seleção territorial destaca município e mantém contexto na URL | Links contextuais com `?aba=loo` e `?aba=glossario` corrigidos (`D-10`) | Zero mistura de eixo `SNIS`/`SINISA`; zeros não imputados em ausência | **`Validado`** / `Baixo` |
| **`M5`** `/clima` | Mapa de cobertura real `2/8`, bloqueio imediato `MISSING_NO_STATION` para `6/8` municípios sem estação (verificado em `Ananindeua 1500800`), corte `>= 80%` completude, estações externas PA com `0% -> MISSING_COLLECTION_FAIL`, sonda `ANA` (`401/404/500`, **`Exercitado`**) | Filtro global comutou para `Ananindeua` e exibiu proibição espacial explícita | Links para `M3`, `M4`, `M2`, `M7`, `M6?aba=lags`, `M8?aba=matriz` | Cobertura `63,12%` e lista dos `2` municípios idênticas a `M1` e `M7` | **`Validado`** / `Baixo` |
| **`M6`** `/laboratorio` | Organização `9` blocos, nota `HEUR-04` fora de Belém, alternância `58m`/`64m`, `4` lags + `Holm-Bonferroni`, `NB2` (`24` + grade `72`), `Ljung-Box 6/12`, `Cook D 0,9326`, `LOO` (`n=8`/`n=5`, `111` exclusões) com potência prospectiva antes do gráfico | `readingMode` controla recorte progressivo (`20` vs `72` linhas na grade) | Retorno contextual `M8 -> M6` (`Voltar para M8`) verificado em tela | `p >= 0,05` reescrito sem afirmar efeito nulo; KPIs lidos dinamicamente do JSON (`D-06`) | **`Validado`** / `Baixo` |
| **`M7`** `/dados-qualidade` | Portão `SDC APPROVED`, barreiras `B1–B4`, matriz `8` mun. x `10` anos e inventário de dados locais retidos vs agregados públicos | `readingMode` controla resumo `24` linhas vs completo `80` linhas | Links bidirecionais para `M8?aba=matriz` e `M6` | Contagem de `11` arquivos aprovados no manifesto bate com o diretório publicado | **`Validado`** / `Baixo` |
| **`M8`** `/evidencias-metodos` | Matriz `8` entradas separando integridade de evidência epidemiológica, exatamente `4` protocolos `A..D`, glossário `18` termos, gerador de citações com lacuna explícita (`ans-tabnet`) | Links internos `?aba=` de protocolos e termos abrem a aba exata | Ligação `M6 <-> M8` bidirecional verificada no navegador | Zero classificação de integridade como evidência epidemiológica (`test_14`) | **`Validado`** / `Baixo` |

---

## 2. Fluxos Navegacionais Auditados no Navegador (`http://127.0.0.1:5173/`)

1. **Fluxo Direto (`M1 -> M2 -> M3 -> M4 -> M5 -> M6 -> M7 -> M8`) em Desktop (`1280x800`):**
   - Executado com contexto `territorio=1501402` (`Belém`), `periodo=2025` e `modo=analitico` (`Analítica Completa`).
   - Todos os `8` cabeçalhos carregaram via `React.lazy` com zero erros de console, zero exceções de página e zero respostas HTTP `4xx/5xx`.
   - O parâmetro `periodo=2025` manteve consistência entre módulos (`2025` em `M3`, série histórica delimitada e rótulo de contexto global preservado).
2. **Fluxo Reverso Contextual (`M6 -> M8?aba=protocolos` e `M8 -> M6`):**
   - Na inspeção inicial, a auditoria detectou **`D-10`** (`Defeito confirmado`, risco `Médio`): `AppContext.buildModuleUrl` concatenava `?territorio=...` mesmo quando o destino já continha `?aba=...`, gerando duas interrogações (`?aba=protocolos?territorio=...`).
   - Após correção em `apps/web/src/context/AppContext.tsx` e asserção automatizada em `wave5c.test.tsx`, a re-verificação ao vivo em `M6 -> "Conferir Protocolo Oficial em M8"` navegou para `/evidencias-metodos?aba=protocolos&territorio=1501402&modo=analitico&periodo=2025&from=M6`, abriu diretamente a aba `4 Protocolos Científicos (A..D)` e exibiu o componente `ReturnBreadcrumb` para retorno a `M6`.
3. **Verificação Responsiva (`Mobile 390x844`):**
   - Na inspeção inicial, `M1` passou sem transbordamento (`375px <= 390px`), mas `M6` apresentou **`D-11`** (`Defeito confirmado`, risco `Médio`): tabelas dentro de `display: grid` sem `minmax(0, 1fr)` expandiam o documento para `~590px`.
   - Após correção (`.stack-grid`, `min-width: 0; max-width: 100%` e `overflow: hidden` no container ECharts em `global.css` e `AccessibleChart.tsx`), a re-verificação em `390x844` em `M6` com tabela acessível aberta registrou **`scrollWidth = 375px <= innerWidth = 390px`** (`0px` de deslocamento horizontal da página), com `.table-scroll` (`309px`) rolando internamente sobre a tabela de `540,375px`.

---

## 3. Consistência Cruzada Entre Módulos

- **Demografia:** soma das populações municipais `Censo 2022` exibidas em `M2` e `M7` corresponde aos `2.370.545` habitantes do KPI de `M1`; ano `2023` mantém estado `MISSING_STRUCTURAL` em todos os módulos.
- **Saúde (`SIH-RD` / `TabNet`):** `1.318` AIHs em `2025` e `930*` AIHs parciais em `2026*` coincidem entre `M1`, `M2`, `M3` e `M7`; a ponte `2.425 = 2.248 + 177` e os subgrupos `A00–A09` permanecem coerentes com `kw08_5_validation_summary_public.json`.
- **Clima (`INMET`):** `63,12%` (`2/8` municípios — Belém e Castanhal) coincide entre `M1`, `M5`, `M7` e `M6`.
- **Pendência residual (`Débito Técnico`, risco `Baixo`):** `apps/web/src/components/ModulePlaceholder.tsx` permanece no repositório sem importação ativa em rotas após `PD-07` (`D-09`), registrado em `discrepancy-register.md` e `remediation-plan.md`.
