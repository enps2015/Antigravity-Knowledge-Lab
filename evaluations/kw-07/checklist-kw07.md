# Checklist da Missão KW-07 — Implementação e Operacionalização do IARA Data Hub

## 1. Entregáveis implementados

- [x] **Bloco 1 — Reconhecimento direcionado:** análise dos guias da KW-06 (`65b6d79`) e dos scripts de KW-04/KW-05 identificando ausência de orquestrador único, configuração declarativa, CLI de consultas e painel operacional.
- [x] **Bloco 2/3 — Configuração declarativa e pacote `iara_hub`:**
  - [projects/kw-07/pyproject.toml](../../projects/kw-07/pyproject.toml)
  - [projects/kw-07/config/pipeline.toml](../../projects/kw-07/config/pipeline.toml)
  - [projects/kw-07/iara_hub/config.py](../../projects/kw-07/iara_hub/config.py) (`load_config` + sanitização)
  - [projects/kw-07/iara_hub/verify.py](../../projects/kw-07/iara_hub/verify.py) (manifestos, SHA-256 e travas científicas)
  - [projects/kw-07/iara_hub/runner.py](../../projects/kw-07/iara_hub/runner.py) (`PipelineOrchestrator` com modo offline, `--dry-run`, restauração atômica em falha e preservação histórica)
  - [projects/kw-07/iara_hub/query.py](../../projects/kw-07/iara_hub/query.py) (`panel`, `sir`, `monthly`, `baselines`)
  - [projects/kw-07/iara_hub/report.py](../../projects/kw-07/iara_hub/report.py) (gerador HTML offline)
  - [projects/kw-07/iara_hub/cli.py](../../projects/kw-07/iara_hub/cli.py) e [projects/kw-07/iara_hub/__main__.py](../../projects/kw-07/iara_hub/__main__.py)
- [x] **Documentação operacional e atualização de navegação:** [projects/kw-07/README.md](../../projects/kw-07/README.md) e [README.md](../../README.md).
- [x] **Bloco 4 — Execução operacional real, clone limpo e validação:**
  - Execução integrada `python -m iara_hub run` encerrada com `PASSED`, gerando como saídas de runtime (pós-`evals`, via `publish_artifacts`) `data/kw-07/latest_run_manifest.json` e `data/kw-07/operational_dashboard.html` (mantidos aqui como referências textuais para não criar dependência circular antes da primeira execução em clone limpo).
  - Cenário isolado de primeiro uso em clone limpo (`git clone --local`, sem `data/kw-07/` prévio): `status`, `verify` e `run` concluíram todos os `6` estágios com `PASSED` (`10 passed` em `test_kw07_orchestrator.py`).
  - Suítes de regressão KW-04 (`test_kw04_integrity.py`, `12/12`) e KW-05 (`test_kw05_evals.py`, `10/10`) aprovadas, com `git diff --check` limpo e preservação integral de KW-01..KW-06.
- [ ] **Commit local KW-07:** pendente revisão e autorização explícita do responsável pelo laboratório.

## 2. Classificação epistêmica e limites de proteção da KW-07

| Capacidade | Nível Epistêmico | Evidência objetiva |
| :--- | :---: | :--- |
| Configuração declarativa `pipeline.toml` e resolução de caminhos/hashes | **Validado** | Conferida em `test_01_config_loading_and_stage_order` e via CLI `verify` |
| Bloqueio offline e simulação `--dry-run` sem efeitos colaterais | **Validado** | Conferidos em `test_03_dry_run_no_side_effects` e `test_04_offline_blocks_rehydrate_network` |
| Primeiro uso em clone limpo sem `data/kw-07/` prévio (`status`, `verify`, `run`) | **Validado** | Conferido em `test_10_clean_clone_first_use_without_data_kw07` (`6/6` estágios aprovados) |
| Restauração *best-effort* em memória via `os.replace` para falhas capturadas e `KeyboardInterrupt` | **Validado** | Conferida em `test_05_failure_handling_and_atomic_restore` (`diagnostics_kw04`, `gold_panel_kw05`, `baselines_kw05`, `evals`, `KeyboardInterrupt`) e `test_06` |
| Orquestração ponta a ponta (`preflight` até `publish_artifacts`) e geração de artefatos em `data/kw-07/` | **Validado** | Execução real `iara_hub run` encerrada com `PASSED` e suítes integradas `10/10`, `12/12`, `10/10` |
| Interface de consulta (`panel`, `sir`, `monthly`, `baselines`) e painel HTML estático offline | **Validado** | Conferidos em `test_07`, `test_08`, execução CLI `query sir` e inspeção do HTML gerado |
| Reidratação via rede (`--rehydrate-inmet --allow-network`) dentro do orquestrador `iara_hub` | **Documentado** | Caminho implementado em `runner.py`; não exercitado com rede na KW-07 por política offline |

> **Escopo exato da preservação histórica:** a restauração utiliza snapshots em memória e escrita por arquivo via `os.replace` para `diagnostics_kw04`, `gold_panel_kw05` e `baselines_kw05` em falhas capturadas e `KeyboardInterrupt` (`SIGINT`). **Não** constitui transação multi-arquivo nem garantia *crash-safe* contra `SIGKILL` (`kill -9`) ou perda abrupta de energia; nesses cenários extremos, a recuperação oficial utiliza `git checkout -- <caminho>`.
