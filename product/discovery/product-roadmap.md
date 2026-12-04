# Priorização e Roadmap Evolutivo — IARA Data Hub

> **Princípio de Evolução:** Conforme [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md) (§4) e [kw08-final-closure-report.md](../../knowledge/kw-08/kw08-final-closure-report.md) (§12), o roadmap do IARA **não** é regido por datas especulativas nem por sofisticação técnica prematura, mas por **marcos empíricos verificáveis** (disponibilidade oficial de novas safras de dados, validação com usuários reais e ganho comprovado fora da amostra).

---

## 1. Critérios de Priorização

Cada oportunidade identificada em [problem-opportunity-map.md](problem-opportunity-map.md) é avaliada em escala padronizada de **`1` (Baixo)** a **`5` (Alto)** nas seis dimensões solicitadas:
- **Valor para o Usuário (`V`):** redução de atrito e resposta direta aos `JTBDs`.
- **Impacto Científico e Social (`I`):** prevenção de erros conceituais (`RUI-01..08`), proteção `SDC` e ganho de transparência pública.
- **Viabilidade Técnica (`VT`):** prontidão atual dos dados já validados em `KW-04..KW-08.6` (`5` = dados 100% prontos e auditados hoje; `1` = fonte indisponível ou bloqueio científico).
- **Esforço (`E`):** complexidade de design informacional e construção (`1` = baixo esforço; `5` = muito alto).
- **Risco (`R`):** risco científico, de privacidade ou de falsa interpretação se implementado cedo (`1` = risco baixo; `5` = risco crítico).
- **Dependências (`D`):** pré-requisitos externos ou científicos necessários antes da entrega.

---

## 2. Matriz Completa de Priorização (`MVP` vs `Fase 2` vs `Fase 3 Experimental`)

| ID | Oportunidade / Capacidade | `V` | `I` | `VT` | `E` | `R` | Dependências Principais | Horizonte |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`OPP-01`** | **Ficha Universal "Como Este Resultado Foi Produzido" (`11` campos)** | `5` | `5` | `5` | `2` | `1` | Metadados já prontos em `KW-06/08` | **MVP** |
| **`OPP-12`** | **Portão Automático Híbrido Local → Web (`SDC k >= 5`, `Option C`, `SHA-256`)** | `4` | `5` | `5` | `2` | `1` | `iara-hub` (`KW-07`) + regras `KW-08.5/08.6` | **MVP** |
| **`OPP-03`** | **Separador Visual de Regimes e Travas Temporais (`SNIS/SINISA`, `IBGE 2023`, `2026*`)** | `5` | `5` | `5` | `2` | `1` | Regras `kw08_coverage_matrix.csv` e `v2` | **MVP** |
| **`OPP-04`** | **Painel Epidemiológico SIH-RD com Guardrails Semânticos (`RES x MOV`, `SDC`)** | `5` | `5` | `5` | `3` | `2` | Artefatos `kw08_5_*_public.*` | **MVP** |
| **`OPP-02`** | **Explorador Territorial Multicenário (`A–D`) sem Ranking Único** | `5` | `5` | `5` | `3` | `2` | `kw08_3` / `kw08_4_territorial_sensitivity` | **MVP** |
| **`OPP-05`** | **Explorador Saneamento 3-Camadas (`Censo 2022` + `SNIS` + `SINISA` / `3` sem `IES0001`)** | `4` | `5` | `5` | `2` | `1` | `kw08_1_snis_sinisa_comparability`, `sinisa_2024` | **MVP** |
| **`OPP-06`** | **Atlas Climático Real (`A201`/`A202`, `6/8` descobertos, `ANA` Omitida)** | `4` | `4` | `5` | `2` | `1` | `climate_completeness`, `inmet_pa_rmb`, sonda `ANA` | **MVP** |
| **`OPP-08`** | **Raio-X de Qualidade e Taxonomia de Ausências vs Zeros Reais** | `4` | `5` | `5` | `2` | `1` | `kw08_2_missing_data_taxonomy.csv` | **MVP** |
| **`OPP-09`** | **Matriz de Evidências & Métodos (`4` Níveis + Integridade vs Epidemiologia)** | `4` | `5` | `5` | `2` | `1` | `kw08_3_evidence_review_separated.csv`, protocolo | **MVP** |
| **`OPP-07`** | **Bancada de Robustez Científica (`58m`/`64m`, `4` lags, `72` `NB2`, `LOO`)** | `4` | `5` | `5` | `3` | `2` | `kw08_2_*`, `kw08_3_*`, `kw08_4_nb2_*` | **MVP** |
| **`OPP-10`** | **Camada Editorial Dual ("O que mostra / O que não prova")** | `5` | `4` | `4` | `3` | `2` | Validação de linguagem (`HIP-02`, `HIP-03`) | **MVP** (núcleo) / **Fase 2** (refino pós-testes) |
| **`OPP-11`** | **Gerador de Pacotes Auditáveis (Nota Técnica / Didático / Imprensa)** | `4` | `4` | `4` | `3` | `2` | Descoberta de formato (`HIP-05`) com usuários | **Fase 2 — Evolução** |
| **`OPP-14`** | **Trilha Didática PBL "Dados Imperfeitos da Amazônia"** | `4` | `4` | `4` | `3` | `1` | Validação com docentes/estudantes (`ARQ-03`) | **Fase 2 — Evolução** |
| **`OPP-13`** | **Monitor de Novas Safras Oficiais (`SIH 2026` 12m, `INMET 2026`, `SINISA 2025+`)** | `4` | `5` | `3` | `3` | `2` | Calendário oficial `DATASUS` (+3–6m lag), `SNSA`, `INMET` | **Fase 2 — Evolução** |
| **`EXP-01`** | **Integração Hidrológica e de Marés (`ANA/SNIRH` + Estações Estuarinas)** | `5` | `5` | `1` | `4` | `3` | Credenciamento formal `ANA/SNIRH` / WSDL validado | **Fase 3 — Experimental** |
| **`EXP-02`** | **Modelagem Climática em `Castanhal (A202)` e Série Estendida (`72m+`)** | `4` | `4` | `2` | `4` | `3` | Fechamento `2026+` + `completude >= 80%` sustentada em `A202` | **Fase 2 / 3 — Condicionada** |
| **`EXP-03`** | **Resolução Semanal `SIH-RD`, `CID-10` 4º Caractere e Controles Negativos** | `4` | `5` | `2` | `5` | `4` | Infraestrutura para `.dbc` estaduais + novo protocolo ético/SDC | **Fase 3 — Experimental** |
| **`EXP-04`** | **Desagregação Intraurbana em Belém (Bairros / Setores Censitários)** | `5` | `5` | `1` | `5` | `5` | Endereçamento geocodificado válido no SIH/SINISA + alto rigor SDC | **Fase 3 — Experimental** |
| **`EXP-05`** | **Modelos Preditivos Avançados com Validação *Out-of-Sample*** | `4` | `3` | `1` | `5` | `5` | Série `>= 72–96m`, hidrologia + ganho comprovado sobre `SeasonalNB`/`LastValueNaive` | **Fase 3 — Experimental** |

---

## 3. Roadmap Evolutivo por Fases e Critérios de Gate

```mermaid
flowchart LR
    P0["PD-01 Product Discovery (Concluído neste ciclo)"] --> G1{"Gate 1: Alinhamento PO + Testes Conceito + UX/UI"}
    G1 --> F1["Fase 1 — MVP (IARA RMB v2 Público-Seguro Web + iara-hub Local)"]
    F1 --> G2{"Gate 2: Validação Real + Novas Safras SIH/INMET/SINISA"}
    G2 --> F2["Fase 2 — Evolução Posterior (Safras 2026 Fechadas, Pacotes Editoriais e Trilha PBL)"]
    F2 --> G3{"Gate 3: Credenciamento ANA + Série Longa + Ganho Out-of-Sample"}
    G3 --> F3["Fase 3 — Experimental (Hidrologia, Semanal/Controles Negativos, Intraurbano e Predição Auditada)"]
```

### 3.1 Fase 1 — MVP (Núcleo Público-Seguro e Transparente)
- **Base científica:** `KW-04` a `KW-08.6` (`RMB`, `8` municípios, `2017–2026*` parcial).
- **Foco:** disponibilizar os `8` módulos em versão enxuta e coerente, garantindo `100%` dos guardrails científicos, Ficha de Transparência (`11` campos) e separação estrita `Option C` / `SDC k >= 5`.
- **Resultado esperado:** base operável para testes de usabilidade e compreensão reais com `ARQ-01..04`.

### 3.2 Fase 2 — Evolução Posterior (Consolidação de Dados e Fluxos por Perfil)
- **Pré-condições empíricas (Gates de Entrada):**
  1. Síntese dos resultados da validação com usuários reais ([user-validation-plan.md](user-validation-plan.md)), ajustando fluxos, densidade de informação e exportáveis;
  2. Fechamento do calendário `2026` no `DATASUS` com janela mínima de maturação `>= 3–6` meses (eliminando `2026*` parcial e consolidando série de Belém `60 -> 72` meses sem viés de cauda);
  3. Fechamento anual `INMET 2026` (`A201`, `A202` e verificação de completude `>= 80%`) e monitoramento de publicação oficial `SINISA 2025+`.
- **Entregas desta fase:** séries anuais completas `2017–2026`, extensão de análise temporal para `Castanhal (A202)` se critério de completude atendido, gerador de pacotes configuráveis (`Nota Técnica`, `Didático PBL`, `Imprensa`) e refinamentos de acessibilidade/leitura guiada.

### 3.3 Fase 3 — Experimental (Condicionada a Desbloqueio de Fontes e Novo Protocolo)
- **Pré-condições obrigatórias:** nenhum item abaixo pode entrar em produção sem novo protocolo científico aprovado e auditoria de risco de privacidade/sobreajuste:
  1. **Hidrologia (`ANA/SNIRH`) e dinâmica estuarina:** somente após acesso credenciado ou API validada para cotas de rios/marés na RMB.
  2. **Granularidade semanal e desfechos de controle negativo (`causas externas`):** superando limites de série mensal curta (`n <= 64`) e testando especificidade de `A09`.
  3. **Desagregação intraurbana (bairros/baixadas de Belém):** condicionada à disponibilidade de geocodificação oficial confiável e revisão rigorosa de anonimato `SDC` em áreas pequenas.
  4. **Avaliação preditiva rigorosa:** permitida apenas quando existir série longa + variáveis ambientais críticas e **apenas se** modelos demonstrarem ganho real fora da amostra sobre baselines ingênuos e sazonais (evitando falhas `PROBAST` documentadas em `SCI-001`).

---

## 4. Matriz de Riscos de Produto, Científicos e Operacionais

| Risco | Probabilidade / Impacto | Mitigação Direta no Produto e Governança |
| :--- | :--- | :--- |
| **Sobrecarga cognitiva por excesso de transparência técnica (`HIP-02`)** | Média / Alto | Adotar camadas progressivas (`Editorial Guiado` + gaveta `11` campos sob demanda + `Analítico Completo`) e testar precocemente no plano de validação. |
| **Uso político de cenário único ou leitura causal indevida (`RUI-02`, `RUI-03`)** | Alta / Crítico | Bloqueios de UX descritos em [information-architecture.md](information-architecture.md): exibição obrigatória de contexto multicenário `A–D` e de todos os `4` lags + aviso de status `inconclusivo`. |
| **Vazamento acidental de células `< 5` ou microdados locais em atualização futura** | Baixa / Crítico | Portão automático pré-publicação (`RF-T-02`) executando suíte equivalente à `KW-08.6` antes de liberar qualquer novo snapshot Web. |
| **Desatualização silenciosa quando novas safras oficiais saírem** | Média / Médio | Painel de cobertura em `M7` com carimbo de data de corte + monitor `OPP-13` documentando safras pendentes (`SIH 2026`, `SINISA 2025+`). |
| **Divergência futura com documentos externos ausentes (`Product Brief v1.0` / `Plano Diretor UX/UI`)** | Média / Médio | Registro formal de lacuna e prioridade `OPEN-01` antes da fase de construção frontend. |
| **Baixa adoção por falta de validação prévia com gestores e sociedade civil** | Média / Alto | Execução obrigatória de [user-validation-plan.md](user-validation-plan.md) antes do congelamento de telas finais. |
