# Governança e Contratos de Dados — IARA Data Hub (PD-04)

> **Princípio de Governança (PD-04 §3-D):** Contratos explícitos impedem que a camada de apresentação ou API converta lacunas estruturais, anos parciais ou limitações ecológicas em números aparentemente precisos e comparáveis. Classificação: **`Documentado`** (alicerçado nos schemas `Validado` da `KW-08.6`).

---

## 1. Contratos de Dados por Domínio (`5` Domínios)

| Domínio | Dataset(s) Canônico(s) Público(s) | Chave Primária | Unidade e Semântica Obrigatória | Regras Estritas de Integridade |
| :--- | :--- | :--- | :--- | :--- |
| **1. Território & Demografia** | `iara_panel_v2_rmb_2017_2026.csv`, `rmb_territorio_reconciliacao.csv`, `kw08_2_municipal_analytical_matrix_wide.csv` | `(cod_ibge_7, ano)` ou `cod_ibge_7` | Município (`IBGE 7` e `6` dígitos biunívocos `c6 == c7[:6]`); população em habitantes (`IBGE`). | `IBGE 2023` obrigatoriamente `null` (`AUSENTE_IBGE_2023` — **nunca interpolar**); registrar `vigencia_legal_inicio = 2023` em `Barcarena (1501303)` (`7` pré-2023 vs `8` desde `2023`). |
| **2. Saúde (`SIH/AIH`)** | `iara_panel_v2_*`, `kw08_5_sih_epi_characterization_public.csv`, `kw08_5_sih_cid10_subgroups_public.csv`, `kw08_5_sih_rd_reconciliation_bridge_public.csv` | `(cod_ibge_7, ano)` ou `(periodo, estrato)` | **`AIH aprovada SUS`** (`!= pessoa única`, `!= incidência`); `MORTE == 1` = óbito intra-hospitalar (`!= letalidade`); `VAL_TOT` = repasse SIH (`!= custo econômico total`). | Separar `MUNIC_RES` (`2.248`) de `MUNIC_MOV` (`2.425 = 2.248 + 177`); marcar `ano_incompleto = True` em `2026*` (`9m`); preservar zeros reais em `AIH_MOV` (`20` células na matriz `long`/`wide`) e `DIAS_PERM == 0` (`46`/`59`); aplicar `SDC k >= 5`; sinalizar `A09` inespecífico. |
| **3. Saneamento (`Censo/SNIS/SINISA`)** | `iara_panel_v2_*`, `sinisa_2024_rmb_consolidado.csv`, `kw08_1_snis_sinisa_comparability_matrix.csv`, `kw08_3_territorial_vulnerability_matrix.csv` | `(cod_ibge_7, ano, sistema_fonte)` | Cobertura em `%` (domiciliar no `Censo 2022` `8/8`; institucional nos prestadores `SNIS`/`SINISA`). | **Proibido concatenar `SNIS (IN056)` e `SINISA (IES0001)`** (`nao_equivalente`); marcar `SINISA 2025–2026` como `ausencia_estrutural`; nos `3` mun. com `GM 2024 = Não` (`Benevides`, `Santa Bárbara`, `Santa Izabel`), `IES0001 = null` com `status = ESGOTO_AUSENTE` (**nunca `0%`**). |
| **4. Clima & Hidrologia** | `climate_completeness_a201_a202.csv`, `inmet_pa_rmb_cobertura_distancias.csv`, `ana_availability_probe.json` | `(codigo_estacao, ano)` | Precipitação em `mm`; completude horária em `%` (corte mínimo `>= 80%`); temperatura em `°C`. | Apenas `A201` (Belém) e `A202` (Castanhal) são locais (`63,12%` pop.); os outros `6` municípios carregam `tem_estacao_local = false` (**proibida extrapolação**); `2022-06` e `2025-12` (`A201`) excluídos (`< 80%`); `A201/2020` preserva flag de anomalia térmica (`< 15 °C`); `ANA/SNIRH` marcado `indisponivel_externo (Exercitado)`. |
| **5. Modelagem & Evidências** | `kw08_2_belem_lag_robustness_comparison.csv`, `kw08_4_nb2_stability_diagnostics.csv`, `kw08_2_sanitation_sensitivity_loo.csv`, `kw08_3_prioritization_scenarios.csv`, `kw08_3_evidence_review_separated.csv` | `(modelo_id, janela, lag)` ou `(cenario_id, cod_ibge_7)` | `IRR` por `+100 mm`, `Spearman rho`, `IC95%`, `p_Holm`, `Cook D`, `Ljung-Box`, escore `[0,1]`. | Obrigatório retornar **todos os `4` lags (`0..3`) juntos**; expor `Ljung-Box lag 12` junto a `lag 6`; classificar `NB2` Belém e `LOO n=8` como `inconclusivo` (jamais preditivo/causal); impedir ranking único em `Cenários A–D` (`M2`); separar `integridade_de_dados` de `evidencia_epidemiologica`. |

---

## 2. Granularidade, Linhagem, Zeros Reais vs. Ausências e Versionamento

1. **Chaves e alerta de não independência:** a tabela [kw08_1_municipal_scientific_matrix.csv](../../data/kw-08/processed/kw08_1_municipal_scientific_matrix.csv) (`640` linhas long = `8 × 10 × 8`) e sua derivada wide (`80 × 31`) representam medidas repetidas longitudinais (`duplicate_composite_keys = 0`). Toda consulta em `M7` e metadado contratual inclui explicitamente `independent_observations_warning`.
2. **Tipificação obrigatória de ausência vs zero real:** em contratos JSON da API/Bundle, toda célula numérica segue o padrão estruturado `{ "value": number | null, "state": "VALID" | "ZERO_REAL" | "MISSING_STRUCTURAL" | "MISSING_DECLARATION_NEG" | "MISSING_NO_STATION" | "MISSING_COLLECTION_FAIL" | "PARTIAL_PERIOD" | "EXTERNAL_UNAVAILABLE" | "SUPPRESSED_SDC" }`. Assim:
   - Zeros observados (`21` células na matriz + `46`/`59` `DIAS_PERM == 0`) carregam `value: 0, state: "ZERO_REAL"`;
   - `IBGE 2023` carrega `value: null, state: "MISSING_STRUCTURAL"`;
   - `IES0001` nos `3` municípios `GM 2024 = Não` carrega `value: null, state: "MISSING_DECLARATION_NEG"`.
3. **Linhagem e versionamento de datasets:** cada dataset público carrega `source_id`, `manifest_sha256`, `pipeline_version` (`kw08.6` / SemVer do bundle), `reference_date` e `extraction_period`, permitindo rastrear até o artefato original catalogado em [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json).

---

## 3. Schema Formal da Ficha Universal de Transparência (`11` Campos)

Todo endpoint/arquivo JSON consumido pelos `8` módulos inclui obrigatoriamente o objeto `transparency_card` implementando `RF-TR-01..11`:

```json
{
  "transparency_card": {
    "fonte": "string (orgao, sistema e source_id no manifesto)",
    "periodo": "string (ex: 2025 completo 12m | 2026* parcial Jan-Set 9m)",
    "territorio": "string (abrangencia IBGE e regra MUNIC_RES vs MUNIC_MOV)",
    "unidade": "string (ex: AIH aprovada SUS != pessoa unica)",
    "denominador": "string | null (base populacional/assistencial ou N/A)",
    "formula": "string (expressao matematica, pesos ou especificacao estatistica)",
    "cobertura": "string (completude espacial/temporal real, ex: 2/8 estacoes = 63,12% pop.)",
    "dados_ausentes": "string (categorias da taxonomia presentes no recorte)",
    "transformacoes": "string (filtros, maturacao >=3m, reagrupamentos SDC k>=5)",
    "versao": "string (versao do release + sha256 resumido do artefato)",
    "limitacoes": ["string (proibicoes inferenciais e ressalvas obrigatorias)"],
    "epistemic_level": "Validado | Exercitado | Documentado | Disponivel",
    "evidence_nature": "integridade_de_dados | descricao_estrutural | evidencia_epidemiologica | lacuna_externa",
    "m7_audit_anchor": "string (deep-link para TELA-M7)",
    "m8_protocol_anchor": "string (deep-link para TELA-M8 / glossario)"
  }
}
```

---

## 4. Validações Automáticas de Qualidade (*Quality Gates*)

Antes de emitir qualquer bundle público, o validador programático do `iara-hub` (expandindo `projects/kw-04/tests`, `kw-05/tests`, `kw-07/tests` e `kw-08/tests`) executa estas asserções bloqueantes:
1. **Unicidade & Biunivocidade:** `8` códigos `cod_ibge_7` únicos, `c6 == c7[:6]`, zero chaves duplicadas em `(cod_ibge_7, ano)`.
2. **Guardrails Históricos:** `IBGE 2023 == null`; `2026*` com `ano_incompleto == true`; `IN056` nulo pós-2022 e `IES0001` nulo em `1501501`/`1506351`/`1506500` em `2024`.
3. **Preservação de Zeros Reais:** confirmar contagem exata de zeros explícitos sem coerção para `NaN`/`null`.
4. **Completude do Contrato de `11` Campos:** falha se qualquer bloco público publicado tiver campo obrigatório vazio ou omitir `limitacoes`.
5. **Integridade de Manifesto:** `100%` dos arquivos do bundle batem `bytes` e `SHA-256` contra o manifesto gerado.
