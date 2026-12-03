# Relatório Final de Fechamento Formal — KW-08 (`KW-08` a `KW-08.4`)

- **Data de referência da auditoria:** `2026-12-03`
- **Escopo auditado:** `KW-08`, `KW-08.1`, `KW-08.2`, `KW-08.3` e `KW-08.4` (`IARA Data Hub` — aquisição oficial, integração v2, robustez estatística, modelagem explicativa exploratória, reconciliação SIH-RD e protocolo científico)
- **Governança aplicável:** [AGENTS.md](../../AGENTS.md) e [evaluations/kw-08/checklist-kw08.md](../../evaluations/kw-08/checklist-kw08.md)

---

## 1. Resumo executivo

A auditoria final de encerramento da **KW-08** verificou a integridade de inventário e hashes (`97` artefatos catalogados no manifesto sob política **Option C (Hybrid)**), reproduziu integralmente o pipeline de reconciliação e validação da **KW-08.4** com determinismo exato em todas as cinco tabelas CSV (`0` divergências SHA-256), saneou inconsistências documentais objetivas sem alterar dados históricos e confirmou que as bases e commits das missões **KW-01 a KW-07** permanecem intactos.

Em estrita observância à taxonomia epistêmica de quatro níveis (`Disponível`, `Documentado`, `Exercitado`, `Validado`):

- **Validado:** integridade estrutural dos dados, manifestos, ponte SIH-RD (`2.425 = 2.248 + 177`), `36/36` conferências epidemiológicas exatas, diagnóstico de estabilidade dos `72` modelos NB2, matriz territorial comparativa (`8` municípios em `4` cenários + subamostra SINISA `n = 5`) e suítes de testes automatizados (`36/36 passed` executados após as edições finais de fechamento).
- **Exercitado (não validado como coleta produtiva):** sonda HTTP de disponibilidade da ANA/SNIRH ([sources/kw-08/ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json)), que registrou resposta vazia/`timeout` e permanece fora das séries modeladas.
- **Exploratório / Não Validado para causalidade ou previsão:** modelos explicativos `Poisson-HAC` e `NB2-HAC` mensais para Belém (`70/72` combinações com `p >= 0,05`; `IRR` entre `0,9138` e `1,1349` por `+100 mm`), sujeitos a autocorrelação residual de longo prazo, amostra curta (`n = 40..64`) e influência elevada de pontos (`2023-01` com `Cook D = 0,9326`).

---

## 2. Inventário dos artefatos

Conforme [sources/kw-08/metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) e [sources/kw-08/source-inventory.md](../../sources/kw-08/source-inventory.md):

| Categoria / Diretório | Quantidade / Escopo | Política Git (Option C) | Referência |
| :--- | :--- | :--- | :--- |
| **Total catalogado no manifesto KW-08** | **97** artefatos de dados, sondas e figuras | Híbrida (`74` rastreados + `23` ignorados) | [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) |
| **Artefatos rastreados no manifesto** | **74** arquivos (`14.904.868` bytes) | Rastreados (`git_tracked: true`) | [source-inventory.md](../../sources/kw-08/source-inventory.md) |
| **Artefatos pesados ignorados no Git** | **23** arquivos (`71.910.733` bytes) — `21` `.dbc` DATASUS (`RDPA2501..2609`) + `2` CSVs horários INMET 2026 (`A201`/`A202`) | Ignorados no `.gitignore` (`git_tracked: false`), reidratáveis por SHA-256 e URL oficial | [collect_datasus_sih_rd.py](../../projects/kw-08/scripts/collect_datasus_sih_rd.py) / [collect_inmet_ana.py](../../projects/kw-08/scripts/collect_inmet_ana.py) |
| **Documentação científica e fechamento (`knowledge/kw-08/`)** | `10` relatórios `.md` + `11` figuras `.svg` | Rastreados no Git (`figures/*.svg` catalogadas no manifesto) | [kw08-4-iara-scientific-protocol.md](kw08-4-iara-scientific-protocol.md) |
| **Scripts e testes (`projects/kw-08/`)** | `12` arquivos em `scripts/` (`11` `.py` + `dbc_explode.c`) + suíte `test_kw08_integrity.py` (`4` testes) | Rastreados no Git | [test_kw08_integrity.py](../../projects/kw-08/tests/test_kw08_integrity.py) |
| **Governança (`evaluations/kw-08/`)** | Checklist oficial de blocos `A` a `I` | Rastreado no Git | [checklist-kw08.md](../../evaluations/kw-08/checklist-kw08.md) |

---

## 3. Integridade e hashes

1. **Manifesto KW-08 (`sources/kw-08/metadata-manifest.json`):** conferência prévia à reexecução registrou **0 divergências** nos `97` arquivos (`74` rastreados e `23` ignorados). A checagem `git check-ignore` confirmou `23/23` artefatos pesados efetivamente cobertos pelo `.gitignore` e presentes em disco.
2. **Determinismo da reexecução KW-08.4:** ao reexecutar `projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py`, as cinco tabelas CSV produzidas mantiveram **hash SHA-256 idêntico byte a byte** antes e depois da execução (`0` diferenças):
   - `data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv`
   - `data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv`
   - `data/kw-08/processed/kw08_4_epi_audit_check.csv`
   - `data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv`
   - `data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv`
   - O arquivo `data/kw-08/processed/kw08_4_validation_summary.json` alterou apenas o campo temporal `generated_at` (`2026-12-03T13:48:40+00:00` -> `2026-12-03T22:14:39+00:00`), alterando seu hash de `cb14cc023895e03e179c71b5c36d6f4926ce5957d45021947bf98435cda87f81` para `523bcf4888c6104622b1d006ea6396a4352c29263f28e5228cfabb3aba7a291e`, com payload analítico **100% idêntico** (`Summary payload equal ignoring generated_at = True`). Após a reexecução, `build_kw08_manifest.py` atualizou o manifesto preservando exatamente `97` arquivos (`74` rastreados / `14.904.868` bytes; `23` ignorados / `71.910.733` bytes).
3. **Preservação histórica KW-04 e KW-05:**
   - Manifesto `sources/kw-04/metadata-manifest.json`: **42/42** entradas rastreadas sem divergências (`mismatches = []`), além de **18** CSVs locais INMET KW-04 preservados em `data/kw-04/raw/`.
   - Painéis `data/kw-05/processed/` (`4` arquivos): hashes SHA-256 verificados sem alteração em relação à linha de base (`baseline_results_summary.json`, `belem_monthly_modeling_series.csv`, `iara_gold_panel_rmb_7x9_pre2023.csv`, `iara_gold_panel_rmb_8x9.csv`).

---

## 4. Reprodutibilidade da reconciliação

A reexecução independente de `run_kw08_4_reconciliation_and_validation.py` reproduziu integralmente a ponte documental e quantitativa entre os microdados SIH-RD (`RDPA2501..RDPA2609`, `21` arquivos `.dbc`) e os recortes analíticos:

- **Identidade exata:** `2.425` registros na tabela intermediária da RMB = **`2.248`** AIHs de residentes da RMB + **`177`** AIHs de não residentes da RMB atendidos em hospitais localizados na RMB.
- **Decomposição geográfica de residência x atendimento (`MUNIC_RES` x `MUNIC_MOV`):**
  - **`2.204`** AIHs de residentes da RMB atendidos em estabelecimentos da própria RMB;
  - **`44`** AIHs de residentes da RMB atendidos em outros municípios do Pará fora da RMB;
  - **`177`** AIHs excluídas por corresponderem a residentes de fora da RMB (`MUNIC_RES` fora da RMB e `MUNIC_MOV` na RMB), assim distribuídas por município do hospital: **Belém (`118`)**, **Castanhal (`44`)**, **Barcarena (`6`)** e **Marituba + Ananindeua (`9`, reagrupado na divulgação pública SDC `k >= 5`)**.
- **Distribuição temporal dos `177` excluídos:** **`84`** na competência `2025` e **`93`** na competência `2026` parcial (`2026-01` a `2026-09`).
- **Critério diagnóstico e duplicidade:** `0` registros oriundos apenas de diagnóstico secundário (`02_DIAGNOSTICO_SECUNDARIO_APENAS = 0`; todos os `2.425` registros possuem `DIAG_PRINC` entre `A00` e `A09`); zero registros órfãos ou duplicações na ponte por arquivo `.dbc`.

---

## 5. Auditoria epidemiológica

Na auditoria original (`data/kw-08/processed/kw08_4_epi_audit_check.csv`, mantida localmente sob Option C) e na versão pública segura [kw08_5_epi_audit_check_public.csv](../../data/kw-08/processed/kw08_5_epi_audit_check_public.csv), todas as asserções diretas nos microdados receberam status **`CONFERIDO_EXATO`** (`delta_n = 0` em todas as linhas; `36/36` originais e `30/30` públicas após controle de divulgação `k >= 5` descrito em [kw08-5-privacy-hardening-report.md](kw08-5-privacy-hardening-report.md)):

- **Volume de AIHs aprovadas de residentes:** `1.318` na competência `2025` (`12` meses) e `930` na competência `2026*` parcial (`9` meses; `total = 2.248`).
- **Valores zero de permanência hospitalar (`DIAS_PERM == 0`):** **`46`** casos em `2025` e **`59`** casos em `2026*`, devidamente registrados sem conversão silenciosa em valores ausentes.
- **Distinções epistêmicas obrigatórias preservadas:**
  1. **AIH aprovada != pessoa única** (contabiliza eventos faturados, podendo incluir reinternações);
  2. **Proporção de óbitos registrados (`MORTE == 1`) != letalidade epidemiológica populacional** (reflete mortalidade intra-hospitalar nas AIHs faturadas);
  3. **`VAL_TOT` != custo econômico total** (expressa apenas valor aprovado da tabela SUS);
  4. **Capítulo CID-10 `A00–A09` != exclusivamente doença de transmissão hídrica** (abrange etiologias infecciosas intestinais heterogêneas, inclusive virais e alimentares);
  5. **Predomínio de `A09` não comprova etiologia hídrica**, refletindo majoritariamente codificação sindrômica inespecífica na atenção hospitalar (`80,65%` em `2025` e `76,77%` em `2026*`).

---

## 6. Estabilidade dos modelos

Em [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv), foram auditadas **`72`** especificações da regressão Binomial Negativa (`NB2`) para a série mensal de Belém:

- **Amplitude de efeitos observados:** `IRR` por `+100 mm` de precipitação variou entre **`0,9138`** e **`1,1349`**.
- **Distribuição de significância (`p_valor_hac`):** **`70/72`** modelos apresentaram `p >= 0,05` (resultado nulo compatível com ausência de associação linear robusta). Apenas **`2/72`** apresentaram `p < 0,05` sem correção para comparações múltiplas:
  1. `JANELA_POS2022_40M` com `NB2_Dinamico_HAC` e `lag 1`: `IRR = 1,1349` (`p = 0,0005`);
  2. `SENS_SEM_TOP2_INFLUENTES` com `NB2_Dinamico_HAC` e `lag 0`: `IRR = 0,9278` (`p = 0,0459`).
- **Autocorrelação residual:** na série estendida (`64m`, `NB2_Dinamico_HAC`, `lag 0`), o teste `Ljung-Box lag 6` apresentou `p = 0,0671`, porém em **`Ljung-Box lag 12`** permaneceu **`p = 0,0168`**, demonstrando persistência de autocorrelação em horizonte sazonal anual mesmo após inclusão de `log(AIH_{t-1})`.
- **Observações influentes e limitações de amostra curta (`n = 40..64`):** o mês **`2023-01`** apresentou elevada alavancagem e influência (`Cook D = 0,9326`, `hat = 0,4523`). Em painéis/séries curtas, especificações autorregressivas dinâmicas (`log Y_{t-1}`) introduzem risco de **viés de Nickell–Hurwicz** e dependência de especificação sazonal (`harmônicos` vs `dummy mensal`). Portanto, os modelos seguem classificados como **exploratórios e não validados para predição ou inferência causal**.

---

## 7. Sensibilidade territorial

A matriz [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv) avalia os **`8`** municípios da Região Metropolitana de Belém (`RMB`) sob múltiplos esquemas de normalização (`min-max`, `z-score`, `rank`), ponderação e disponibilidade de fontes (`Cenários A..D` + subamostra `SINISA 2024`):

- **Dependência metodológica:** nenhum ordenamento é invariante à definição de indicadores e pesos:
  - **Belém** alterna entre **`8º`** (Cenários `A` e `D`) e **`1º`** (`Cenário C`, com amplitude total de **`7`** posições entre cenários `A–D`);
  - **Benevides** varia até **`4`** posições dentro do próprio `Cenário A` (`2º` a `6º`) e **`6`** entre `A–D`;
  - **Barcarena** permanece em `1º` em todo o `Cenário A`, mas passa a `4º` nos cenários `C`, `D` e na subamostra `SINISA 2024`;
  - **Santa Bárbara do Pará**, **Santa Izabel do Pará** e **Benevides** recebem status **`EXCLUIDO_IES0001_AUSENTE`** na subamostra `SINISA 2024` (`n = 5` municípios restantes).
- **Interpretação epistêmica (Fato vs Inferência):** é **fato** que a posição relativa muda drasticamente conforme cobertura do `SNIS 2022` vs `SINISA 2024` e escolha de pesos. É inadmissível — e rejeitado por este protocolo — apresentar qualquer cenário isolado como *ranking universal de vulnerabilidade municipal*; ademais, análises ecológicas transversais com apenas `n = 8` municípios não suportam inferência causal ou modelos multivariados complexos.

---

## 8. Consistência documental

Todos os seis documentos estruturantes previstos no Bloco 3 foram inspecionados integralmente e confrontados com as tabelas geradas:

1. [knowledge/kw-08/kw08-3-analytical-strategy-and-modeling-report.md](kw08-3-analytical-strategy-and-modeling-report.md) — **Corrigido pontualmente:** na Seção `4`, item `2`, substituiu-se `alpha = 0,117` (inconsistente com os logs e o CSV) pelos valores exatos observados em `kw08_3_explanatory_modeling_diagnostics.csv`: **`alpha = 0,1220`** em `58m` (`lag 0`, `Ljung-Box lag 6 p = 0,00073`) e **`0,1148`** em `64m` (`lag 0`, `Ljung-Box lag 6 p = 0,00023`).
2. [sources/kw-08/source-inventory.md](../../sources/kw-08/source-inventory.md) — **Corrigido pontualmente:** removidas linhas em branco extras ao final do arquivo e adicionada a referência ao presente relatório de fechamento na Seção `2.9`. Contagens (`97 = 74 + 23`) e tamanhos (`14.904.868` e `71.910.733` bytes) conferem exatamente com `metadata-manifest.json`.
3. [knowledge/kw-08/kw08-4-epidemiological-audit-report.md](kw08-4-epidemiological-audit-report.md) — **Consistente** (`2.425 = 2.248 + 177`, `36/36` exatos, `DIAS_PERM == 0`, distinções conceituais).
4. [knowledge/kw-08/kw08-4-model-stability-report.md](kw08-4-model-stability-report.md) — **Consistente** (`72` combinações NB2, `IRR [0,9138; 1,1349]`, `70/72` `p >= 0,05`, `2/72` `p < 0,05`, `Cook D 0,9326`, sensibilidade territorial `n = 8` / subamostra `n = 5`).
5. [knowledge/kw-08/kw08-4-iara-scientific-protocol.md](kw08-4-iara-scientific-protocol.md) — **Consistente** (separação dos `4` desenhos de estudo, condições de validade e proibições inferenciais).
6. [evaluations/kw-08/checklist-kw08.md](../../evaluations/kw-08/checklist-kw08.md) — **Atualizado** com o **Bloco I (Fechamento formal e auditoria final KW-08)** e o resultado da regressão final das quatro suítes.

---

## 9. Resultado das quatro suítes

Regressão integral executada sobre as quatro suítes do repositório após as edições de fechamento (conforme registrado em [evaluations/kw-08/checklist-kw08.md](../../evaluations/kw-08/checklist-kw08.md)):

- `projects/kw-08/tests/test_kw08_integrity.py`: **`4 passed`** (`test_kw08_manifest_sha256_and_hybrid_policy`, `test_kw08_panel_v2_dimensions_and_epistemic_guards`, `test_kw08_interim_harmonization_and_datasus_reconciliation`, `test_kw08_privacy_and_hygiene`).
- `projects/kw-07/tests/test_kw07_orchestrator.py`: **`10 passed`** (incluindo `test_10_clean_clone_first_use_without_data_kw07`).
- `projects/kw-05/tests/test_kw05_evals.py`: **`10 passed`**.
- `projects/kw-04/tests/test_kw04_integrity.py`: **`12 passed`** (incluindo `test_markdown_utf8_and_relative_links` e preservação KW-01..KW-03).
- **Consolidado esperado e conferido:** **`36/36 passed`**, sem testes ignorados ou relaxados.

---

## 10. Estado do Git

Regras de governança Git auditadas durante o fechamento:

- **Branch e histórico:** `main`, com `HEAD` preservado em `862a2db` (`feat(kw-07): implement and validate IARA operational data hub`), mantendo intactos os commits anteriores (`65b6d79`, `dfb123e`, `165dc9d`, `a81131d`).
- **Staging:** estritamente vazio (`git diff --cached` vazio). Nenhuma operação de `git add`, `git commit` ou `git push` foi executada.
- **Alterações fora do diretório `kw-08` restritas e justificadas:** `.gitignore` (regras de exclusão para os `23` binários pesados `.dbc` / CSVs horários `2026`) e `projects/kw-07/tests/test_kw07_orchestrator.py` (correção pontual da preparação de diretório em `test_10_clean_clone_first_use_without_data_kw07`, já validada na `KW-08.1` com `10/10` aprovação).
- **Higiene e privacidade:** `git diff --check` limpo e conformidade verificada pelas suítes automáticas quanto a quebras de linha `LF`, ausência de trailing whitespace e ausência de credenciais, hostnames, e-mails ou caminhos pessoais absolutos.

---

## 11. Pendências e riscos residuais

1. **Cobertura meteorológica limitada (`INMET`):** série restrita às estações automáticas `A201` (Belém) e `A202` (Castanhal); demais `6` municípios da RMB não possuem estação INMET local de referência neste recorte, exigindo cautela em extrapolações espaciais (e a alternativa `ANA/SNIRH` permaneceu apenas no nível **Exercitado** por indisponibilidade de payload válido na sonda técnica).
2. **Defasagem populacional oficial (`IBGE`):** inexistência de estimativa oficial publicada para `2023` na série histórica, mitigada por análises de sensibilidade excluindo `2023` sem anulação da conclusão principal.
3. **Heterogeneidade de resposta `SINISA 2024`:** ausência do indicador `IES0001` em `3` dos `8` municípios da RMB (`Benevides`, `Santa Bárbara do Pará`, `Santa Izabel do Pará`), impedindo ranqueamento homogêneo sem imputação ou mudança de fonte (`SNIS 2022`).
4. **Capacidade preditiva e causalidade clínica não demonstradas:** os modelos `NB2-HAC` não atingiram poder explicativo ou estabilidade suficiente para uso operacional em previsão de surtos ou atribuição causal direta entre chuva extrema e internações `A00–A09`.
5. **Pendência operacional Git:** todos os artefatos da `KW-08` permanecem como alterações locais (`working tree` + `untracked files`), aguardando revisão e **staging/commit nominal autorizado** pelo responsável pelo laboratório.

---

## 12. Decisão técnica recomendada

**Decisão:** **`Encerramento condicionado`** (`técnica e cientificamente pronto para encerramento da KW-08, com todos os critérios epistêmicos, reprodutibilidade, regressão 36/36 e consistência documental atendidos, condicionado apenas ao futuro staging/commit nominal autorizado pelo responsável`).

Não há recomendação de abertura imediata de `KW-09` preditiva sobre a mesma série curta sem ampliação de janela temporal, resolução espacial climática e desenho epidemiológico específico conforme o protocolo [kw08-4-iara-scientific-protocol.md](kw08-4-iara-scientific-protocol.md).
