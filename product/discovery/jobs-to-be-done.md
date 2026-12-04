# Catálogo de Jobs To Be Done (JTBD) — IARA Data Hub

> **Nota Epistêmica:** Os trabalhos listados abaixo estruturam necessidades funcionais, epistêmicas e decisórias derivadas das questões centrais do **PD-01** e das evidências produzidas em **KW-01 a KW-08.7**. Enquanto o **suporte de dados disponível no IARA** é **`Fato documentado`** (com classificação exata `Validado`, `Inconclusivo` ou `Não avaliável`), a **demanda e frequência real desses trabalhos pelos usuários finais** é **`Hipótese — pendente validação empírica`** ([user-validation-plan.md](user-validation-plan.md)).

---

## 1. Visão Estrutural dos Jobs por Dimensão

Os Jobs do IARA agrupam-se em três famílias complementares que materializam o princípio orientador do produto:

1. **Jobs Funcionais de Exploração e Comparação (`JTBD-01` a `JTBD-08`):** navegar território, saúde, saneamento, clima e séries históricas respeitando lacunas e regimes.
2. **Jobs Epistêmicos e de Auditoria Metodológica (`JTBD-09` a `JTBD-12`):** inspecionar origem, fórmula, estabilidade, nível de evidência e limites científicos.
3. **Jobs Decisórios, Pedagógicos e Operacionais (`JTBD-13` a `JTBD-16`):** transformar resultados em subsídios confiáveis para gestão pública, ensino, reportagem e operação híbrida segura.

---

## 2. Catálogo Completo (`JTBD-01` a `JTBD-16`)

### 2.1 Identificação de Territórios Vulneráveis (`JTBD-01` a `JTBD-02`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-01`** | **Quando** avalio desigualdades entre os `8` municípios da RMB, **quero** visualizar perfis de vulnerabilidade sob múltiplos critérios explícitos (déficit sanitário, carga relativa de AIHs, volume absoluto e cegueira informacional), **para que** eu identifique territórios críticos sem depender de um ranking único arbitrário. | `ARQ-02`, `ARQ-01`, `ARQ-04` | Decisório / Funcional | `M1`, `M2`, `M8` | **`Validado`** (`kw08_3_prioritization_scenarios.csv`, Cenários A–D e matriz de sensibilidade `kw08_4_territorial_sensitivity_matrix.csv`) |
| **`JTBD-02`** | **Quando** um município muda de posição ao trocar a fonte de saneamento (`Censo 2022` vs `SINISA 2024`) ou os pesos do critério, **quero** enxergar imediatamente essa sensibilidade e eventuais municípios excluídos (`3/8` sem `IES0001`), **para que** eu não tome decisões frágeis ou penalize municípios com falha de declaração. | `ARQ-02`, `ARQ-01` | Epistêmico / Decisório | `M2`, `M4`, `M7` | **`Validado`** (`kw08_4_territorial_sensitivity_matrix.csv`, subamostra `n = 5` e declaração `GM 2024`) |

### 2.2 Investigação de Relações entre Saneamento, Clima e Saúde (`JTBD-03` a `JTBD-04`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-03`** | **Quando** investigo se variações mensais de chuva explicam variações nas internações `A00–A09` em Belém, **quero** comparar modelos brutos com especificações ajustadas por tendência, sazonalidade e autocorrelação em todos os `4` lags (`0..3`), **para que** eu distinga co-sazonalidade aparente de associação robusta real. | `ARQ-01`, `ARQ-03` | Funcional / Epistêmico | `M6`, `M5`, `M3`, `M8` | **`Inconclusivo` (achado validado como nulo/instável)** (`kw08_2_belem_lag_robustness_comparison.csv`, `kw08_4_nb2_stability_diagnostics.csv`: `70/72` `p >= 0,05`) |
| **`JTBD-04`** | **Quando** examino correlações transversais entre saneamento e taxas de AIH nos `8` municípios da RMB, **quero** ver o poder estatístico real da amostra (`22,1%` para `rho = 0,50`) e a oscilação leave-one-out (`LOO`), **para que** eu compreenda por que ausência de significância não prova ausência de efeito nem autoriza regressões causais. | `ARQ-01`, `ARQ-02`, `ARQ-03` | Epistêmico | `M6`, `M4`, `M8` | **`Inconclusivo`** (`kw08_2_sanitation_sensitivity_loo.csv`) |

### 2.3 Verificação de Origem, Fórmula e Qualidade de Indicadores (`JTBD-05` a `JTBD-06`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-05`** | **Quando** consulto qualquer taxa, contagem ou percentual no IARA, **quero** inspecionar em um único local fonte primária, período, território, unidade, denominador, fórmula, cobertura, ausências, transformações, versão e limitações, **para que** eu saiba exatamente como o número foi produzido antes de interpretá-lo. | `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` | Epistêmico | `M1..M8` (Transversal) | **`Documentado` / `Validado`** (manifestos `sources/kw-04..08`, [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md)) |
| **`JTBD-06`** | **Quando** encontro uma célula vazia, um zero ou um valor reagrupado/suprimido, **quero** saber se trata de ausência estrutural (`IBGE 2023`), declaração negativa (`IES0001`), ano parcial (`2026*`), falta de estação (`INMET`), zero observado real (`DIAS_PERM == 0`) ou supressão de privacidade (`SDC k >= 5`), **para que** eu nunca confunda vazio com zero nem falha de coleta com realidade sanitária. | `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` | Epistêmico / Funcional | `M7`, `M3`, `M4`, `M5` | **`Validado`** (`kw08_2_missing_data_taxonomy.csv`, `kw08_5_disclosure_control_log.json`) |

### 2.4 Comparação entre Municípios e Períodos (`JTBD-07` a `JTBD-08`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-07`** | **Quando** comparo internações entre municípios da RMB ao longo de `2017–2026*`, **quero** alternar e contrastar residência (`MUNIC_RES`) versus local do hospital (`MUNIC_MOV`) com sinalização clara de ano parcial (`2026*`, `9` meses) e defasagem `DT_INTER` vs `ANO_CMPT`, **para que** eu não atribua concentração hospitalar urbana de Belém/Castanhal a risco residencial ou compare `9` meses com `12`. | `ARQ-02`, `ARQ-01`, `ARQ-04` | Funcional | `M3`, `M2`, `M7` | **`Validado`** (`iara_panel_v2_rmb_2017_2026.csv`, ponte `2.425 = 2.248 + 177` em `kw08_5_sih_rd_reconciliation_bridge_public.csv`) |
| **`JTBD-08`** | **Quando** analiso a evolução do saneamento entre `2017` e `2024`, **quero** visualizar separadamente o bloco `SNIS (2017–2022)` e o bloco `SINISA (2023–2024)` junto à linha de base domiciliar do `Censo 2022` (`8/8`), **para que** eu realize comparações válidas sem emendar indicadores não equivalentes (`IN056 != IES0001`). | `ARQ-02`, `ARQ-01`, `ARQ-03` | Funcional / Epistêmico | `M4`, `M7`, `M8` | **`Validado`** (`kw08_1_snis_sinisa_comparability_matrix.csv`, glossários PDF SNSA) |

### 2.5 Avaliação da Confiabilidade de uma Evidência (`JTBD-09` a `JTBD-10`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-09`** | **Quando** me deparo com uma afirmação analítica ou resultado de modelo no IARA, **quero** ver sua classificação epistêmica explícita (`Disponível`, `Documentado`, `Exercitado`, `Validado`) e a distinção entre **integridade de dados** e **evidência epidemiológica**, **para que** eu avalie o grau real de confiança antes de agir ou publicar. | `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` | Epistêmico | `M8`, `M6`, `M1` | **`Validado`** (`kw08_3_evidence_review_separated.csv`, `AGENTS.md`) |
| **`JTBD-10`** | **Quando** preciso avaliar se a base climática ou hidrológica suporta determinada hipótese territorial, **quero** consultar cobertura espacial (`2/8` estações locais, `63,12%` da população), completude anual (`A202`), anomalias documentadas (`A201/2020`) e bloqueio externo da `ANA/SNIRH`, **para que** eu não baseie conclusões em variáveis ausentes ou extrapolações inválidas. | `ARQ-01`, `ARQ-02`, `ARQ-05` | Epistêmico / Funcional | `M5`, `M7`, `M8` | **`Validado`** (cobertura INMET + `ana_availability_probe.json` nível `Exercitado`) |

### 2.6 Conversão em Subsídios para Políticas Públicas, Ensino e Reportagem (`JTBD-11` a `JTBD-13`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-11`** | **Quando** preparo subsídios para planos de saneamento, comitês de saúde ou audiências públicas, **quero** exportar pacotes resumidos por município/cenário já acompanhados de notas de metodologia, limitações e citações oficiais, **para que** minhas recomendações sejam tecnicamente defensáveis e auditáveis por terceiros. | `ARQ-02` | Decisório | `M2`, `M3`, `M4`, `M8` | **`Documentado`** (dados prontos em `kw08_3/08_4/08_5`; pacote de exportação editorial é requisito de produto) |
| **`JTBD-12`** | **Quando** ministro aulas ou realizo estudos acadêmicos sobre saneamento e saúde na Amazônia, **quero** acessar guias didáticos de leitura de dados reais, glossário de distinções conceituais (`AIH`, `A09`, `SNIS/SINISA`) e conjuntos públicos íntegros, **para que** estudantes aprendam rigor científico aplicado a dados brasileiros reais. | `ARQ-03` | Funcional / Epistêmico | `M1`, `M7`, `M8`, `M6` | **`Documentado`** (`docs/kw-06/`, `knowledge/kw-08/`, `data/kw-08/processed/kw08_5_*_public.*`) |
| **`JTBD-13`** | **Quando** apuro uma pauta jornalística ou nota de controle social sobre água, esgoto e diarreias na RMB, **quero** explicações em linguagem acessível ligadas a verificações rápidas ("o que os dados mostram" vs "o que não é possível afirmar"), **para que** eu publique informações precisas de interesse público sem distorção estatística. | `ARQ-04` | Decisório / Epistêmico | `M1`, `M2`, `M4`, `M3`, `M8` | **`Documentado`** (base factual pronta; camada editorial acessível é oportunidade `PD-01`) |

### 2.7 Governança, Privacidade (SDC) e Operação Híbrida (`JTBD-14` a `JTBD-16`)

| ID | Declaração JTBD (`Quando... quero... para que...`) | Arquétipos | Tipo | Módulos | Suporte Atual nos Dados (`KW-08`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`JTBD-14`** | **Quando** opero o laboratório localmente (`iara-hub`), **quero** verificar manifestos `SHA-256`, executar pipelines reprodutíveis e validar todas as travas metodológicas antes de publicar atualizações, **para que** nenhum dado corrompido ou regressão epistêmica chegue ao ambiente público. | `ARQ-05`, `ARQ-01` | Funcional | Adm & Operação, `M7` | **`Validado`** (`projects/kw-07/` e suítes `pytest` `KW-04`/`KW-05`/`KW-07`/`KW-08`) |
| **`JTBD-15`** | **Quando** preparo ou reviso dados para disponibilização na camada Web pública, **quero** garantir que somente artefatos agregados aprovados no controle de divulgação (`SDC k >= 5`) sejam publicados, bloqueando arquivos individuais `Option C` e células `< 5` reconstruíveis, **para que** a privacidade hospitalar e a governança do laboratório sejam preservadas integralmente. | `ARQ-05`, `ARQ-02` | Decisório / Segurança | Adm & Operação, `M7`, `M3` | **`Validado`** (`kw08-5-privacy-hardening-report.md`, `kw08-6-final-disclosure-audit.md`) |
| **`JTBD-16`** | **Quando** uma nova competência oficial (`SIH 2026` fechado, `SINISA 2025+`, possível credenciamento `ANA`) for disponibilizada no futuro, **quero** identificar rapidamente quais lacunas de cobertura ela fecha e quais análises passam a ser desbloqueadas com segurança, **para que** o produto evolua de forma orientada a evidência empírica. | `ARQ-05`, `ARQ-01`, `ARQ-02` | Decisório / Epistêmico | `M7`, `M8`, Adm & Operação | **`Documentado`** (`kw08_coverage_matrix.csv`, roadmap em [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md)) |
