# Revisão Adversarial (*Red-Team*) e Avaliação — Missão KW-04

Este documento preserva o histórico integral de auditoria adversarial independente conduzida por subagente `research` em contexto isolado (modo estritamente somente leitura) sobre os artefatos da **Missão KW-04**, cobrindo os 9 vetores de refutação da Seção 8 e a rubrica [docs/rubric-v1.md](../../docs/rubric-v1.md).

---

## 1. Auditoria Adversarial Independente — Rodada 1 (Pré-Correções)

A Rodada 1 avaliou os 9 vetores de refutação sobre os arquivos iniciais da KW-04 (conferindo `42/42` checksums `SHA-256`, `80/80` links relativos, privacidade limpa, preservação integral de KW-01/02/03 e `9/9 PASS` no `pytest`).

### Defeitos identificados na Rodada 1
- **Críticos:** Nenhum.
- **Maiores (`2`):**
  1. **M1 (Vetor 3 — Cobertura populacional climática):** `knowledge/kw-04/quality-diagnostic.md` (Dimensão 11) atribuía `44,7%` da população RMB (`2022`) aos `6` municípios sem estação INMET, quando os dados oficiais somam `874.886 / 2.370.545` = **`36,91%`**; além de `157.800` linhas INMET (Dimensão 1) frente a `157.776` linhas reais nos `18` CSVs.
  2. **M2 (Vetor 1 — Divergências de tamanho/volume):** `sources/kw-04/source-inventory.md` e `projects/kw-04/ingestion-architecture.md` exibiam tamanhos de revisão preliminar divergentes do manifesto final (`SIDRA 6803`: `2,6 KB` vs `44.921 B`; soma IBGE: `~106 KB` vs `150.197 B`; INMET `18` CSVs: `14,15 MiB` vs `13,60 MiB`; tráfego INMET: `~3–4 MB` vs `4,45 MiB`; TabNet: `8` arquivos/`~6,3 KB` vs `9` arquivos/`7,11 KiB`; PDFs SINISA: `1,25 MiB` vs `1,22 MiB`; `sinisa_snis_catalog_probe.json`: `19 KB` vs `22,66 KiB`; `SRC-02`/`03`: `2.037 B`/`3.400 B` vs `2.006 B`/`3.406 B`).
- **Menores (`4`):**
  1. **m1 (Vetor 4):** desalinhamento entre `feasibility-matrix.md` e `processing-plan.md` / `epidemiological-diagnostic.md` sobre confundidores (`ANS`, `rotavírus`, `renda`).
  2. **m2 (Vetor 8):** expressão ampla `"e métricas de qualidade"` em `evaluations/kw-04/quality-audit.md` §2 sem delimitar apenas o subconjunto recomputado em `pytest`.
  3. **m3 (Vetor 2):** `epi_a00_a09_diagnostics.csv` calculava taxa em `ano=2026` parcial sem coluna booleana `ano_incompleto`.
  4. **m4 (Vetor 7):** ausência de regras operacionais explícitas anti-vazamento (*scalers* por *fold* e congelamento de revisões futuras) na Q8 de `feasibility-matrix.md`.

### Pontuação e Veredito da Rodada 1
- **Notas (`docs/rubric-v1.md`):** Dim. 1 = `2`, Dim. 2 = `2`, Dim. 3 = `3`, Dim. 4 = `2`, Dim. 5 = `3`, Dim. 6 = `3` $\rightarrow$ **Total: `15 / 18` (`83,3%`)**.
- **Critério qualitativo (não puramente percentual):** reprovado apesar do piso numérico por manter **2 defeitos maiores factuais**.
- **Veredito da Rodada 1:** **`REPROVADO PARA COMMIT`**.

---

## 2. Correções Cirúrgicas Aplicadas Pós-Rodada 1

- **M1:** corrigidos em [knowledge/kw-04/quality-diagnostic.md](../../knowledge/kw-04/quality-diagnostic.md) os valores exatos **`36,91%`** (`874.886 / 2.370.545`) e **`157.776`** linhas horárias INMET, com asserção automatizada adicionada em [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py).
- **M2:** todos os tamanhos de arquivo e tráfego de rede em [sources/kw-04/source-inventory.md](../../sources/kw-04/source-inventory.md) e [projects/kw-04/ingestion-architecture.md](../../projects/kw-04/ingestion-architecture.md) alinhados exatamente com [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json) e [ingestion-log.json](../../sources/kw-04/ingestion-log.json).
- **m1:** adicionadas Seção 5 em [epidemiological-diagnostic.md](../../knowledge/kw-04/epidemiological-diagnostic.md) e Etapa 6 em [processing-plan.md](../../projects/kw-04/processing-plan.md) cobrindo `ANS`, `IBGE renda`, `COVID-19` e `rotavírus`.
- **m2:** delimitado explicitamente o escopo validado em [quality-audit.md](quality-audit.md) §2.
- **m3:** adicionada coluna `ano_incompleto` em [run_diagnostics.py](../../projects/kw-04/scripts/run_diagnostics.py) e [epi_a00_a09_diagnostics.csv](../../data/kw-04/derived/epi_a00_a09_diagnostics.csv) (com `taxa_bruta_res_100k` nula em `2026` e verificada em `pytest`).
- **m4:** explicitadas regras operacionais anti-vazamento na Q8 de [feasibility-matrix.md](../../projects/kw-04/feasibility-matrix.md).

---

## 3. Auditoria Adversarial Independente — Rodada 2 (Pós-Correções — *Histórico Superado pela Rodada 3*)

Um novo subagente `research` independente (contexto isolado, somente leitura) auditou o estado corrigido da KW-04 e confirmou a **resolução integral de todos os 6 defeitos da Rodada 1** (`M1`, `M2`, `m1`–`m4`), validando independentemente em disco: `42/42` arquivos brutos (`SHA-256`), `157.776` linhas INMET, `36,91%` (`874.886 / 2.370.545`) da população sem estação INMET, `93/93` links relativos íntegros, `0` vazamentos de privacidade/segredos, `0` *trailing whitespace*, preservação de KW-01/02/03 e `9/9 PASS` no `pytest`.

- **Defeitos remanescentes detectados na Rodada 2:**
  - **Críticos:** `0`.
  - **Maiores:** `0`.
  - **Menores (`2`):** `m-R2-1` (`"5 etapas"` vs. `6` etapas em `projects/kw-04/processing-plan.md` linha 29) e `m-R2-2` (faixa `"~90–107 MB"` vs. `80,6–117,9 MB` para os ZIPs externos INMET) — **ambos corrigidos em seguida** na preparação final pré-commit.

| Dimensão (`docs/rubric-v1.md`) | Nota (`0–3`) | Justificativa objetiva do auditor (Rodada 2) |
| :--- | :---: | :--- |
| **1. Rigor factual e rastreabilidade** | **3** | Todas as conclusões, métricas e `42/42` arquivos (`SHA-256` e tamanhos exatos) estão 100% ancorados em evidências verificáveis (`M1` e `M2` sanados). |
| **2. Aderência à taxonomia de 4 níveis** | **3** | Separação estrita entre `Disponível`, `Documentado`, `Exercitado` e `Validado` (`m2` sanado); informação histórica de `63` linhas mantida como não verificada. |
| **3. Reprodutibilidade técnica** | **3** | Ambiente isolado `uv`, scripts determinísticos em `stdlib` *(nota de errata posterior `m2`: apenas `run_diagnostics.py` é determinístico em `stdlib`; `collect_official_samples.py` importa `pypdf` e depende de rede)* e suíte `test_kw04_integrity.py` com `9/9 PASS` em reexecução limpa. |
| **4. Integridade estrutural e clareza** | **2** | Estrutura limpa, `93/93` links íntegros e `0` whitespace; `-1` apenas pelos 2 ajustes editoriais menores `m-R2-1` e `m-R2-2` (corrigidos pós-parecer). |
| **5. Análise crítica e registro de lacunas** | **3** | Exposição exemplar de todas as quebras, atrasos, viés `nipa`/`nrpa`, células pequenas, sobredispersão, `36,91%` sem INMET, `-5,0 °C`, 4 confundidores e regras anti-vazamento. |
| **6. Escopo, privacidade e segurança** | **3** | `0` vazamentos, `git diff --name-only` restrito a `README.md`, KW-01/02/03 preservados e `.venv/` fora do Git. |
| **Escore Total (Rodada 2)** | **17 / 18** | **`94,4%`** (todas as dimensões `>= 2`; dimensões `1, 2, 6` `= 3`; **zero falhas críticas ou maiores**). |

- **Limitações estruturais de independência declaradas:** auditoria conduzida por subagente automatizado da mesma plataforma em modo somente leitura/offline (não substitui revisão por pares humana externa nem reexecutou requisições HTTP externas ao vivo, baseando-se nos `42` snapshots preservados e recomputação independente em memória).
- **Veredito histórico da Rodada 2 (SUPERADO):** **`APROVADO PARA COMMIT`** — **superado expressamente pela Auditoria Independente Final (Rodada 3)** abaixo, que detectou novos defeitos não cobertos nas rodadas anteriores.

---

## 4. Auditoria Independente Final e Correções Integrais — Rodada 3 (Política Híbrida Opção C)

### 4.1 Resultado da Auditoria Independente Final (Portão Pré-Commit Anterior)
Na verificação independente final pré-commit em modo estritamente somente leitura (incluindo novo subagente `research` isolado), a pontuação caiu para **`14 / 18` (`77,8%`, `REPROVADO PARA COMMIT`)** na rubrica [docs/rubric-v1.md](../../docs/rubric-v1.md) (`Dim.1=2, Dim.2=3, Dim.3=2, Dim.4=2, Dim.5=3, Dim.6=2`), com **`0` Críticos**, **`4` Maiores (`M1–M4`)** e **`8` Menores (`m1–m8`)**:

- **Defeitos Maiores (`M1–M4`):**
  1. **M1:** `knowledge/kw-04/quality-diagnostic.md` (Dimensão 5) afirmava `"chuva/umidade vazia"` e `"horas 1682–1701"` no evento térmico `A201/2020`, quando em `inmet_A201_2020.csv` a chuva **não** estava vazia (`L1682 = 10,2 mm`, `L1691 = 0,2 mm`; apenas umidade estava vazia) e `1682–1699` são linhas CSV correspondentes a `16` horas `< 15 °C`.
  2. **M2:** `datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv` usa **ano de processamento `2024` (`1.627` AIHs)** e não **ano de atendimento `2024` (`1.795` AIHs; diferença `-168` AIHs / `-9,36%`)**, omissão repetida em 4 documentos e em `quality_metrics_summary.json`.
  3. **M3:** `ingestion-log.json` somava `1.863.740 B` (`1,78 MiB`) de 5 PDFs `"200-cached"` dentro de `total_bytes_downloaded = 7.423.303 B` (rede real = `5.559.563 B` / `5,30 MiB`); `data/kw-04/raw/` misturava `2` resumos gerados por script (`inmet_rmb_range_summary.json`, `sinisa_snis_catalog_probe.json`), `2` catálogos PA filtrados e `9` TabNet transcodificados sob o rótulo de respostas brutas; `20/42` arquivos estavam sem `output_file` no log.
  4. **M4:** ausência de política explícita de versionamento em `.gitignore` para os `15,58 MiB` em `data/kw-04/raw/`.
- **Defeitos Menores (`m1–m8`):** `m1` (`"agency"` genérico nos 5 PDFs); `m2` (afirmação `"scripts determinísticos em stdlib"` na Rodada 2 apesar de `collect_official_samples.py` usar `pypdf`/rede); `m3` (omissão da mudança de coordenadas em `A201`); `m4` (lacunas de cobertura em `test_kw04_integrity.py`); `m5` (código morto `cid_labels`, `import math`, `parse_pt_float` e ausência de `\n` no EOF); `m6` (omissão da coluna `2016` = `443` AIHs em `nipa`); `m7` (status superado da Rodada 2 no `README.md`/checklist); `m8` (contagem do bloco `16` horas `< 15 °C` e inclusão automática de `2026/Jul–Ago` em `months_complete`).

### 4.2 Decisão Formal e Correções Aplicadas
Mediante autorização expressa para correção integral sob a **Política Híbrida (Opção C)**:
- **M1:** descrição de `A201/2020` corrigida com exatidão em [quality-diagnostic.md](../../knowledge/kw-04/quality-diagnostic.md), [data-dictionary.md](../../knowledge/kw-04/data-dictionary.md), [run_diagnostics.py](../../projects/kw-04/scripts/run_diagnostics.py) e [quality_metrics_summary.json](../../data/kw-04/derived/quality_metrics_summary.json) (`16` horas `< 15 °C` nas linhas `1682–1699`; `L1682`: `-2,3 °C`, `10,2 mm` chuva, umidade vazia; `L1691`: `-5,0 °C`, `0,2 mm` chuva, umidade vazia; impacto na média `26,995 °C -> 26,958 °C`).
- **M2:** explicitação de `ano de processamento 2024` (`1.627` AIHs) vs. `ano de atendimento 2024` (`1.795` AIHs; `-168` AIHs) em toda a documentação, JSON derivado e suíte de testes.
- **M3 / m1:** [ingestion-log.json](../../sources/kw-04/ingestion-log.json) reconciliado **preservando integralmente timestamps e entradas originais**, separando `network_bytes_downloaded = 5.559.563 B` (`5,30 MiB`), `cached_bytes_read = 1.863.740 B` (`1,78 MiB`) e `total_payload_bytes = 7.423.303 B`; agências dos 5 PDFs corrigidas (`Ministério das Cidades (SNSA)` vs. `DATASUS / Ministério da Saúde`); `output_files` e `transformation` adicionados; `inmet_rmb_range_summary.json` e `sinisa_snis_catalog_probe.json` reposicionados para `sources/kw-04/`; os `42` artefatos classificados em 4 categorias em [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json).
- **M4 (Política Híbrida Opção C):** [`.gitignore`](../../.gitignore) atualizado para ignorar exclusivamente os `18` CSVs horários INMET (`data/kw-04/raw/inmet_A201_*.csv`, `data/kw-04/raw/inmet_A202_*.csv`, `13,60 MiB`), mantendo **`24` arquivos versionáveis (`1,98 MiB`)** no Git e suporte a reidratação verificada (`--rehydrate-inmet`) em [collect_official_samples.py](../../projects/kw-04/scripts/collect_official_samples.py) e [processing-plan.md](../../projects/kw-04/processing-plan.md).
- **m2–m8 e suíte `pytest` (`12` testes):** código morto e EOF newlines corrigidos; coordenadas `A201`/`A202` e coluna `2016` (`443` AIHs) em `nipa` documentadas; janela mensal principal revisada para `66` meses consolidados (`Jan/2021–Jun/2026`, corte mínimo de 3 meses excluindo `Jul–Set/2026`), preservando `68` meses apenas como sensibilidade sob alerta; [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) ampliado com verificação de clone limpo e teste condicional INMET.

### 4.3 Reavaliação Adversarial Independente (Pós-Correções — Rodada 3)

Um novo subagente `research` independente (`KW-04 Red-Team Post-Fix Auditor Round 3`, contexto isolado, estritamente somente leitura e sem chamadas de rede) auditou diretamente em disco todos os artefatos pós-correção, confirmando a **resolução integral de `M1–M4` e `m1–m8`** e executando com sucesso a suíte `pytest` nos dois cenários (`12 passed in 3.26s` local completo; `11 passed, 1 skipped in 3.49s` em `KW04_SIMULATE_CLEAN_CLONE=1`).

- **Defeitos remanescentes detectados na reavaliação da Rodada 3:**
  - **Críticos:** `0`.
  - **Maiores:** `0`.
  - **Menores (`1`, não bloqueante):** `m-R3-1` — em `projects/kw-04/scripts/collect_official_samples.py` (linhas `528–553`, `258`, `462`), o fluxo completo de re-coleta do zero (`write_manifests()`) ainda não emite `zip_entry`/`crc32`/`category_counts` nos mesmos campos do manifesto reconciliado nem `"transformation"` via `record_log()`, embora o fluxo `--rehydrate-inmet` (para clone limpo) e o manifesto versionado em disco estejam 100% íntegros (registrado para alinhamento eventual na KW-05 caso ocorra nova coleta integral).

| Dimensão (`docs/rubric-v1.md`) | Nota (`0–3`) | Justificativa objetiva do auditor (Rodada 3 Pós-Correções) |
| :--- | :---: | :--- |
| **1. Rigor factual e rastreabilidade** | **3** | 100% dos valores, `42/42` checksums `SHA-256`, episódio `A201/2020` (`L1682–1699`), `proc` vs. `atend` (`1.627` vs. `1.795`), rede vs. cache (`5.559.563` vs. `1.863.740 B`), fórmulas SINISA Água/Esgoto e `36,91%` conferidos diretamente em disco. |
| **2. Aderência à taxonomia de 4 níveis** | **3** | Separação rigorosa entre `Disponível`, `Documentado`, `Exercitado` e `Validado`; escopo delimitado em `quality-audit.md`; `63` registros históricos do IARA mantidos como não verificados. |
| **3. Reprodutibilidade técnica** | **2** | Ambiente `uv` isolado, `--rehydrate-inmet`, `run_diagnostics.py` determinístico e `pytest` (`12 passed` / `11 passed, 1 skipped`); `-1` pela observação menor `m-R3-1` caso o coletor completo fosse reexecutado do zero. |
| **4. Integridade estrutural e clareza** | **3** | Todos os `M1–M4` e `m1–m8` sanados sem resíduos; sondas reposicionadas em `sources/kw-04/`; links relativos, UTF-8, trailing whitespace e EOF newlines íntegros. |
| **5. Análise crítica e registro de lacunas** | **3** | Exposição exemplar de quebras (`Ananindeua -93,2%`), defasagens (`2023/Dez 46,34%`, janela `66` meses), rupturas `IBGE`/`SINISA`, viés `nipa`/`nrpa`, `A202`, `A201/2020`, 4 confundidores e bloqueio Go/No-Go para ML em `N=72`. |
| **6. Escopo, privacidade e segurança** | **3** | `0` vazamentos, `0` staged, apenas `.gitignore` e `README.md` modificados entre rastreados, `46` arquivos untracked esperados sob Opção C, KW-01/02/03 100% preservados. |
| **Escore Total (Rodada 3)** | **17 / 18** | **`94,4%`** (todas as dimensões `>= 2`; Dim. `1, 2, 6` `= 3`; **zero defeitos críticos ou maiores**). |

- **Limitações estruturais de independência declaradas:** auditoria conduzida por subagente automatizado da mesma plataforma em modo estritamente somente leitura e offline, não substituindo revisão humana externa por pares e sem reexecução HTTP ao vivo das APIs externas ou de `--rehydrate-inmet` em rede.
- **Veredito explícito da Rodada 3 (Pós-Correções):** **`APROVADO PARA COMMIT`** *(sujeito à confirmação explícita de autorização de `git add` / `git commit` pelo responsável pelo laboratório)*.
