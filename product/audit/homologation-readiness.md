# Prontidão para Homologação e Plano de Validação com Usuários Reais (`Bloco G`) — IARA Data Hub (PD-08)

> **Regra Epistêmica Inviolável (`AGENTS.md` e PD-08 §9):** Nenhuma sessão com usuários reais foi executada até esta etapa. Nenhuma entrevista ou métrica empírica foi simulada. A validação empírica com usuários permanece estritamente **`Documentado` (pendente)**.

---

## 1. Revisão das Jornadas JTBD e dos `4` Testes Conceituais Planejados

Ao cruzar a implementação verificada (`M1`–`M8`) com as `10` hipóteses comportamentais (`HIP-01`..`HIP-10`) e as `4` tarefas conceituais definidas em [user-validation-plan.md](../discovery/user-validation-plan.md):

| Jornada / Tarefa Conceitual | Fluxo Implementado na Aplicação | Prontidão Técnica para Sessão | Principal Risco Cognitivo a Medir com Humanos |
| :--- | :--- | :--- | :--- |
| **Tarefa 1 — Prioridade Territorial sem Ranking Único (`M1 -> M2`)** | `M2Territorial.tsx` apresenta cenários `A–D`, amplitude de variação, exclusão `SINISA n=5` e alerta de falácia ecológica (`D-08`) | **Pronta** | Gestores (`ARQ-02`) ainda buscarem "qual é o primeiro lugar geral" ou subestimarem municípios com lacuna de dados (`HIP-01`). |
| **Tarefa 2 — Lacuna vs Zero Real (`M3` + `M4`)** | `M3` separa `2026*` (`9m` parcial) de `2025` (`12m`); `M4` separa fisicamente `SNIS` \| `SINISA` e exibe `GM = Não` sem imputar `0%` | **Pronta** | Público geral e gestores confundirem queda de volume `2026*` parcial com queda real epidemiológica (`HIP-03`, `HIP-04`). |
| **Tarefa 3 — Auditoria da Origem via Ficha `11` Campos (`M1` / `M3` -> Drawer -> `M8`)** | Modal `11` campos em um clique em todos KPIs e cabeçalhos, conectado a `M8` com `?aba=protocolos` corrigido (`D-10`) | **Pronta** | Sobrecarga textual em usuários não acadêmicos (`HIP-02`, tempo `< 60s`). |
| **Tarefa 4 — Leitura do Resultado Inconclusivo em Belém (`M5 -> M6 -> M8`)** | `M6` separa `9` blocos, corrige frase `70/72` (`D-06`), explicita potência prospectiva Monte Carlo + ressalva `n=5` exata e separa matriz em `M8` | **Pronta** | Usuários interpretarem `p >= 0,05` ou potência `22,1%` como "comprovação de que chuva/saneamento não influenciam diarreia" (`HIP-07`). |

---

## 2. Protocolo Objetivo de Execução da Homologação com Usuários Reais

### 2.1 Amostra, Perfis e Critérios de Recrutamento
- **Meta de amostra piloto:** **`12` a `16` participantes** (`3–4` por arquétipo: `ARQ-01` Pesquisadores, `ARQ-02` Gestores Públicos, `ARQ-03` Estudantes/Educadores, `ARQ-04` Jornalismo/Sociedade Civil), todos com atuação real na RMB/Amazônia ou experiência prévia com bases públicas equivalentes, mediante **TCLE explícito** e anonimização integral.

### 2.2 Estrutura de Sessão (`45–55 min` por participante, protocolo *think-aloud*)

| Sessão / Bloco | Perfil Foco | Tarefa Objetiva (Sem Indução) | Indicador de Sucesso (`Pass`) | Erros Observáveis a Registrar |
| :--- | :--- | :--- | :--- | :--- |
| **S1 — Decisão Territorial (`M2 + M4`)** | `ARQ-02` | Identificar município prioritário justificando qual cenário (`A–D`) adotou e explicar a situação de esgoto de `Benevides` | `>= 75%` escolhem e defendem um cenário sem afirmar "ranking único"; `>= 80%` distinguem `GM = Não` de `0%` | Tratar `Cenario A` como verdade única (`RUI-01`); ler ausência `SINISA` como `0%` de cobertura (`RUI-04`) |
| **S2 — Vigilância & Série Parcial (`M1 + M3 + M5`)** | `ARQ-02`, `ARQ-04` | Responder se houve melhora real das internações em `2026*` vs `2025`, distinguir residente vs atendido em `Belém` e avaliar chuva em `Ananindeua` | `>= 80%` recusam comparação direta `2026*`/`2025`; explicam `AIH != pessoa` e bloqueio de chuva em `Ananindeua` | Concluir queda em `2026*` (`RUI-05`); tratar `AIH` como pessoas únicas (`RUI-03`); extrapolar chuva de Belém para Ananindeua |
| **S3 — Evidência Inconclusiva (`M6 + M8`)** | `ARQ-01`, `ARQ-03`, `ARQ-04` | Interpretar correlação bruta vs `70/72 p >= 0,05` e potência `22,1%`; localizar definição metodológica e citação oficial | `>= 75%` formulam "inconclusivo / sem evidência firme nos dados atuais"; `>= 75%` encontram Ficha `11` campos em `< 60s` | Concluir "efeito zero provado" ou atribuir causalidade direta (`RUI-02`); ignorar limitações amostrais |
| **S4 — Acessibilidade & Uso Móvel** | Todos (`+ 1–2` usuários de leitor de tela/teclado) | Completar tarefa principal via teclado apenas (`Tab`/`Enter`/`Esc`) e em tela estreita (`~390px`) | Zero travamentos de foco ou conteúdo inacessível sem mouse | Armadilha de foco no Drawer; impossibilidade de ler tabela alternativa |

### 2.3 Critérios de Encerramento da Homologação e Registro
1. **Critérios de aprovação da rodada:**
   - Taxa de erro conceitual grave (`RUI-01..05`) **`<= 25%`** após ajustes de copy/UX em pelo menos `3` dos `4` arquétipos.
   - Zero defeitos críticos (`Crítico`) de navegação, congelamento ou erro `4xx/5xx` observados em uso real.
   - Zero vazamentos ou suspeitas infundadas de falha técnica (`HIP-09`).
2. **Modelo padronizado de registro de feedback** (armazenar futuramente apenas de forma anonimizada em `evaluations/pd-09/`):
   - `sessao_id`, `perfil_arq`, `dispositivo_viewport`, `tarefa_id`, `tempo_segundos`, `sucesso_bool`, `erro_observado_codigo` (`RUI-*`), `citacao_literal_usuario`, `observacao_pesquisador`, `acao_ux_sugerida`.
