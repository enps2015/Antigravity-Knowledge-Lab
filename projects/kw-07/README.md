# IARA Data Hub (`iara-hub`) — Pacote Operacional KW-07

Pacote executável unificado que orquestra, verifica, consulta e publica o painel operacional local do **IARA Data Hub** utilizando exclusivamente a biblioteca padrão do Python (`>= 3.11`) sobre os ambientes já validados (`projects/kw-04/.venv` e `projects/kw-05/.venv`).

## Arquitetura implementada

- [config/pipeline.toml](config/pipeline.toml): configuração declarativa de interpretadores, caminhos relativos, ordem de estágios (`preflight` $\rightarrow$ `diagnostics_kw04` $\rightarrow$ `gold_panel_kw05` $\rightarrow$ `baselines_kw05` $\rightarrow$ `evals` $\rightarrow$ `publish_artifacts`), hashes determinísticos `SHA-256` e contagens esperadas.
- [iara_hub/config.py](iara_hub/config.py): leitor `tomllib` tipado e sanitizador (`sanitize_text` / `sanitize_obj`) que remove caminhos absolutos pessoais e identificadores de máquina.
- [iara_hub/verify.py](iara_hub/verify.py): verificação de manifestos (`24` + `9` versionados e `18` CSVs INMET), integridade de hashes do Painel Gold e auditoria das travas metodológicas (`IBGE 2023` nulo, separação `SNIS`/`SINISA`, ausência de extrapolação INMET).
- [iara_hub/runner.py](iara_hub/runner.py): orquestrador com modo `offline` por padrão (`--rehydrate-inmet` bloqueado sem `--allow-network`), simulação `--dry-run`, recuperação atômica em falha de subprocesso e preservação opcional de arquivos históricos versionados (`KW-04`/`KW-05`).
- [iara_hub/query.py](iara_hub/query.py): consultas CLI (`panel`, `sir`, `monthly`, `baselines`) preservando `NaN`/`None` e notas epidemiológicas (`AIH` vs. pessoas únicas/incidência; `CID-10 A00–A09` multivias).
- [iara_hub/report.py](iara_hub/report.py): gerador de painel HTML estático 100% offline (`data/kw-07/operational_dashboard.html`).
- [iara_hub/cli.py](iara_hub/cli.py): interface CLI unificada (`status`, `verify`, `run`, `query`, `dashboard`).

## Comandos principais de operação e reprodução

```bash
# 1. Diagnóstico rápido do estado local
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub status

# 2. Verificação completa de manifestos, SHA-256 e travas
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub verify

# 3. Simulação (dry-run) e execução integrada completa em modo offline
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub run --dry-run
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub run

# 4. Consultas operacionais aos resultados Gold
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub query sir
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/python -m iara_hub query panel --municipio Belem --ano-inicio 2022 --ano-fim 2025

# 5. Suíte de testes da KW-07
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=projects/kw-07 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-07/tests/test_kw07_orchestrator.py
```

## Preservação Histórica, Recuperação e Limites

- **Primeiro uso em clone limpo:** o orquestrador executa `status`, `verify` e `run` sem exigir `data/kw-07/` prévio; a etapa `publish_artifacts` cria `data/kw-07/latest_run_manifest.json` e `data/kw-07/operational_dashboard.html` ao final da primeira corrida após `evals`.
- **Proteção implementada (`best-effort` em memória):** os estágios `diagnostics_kw04`, `gold_panel_kw05` e `baselines_kw05` capturam snapshot em memória dos arquivos históricos protegidos e executam restauração em bloco `finally` com escrita por arquivo via temporário + `os.replace` em falhas capturadas (`returncode != 0`, exceção ou `KeyboardInterrupt`/`SIGINT`).
- **Limites declarados:** este mecanismo **não** constitui transação multi-arquivo nem recuperação *crash-safe* contra `SIGKILL` (`kill -9`) ou perda abrupta de energia durante subprocessos em andamento; caso ocorra interrupção abrupta externa do processo, a recuperação oficial dos artefatos versionados é `git checkout -- <caminho>`.
