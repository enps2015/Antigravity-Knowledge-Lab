# Auditoria de Qualidade e Testes Reproduzíveis — Missão KW-04

Este registro consolida os resultados objetivos dos testes automatizados executados no ambiente isolado `uv` (`projects/kw-04/`) via `uv run --project projects/kw-04 pytest -p no:cacheprovider -v projects/kw-04/tests/test_kw04_integrity.py`, validando independentemente a Política Híbrida (Opção C), integridade de arquivos, metadados, chaves, consistência temporal/territorial, recomputação de métricas e conformidade de privacidade/escopo nos cenários **local completo (`12 passed`)** e **clone limpo simulado sem INMET (`11 passed, 1 skipped`)**.

---

## 1. Execução da Suíte Expandida `test_kw04_integrity.py` (`12` testes)

| Teste (`pytest`) | Domínio auditado | Cenário Local (`18/18` INMET) | Cenário Clone Limpo (`0/18` INMET) | Evidência verificada diretamente nos arquivos brutos |
| :--- | :--- | :---: | :---: | :--- |
| `test_iara_not_fabricated` | Não fabricação do dataset ausente | **PASS** | **PASS** | `data/iara/iara_municipios_rmb.csv` inexistente em `<workspace-root>`. |
| `test_manifest_hybrid_policy_and_versioned_sha256` | Política Híbrida e `24` versionáveis | **PASS** | **PASS** | `42` catalogados (`24` versionáveis conferidos byte-a-byte/`SHA-256` + `18` INMET com metadados completos de reidratação); sondas movidas para `sources/kw-04/`. |
| `test_gitignore_hybrid_policy_enforced` | Regra `.gitignore` Opção C | **PASS** | **PASS** | `git check-ignore` confirma `18/18` INMET ignorados (`exit 0`) e `24/24` versionáveis elegíveis (`exit 1`). |
| `test_derived_files_json_csv_and_schema` | Derivados, JSON/CSV, `M1`/`M2`/`m8` | **PASS** | **PASS** | Valida `4` derivados, `ano_processamento_2024` (`1.627` vs `1.795`, `-168`), `66` meses consolidados vs `68` sensibilidade, e bloco `16` h `T < 15 °C` (`26,958` vs `26,995 °C`). |
| `test_markdown_utf8_and_relative_links` | Encoding UTF-8 e links relativos | **PASS** | **PASS** | Todos os `.md` do repositório em UTF-8 e links relativos internos (`>= 50`) resolvidos sem quebras. |
| `test_ingestion_log_network_vs_cache_and_agencies` | Rede vs. cache e agências PDF | **PASS** | **PASS** | `network_bytes_downloaded = 5.559.563 B`, `cached_bytes_read = 1.863.740 B`, `total_payload_bytes = 7.423.303 B`, `agency` correta nos 5 PDFs e `2016` (`443`) em `nipa`. |
| `test_territorial_keys_and_bijection` | Chaves, RMB e cobertura espacial | **PASS** | **PASS** | `8` códigos IBGE (`00601`), bijeção `6/7` dígitos, `7` pré-2023 vs. Barcarena (`2023`) e `874.886 / 2.370.545` = `36,91%` sem INMET. |
| `test_epidemiological_recomputation_full` | Recomputação epidemiológica integral | **PASS** | **PASS** | `30.280`, `28.982`, `A09 = 69,95%`, `nrpa` vs `nipa` (`28.982` vs `29.556`), `Var/Mean` anual/mensal (`66` meses), atraso `2023/Dez` (`46,34%`), queda `2026/Ago->Set` (`-54,42%`), `1.627` vs `1.795` (`21` zeros, `45` `<5`). |
| `test_sinisa_official_pdf_agua_and_esgoto_pairings` | Fórmulas SINISA Água e Esgoto | **PASS** | **PASS** | Pareamento na mesma entrada em **ambos os PDFs** (`IAG0001/IN055`, `IAG0002/IN023`, `IAG2013/IN049`, `IES0001/IN056`, `IES2003/IN046`, `IES2004/IN016`) e ausência de `IES1008`/`IES1009`. |
| `test_privacy_whitespace_eof_and_kw01_to_03_preservation` | Privacidade, EOF e KW-01..03 | **PASS** | **PASS** | Varredura com regex genérica de e-mail em `.md`, `.py`, `.json`, `.toml`, `.lock` e `.csv` não-INMET; `0` trailing whitespace; EOF `\n`; apenas `.gitignore` e `README.md` modificados; `0` staged. |
| `test_clean_clone_offline_behavior` | Simulação clone limpo e fail-fast | **PASS** | **PASS** | Confirma aprovação com `24` versionáveis apenas e falha explícita (`AssertionError`) ao corromper arquivo versionado. |
| `test_inmet_local_csvs_integrity_and_anomalies_when_present` | Integridade INMET condicional | **PASS** | **SKIPPED** *(esperado)* | Quando `18/18` INMET em disco: valida `18` SHA-256, `157.776` linhas, completude `A202`, coordenadas `A201`/`A202`, `L1682` (`10,2 mm`, `-2,3 °C`, umid `""`), `L1691` (`,2 mm`, `-5 °C`, umid `""`), `16` h `< 15 °C`. Falha se conjunto parcial (`1..17`). |

---

## 2. Reclassificação Epistêmica Obtida pelos Testes Independentes

| Item / Artefato | Nível antes dos testes | Nível pós-`pytest` | Base independente |
| :--- | :---: | :---: | :--- |
| Regras de integridade `data/kw-04/raw/`, `derived/`, `sources/kw-04/` e o subconjunto de métricas quantitativas recomputadas | `Exercitado` | **`Validado`** | Asserções criptográficas (`SHA-256`) e recomputação independente em [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) *(auditoria da prosa consolidada na revisão adversarial em [red-team-and-evaluation.md](red-team-and-evaluation.md))*. |
| Coleta inicial em rede (em ambiente remoto vivo) | `Exercitado` | **`Exercitado`** | Testes `pytest` verificam localmente os snapshots preservados sem reexecutar requisições HTTP externas. |
| Séries tabulares `SNIS 2017–2022` e `SINISA 2023+` por município | `Documentado` | **`Documentado`** | Fórmulas oficiais validadas nos PDFs; extração numérica municipal reservada para a KW-05. |
