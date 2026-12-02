# Guia de Arquitetura, Pipeline e Operação — IARA Data Hub (KW-06)

Este guia descreve a arquitetura lógica, o fluxo de dados, os contratos operacionais de ingestão/processamento e os procedimentos de manutenção contínua do IARA Data Hub (`Tópicos 3, 6 e 13`).

---

## 1. Arquitetura lógica e fluxo de dados (Tópico 3)

O projeto adota arquitetura modular isolada por missão (`projects/kw-04/` para diagnóstico exploratório e Política Híbrida; `projects/kw-05/` para reconstrução Gold, baselines estatísticos e Evals), mantendo separação estrita entre dados brutos auditáveis, derivados reproduzíveis, código executável e evidências de avaliação:

```mermaid
flowchart LR
    A["APIs e Portais Oficiais\n(IBGE, DATASUS, ANS, SNIS, SINISA, INMET)"] -->|"HTTP Range / GET / POST\n(< 50 MiB RAM em stdlib)"| B["Camada Raw Auditada\ndata/kw-04/raw/ + data/kw-05/raw/"]
    B -->|"Política Híbrida Opção C\n(18 CSVs INMET fora do Git; 29 brutos em raw/ e 33 catalogados nos manifestos)"| C["Scripts de Processamento Determinístico\nrun_diagnostics.py | build_gold_panel.py"]
    C -->|"CSV UTF-8 LF + Manifestos JSON"| D["Camada Derived & Gold\ndata/kw-04/derived/ + data/kw-05/processed/"]
    D -->|"Sem mistura SNIS/SINISA\nSem imputação IBGE 2023\nSem vazamento temporal"| E["Baselines Estatísticos\nrun_statistical_baselines.py -> baseline_results_summary.json"]
    B --> F["Suítes de Evals e Regressão\ntest_kw04_integrity.py (12) + test_kw05_evals.py (10)"]
    D --> F
    E --> F
```

### Restrições arquiteturais preservadas (`ADR-0001` e `Política Híbrida Opção C`)

- **Isolamento de dependências via `uv`:** o Python global do sistema (`3.13.18`) não é alterado. Os projetos utilizam `.venv/` locais (`CPython 3.11.15`), ignorados via `.gitignore` ([projects/kw-04/pyproject.toml](../../projects/kw-04/pyproject.toml) e [projects/kw-05/pyproject.toml](../../projects/kw-05/pyproject.toml)).
- **Contenção de memória e tráfego:** em vez de baixar `920,46 MB` (`877,82 MiB`) de ZIPs anuais do INMET ou ~`5.570` municípios nos ZIPs de `SNIS`/`SINISA`, a coleta consulta o cabeçalho EOCD e o Diretório Central dos arquivos ZIP via requisições HTTP `Range`, extraindo e filtrando em memória apenas as estações `A201`/`A202` e os `8` códigos IBGE da RMB.
- **Política Híbrida (Opção C):** definida e validada na KW-04 ([ingestion-architecture.md](../../projects/kw-04/ingestion-architecture.md)), versiona diretamente no Git todos os snapshots leves e metadados (`24` arquivos na KW-04 somando `2.073.954 B`, além dos `9` arquivos de proveniência/dados brutos da KW-05 somando `54.327 B`) e exclui via `.gitignore` os `18` CSVs horários brutos do INMET (`14.259.129 B` / `13,60 MiB`), que permanecem reidratáveis por demanda via `--rehydrate-inmet` com verificação `SHA-256`.

---

## 2. Pipeline completo: ingestão, painéis e baselines (Tópico 6)

### Etapa A — Coleta diagnóstica e reidratação climática (`KW-04`)

- Script: [collect_official_samples.py](../../projects/kw-04/scripts/collect_official_samples.py) (`Validado` na KW-04).
- Responsabilidades: consultar IBGE (`00601`, `SIDRA 6579`, `4714`, `9514`, `6805`), DATASUS TabNet (`nrpa.def`, `nipa.def` com conversão `ISO-8859-1 -> UTF-8` e filtros para `8` municípios e `CID-10 A00–A09`), catálogos INMET `PA`, `18` CSVs horários `A201`/`A202` (`2017–2025`), glossários PDF do SINISA e sonda do catálogo SNIS/SINISA.
- Saídas diagnósticas associadas: [run_diagnostics.py](../../projects/kw-04/scripts/run_diagnostics.py) produz os 4 derivados em `data/kw-04/derived/` (`rmb_territorio_reconciliacao.csv`, `climate_completeness_a201_a202.csv`, `epi_a00_a09_diagnostics.csv`, `quality_metrics_summary.json`).

### Etapa B — Aquisição complementar controlada para séries e covariáveis (`KW-05`)

- Script: [collect_kw05_sources.py](../../projects/kw-05/scripts/collect_kw05_sources.py) (`Validado` na KW-05).
- Responsabilidades:
  1. Extrair em memória `SINISA Água 2023` e `SINISA Esgoto 2023` (planilhas `Base Municipal`) apenas para os `8` municípios RMB (`sinisa_agua_2023_rmb.json`, `sinisa_esgoto_2023_rmb.json`), além de sondar ausência de `2024`/`2025` em [sinisa_2024_availability_probe.json](../../sources/kw-05/sinisa_2024_availability_probe.json).
  2. Extrair em memória planilhas `SNIS AE 2017–2022` (COSANPA, LPU e Pesquisa Simplificada de `2017`; planilhas `2018–2022`) apenas para a RMB (`snis_ae_2017_2022_rmb.json`).
  3. Consultar `FTP` IBGE (`Estimativas_2024`, `Estimativas_2025`, ausência de `Estimativas_2022`/`2023` e `Retroprojecao 2010–2022`) e `SIDRA 6579` gravando [ibge_demography_probe.json](../../sources/kw-05/ibge_demography_probe.json).
  4. Coletar `SIDRA 9543` (alfabetização 15+ anos, Censo `2022`) e `SIDRA 10295` (renda per capita média/mediana, Censo `2022`).
  5. Coletar taxa de cobertura médica `ANS TabNet` (`dez/2017–dez/2025`) e internações anuais `DATASUS nrpa.def < 5 anos` (`2017–2025`) para a RMB.
  6. Atualizar [ingestion-log.json](../../sources/kw-05/ingestion-log.json) e [metadata-manifest.json](../../sources/kw-05/metadata-manifest.json).

### Etapa C — Reconstrução determinística do Painel Gold e série mensal (`KW-05`)

- Script: [build_gold_panel.py](../../projects/kw-05/scripts/build_gold_panel.py) (`Validado` por reexecução com `SHA-256` idêntico bit a bit).
- Entradas: snapshots somente leitura de `data/kw-04/raw/` + `data/kw-05/raw/`.
- Regras rígidas codificadas:
  - Marcação explícita `painel_proveniencia = RECONSTRUCAO_OFICIAL_AUDITAVEL_KW05` e `arquivo_historico_original_presente = False`.
  - Barcarena (`1501303`) marcada com `in_rmb_vigente_ano = False` para `2017–2022` e `True` em `2023+`, mantendo `in_historico_7_pre2023 = False`.
  - População `2023` estritamente nula em `pop_ibge` (`pop_regime = AUSENTE_IBGE_2023`), preservando `DFE0001` apenas em coluna auxiliar `pop_sinisa_dfe0001_ref`.
  - Separação de `snis_in*` (`<= 2022`) e `sinisa_*` (`2023`) sem mesclar `IN056` com `IES0001`.
  - Gate climático INMET `>= 80%` na completude de precipitação horária e remoção de anomalias térmicas `< 15 °C`, sem extrapolação para os 6 municípios sem estação (`estacao_inmet = Nenhuma`).
- Saídas determinísticas:
  - [iara_gold_panel_rmb_8x9.csv](../../data/kw-05/processed/iara_gold_panel_rmb_8x9.csv) (`72` linhas × `58` colunas).
  - [iara_gold_panel_rmb_7x9_pre2023.csv](../../data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv) (`63` linhas × `58` colunas).
  - [belem_monthly_modeling_series.csv](../../data/kw-05/processed/belem_monthly_modeling_series.csv) (`66` linhas × `15` colunas, `2021-01..2026-06`).

### Etapa D — Modelagem de baseline e validação temporal (`KW-05`)

- Script: [run_statistical_baselines.py](../../projects/kw-05/scripts/run_statistical_baselines.py) (`Validado` sem avisos de rank/convergência).
- Gera [baseline_results_summary.json](../../data/kw-05/processed/baseline_results_summary.json) contendo descritivos, padronização indireta `SIR` (`2022`), correlações Spearman `M = 8`, modelos de contagem `2017–2022` (`Poisson`, `Quasi-Poisson`, `Binomial Negativa MLE`) e validação estritamente fora da amostra (`Expanding 36m`, `Rolling-24 36m` e `Expanding 42m`) em Belém.

---

## 3. Guia operacional para manutenção e atualização (Tópico 13)

Ao incorporar novas competências temporais em futuras missões:

1. **Nunca sobrescrever evidências passadas:** manter os registros em `evaluations/kw-01..05/` e os testes de regressão KW-04/KW-05 intactos (`AGENTS.md` §2.5).
2. **Reidratação limpa do INMET:** em clones limpos sem os `18` CSVs ignorados, executar `projects/kw-04/.venv/bin/python projects/kw-04/scripts/collect_official_samples.py --rehydrate-inmet` antes de rodar `build_gold_panel.py`.
3. **Inclusão de novo ano (`2026`+):**
   - Atualizar primeiro as sondas (`SINISA`, `IBGE`) antes de expandir a janela do painel; se um indicador seguir ausente oficialmente, adicionar registro explícito de ausência e preservar `NaN`.
   - Para `DATASUS SIH`, respeitar o corte de defasagem mínima observada na KW-04 (~`3` a `6` meses entre competência de atendimento e consolidação) sinalizando meses recentes com flag provisória.
   - Antes de qualquer modelagem com novo ano do SINISA (`2024+`), auditar se houve mudança conceitual equivalente à ruptura `IN056 -> IES0001` e se `IAG2013` corrigiu os artefatos de `~99,98%`.
4. **Portão pré-commit obrigatório:** executar as suítes `pytest` com `PYTHONDONTWRITEBYTECODE=1` e `-p no:cacheprovider`, rodar `git diff --check`, confirmar ausência de dados pessoais/caminhos absolutos e realizar `git add -- <arquivos>` nominalmente.
