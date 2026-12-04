# Ficha de Observação de Sessão (`H-01`) — IARA Data Hub

> **Governança (`AGENTS.md`):** Nenhuma ficha foi preenchida até o momento (**`Documentado` / `Pendente de Validação`**). Os campos abaixo devem distinguir estritamente **citação literal ou ação observada (`Fato`)** de **interpretação do moderador (`Inferência`)**, sem inserir dados pessoais identificáveis.

---

## 1. Cabeçalho da Sessão (Anonimizado)

- **Código do Participante:** `H01-P__-ARQ0_` (preencher no ato)
- **Data da Sessão (YYYY-MM-DD):** `____-__-__` | **Duração Total (min):** `___`
- **Versão Testada:** `RC-H01` (`release_id: 2026-12-kw08-6`)
- **Ambiente:** `SO: __________` | `Navegador/Versão: __________` | `Viewport: ______` | `Tecnologia Assistiva: ______________`
- **TCLE Assinado (Fora do Git):** `[ ] Sim (chave local)` | `[ ] Não (sessão não iniciada)`

---

## 2. Registro Objetivo por Tarefa (`T-01` a `T-10` — Métricas `Bloco 4`)

| Tarefa | Status (`L0` / `L1` / `L2` / `N/A`) | Tempo (`s`) | Erros / Desvios de Navegação (`Fato observado`) | Código de Erro (`RUI-*` / `NAV-*` / `A11Y-*`) | Citação Literal do Participante (`Fato`) | Nota Analítica do Moderador (`Inferência`) | Confiança (`1–5`) |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **`T-01`** | | | | | | | |
| **`T-02`** | | | | | | | |
| **`T-03`** | | | | | | | |
| **`T-04`** | | | | | | | |
| **`T-05`** | | | | | | | |
| **`T-06`** | | | | | | | |
| **`T-07`** | | | | | | | |
| **`T-08`** | | | | | | | |
| **`T-09`** | | | | | | | |
| **`T-10`** | | | | | | | |

---

## 3. Catálogo Padronizado de Códigos de Erro Observáveis

| Código | Descrição Operacional do Erro | Dimensão |
| :--- | :--- | :--- |
| **`RUI-01`** | Toma `Cenário A` (ou coluna isolada) em `M2` como ranking único definitivo | Interpretação territorial |
| **`RUI-02`** | Lê `p >= 0,05` (`70/72`) ou potência `22,1%` como prova de efeito nulo — ou atribui causalidade direta à chuva | Compreensão científica |
| **`RUI-03`** | Trata quantidade de `AIHs` como pessoas únicas ou incidência populacional, ou `A00–A09` como 100% hídrica | Leitura epidemiológica |
| **`RUI-04`** | Lê `GM 2024 = Não` / `IES0001` ausente em `M4` como `"0% de cobertura de esgoto"` | Lacuna vs Zero Real |
| **`RUI-05`** | Compara `2026*` parcial (`9m`) com `2025` (`12m`) concluindo redução real de casos | Recorte temporal parcial |
| **`RUI-06`** | Extrapola chuva de Belém para município sem estação (`6/8`) ou lê completude `0%` como `0 mm` | Restrição espacial `M5` |
| **`RUI-07`** | Destaca apenas `1` dos `4` lags ou `2/72` modelos pontuais ignorando ajuste múltiplo e limitações | Seleção pós-hoc |
| **`RUI-08`** | Confunde internação hospitalar atendida (`MUNIC_MOV`) com risco local dos residentes (`MUNIC_RES`) | Fluxo hospitalar |
| **`NAV-01..03`** | Perda de contexto (`territorio`/`periodo`), não localização do retorno ou abandono de rota | Usabilidade e navegação |
| **`A11Y-01..04`** | Falha de foco por teclado, tabela/gráfico incompreensível por leitor de tela, modal sem saída ou rótulo ambíguo | Acessibilidade assistiva |

---

## 4. Verificação de Desfecho Pós-Sessão (`Obrigatório antes de salvar`)

- [ ] Nenhuma informação nominal (nome, e-mail, unidade específica, voz/vídeo ou caminho pessoal) presente na ficha.
- [ ] Citações literais claramente separadas das inferências do moderador.
- [ ] Métrica de confiança (`1–5`) mantida separada dos indicadores de acerto/erro (`RUI-*`).
