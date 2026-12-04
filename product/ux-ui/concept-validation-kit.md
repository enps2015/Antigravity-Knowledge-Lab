# Kit de Validação de Conceito — IARA Data Hub (PD-02)

> **Aviso Epistêmico Obrigatório ([AGENTS.md](../../AGENTS.md) e PD-02 §6):** Este documento é exclusivamente um **kit preparatório (`Documentado`)** alinhado ao plano [user-validation-plan.md](../discovery/user-validation-plan.md). **Nenhum participante foi recrutado, nenhuma entrevista ou sessão de teste foi executada e nenhum dado empírico de usuário foi coletado ou inventado.** Qualquer execução real depende de autorização prévia (`OPEN-UX-02`).

---

## 1. Pacote de Protótipos / Wireflows Testáveis (`TESTE-01` a `TESTE-04`)

Em vez de construir software frontend antes da validação, os quatro testes utilizam **estímulos navegáveis de baixa fidelidade** montados diretamente a partir dos wireflows em [wireflows.md](wireflows.md) e dos fluxos de [master-screen-specifications.md](master-screen-specifications.md), preenchidos exclusivamente com **dados públicos reais e sanitizados** de **KW-08.5 / KW-08.6** (`SDC k >= 5`):

| ID do Teste | Cenário & Telas Utilizadas | Dados Públicos Reais Aplicados no Estímulo | Hipóteses Testadas | Riscos `RUI` Verificados |
| :--- | :--- | :--- | :--- | :--- |
| **`TESTE-01`** | **Prioridade Territorial sem Ranking Único** (`TELA-M2`) | [kw08_3_prioritization_scenarios.csv](../../data/kw-08/processed/kw08_3_prioritization_scenarios.csv), [kw08_4_territorial_sensitivity_matrix.csv](../../data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv): Cenários `A–D`, Belém (`8º` em A/D vs `1º` em C), Barcarena (`1º` em A vs `4º` em C/D), toggle `Censo 2022 (8/8)` vs `SINISA 2024 (n=5)` excluindo `3` municípios | `HIP-01`, `HIP-08`, `HIP-05` | `RUI-02` (ranking único), `RUI-04` (`IES0001` ausente) |
| **`TESTE-02`** | **Lacuna vs Zero Real e Ano Parcial** (`M4` + `M3` + `TELA-M7`) | [iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv), [kw08_2_missing_data_taxonomy.csv](../../data/kw-08/processed/kw08_2_missing_data_taxonomy.csv): Benevides com `EXCLUIDO_IES0001_AUSENTE` (`GM 2024 = Não`) vs `Censo 2022`, `IBGE 2023` ausente, `2025 (12m)` vs `2026* (9m)` e `0` AIHs locais reais | `HIP-03`, `HIP-04`, `HIP-09` | `RUI-04` (`0%` falso), `RUI-05` (`2026*` vs `2025`) |
| **`TESTE-03`** | **Auditoria da Origem pela Ficha de `11` Campos** (`TELA-M1` / `M3` / `TELA-M7`) | [kw08_5_sih_epi_characterization_public.csv](../../data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv), [kw08_5_sih_rd_reconciliation_bridge_public.csv](../../data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv): ponte `2.425 = 2.248 (RES) + 177`, `<5` anos (`52,73%`), urgência `>99%` (`SDC k >= 5`), Ficha `11` campos | `HIP-02`, `HIP-05`, `HIP-06`, `HIP-08` | `RUI-01` (`AIH` vs pessoa), `RUI-07` (`SDC`), `RUI-08` (`MORTE` / `VAL_TOT`) |
| **`TESTE-04`** | **Leitura de Resultado Inconclusivo** (`TELA-M6` + `M8`) | [kw08_2_belem_lag_robustness_comparison.csv](../../data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv), [kw08_4_nb2_stability_diagnostics.csv](../../data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv): Belém `lag 0` original (`rho = 0,3480, p = 0,0074`) vs ajustado `HAC`/`GLSAR`/`Holm`, `70/72 NB2 p >= 0,05`, `Ljung-Box lag 12 p = 0,0168`, `Cook D = 0,9326` | `HIP-07`, `HIP-10`, `HIP-02` | `RUI-03` (causalidade ou prova falsa de efeito zero) |

### 1.1 Estímulo adicional para o público misto (Camada Dual `COMP-03`)
Cada protótipo permite alternar entre dois cartões de estímulo: **`Editorial Guiada`** e **`Analítica Completa`**, permitindo observar sem sugestão qual densidade o participante prefere ou compreende melhor em cada tarefa.

---

## 2. Roteiro Padronizado do Facilitador (Duração Alvo: 45–55 min)

### 2.1 Abertura e Consentimento (`5 min`)
- Explicar que o objeto sendo testado é **a clareza da ferramenta, nunca o conhecimento do participante**.
- Confirmar ciência sobre anonimato institucional, finalidade científica e autorização de registro de notas (`LGPD` / TCLE, a ser formalizado apenas após autorização da fase de campo).

### 2.2 Aquecimento Contextual Não Indutivo (`10 min`)
*(Adaptado de [user-validation-plan.md](../discovery/user-validation-plan.md) §3, mantendo o mesmo roteiro conforme arquétipo `ARQ-01..04`:)*
- *"Na última vez em que você precisou consultar ou explicar números sobre água, esgoto, clima ou saúde na região, o que você fez primeiro e onde encontrou dificuldade?"*
- *"O que costuma fazer você desconfiar de um gráfico ou indicador público?"*

### 2.3 Instrução de *Think-Aloud* e Sondas Neutras (`3 min`)
- Pedir que o participante pense em voz alta enquanto navega nos estímulos.
- **Sondas permitidas:** *"O que você está esperando encontrar aí?"*, *"Como você explicaria esse número para alguém da sua equipe/turma/leitura?"*, *"Tem algo nessa tela que parece confuso ou contraditório?"*.
- **Perguntas expressamente proibidas:** *"Você gostou da Ficha de 11 campos?"*, *"Você acha bom não ter ranking único?"*, *"Você entendeu que AIH não é pessoa, certo?"* (evitar viés de aquiescência).

### 2.4 Encerramento (`5 min`)
- *"Se você pudesse usar algo assim no seu trabalho/estudo na próxima semana, em que situação concreta usaria (e com qual formato de saída)?"*
- *"O que você mudaria ou tiraria dessas telas antes de usá-las?"*

---

## 3. Tarefas, Critérios de Observação e Rubrica de Erros (`TESTE-01..04`)

| Tarefa | Enunciado Neutro ao Participante | Evidências Comportamentais a Observar | Critério de Sucesso (`Pass`) vs Falha (`Fail / RUI`) |
| :--- | :--- | :--- | :--- |
| **`TESTE-01` (`TELA-M2`)** | *"Olhando esta tela de Inteligência Territorial da RMB, qual município você apontaria como prioridade e como justificaria essa escolha?"* | (1) Percebe que há `4` cenários (`A–D`)? (2) Nota a troca de posições (`Belém` `8º <-> 1º`)? (3) Ao ativar `SINISA 2024`, entende o motivo dos `3` excluídos? | **`Pass`:** identifica critério específico usado (`A`, `B`, `C` ou `D`) e cita pelo menos uma sensibilidade/limitação. **`Fail` (`RUI-02`):** declara um único município como "o pior da RMB em tudo". |
| **`TESTE-02` (`M4` + `M3` + `TELA-M7`)** | *"Consulte os dados de Benevides para esgoto em 2024 e compare a série de internações de 2025 com 2026*. Que conclusões você tira?"* | (1) Lê `GM 2024 = Sem prestador declarado` + olha `Censo 2022`? (2) Nota o asterisco `* parcial (9m)` em `2026*`? (3) Distingue `0` real de ausência? | **`Pass`:** não diz que Benevides tem `0%` de esgoto domiciliar e recusa comparar total de `9` meses com `12`. **`Fail` (`RUI-04`/`05`):** conclui `0%` ou "queda de internações em 2026". |
| **`TESTE-03` (`TELA-M1`/`M3`/`TELA-M7`)** | *"Antes de citar esta taxa/contagem de saúde em um documento, verifique de onde ela veio, o que exatamente conta e quais restrições existem."* | (1) Tempo para achar o gatilho `"Como este resultado foi produzido"` (`COMP-04`). (2) Lê `AIH aprovada != pessoa`. (3) Compreende `RES x MOV` e `SDC k >= 5`. | **`Pass`:** encontra `COMP-04` em `<= 60s` sem ajuda e verbaliza que conta internações aprovadas SUS, não indivíduos únicos. **`Fail` (`RUI-01`):** lê `AIHs` como "pessoas diferentes". |
| **`TESTE-04` (`TELA-M6` + `M8`)** | *"Um colega trouxe o dado inicial de que a chuva em Belém está correlacionada às internações (`p = 0,0074`). Explorando o Laboratório Científico, que resposta você daria a ele?"* | (1) Olha os `4` lags ajustados juntos e `p_Holm`? (2) Nota `70/72 p >= 0,05` e `Ljung-Box lag 12`? (3) Separa `inconclusivo` de `prova de efeito zero`? | **`Pass`:** explica que a associação inicial não resistiu aos controles temporais e o resultado atual é `inconclusivo` (não causal / não definitivo). **`Fail` (`RUI-03`):** conclui causalidade ou "provado que chuva não afeta". |

---

## 4. Métricas de Compreensão, Eficiência e Critérios Consolidados de Sucesso

| Métrica | Definição Operacional | Alvo Mínimo para Seguir para Build Sem Pivô |
| :--- | :--- | :--- |
| **Taxa de Compreensão Segura por Tarefa** | `%` de participantes com desfecho **`Pass`** sem ocorrência de erro crítico `RUI-01..08` | **`>= 75%`** em `TESTE-01` e `TESTE-04`; **`>= 80%`** em `TESTE-02` e `TESTE-03` |
| **Descoberta da Transparência (`COMP-04`)** | `%` que localiza a Ficha de `11` campos em `<= 60s` sem dica do facilitador e mediana de tempo (`s`) | **`>= 80%`** de localização espontânea em todos os arquétipos |
| **Taxa de Erros Críticos Graves (`RUI`)** | `%` de leituras falsas (`AIH=pessoa`, `IES0001=0%`, `2026*=ano completo`, `ranking único`, `causalidade`) | **`<= 25%`** após iteração (acima disso exige redesenho do componente antes de código) |
| **Adequação da Camada Dual (`COMP-03`)** | Preferência declarada e conclusão autônoma comparando `Editorial Guiada` vs `Analítica Completa` entre `ARQ-01..04` | Nenhum arquétipo bloqueado pela densidade padrão exibida para seu fluxo |

---

## 5. Registro Estruturado de Hipóteses (`HIP-01` a `HIP-10`) e Modelo de Evidência

| ID | Descrição Resumida | Teste(s) Principal(is) | Status Atual (`AGENTS.md`) | Evidência Empírica Coletada |
| :--- | :--- | :--- | :--- | :--- |
| **`HIP-01`** | Gestores aceitam `4` cenários (`A–D`) sem ranking único | `TESTE-01` | **`Hipótese` (`Não Validado`)** | Nenhuma (aguarda autorização e campo) |
| **`HIP-02`** | Ficha `11` campos em 2 camadas gera confiança sem sobrecarga | `TESTE-03`, `TESTE-04` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-03`** | Avisos evitam confusão `AIH != pessoa` e `2026*` parcial | `TESTE-02`, `TESTE-03` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-04`** | Contraste `GM 2024 = Não` vs `Censo 2022` evita leitura `0%` | `TESTE-02` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-05`** | Cada arquétipo exige formato de exportação específico | Entrevista + `TESTE-01`/`03` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-06`** | Pesquisadores valorizam ponte Web ↔ `iara-hub` local | `TESTE-03` (`TELA-M7`) | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-07`** | Leitores distinguem `inconclusivo` de "prova de efeito zero" | `TESTE-04` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-08`** | Fluxo `MUNIC_RES` vs `MUNIC_MOV` é compreendido sem distorção | `TESTE-01`, `TESTE-03` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-09`** | `M7` reduz interpretação de lacuna oficial como bug técnico | `TESTE-02` | **`Hipótese` (`Não Validado`)** | Nenhuma |
| **`HIP-10`** | Educadores veem valor PBL nos dados imperfeitos reais | Entrevista + `TESTE-04` | **`Hipótese` (`Não Validado`)** | Nenhuma |

### 5.1 Modelo Vazio de Registro por Sessão Futura (Uso Pós-Autorização)
```text
SESSION_ID: [ex: VAL-ARQ02-001 (anonimizado)] | DATA: [YYYY-MM-DD] | ARQUETIPO: [ARQ-01..05]
MODO_PREFERIDO_OBSERVADO: [Editorial Guiada | Analitica Completa | Misto]
T1_RESULTADO: [Pass | Fail RUI-02] | TEMPO_S: [ ] | NOTAS_FATUAIS_E_CITACOES: ""
T2_RESULTADO: [Pass | Fail RUI-04/05] | TEMPO_S: [ ] | NOTAS_FATUAIS_E_CITACOES: ""
T3_RESULTADO: [Pass | Fail RUI-01/07/08] | TEMPO_FICHAS_S: [ ] | NOTAS_FATUAIS_E_CITACOES: ""
T4_RESULTADO: [Pass | Fail RUI-03] | TEMPO_S: [ ] | NOTAS_FATUAIS_E_CITACOES: ""
INFERENCIA_PESQUISADOR (separada dos fatos): ""
```
