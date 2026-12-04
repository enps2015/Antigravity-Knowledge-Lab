# Auditoria Epidemiológica e Metodológica (`Bloco C`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Verificação presencial nas interfaces (`apps/web/src/modules/*.tsx`, `TransparencyDrawer.tsx`, `KpiCard.tsx`) e payloads JSON para confirmar se todas as `12` salvaguardas epidemiológicas aparecem visivelmente nas telas ao usuário final, e não apenas em relatórios técnicos internos. Nível epistêmico de presença em tela: **`Validado`**; risco residual após `D-08`: **`Baixo`**.

---

## 1. Matriz de Presença em Tela dos 12 Princípios Metodológicos

| # | Princípio Epidemiológico / Metodológico Obrigatório | Tela(s) Onde Aparece Visivelmente | Verificação & Observação de Auditoria (`PD-08`) | Status / Risco |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **AIH não equivale a pessoa única** (múltiplas internações/reinvisitas) | `M1Overview.tsx`, `M3Health.tsx`, `TransparencyDrawer.tsx` | Exibido no subtítulo do gráfico `M1` (`AIHs aprovadas SUS != pessoas unicas`), na nota de tela adicionada em `M1` (`D-08`) e nos alertas/fichas de `M3`. | **`Validado`** / `Baixo` |
| **2** | **AIH não equivale a incidência populacional** (demanda assistencial aprovada SUS) | `M1Overview.tsx`, `M3Health.tsx`, `M8EvidenceMethods.tsx` | Explicado no bloco de contraste/nota metodológica em `M1` (`D-08`), nos cabeçalhos e Ficha de `M3` (`denominador SUS-dependente / bruta`), e no protocolo `M8`. | **`Validado`** / `Baixo` |
| **3** | **CID-10 `A00–A09` não equivale automaticamente a veiculação hídrica** | `M1Overview.tsx`, `M3Health.tsx` | Exibido na tabela CID-10 `A00–A09` em `M3` (`nota_epistemica_transmissao`: etiologia multicausal — alimentos, contato, viral/bacteriana) e reforçado em `M1` (`D-08`). | **`Validado`** / `Baixo` |
| **4** | **Município de residência (`MUNIC_RES`) e atendimento (`MUNIC_MOV`) são dimensões distintas** | `M1Overview.tsx`, `M3Health.tsx`, `M2Territorial.tsx` | Abas e quadros dedicados em `M3` (ponte `2.248 + 177 = 2.425` e razão `MOV/RES` em `M2`), além de verbete específico no glossário `M8`. | **`Validado`** / `Baixo` |
| **5** | **Óbitos em AIHs hospitalares não equivalem a letalidade epidemiológica** | `M3Health.tsx`, `M8EvidenceMethods.tsx` | Exibido explicitamente na seção de perfil clínico e desfechos de `M3` (`obito_hospitalar_morte`: óbito em internação SUS != letalidade populacional de doença). | **`Validado`** / `Baixo` |
| **6** | **`VAL_TOT` não equivale a custo econômico total** (repasse/tabela SUS) | `M1`, `M2`, `M3`, `M4`, `M8` | Rótulo explícito `"Repasse SIH VAL_TOT (R$ != custo)"` em `M3` e notas nas fichas de transparência (`M8`). | **`Validado`** / `Baixo` |
| **7** | **`SNIS` e `SINISA` mantêm regimes separados** | `M1Overview.tsx`, `M4Sanitation.tsx`, `M7DataQuality.tsx` | Separação física em dois gráficos e duas tabelas distintas em `M4` (`Regime 1 — SNIS 2017–2022` vs `Regime 2 — SINISA 2023–2024`), com proibição explícita de concatenação. | **`Validado`** / `Baixo` |
| **8** | **Ausência de declaração (`GM = Não` / `MISSING_*`) não equivale a zero** | `M2`, `M3`, `M4`, `M5`, `M7` | Badge visual hachurado (`MISSING_DECLARATION_NEG`, `MISSING_STRUCTURAL`, `MISSING_COLLECTION_FAIL`), preservação explícita de `Benevides`, `Santa Bárbara` e `Santa Izabel` em `M4` e `ZERO_REAL` separado (`DIAS_PERM == 0`: `46`/`59`). | **`Validado`** / `Baixo` |
| **9** | **Ausência de estação meteorológica não equivale a ausência de fenômeno climático** | `M1Overview.tsx`, `M5Climate.tsx` | Em `M5`, selecionar qualquer dos `6/8` municípios sem estação exibe `MISSING_NO_STATION` ("ausencia de estacao local != ausencia de chuva/calor") com distância apenas geométrica. | **`Validado`** / `Baixo` |
| **10** | **Cobertura espacial limitada (`2/8`) não permite extrapolação indiscriminada** | `M1`, `M5`, `M6` | `M5` bloqueia séries climáticas para `6/8` municípios; `M6` exibe aviso `HEUR-04` sempre que o usuário seleciona município distinto de Belém (`1501402`). | **`Validado`** / `Baixo` |
| **11** | **Correlação não demonstra causalidade** | `M5Climate.tsx`, `M6ScientificLab.tsx`, `M8EvidenceMethods.tsx` | Explícito no contraste editorial de `M1`/`M6`, nos `9` blocos de enquadramento científico de `M6` e nos filtros da matriz `M8` (`correlacao ecologica observacional`). | **`Validado`** / `Baixo` |
| **12** | **Falácia ecológica explicitamente contemplada** | `M2Territorial.tsx`, `M4Sanitation.tsx`, `M6ScientificLab.tsx`, `M8EvidenceMethods.tsx` | Presente no glossário `M8`, nos blocos `M6`, e agora exibida explicitamente em `M2` (matriz de cenários `A–D`) e `M4` (painel municipal de saneamento) após correção `D-08`. | **`Validado`** / `Baixo` |

---

## 2. Achado de Auditoria (`D-08`) e Risco Residual

- **Discrepância identificada (`D-08` — `Médio/Baixo`, `Defeito confirmado`):** antes da PD-08, o termo e aviso de *falácia ecológica* apareciam principalmente em `M6`/`M8`, mas não nas telas territoriais e de saneamento (`M2` e `M4`), e `M1` deixava `CID-10 A00–A09 != veiculação hídrica` para o `M3`.
- **Correção aplicada:** incluídos quadros/alertas sintéticos diretamente visíveis nas telas de `M1`, `M2` e `M4`, sem sobrecarregar a leitura editorial.
- **Limitação pendente (externa):** se leitores leigos ou gestores efetivamente compreendem esses alertas sem confundir `2026*` parcial ou `GM = Não` continua dependendo de testes empíricos com usuários reais (**`Validação pendente`**, `Bloco G`).
