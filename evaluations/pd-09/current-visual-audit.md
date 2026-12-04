# Auditoria Visual Atual (`RC-H01`) — Cópia de Avaliação PD-09

> Este documento consolida a entrega oficial em `evaluations/pd-09/` vinculada integralmente à auditoria forense detalhada em [product/design/audit/current-visual-audit.md](../../product/design/audit/current-visual-audit.md) e às `28` capturas reais em [screenshots/current/INDEX.md](screenshots/current/INDEX.md).

## Síntese Executiva da Auditoria (`Validado` contra Capturas Reais)

- **Conclusão central:** a rejeição estética pelo proprietário é **tecnicamente fundada**. Embora os dados, contratos `JSON Schema`, Portão SDC (`APPROVED`), guardrails epidemiológicos (`12/12`) e estabilidade responsiva (`D-11`) estejam sólidos na `RC-H01`, a camada visual apresenta `4` falhas críticas (`VIS-01`..`VIS-04`), `5` altas (`VIS-05`..`VIS-09`), `4` médias (`VIS-10`..`VIS-13`) e `3` baixas (`VIS-14`..`VIS-16`).
- **Principais evidências diretas:**
  1. `01-m1-desktop-1440x900-editorial.png`: `100%` da dobra inicial ocupada por alertas e cabeçalhos, cortando os KPIs na base (`y ~ 860px`).
  2. `20-m1-mobile-390x844.png`: cabeçalho e barra de contexto consomem `~540 px` (`> 64%`) em mobile `390×844`.
  3. `05-m2-desktop-full-sinisa-table.png` & `10-m5-desktop-full-belem.png`: colisão severa dos `8` rótulos municipais no núcleo metropolitano, ausência de escala em quilômetros, norte, graticula `WGS84` e limite metropolitano composto.
  4. `03-m1-desktop-1440x900-drawer.png` & `13-m6-desktop-full-lags-table.png`: vazamento de chave técnica (`descricao_estrutural`), colchetes `[VALIDADO]`/`[!]`, omissão generalizada de acentuação em português e colisão do título `"Spearman rho"` sobre a legenda do ECharts em `26-m6-mobile-390x844-table.png`.
  5. `09-m4-desktop-full-snis-sinisa.png`: gráficos vazios em branco nos municípios com declaração negativa `GM 2024 = Não`.

Consulte a análise completa dos `10` critérios, o inventário de tokens/componentes e a matriz completa `VIS-01`–`VIS-16` em [product/design/audit/current-visual-audit.md](../../product/design/audit/current-visual-audit.md).
