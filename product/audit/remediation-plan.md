# Plano de Remediação e Backlog Pós-Auditoria (`remediation-plan.md`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Separa ações já executadas e verificadas nesta auditoria (`PD-08`) das pendências externas e melhorias programadas antes ou depois da publicação aberta.

---

## 1. Remediações Já Executadas e Verificadas na `PD-08`

| Discrepância | Ação Executada | Evidência de Verificação |
| :--- | :--- | :--- |
| **`D-01` & `D-02`** | Errata aplicada em `product/implementation/pd07-implementation-report.md` (`2023-01` para `Cook D = 0,9326`; `7,131–12,564` / `12,574` para dispersão Poisson) | Conferido diretamente contra `kw08_3` e `kw08_4` CSVs |
| **`D-03` & `D-04`** | Sanitização de texto `Option C` em `bundle_builder.py`, extensão da Barreira `B4` em `sdc_gate.py`, `chmod 0o755`/`0o644` em `_atomic_copy_dir` e reconstrução do bundle | `test_15_pd08_security_hardening_option_c_text_and_permissions` aprovado (`15/15`) + permissão `drwxr-xr-x` verificada |
| **`D-05` & `D-07`** | Tokens `--accent-missing`, `--accent-partial`, `--accent-sdc` em `tokens.css` e classe `.grid-3` responsiva em `global.css` | Compilação `vite build` limpa + verificação visual |
| **`D-06`** | Correção semântica em `M6ScientificLab.tsx` (`p >= 0,05` sem afirmar efeito nulo, leitura dinâmica dos KPIs, potência prospectiva Monte Carlo + ressalva `n=5` exata) | `wave5c.test.tsx` + reexecução Python + navegador ao vivo |
| **`D-08`** | Guardrails visíveis em tela para `falácia ecológica` (`M2`, `M4`), `AIH != pessoa != incidência` e multicausalidade `CID-10 A00–A09` (`M1`) | Inspeção JSX + navegador ao vivo |
| **`D-10` & `D-11`** | Correção de `buildModuleUrl` (`?` único) em `AppContext.tsx` + `.stack-grid` / `min-width: 0` em `global.css`, `AccessibleChart.tsx`, `M3`, `M4`, `M5`, `M6`, `M8` | `wave5c.test.tsx` + re-verificação no navegador em `1280x800` e `mobile 390x844` (`375px <= 390px`) |

---

## 2. Backlog Obrigatório Antes da Publicação Aberta Geral (`P0`)

| Prioridade | Item | Justificativa / Condição de Saída | Tipo |
| :---: | :--- | :--- | :--- |
| **`P0-1`** | **Executar validação empírica com usuários reais (`12–16` participantes, `ARQ-01`..`ARQ-04`)** | Conforme protocolo em [homologation-readiness.md](homologation-readiness.md) e [user-validation-plan.md](../discovery/user-validation-plan.md); exige taxa de erro grave `RUI-* <= 25%` e relatório em `evaluations/pd-09/`. | **`Validação pendente`** |
| **`P0-2`** | **Configurar cabeçalhos de segurança HTTP e roteamento SPA no ambiente de hospedagem** | Aplicar `Content-Security-Policy` restritiva (`script-src 'self'`, `object-src 'none'`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` / `frame-ancestors 'none'` e `Referrer-Policy` no servidor estático escolhido para publicação web. | **`Dependência externa`** |
| **`P0-3`** | **Testar com tecnologia assistiva real (`NVDA` / `VoiceOver` / `ORCA`) durante a homologação** | Confirmar operabilidade real de `AccessibleChart`, `ReturnBreadcrumb`, tabs e `TransparencyDrawer` por usuários de teclado/leitor de tela. | **`Validação pendente`** |

---

## 3. Melhorias Técnicas Recomendadas Pós-Homologação (`P1`)

| Prioridade | Item | Impacto Esperado | Origem |
| :---: | :--- | :--- | :--- |
| **`P1-1`** | Adicionar suíte `Playwright` + `@axe-core/playwright` em viewport desktop e `390x844` | Captura regressões de CSS grid, `scrollWidth`, rotas reais sobre HTTP estático e violações WCAG no CI (lacuna identificada no `Bloco F`). | `test-coverage-audit.md` |
| **`P1-2`** | Substituir `alpha=0.0919` literal pelo valor `alpha_est` do MLE na linha `442` de `run_kw08_4_reconciliation_and_validation.py` em futuro ciclo `KW-09` | Garante atualização automática de `Cook D` caso novas janelas climáticas de `2026` sejam adicionadas em missão futura (mantendo `KW-08` intacto agora). | `scientific-statistical-audit.md` |
| **`P1-3`** | Avaliar arquivamento ou remoção de `apps/web/src/components/ModulePlaceholder.tsx` após aceite de homologação | Eliminar único arquivo órfão sem afetar documentação histórica `PD-05`. | `D-09` |
