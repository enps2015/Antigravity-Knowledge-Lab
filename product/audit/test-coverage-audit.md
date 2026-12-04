# Auditoria das Suítes de Testes e Cobertura (`Bloco F`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Avaliação crítica do alcance real, força das asserções, fragilidades, lacunas de cobertura e dependências ambientais de todas as suítes do projeto. Nenhum teste foi suavizado para mascarar falhas: o único ajuste em `wave5c.test.tsx` acompanhou a correção científica **`D-06`** (`"modelos nulos"` -> `"especificacoes sem evidencia estatistica"`) e endureceu a asserção de URLs **`D-10`**; além disso, foi adicionado o teste negativo **`test_15`** em `test_pd05_sdc_gate_and_bundle.py` para cobrir **`D-03`** e **`D-04`**.

---

## 1. Inventário de Suítes Executadas na `PD-08`

| Suíte / Arquivo | Escopo Coberto | Quantidade de Casos | O que Realmente Verifica |
| :--- | :--- | :---: | :--- |
| `projects/kw-04/tests/test_kw04_integrity.py` | Integridade `KW-04`, bijectividade territorial, recomputação epidemiológica, pareamentos `SINISA`, privacidade e comportamento offline | `12` casos | Regressão histórica `KW-01..KW-04` |
| `projects/kw-07/tests/test_kw07_orchestrator.py` | Orquestrador CLI `iara-hub`, *dry-run*, bloqueio de rede em modo offline, restauração atômica e clone limpo | `10` casos | Integridade do pacote `projects/kw-07` |
| `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` | `build_public_release_bundle`, `< 1 MiB`, `4` barreiras SDC fail-closed (`k < 5`, reconstrução `% x denom`, complementar, `Option C`, allowlist, coerção `MISSING -> 0`, esquema JSON), contratos `M1..M8`, permissões `0o755`/`0o644` e textos `Option C` (`test_15`) | `15` casos | Segurança do Portão SDC, contratos de saída e determinismo |
| `projects/kw-08/tests/test_kw08_integrity.py` | Manifesto SHA-256 `KW-08`, dimensões `iara_panel_v2`, guardas epistêmicos, reconciliação SIH-RD/TabNet, controle de divulgação `KW-08.5`/`KW-08.6` e reprodução sem arquivos `Option C` | `7` casos | Regressão científica e SDC `KW-08` |
| `apps/web/src/__tests__/app.test.tsx` | Boot real do bundle em `M1`, `M2`, `M7`, Ficha `11` campos, tabela acessível, troca para rota desconhecida e `8` links globais ativos | `3` casos | Shell, rotas e fluxo Onda 5A |
| `apps/web/src/__tests__/wave5b.test.tsx` | `M3`, `M4` (`SNIS \| SINISA`, `GM = Não != 0%`), `M5` (bloqueio espacial nos `6/8` municípios, sonda ANA) e preservação de contexto `M3 -> M7` | `4` casos | Regras científicas e de UI Onda 5B |
| `apps/web/src/__tests__/wave5c.test.tsx` | `M6` (`9` blocos, `4` lags + Holm, `72` NB2, Cook `D`, `LOO 22,1%`/`17,9%`), `M8` (separação integridade vs epidemiologia, `4` protocolos, glossário, citações com `ans-tabnet`), walkthrough `M1..M8`, retorno `M8 <-> M6` e validação de query string `?aba=` (`D-10`) | `3` casos | Onda 5C, rastreabilidade de contratos e integração `8/8` |
| `apps/web` TypeScript + Vite Build | `tsc --noEmit` + compilação `vite build` em duplicata comparada por `sha256sum` | Verificação estática + `2` builds limpos | Tipagem estrita (`TS6133`, etc.) e reprodutibilidade bit a bit |

---

## 2. Diagnóstico Crítico de Lacunas, Fragilidades e Falsos Positivos Potenciais

| Categoria | Achado Observado na Auditoria | Risco / Classificação |
| :--- | :--- | :---: |
| **Falso negativo em CSS/Responsividade no Vitest (`jsdom`)** | O ambiente `jsdom` não executa motor de layout CSS real nem mede `scrollWidth`. Por isso, `D-05` (variáveis CSS indefinidas), `D-07` (`.grid-3` ausente) e `D-11` (overflow horizontal em `390x844` no `M6`) **passaram `100%` no `Vitest`** e só foram descobertos pela auditoria visual/DOM no navegador real. | **Risco potencial (`Médio`)** — exige suite E2E browser real (ex.: Playwright) em CI futuro. |
| **Avisos do `ECharts` em `jsdom`** | `wave5c.test.tsx` emite `[ECharts] Can't get DOM width or height...` em `stderr` porque containers em `jsdom` têm `clientWidth/clientHeight = 0`; apesar de renderizar SVG/fallback sem quebrar, as geometrias visuais dos gráficos não são testadas ali. | **Limitação conhecida (`Baixo`)** |
| **Falsos positivos de `fetch` mockado em Vitest** | Os testes `app.test.tsx`, `wave5b.test.tsx` e `wave5c.test.tsx` usam `installRealBundleFetchMock()`, que lê os JSONs reais importados estaticamente pelo Vite em vez de buscar via HTTP em `public/data/`. Isso **não detectou `D-04`** (diretório `0o700` que causaria `403` em servidor web) nem falhas de roteamento HTTP SPA fallback. | **Limitação conhecida (`Médio`)** — parcialmente mitigada por `test_15` (permissões) e auditoria no Vite server real (`200 OK`). |
| **Ausência de `axe-core` automatizado e leitor de tela** | Contraste `WCAG` foi validado matematicamente sobre `tokens.css`, mas não há auditoria automatizada `axe-core` em cada rota nem teste com tecnologia assistiva. | **Validação pendente (`Médio`)** |
| **Acoplamento ao `.venv` local de `projects/kw-05`** | As suítes `KW-07` e `KW-08` dependem do ambiente Python `projects/kw-05/.venv/bin/pytest` e falham se invocadas com Python sem `statsmodels`/`scipy`/`jsonschema` instalados. | **Dependência ambiental (`Baixo`)** |
| **Testes de regressão vs. validação científica/usuário** | Todos os testes automatizados verificam integridade de código e fidelidade ao dataset processado, mas **não substituem revisão estatística por pares nem pesquisa empírica com usuários**. | **Distinção epistêmica (`Crítico` manter separação)** |
