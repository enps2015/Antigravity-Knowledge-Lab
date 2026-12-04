# Arquitetura de Aplicação, Serviços Analíticos e API — IARA Data Hub (PD-04)

> **Escopo (Frentes E & F):** Especifica como cada um dos **`8` módulos (`M1..M8`)** consome os contratos de dados, como os componentes reutilizáveis implementam o `Design System v1` e como a arquitetura mantém estritamente separados **cálculo**, **apresentação** e **interpretação**, **sem implementar modelos preditivos**. Classificação: **`Documentado`**.

---

## 1. Separação Arquitetural: Cálculo ≠ Apresentação ≠ Interpretação

| Camada Funcional | Onde Executa | Responsabilidade Estrita | O que é Proibido |
| :--- | :--- | :--- | :--- |
| **1. Cálculo Analítico** | **Exclusivo no Lab Local** (`iara-hub`, `Python`/`DuckDB`/`statsmodels`) | Decodificação `.dbc`, harmonização `v2`, regressões `NB2-HAC`/`GLSAR(2)`, `Holm-Bonferroni`, `Cook D`, `LOO` e cálculo dos cenários `A–D`. | Executar modelagem estatística ad-hoc ou inferência preditiva dinâmica no navegador Web. |
| **2. Apresentação (`UI`)** | **Aplicação Web (`React + Vite` + `Apache ECharts SVG` + `TopoJSON`)** | Renderizar valores tipados, `state_flags` (`EST-01..10`), hachuras `decal`, `tabular-nums`, alternância `Editorial/Analítica` e `WCAG 2.1 AA`. | Transformar `null` em `0`, suavizar quebras `SNIS \| SINISA` ou omitir barras `IC95%`. |
| **3. Interpretação & Transparência** | **Contratos Versionados em JSON/Markdown** (`transparency_card` + `M8`) | Fornecer os `11` campos metodológicos, textos editoriais `"O que mostra / não afirma"`, selos epistêmicos e protocolo dos `4` desenhos. | Gerar interpretações dinâmicas não auditadas (ex.: texto livre por IA sem base rastreável). |

---

## 2. Mapeamento de Consumo dos Oito Módulos (`M1` a `M8`)

No MVP (`ADR-002`), os recursos contratuais abaixo são servidos como arquivos JSON/TopoJSON estáticos versionados sob `/data/v1/{release_id}/`. Na Fase 2/3, os mesmos contratos podem ser servidos via endpoints *read-only* `FastAPI` (`/api/v1/...`) mantendo exatamente os mesmos payloads.

| Módulo | Recursos Contratuais Consumidos | Componentes Principais Reutilizados (`COMP-*`) | Regras de Incerteza, Cache & Traceability |
| :--- | :--- | :--- | :--- |
| **`M1` Visão Geral** | `overview.json` (resumo RMB + `iara_panel_v2`), `coverage-summary.json`, `rmb-8mun.topojson` | `COMP-01..05`, `COMP-08`, `COMP-09`, `COMP-10`, `COMP-17` | Recalcula KPIs localmente sobre o resumo de `8` municípios sem nova requisição; `2026*` sempre isolado com `state = PARTIAL_PERIOD`. |
| **`M2` Inteligência Territorial** | `territorial-scenarios.json` (`kw08_3`), `territorial-sensitivity.json` (`kw08_4`), `rmb-8mun.topojson` | `COMP-04`, `COMP-05`, `COMP-11`, `COMP-12`, `COMP-13`, `COMP-14`, `COMP-16`, `COMP-17` | O payload entrega os **`4` cenários (`A–D`) acoplados** no mesmo envelope; em `SINISA 2024 (n=5)`, retorna explicitamente `EXCLUIDO_IES0001_AUSENTE`. |
| **`M3` Saúde** | `health-panel.json` (`iara_panel_v2`), `health-sih-public.json` (`kw08_5_sih_*_public`), `health-bridge-public.json` (`2.425 = 2.248 + 177`) | `COMP-04`, `COMP-07`, `COMP-10`, `COMP-11`, `COMP-12`, `COMP-14`, `COMP-15`, `COMP-16`, `COMP-17` | Exclusivamente agregados `SDC k >= 5`; bloqueia cálculo de variação `%` bruta `2026* (9m)` vs `2025 (12m)`; `DIAS_PERM == 0` marcado `ZERO_REAL`. |
| **`M4` Saneamento** | `sanitation-regimes.json` (`Censo 22`, `SNIS`, `SINISA 24`), `sanitation-acertar.json` | `COMP-04`, `COMP-07`, `COMP-10`, `COMP-11`, `COMP-12` (divisor de regime), `COMP-14`, `COMP-15` | Separa arrays `snis_2017_2022` e `sinisa_2023_2024`; `Benevides`/`Sta Bárbara`/`Sta Izabel` carregam `MISSING_DECLARATION_NEG` com atalho para `Censo 2022`. |
| **`M5` Clima** | `climate-stations.json` (`A201`, `A202`, `A213`, `A227`, `A236`), `climate-completeness.json`, `ana-status.json` (`401/404/500`), `rmb-8mun.topojson` | `COMP-04`, `COMP-05`, `COMP-11`, `COMP-12`, `COMP-13`, `COMP-15`, `COMP-17` | Para `6/8` municípios sem estação local, contrato retorna `has_local_station: false` (`EST-07`) + distâncias de referência; `ANA` retorna `EXTERNAL_UNAVAILABLE`. |
| **`M6` Laboratório Científico** | `lab-belem-lags.json` (`58m`/`64m`, `4` lags + `Holm`), `lab-nb2-72.json` (`Cook D`, `Ljung-Box`), `lab-sanitation-loo.json` (`n=8`/`n=5`) | `COMP-04`, `COMP-05`, `COMP-06` (aviso escopo Belém), `COMP-10`, `COMP-11`, `COMP-12`, `COMP-14`, `COMP-15`, `COMP-17` | Payload de `4` lags nunca pode ser filtrado para ocultar `3` lags; resposta sempre inclui `ljung_box_lag6` **e** `ljung_box_lag12` + `epistemic_status = Inconclusivo`. |
| **`M7` Dados & Qualidade** | `quality-coverage-8x10.json`, `quality-missing-taxonomy.json` (`221` vs zeros), `quality-dictionary.json`, `sdc-disclosure-log.json`, `public-manifest.json` | `COMP-04`, `COMP-05`, `COMP-11`, `COMP-14`, `COMP-15`, `COMP-16`, `COMP-18` (retorno contextual) | Lista downloads públicos com `SHA-256`; os `34` arquivos `Option C` constam apenas como inventário não baixável (`local_only: true`). |
| **`M8` Evidências & Métodos** | `methods-evidence-matrix.json` (`kw08_3_evidence_review_separated`), `methods-protocol.json`, `glossary.json` | `COMP-04`, `COMP-05`, `COMP-07`, `COMP-10`, `COMP-11`, `COMP-14`, `COMP-16` (gerador de citação), `COMP-18` | Separa explicitamente `integridade_de_dados` vs `evidencia_epidemiologica`; gerador de citação injeta versão, corte e limitações. |

---

## 3. Contrato Padrão de Envelope de Serviço (Estático MVP & API Fase 2)

```json
{
  "contract_version": "1.0.0",
  "release_id": "2026-12-kw08-6",
  "module": "M3",
  "resource": "health-sih-public",
  "manifest_sha256": "682d1631d92008b950a4f75f43041c3939ad058fb4bcdac1c6b19939854a8088",
  "epistemic_level": "Validado",
  "state_flags": {
    "has_partial_period": true,
    "partial_years": [2026],
    "sdc_threshold_k": 5,
    "sdc_applied": true
  },
  "data": {
    "metrics": []
  },
  "transparency_card": {
    "fonte": "DATASUS SIH-RD (RDPA2501..2609)",
    "periodo": "2025 (12m) e 2026* parcial (Jan-Set, 9m)",
    "territorio": "RMB (8 municipios; MUNIC_RES separado de MUNIC_MOV)",
    "unidade": "AIH aprovada SUS (nao equivale a pessoa unica)",
    "denominador": "Pop. IBGE Est. 2025 / Censo 2022 (<5 anos)",
    "formula": "Contagem de AIHs DIAG_PRINC A00-A09 com SDC k>=5",
    "cobertura": "8/8 municipios (estabelecimentos PA em RDPA)",
    "dados_ausentes": "Meses 2026-10..12 nao ocorridos/publicados",
    "transformacoes": "Reagrupamento Outros CID-10 (n>=12) e supressao pct_urgencia 2026*",
    "versao": "IARA v2 / KW-08.6",
    "limitacoes": [
      "AIH aprovada != pessoa unica",
      "A09 inespecifico (80,65% em 2025) nao comprova etiologia hidrica"
    ]
  }
}
```

---

## 4. Reutilização, Cache e Desempenho

- **Reutilização de componentes analíticos:** os componentes `COMP-04` (Ficha `11` campos), `COMP-11` (Tabela tipada por `state`), `COMP-12` (Wrapper Apache ECharts SVG com `decal` + botão tabela irmã), `COMP-13` (Mapa `TopoJSON`), `COMP-16` (Exportador carimbado), `COMP-17` (Alertas Consolidados) e `COMP-18` (Breadcrumb Retorno) formam um núcleo compartilhado pelos `8` módulos (`ZERO` duplicação de gráficos por página).
- **Estratégia de cache em duas camadas:**
  1. `latest-release.json` (apontador pequeno `< 2 KB`): cache curto (`max-age=300, must-revalidate`) permitindo rollbacks ou atualizações rápidas.
  2. Diretórios de dados e assets `/data/v1/{release_id}/*` e `/assets/*-[hash].js`: **cache imutável longo** (`max-age=31536000, immutable`), garantindo carregamento instantâneo e integridade determinística.
- **Carregamento sob demanda (*lazy loading*):** *code-splitting* por módulo (`M1..M8`), carregando `M6` (`Lab Científico`) e payloads detalhados apenas quando o usuário navega para aquela rota, mantendo a primeira dobra (`M1`) leve em conexões amazônicas limitadas.
