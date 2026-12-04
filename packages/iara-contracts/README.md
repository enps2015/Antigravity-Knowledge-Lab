# Contratos Públicos do IARA Data Hub (`packages/iara-contracts`)

Este pacote define os **contratos JSON versionados** compartilhados entre o gerador de releases do laboratório local (`projects/kw-07/iara_hub/release/`) e a aplicação Web (`apps/web/`).

## 1. Schemas Definidos (`1.0.0`)

| Arquivo | Módulo / Papel | Regras Críticas Validadas |
| :--- | :--- | :--- |
| [transparency-card.schema.json](schemas/transparency-card.schema.json) | Ficha Universal (`11` campos) | Exige `fonte`, `periodo`, `territorio`, `unidade`, `denominador`, `formula`, `cobertura`, `dados_ausentes`, `transformacoes`, `versao`, `limitacoes`, `epistemic_level`, `evidence_nature` |
| [envelope.schema.json](schemas/envelope.schema.json) | Envelope comum | Valida `contract_version`, `release_id`, `module`, `state_flags` (`sdc_threshold_k >= 5`, `has_partial_period`) e `transparency_card` |
| [overview.schema.json](schemas/overview.schema.json) | `M1` Visão Geral | Exige `8` municípios, `10` anos, contraste editorial dual e status `ANA` |
| [territorial.schema.json](schemas/territorial.schema.json) | `M2` Inteligência Territorial | Exige os `4` cenários `A–D` juntos, aviso anti-ranking único e `3` municípios excluídos em `SINISA 2024` |
| [health.schema.json](schemas/health.schema.json) | `M3` Saúde (`SIH-RD`/`TABNET`) | Separa `MUNIC_RES` vs `MUNIC_MOV`, exige ponte `2.425 = 2.248 + 177`, subgrupos CID-10 sob `SDC k >= 5`, lag `DT_INTER` e guardrails |
| [sanitation.schema.json](schemas/sanitation.schema.json) | `M4` Saneamento (`Censo/SNIS/SINISA`) | Separa fisicamente regimes `SNIS | SINISA`, preserva `3` `GM 2024 = Não`, tabela De-Para ACERTAR e ausência explícita de investimentos |
| [climate.schema.json](schemas/climate.schema.json) | `M5` Clima (`INMET`/`ANA`) | Restringe dados locais às estações `A201`/`A202`, bloqueia extrapolação nos `6/8` `MISSING_NO_STATION` e registra `ANA` indisponível |
| [laboratory.schema.json](schemas/laboratory.schema.json) | `M6` Laboratório Científico | Exige `9` campos científicos separados, `8` registros dos `4` lags + Holm-Bonferroni (`58m`/`64m`), `24` modelos explicativos `NB2`, grade `72` `NB2` (`Ljung-Box lag 12`, `Cook D 0,9326`) e `111` exclusões `LOO` + potência `22,1%` |
| [quality.schema.json](schemas/quality.schema.json) | `M7` Dados & Qualidade | Exige matriz `80` linhas (`8×10`), taxonomia de ausências vs zeros reais, resumo `SDC` e bloqueio de links `Option C` |
| [evidence.schema.json](schemas/evidence.schema.json) | `M8` Evidências & Métodos | Separa rigorosamente integridade de dados vs evidência epidemiológica, exige exatamente `4` protocolos `A..D`, glossário `>= 15` termos e gerador de citações sem invenção |

## 2. Contrato Tipado `{ value, state }`

Para impedir que a camada visual converta lacunas científicas em zeros ou séries contínuas, toda célula métrica tipada utiliza:

```json
{
  "value": null,
  "state": "MISSING_STRUCTURAL"
}
```

Estados autorizados no contrato: `VALID`, `ZERO_REAL`, `MISSING_STRUCTURAL`, `MISSING_DECLARATION_NEG`, `MISSING_NO_STATION`, `MISSING_COLLECTION_FAIL`, `PARTIAL_PERIOD`, `EXTERNAL_UNAVAILABLE`, `SUPPRESSED_SDC`.

## 3. Processo Determinístico de Release

1. `bundle_builder.py` lê exclusivamente artefatos públicos versionados de `KW-04` e `KW-08.6` (sem ler arquivos `Option C`).
2. Constrói `overview.json`, `territorial.json`, `quality.json`, `rmb-8mun.topojson` e `public-manifest.json` em diretório temporário com JSON determinístico (`sort_keys=True`, `LF` e sem timestamp mutável).
3. `sdc_gate.py` executa as **`4` barreiras** em modo *fail-closed* sobre a árvore candidata.
4. Somente com `status == "APPROVED"` os arquivos são promovidos atomicamente para `apps/web/public/data/v1/{release_id}/` e referenciados em `latest-release.json`.
