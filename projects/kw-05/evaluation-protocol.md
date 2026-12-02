# Protocolo de Execução e Avaliação — KW-05

Este protocolo define o ambiente isolado, a ordem de reprodução do pipeline IARA na KW-05 e os critérios objetivos de aceitação dos modelos e Evals.

## 1. Ambiente isolado (`uv`)

- Manifesto de dependências: [pyproject.toml](pyproject.toml) (Python `>= 3.11`, `pandas`, `numpy`, `scipy`, `statsmodels`, `openpyxl`, `xlrd`, `pypdf`, `pytest`).
- Nenhuma dependência foi instalada globalmente; todas residem exclusivamente em `projects/kw-05/.venv` (ignorado no `.gitignore` na raiz do projeto).
- Todos os comandos Python/Pytest usam `PYTHONDONTWRITEBYTECODE=1` e `pytest -p no:cacheprovider` para evitar poluição por `__pycache__` ou `.pytest_cache`.

## 2. Pipeline reprodutível (ordem de execução)

1. **Coleta oficial controlada (`collect_kw05_sources.py`):**
   - Extrai em memória apenas os 8 municípios da RMB para `SINISA 2023`, `SNIS 2017–2022`, `IBGE SIDRA 9543/10295`, `ANS TabNet 2017–2025` e `DATASUS nrpa <5`, além das sondas negativas (`IBGE 2022/2023` e `SINISA 2024/2025`).
   - Reexecução completa ou retomada offline a partir dos artefatos brutos em `data/kw-05/raw/`.
2. **Construção determinística dos datasets (`build_gold_panel.py`):**
   - Comando: `PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/python projects/kw-05/scripts/build_gold_panel.py`
   - Saídas: [iara_gold_panel_rmb_8x9.csv](../../data/kw-05/processed/iara_gold_panel_rmb_8x9.csv), [iara_gold_panel_rmb_7x9_pre2023.csv](../../data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv) e [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv).
3. **Baselines estatísticos e validação temporal (`run_statistical_baselines.py`):**
   - Comando: `PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/python projects/kw-05/scripts/run_statistical_baselines.py`
   - Saída: [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json).

## 3. Portões metodológicos (Go / No-Go aplicados)

| Regra | Condição obrigatória | Implementação verificada |
| :--- | :--- | :--- |
| **G1 — Separação `SNIS` / `SINISA`** | Colunas separadas; proibido juntar `IN056` + `IES0001` | Verificado em `test_03` (`build_gold_panel.py`) |
| **G2 — Proibição de imputação `IBGE 2023`** | `pop_ibge = NaN` em `2023`; `DFE0001` em coluna auxiliar própria | Verificado em `test_04` |
| **G3 — Padronização etária adequada** | Proibida padronização direta 12 faixas; usada indireta (`SIR` + Byar IC 95%) em `2022` | Verificado em `test_07` e `test_10` |
| **G4 — Proibição de ML caixa-preta em `N=72`** | Proibidos `XGBoost`, `RandomForest`, `SHAP` e `train_test_split` aleatório | Verificado por varredura AST/texto em `test_07` |
| **G5 — Anti-vazamento temporal (`h=1`)** | `max(train_t) < test_t`; *scalers* ajustados apenas dentro do *fold* de treino | Verificado por asserção em execução e auditoria de *folds* em `test_07` |
| **G6 — Integridade de arquivos e privacidade** | `100%` LF (`\n`), `0` *trailing whitespace*, `0` caminhos pessoais/emails, hashes `sha256` íntegros | Verificado em `test_08` e `test_09` |

## 4. Suítes de teste executadas

- Suíte KW-05 (`10` casos): `PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-05/tests/test_kw05_evals.py`
- Suíte de regressão KW-04 (`12` casos): `PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py`
- Simulação de clone limpo KW-04 (`11 passed, 1 skipped`): `PYTHONDONTWRITEBYTECODE=1 KW04_SIMULATE_CLEAN_CLONE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py`
