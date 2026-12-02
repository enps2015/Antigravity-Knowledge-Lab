# Auditoria de Evals, Reprodutibilidade e Regressão — KW-05

Esta auditoria registra as verificações programáticas executadas na Missão KW-05 conforme [AGENTS.md](../../AGENTS.md) e [docs/rubric-v1.md](../../docs/rubric-v1.md).

## 1. Cobertura da suíte KW-05 ([test_kw05_evals.py](../../projects/kw-05/tests/test_kw05_evals.py))

| Teste | Escopo auditado | Resultado | Nível Epistêmico |
| :--- | :--- | :--- | :--- |
| `test_01_deterministic_panel_rebuild_and_keys` | Reexecução subprocess de `build_gold_panel.py` + comparação SHA-256 + `8x9=72`, `7x9=63`, `mensal=66` + regra Barcarena (`LC 141/2023`) | PASS (`revalidado na execução final`) | **Validado** |
| `test_02_original_iara_absent_and_previous_missions_intact` | Ausência de `data/iara/iara_municipios_rmb.csv`, flags de proveniência e limite estrito aos `8` códigos RMB em `raw/` | PASS | **Validado** |
| `test_03_no_snis_sinisa_concatenation` | Isolamento entre colunas `snis_in*` (`<=2022`), `sinisa_*` (`2023`) e `2024–2025`, além de ausência de coluna mista `IN056+IES0001` | PASS | **Validado** |
| `test_04_no_silent_ibge_2023_imputation` | `pop_ibge`, `taxa_bruta_100k` e `pop_sus_dependente_est` estritamente `NaN` em `2023`; `DFE0001` isolado em `pop_sinisa_dfe0001_ref` | PASS | **Validado** |
| `test_05_sih_nrpa_nipa_consistency_and_lt5_decomposition` | Soma `lt5 + ge5 == total`, consistência exata Belém mensal vs. painel anual `2021–2025`, limite de corte `<= 2026-06` | PASS | **Validado** |
| `test_06_climate_quality_gate_and_no_extrapolation` | `Nenhuma` estação nos `6` municípios sem estação, máscara `<80%` em `A202` (`2021–2023`), remoção de `16` anomalias `<15°C` em `A201` (`2020`), `58/60` meses OK em Belém (`2022-06` e `2025-12` mascarados) | PASS | **Validado** |
| `test_07_temporal_anti_leakage_and_prohibited_models` | Limite `years_used <= 2022` nos modelos anuais, `max(train_t) < test_t` e *scalers* só de treino nos folds mensais, ausência de ML proibido | PASS | **Validado** |
| `test_08_manifest_sha256_and_ingestion_integrity` | Conferência de tamanho e `SHA-256` real de todos os `9` arquivos de [metadata-manifest.json](../../sources/kw-05/metadata-manifest.json) e entradas de [ingestion-log.json](../../sources/kw-05/ingestion-log.json) | PASS | **Validado** |
| `test_09_privacy_hygiene_markdown_links_and_lf` | Ausência de CRLF, caminhos absolutos pessoais, e-mails e *trailing whitespace*; verificação de todos os links relativos em `.md` da KW-05 | PASS | **Validado** |
| `test_10_statistical_outputs_consistency` | Coerência aritmética dos esperados no `SIR 2022` (`soma == 1682`), limites IC 95% Byar e ordenação de MAE mensal em Belém | PASS | **Validado** |

## 2. Regressão sobre a KW-04 ([test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py))

- **Diagnóstico inicial (`m-R3-1`):** `test_privacy_whitespace_eof_and_kw01_to_03_preservation` dependia originalmente de uma expectativa pré-commit (`git diff --name-only == ['.gitignore', 'README.md']`), quebrando após o commit da KW-04 e durante a evolução da KW-05.
- **Correção autorizada aplicada na KW-05:** a checagem transitória de working tree foi substituída por verificações permanentes sem enfraquecimento:
  - existência e ancestralidade dos commits reais `KW-02` (`28ee5a7c76b87e13a5edd2c2579f76e739191b69`), `KW-03` (`5265445da87237ac5e89decd46b87ad167796bca`), `KW-04-main` (`a81131db71dbc744b85cc6adb102d249a16defb2`) e `KW-04-docs` (`165dc9d9900748c03bc7702fd4e3070ca21e2189`);
  - preservação byte a byte dos `11` arquivos KW-01..KW-03 e ausência de alterações unstaged/staged neles;
  - preservação byte a byte de todos os arquivos protegidos da KW-04 (excetuando apenas `projects/kw-04/tests/test_kw04_integrity.py` onde residia a correção autorizada);
  - manutenção integral de `git diff --check`, `git diff --cached --check` e varredura de privacidade, trailing whitespace e EOF.
- **Resultado final observado:** **`12/12 PASSED`** no modo padrão (`exit 0`) e **`11 passed, 1 skipped`** na simulação de clone limpo (`KW04_SIMULATE_CLEAN_CLONE=1`, `exit 0`).
