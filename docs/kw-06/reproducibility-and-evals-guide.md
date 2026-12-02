# Guia de Reprodutibilidade, Ambientes e Evals — IARA Data Hub (KW-06)

Este guia fornece os comandos exatos para reproduzir os dados, modelos estatísticos e suítes de validação de ponta a ponta no repositório local (`Tópicos 11 e 12`).

---

## 1. Reprodutibilidade: ambiente, dependências e comandos (Tópico 11)

### 1.1 Pré-requisitos e ambientes isolados (`uv`)

- **Sistema testado:** Linux (`openSUSE Tumbleweed`), `uv 0.11.8`, `git 2.56.1`, `CPython 3.11.15` nos ambientes virtuais locais.
- **Isolamento obrigatório:** as dependências diretas são declaradas por faixas de versão em `pyproject.toml`, enquanto as versões exatas resolvidas e instaladas ficam travadas em `uv.lock`:
  - `KW-04`: [projects/kw-04/pyproject.toml](../../projects/kw-04/pyproject.toml) declara `pypdf>=7.2.0` e `pytest>=9.2.0`, resolvidas em [projects/kw-04/uv.lock](../../projects/kw-04/uv.lock) como `pypdf==7.2.0` e `pytest==9.2.0`.
  - `KW-05`: [projects/kw-05/pyproject.toml](../../projects/kw-05/pyproject.toml) declara exclusivamente as dependências diretas `numpy>=2.1.0,<3.0`, `openpyxl>=3.1.5,<4.0`, `pypdf>=5.0.0,<8.0`, `pytest>=8.3.0,<10.0`, `scipy>=1.14.0,<2.0`, `statsmodels>=0.14.4,<1.0` e `xlrd>=2.0.1,<3.0`. Já [projects/kw-05/uv.lock](../../projects/kw-05/uv.lock) registra a resolução exata (`numpy==2.5.5`, `scipy==1.18.1`, `statsmodels==0.15.0`, `openpyxl==3.1.5`, `xlrd==2.0.2`, `pypdf==7.2.0`, `pytest==9.2.0`), incluindo **`pandas==3.1.2` como dependência transitiva** (puxada pelo `statsmodels`, não declarada diretamente no `pyproject.toml` da KW-05).

Caso os ambientes `.venv` ainda não existam em um clone limpo:

```bash
uv sync --project projects/kw-04 --frozen
uv sync --project projects/kw-05 --frozen
```

### 1.2 Reidratação opcional dos CSVs INMET (Política Híbrida Opção C)

Os `18` CSVs horários do INMET (`A201` Belém e `A202` Castanhal, `2017–2025`, `14.259.129 B`) não são versionados no Git por força do `.gitignore`. Para restaurá-los com verificação `SHA-256` em um clone novo antes de reconstruir o Painel Gold:

```bash
PYTHONDONTWRITEBYTECODE=1 projects/kw-04/.venv/bin/python projects/kw-04/scripts/collect_official_samples.py --rehydrate-inmet
```

*(Na máquina local atual do laboratório, os `18` CSVs já residem em `data/kw-04/raw/`.)*

### 1.3 Reconstrução determinística dos painéis e baselines (`offline`)

Todos os scripts operam a partir dos snapshots já coletados em `data/kw-04/raw/` e `data/kw-05/raw/`, sem tráfego de rede:

```bash
# 1. Reconstruir derivados diagnósticos da KW-04
PYTHONDONTWRITEBYTECODE=1 projects/kw-04/.venv/bin/python projects/kw-04/scripts/run_diagnostics.py

# 2. Reconstruir Painel Gold 8x9 (72), recorte 7x9 (63) e série mensal de Belém (66)
PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/python projects/kw-05/scripts/build_gold_panel.py

# 3. Reexecutar baselines estatísticos (SIR 2022, NB/Quasi-Poisson 2017-2022, Expanding/Rolling Belém)
PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/python projects/kw-05/scripts/run_statistical_baselines.py
```

### 1.4 Hashes `SHA-256` determinísticos esperados (`Validado`)

| Artefato gerado por `build_gold_panel.py` | Linhas | `SHA-256` esperado |
| :--- | :---: | :--- |
| [iara_gold_panel_rmb_8x9.csv](../../data/kw-05/processed/iara_gold_panel_rmb_8x9.csv) | `72` | `f985241e82680a1874ff7d73ff01838dc3a74858b2734b3272387b36e1f60a81` |
| [iara_gold_panel_rmb_7x9_pre2023.csv](../../data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv) | `63` | `4fda6db7012fee2615076e85098c37215a9f32e2deae9aca64f0ecf9506fd3ce` |
| [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv) | `66` | `646c65d03ccf896a91c2836876e4f3fe23e52222d464dbb1b568808c370e254c` |

*(Observação: [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json) atualiza o campo `generated_at` a cada execução, mantendo idênticos todos os campos numéricos estatísticos.)*

---

## 2. Testes, Evals e critérios de validação (Tópico 12)

Sempre execute as suítes com `PYTHONDONTWRITEBYTECODE=1` e `-p no:cacheprovider` para evitar geração de `__pycache__` e `.pytest_cache`:

```bash
# Suíte de integridade KW-04 (12 testes; espera 12 passed)
PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py

# Suíte de Evals e anti-vazamento KW-05 (10 testes; espera 10 passed)
PYTHONDONTWRITEBYTECODE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-05/tests/test_kw05_evals.py

# Cenário de clone limpo simulado KW-04 (espera 11 passed, 1 skipped)
PYTHONDONTWRITEBYTECODE=1 KW04_SIMULATE_CLEAN_CLONE=1 projects/kw-05/.venv/bin/pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py
```

### Cobertura exata e limites dos testes automatizados

| Suíte | O que valida de forma independente (`Validado`) | O que fica fora do alcance automático (`Limitação`) |
| :--- | :--- | :--- |
| [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) (`12` casos) | Ausência de IARA legado, manifestos `24+18` com `SHA-256`, `.gitignore`, recomputação epidemiológica integral, fórmulas PDF do SINISA, preservação byte a byte dos 11 arquivos KW-01..KW-03 + commits ancestrais + privacidade/whitespace | Não valida novas fontes externas na internet durante execução offline; assume integridade das respostas oficiais já coletadas |
| [test_kw05_evals.py](../../projects/kw-05/tests/test_kw05_evals.py) (`10` casos) | Determinismo `SHA-256` da reconstrução Gold, bloqueio `SNIS+SINISA`, nulidade `IBGE 2023`, `lt5 + ge5 == total`, gate INMET `>= 80%`, `max(train_t) < test_t`, proibição de `XGBoost`/`RandomForest`/`SHAP`, hashes `9` artefatos KW-05, links relativos em `*/kw-05/` e higiene (`LF`, sem dados pessoais) | Não audita causalidade substantiva (que permanece vetada metodologicamente) nem valida links fora das pastas `kw-05` (os links da `docs/kw-06/` são verificados separadamente) |
