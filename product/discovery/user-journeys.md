# Jornadas Ponta a Ponta dos Usuários — IARA Data Hub

> **Nota Epistêmica:** As cinco jornadas abaixo descrevem fluxos pretendidos de uso derivados dos arquétipos ([user-segments-and-archetypes.md](user-segments-and-archetypes.md)) e JTBDs ([jobs-to-be-done.md](jobs-to-be-done.md)). As **fontes de dados, métricas e limitações citadas são `Fato documentado`** de **KW-04 a KW-08.6**; as **fricções esperadas e eficiência dos fluxos são `Hipótese — pendente validação empírica`**.

---

## 1. Visão Resumida das Jornadas

| ID | Arquétipo | Cenário Central | Módulos Atravessados | Modo |
| :--- | :--- | :--- | :--- | :--- |
| **`JRN-01`** | `ARQ-01` Pesquisador / Cientista | Investigar associação chuva–AIH em Belém, auditar `72` modelos NB2 e exportar pacote metodológico | `M1` → `M5` → `M3` → `M6` → `M8` → Lab Local | Híbrido (Web + Local) |
| **`JRN-02`** | `ARQ-02` Gestor Público | Avaliar prioridades na RMB nos `4` cenários `A–D`, separar `RES x MOV` e gerar subsídio para política pública | `M1` → `M2` → `M4` → `M3` → `M8` | Web |
| **`JRN-03`** | `ARQ-03` Estudante / Educador | Preparar aula ou estudo PBL sobre saneamento e saúde na RMB entendendo lacunas e vieses reais | `M1` → `M7` → `M4` → `M3` → `M8` | Web (+ Local opcional) |
| **`JRN-04`** | `ARQ-04` Sociedade / Jornalismo | Apurar situação de um município (ex.: Benevides ou Barcarena) e verificar se há relação comprovada com chuva | `M1` → `M2` → `M4` → `M5` → `M8` | Web |
| **`JRN-05`** | `ARQ-05` Curador / Operador IARA | Verificar integridade local (`iara-hub`), aplicar/auditar `SDC k >= 5` e liberar pacote público para a Web | Adm/Operação → `M7` → `M8` | Local → Web |

---

## 2. Detalhamento das Jornadas Ponta a Ponta

### 2.1 `JRN-01` — Investigação Científica de Série Temporal e Auditoria de Modelos (`ARQ-01`)
- **Objetivo:** Verificar se variações mensais de precipitação em Belém explicam internações `A00–A09` além de tendência e sazonalidade, auditando robustez e reprodutibilidade antes de citar ou estender a análise.
- **Ponto de entrada:** Portal Web — Módulo **Visão Geral (`M1`)** ou acesso direto ao **Laboratório Científico (`M6`)**; opcionalmente repositório local (`iara-hub`).
- **Ações:**
  1. Seleciona o município de **Belém (`1501402`)** no seletor territorial e entra em **Clima (`M5`)** para confirmar cobertura da estação `A201`, completude mensal (`>= 80%`) e falhas (`2022-06`, `2025-12`).
  2. Navega para **Saúde (`M3`)** para verificar o alinhamento mensal por `DT_INTER` (janela `>= 3` meses de maturação) vs `ANO_CMPT` e distinguir `MUNIC_RES` de `MUNIC_MOV`.
  3. Acessa **Laboratório Científico (`M6`)** e compara a correlação bruta (`58m` lag `0`: `rho = 0,3480, p = 0,0074`) com a série estendida (`64m`), os `4` lags (`0..3`), `Holm-Bonferroni`, `MBB`, `HAC`, `GLSAR(2)` e a grade de **`72` especificações `NB2`** (`70/72` com `p >= 0,05`, `Ljung-Box lag 12 p = 0,0168`, `2023-01 Cook D = 0,9326`).
  4. Abre a gaveta **"Como este resultado foi produzido"** (`11` campos) e segue para **Evidências & Métodos (`M8`)** para consultar o protocolo científico (`kw08-4-iara-scientific-protocol.md`).
  5. Exporta o CSV público de diagnósticos ([kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv)) com metadados ou copia o comando de reprodução local no `iara-hub`.
- **Dados necessários:** `belem_monthly_modeling_series.csv` (`KW-05`), [kw08_2_belem_lag_robustness_comparison.csv](../../data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv), [kw08_3_explanatory_modeling_diagnostics.csv](../../data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv), [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv), [climate_completeness_a201_a202.csv](../../data/kw-04/derived/climate_completeness_a201_a202.csv).
- **Resultados esperados:** O pesquisador conclui com segurança que a associação chuva–AIH em Belém **não resistiu aos ajustes** (`inconclusiva`), identifica os riscos de série curta (`Nickell-Hurwicz`, `Cook D`) e obtém artefatos rastreáveis por `SHA-256`.
- **Dificuldades / fricções (`Hipótese`):** Excesso de tabelas simultâneas se os `72` modelos não forem resumidos por padrão; tentação inicial de interpretar os `2/72` casos com `p < 0,05` sem enxergar o ajuste de Holm-Bonferroni e o `Ljung-Box lag 12`.
- **Transparência e evidências necessárias (`11` campos):** `Fonte` (`INMET A201`, `DATASUS SIH`), `Período` (`2021-01..2026-06`), `Território` (Belém apenas — não extrapolável), `Unidade` (`AIH aprovada` e `mm/mês`), `Denominador` (`offset log(pop/100k)`), `Fórmula` (`NB2` + `HAC` + `Holm`), `Cobertura` (`>= 80%` completude horária), `Dados ausentes` (`IBGE 2023` + `2022-06`/`2025-12`), `Transformações` (harmônicos, `t_idx`, `is_pos_2022_nivel`, `log(AIH_{t-1})`), `Versão` (`v2` + `KW-08.4`), `Limitações` (não causal, não preditivo).

### 2.2 `JRN-02` — Priorização Territorial Multicenário para Decisão Pública (`ARQ-02`)
- **Objetivo:** Identificar prioridades de saneamento básico e atenção hospitalar infantil (`< 5` anos) na RMB para subsidiar nota técnica de planejamento regional.
- **Ponto de entrada:** **Visão Geral (`M1`)** → cartão territorial da RMB → **Inteligência Territorial (`M2`)**.
- **Ações:**
  1. Visualiza os `8` municípios no mapa/matriz comparativa de **Inteligência Territorial (`M2`)** e alterna entre os **Cenários `A` (Déficit Sanitário `Censo 2022`)**, **`B` (Carga Relativa `AIH 2025`)**, **`C` (Volume Absoluto)** e **`D` (Lacunas Informacionais)**.
  2. Observa a tabela de estabilidade/sensibilidade entre cenários (ex.: `Barcarena` `1º` em `A`, `4º` em `C`/`D`; `Belém` `1º` em `C`, `8º` em `A`/`D`; `Benevides`, `Santa Bárbara` e `Santa Izabel` liderando lacunas em `D`).
  3. Clica em um município prioritário (ex.: `Benevides` ou `Barcarena`) para abrir **Saneamento (`M4`)** e verifica por que `IES0001` está ausente na subamostra `SINISA 2024` (`GM 2024 = Não`) em contraste com `Censo 2022`.
  4. Abre **Saúde (`M3`)** e ativa a comparação **`MUNIC_RES` vs `MUNIC_MOV`** para separar demanda da população residente (`2.248`) de atração hospitalar de não residentes (`177` recebidos, majoritariamente em Belém e Castanhal).
  5. Exporta síntese comparativa com os `4` cenários e ficha de ressalvas metodológicas pronta para anexar ao relatório técnico.
- **Dados necessários:** [kw08_3_territorial_vulnerability_matrix.csv](../../data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv), [kw08_3_prioritization_scenarios.csv](../../data/kw-08/processed/kw08_3_prioritization_scenarios.csv), [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv), [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_5_sih_rd_reconciliation_bridge_public.csv](../../data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv).
- **Resultados esperados:** O gestor justifica prioridades diferenciadas por objetivo de política (investimento estrutural de rede vs vigilância pediátrica vs redução de vazios informacionais) sem defender um ranking único vulnerável a contestação.
- **Dificuldades / fricções (`Hipótese`):** Expectativa inicial por "uma nota só de `0` a `10`"; dúvida sobre se `2026*` parcial pode entrar no balanço anual; risco de ler `IES0001` ausente como `0%` de saneamento.
- **Transparência e evidências necessárias (`11` campos):** destaque visível para `Fonte` (`Censo 2022`, `SINISA 2024`, `GM 2024`, `SIH-RD 2025`), `Período` (`2025` completo vs `2026*` parcial), `Fórmula` (normalização min-max e pesos de cada cenário), `Dados ausentes` (3 municípios `GM 2024`) e `Limitações` (`n = 8` ecológico, `AIH != pessoa`).

### 2.3 `JRN-03` — Uso Educacional e Aprendizado Baseado em Projetos (`ARQ-03`)
- **Objetivo:** Conduzir atividade prática de disciplina universitária sobre interpretação crítica de dados ambientais e epidemiológicos na Amazônia.
- **Ponto de entrada:** **Visão Geral (`M1`)** → trilha editorial → **Dados & Qualidade (`M7`)** e **Evidências & Métodos (`M8`)**.
- **Ações:**
  1. Em **Dados & Qualidade (`M7`)**, o educador/estudante inspeciona a **Taxonomia de Dados Ausentes** (`221` eventos em `4` categorias) e compara o tratamento de `IBGE 2023` nulo versus zeros reais (`DIAS_PERM == 0` ou `0` AIHs locais).
  2. Navega para **Saneamento (`M4`)** para estudar a matriz de comparabilidade `SNIS -> SINISA` (`IAG0001` vs `IN055` parcialmente equivalente; `IES0001` vs `IN056` não equivalente).
  3. Acessa **Saúde (`M3`)** para observar como o corte `2025` vs `2026*` exige separação por `DT_INTER` e controle de privacidade `SDC k >= 5` em `A00–A08`.
  4. Em **Evidências & Métodos (`M8`)**, lê a matriz de `4` níveis epistêmicos (`Disponível`, `Documentado`, `Exercitado`, `Validado`) contrastando um achado robusto (reconciliação `SIH-RD`) com um inconclusivo (`NB2` Belém).
  5. Baixa a matriz wide ([kw08_2_municipal_analytical_matrix_wide.csv](../../data/kw-08/processed/kw08_2_municipal_analytical_matrix_wide.csv)) e seus metadados para exercício em sala de aula.
- **Dados necessários:** [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv), [kw08_1_snis_sinisa_comparability_matrix.csv](../../data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv), [kw08_2_municipal_analytical_matrix_wide.csv](../../data/kw-08/processed/kw08_2_municipal_analytical_matrix_wide.csv), [kw08_3_evidence_review_separated.csv](../../data/kw-08/processed/kw08_3_evidence_review_separated.csv), [kw08_5_sih_epi_characterization_public.csv](../../data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv).
- **Resultados esperados:** Estudantes compreendem por que as `640` linhas long da matriz municipal não são `640` observações independentes e aprendem a distinguir evidência robusta de correlação sazonal espúria.
- **Dificuldades / fricções (`Hipótese`):** Termos técnicos (`GLSAR`, `HAC`, `SDC`, `competência`) sem glossário integrado no contexto imediato da tabela.
- **Transparência e evidências necessárias (`11` campos):** foco didático em `Unidade`, `Denominador`, `Transformações`, `Dados ausentes` e links diretos para o dicionário de variáveis e notas técnicas oficiais.

### 2.4 `JRN-04` — Consulta Cidadã e Apuração Jornalística Baseada em Evidências (`ARQ-04`)
- **Objetivo:** Verificar dados confiáveis de água, esgoto e internações intestinais em um município da RMB e checar se existe prova científica ligando chuvas recentes a aumento dessas internações.
- **Ponto de entrada:** **Visão Geral (`M1`)** (leitura editorial acessível em desktop ou mobile).
- **Ações:**
  1. Seleciona um município (ex.: **Belém** ou **Benevides**) na busca rápida e lê o resumo editorial **"O que sabemos / O que não podemos afirmar"** do território.
  2. Em **Saneamento (`M4`)**, confere os percentuais domiciliares do `Censo 2022` (água em rede, esgoto ligado, fossa rudimentar) e vê o aviso claro caso o município não tenha prestador formal de esgoto no `SINISA 2024`.
  3. Em **Saúde (`M3`)**, observa o número de internações SUS aprovadas (`AIHs A00–A09`), a proporção infantil (`< 5` anos) e a nota explícita de que **`AIH` não equivale a pessoas diferentes** nem **`A09` prova contaminação da água**.
  4. Em **Clima (`M5`)** e **Evidências & Métodos (`M8`)**, verifica se o município possui estação meteorológica local (somente Belém e Castanhal possuem) e lê a síntese verificada de que **os modelos atuais não permitem afirmar efeito causal direto da chuva mensal nem prever surtos**.
  5. Copia a citação formatada com fonte oficial, período e URL/versão do IARA.
- **Dados necessários:** [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_3_territorial_vulnerability_matrix.csv](../../data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv), [kw08_5_exploratory_stats_public.json](../../data/kw-08/processed/kw08_5_exploratory_stats_public.json), [kw08_5_strategy_summary_public.json](../../data/kw-08/processed/kw08_5_strategy_summary_public.json).
- **Resultados esperados:** Publicação de reportagem ou nota comunitária rigorosa, livre de sensacionalismo causal ou erro de unidade (`AIH` vs pessoas), com citação correta das fontes primárias.
- **Dificuldades / fricções (`Hipótese`):** Excesso de siglas institucionais (`DATASUS`, `SIH-RD`, `SINISA`, `SNIS`, `INMET`) e leitura em telas menores de tabelas muito largas.
- **Transparência e evidências necessárias (`11` campos):** versão editorial clara priorizando `Fonte`, `Período`, `Território`, `Unidade`, `Cobertura`, `Dados ausentes` e `Limitações`, com opção de expandir detalhes técnicos completos.

### 2.5 `JRN-05` — Curadoria Local, Controle SDC e Publicação Híbrida Segura (`ARQ-05`)
- **Objetivo:** Validar uma atualização local do pipeline IARA (`iara-hub`), assegurar integridade `SHA-256` e garantir que apenas artefatos compatíveis com `Option C` e `SDC k >= 5` sejam disponibilizados na camada Web.
- **Ponto de entrada:** Ambiente local (`iara-hub CLI`) → **Capacidade Transversal de Administração & Operação** → **Dados & Qualidade (`M7`)**.
- **Ações:**
  1. Executa diagnóstico e verificação de manifestos (`iara-hub status` e `iara-hub verify`), confirmando integridade dos `73` artefatos versionáveis e dos locais presentes em disco.
  2. Roda a suíte de validação científica e de privacidade/SDC (`test_kw08_integrity.py`, `test_kw04_integrity.py`, `test_kw05_evals.py`, `test_kw07_orchestrator.py`), checando a ausência de células `< 5` reconstruíveis por proporções ou complementares.
  3. Inspeciona a lista nominal de artefatos liberados para a camada Web (`kw08_5_*_public.*`, painéis agregados e figuras públicas) versus lista bloqueada (`Option C`, `34` arquivos locais/pesados).
  4. Publica o snapshot atualizado para o portal Web com identificador de versão e carimbo de data de geração sem expor caminhos locais ou metadados sensíveis de máquina.
  5. Verifica em **Dados & Qualidade (`M7`)** e **Evidências & Métodos (`M8`)** se versão, cobertura e matriz de evidências refletem exatamente a nova corrida.
- **Dados necessários:** [pipeline.toml](../../projects/kw-07/config/pipeline.toml), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json), [kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json), [kw08_coverage_matrix.csv](../../data/kw-08/processed/kw08_coverage_matrix.csv).
- **Resultados esperados:** Publicação Web 100% reproduzível a partir de clone limpo, com zero vazamento de registros individuais `SIH-RD`, zero caminhos pessoais e consistência exata entre relatórios, gráficos e tabelas.
- **Dificuldades / fricções (`Hipótese`):** Sem checklist automatizado pré-publicação, uma alteração num JSON público pode reintroduzir vetor de reconstrução (como ocorreu e foi sanado no caso `pct_urgencia` na `KW-08.6`).
- **Transparência e evidências necessárias (`11` campos):** `Versão`, `Transformações`, `Fonte`, `Cobertura`, assinatura `SHA-256` e log de auditoria SDC vinculada a cada snapshot publicado.
