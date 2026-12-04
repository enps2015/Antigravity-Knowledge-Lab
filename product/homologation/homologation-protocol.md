# Protocolo Geral de Homologação Controlada (`H-01`) — IARA Data Hub

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este protocolo encontra-se no nível **`Documentado` (Pendente de Validação)** até a realização efetiva de sessões com usuários reais (`ARQ-01` a `ARQ-04`), testes reais em leitores de tela (`Bloco 5`) e conferência pós-deploy (`Bloco 6`). Nenhuma entrevista foi realizada ou simulada; **satisfação subjetiva nunca substitui compreensão conceitual ou desempenho observável em tarefa**.

---

## 1. Versão Candidata Congelada (`RC-H01`) e Escopo

- **Versão congelada sob avaliação:** `RC-H01` (estado pós-`PD-08`, branch `main`, commit base `f03302ff5c9bdbbe25f4c662dc432acda6034c58`, hash composto de `apps/web/src/`: `80f12ace8733b26ccd58e0118c8690855f3b23275cdf088d3799c9da2128bd94`).
- **Bundle público congelado:** `release_id = 2026-12-kw08-6` (`563.399` bytes, `11` artefatos aprovados no Portão SDC, manifesto `dac0472ae419ed80fcbcb635f0f9c0e20997072c179be39624918b6e33486fb1`, zero artefatos `Option C`).
- **Regra de congelamento:** durante toda a janela de homologação controlada, nenhuma nova funcionalidade é adicionada, nenhum dado histórico `KW-01`–`KW-08` é alterado e qualquer defeito bloqueante encontrado segue o fluxo formal de severidade e triagem ([severity-and-priority-rubric.md](severity-and-priority-rubric.md)).

---

## 2. Estrutura Operacional das Sessões (`50–60 min`)

| Etapa | Duração | Responsável / Instrumento | Regra Epistêmica |
| :--- | :---: | :--- | :--- |
| **1. Acolhimento & TCLE** | `5 min` | [consent-and-privacy.md](consent-and-privacy.md) | Código anonimizado (`H01-PXX-ARQYY`); TCLE assinado antes de iniciar. |
| **2. Contexto Prévio & Aquecimento** | `5 min` | [moderator-guide.md](moderator-guide.md) | Sem induzir termos do produto; registra familiaridade real com fontes públicas. |
| **3. Execução das Tarefas (`T-01`..`T-10`)** | `30–35 min` | [task-scenarios.md](task-scenarios.md) & [observation-sheet.md](observation-sheet.md) | Protocolo *think-aloud* neutro; proibido revelar botões, abas ou respostas certas. |
| **4. Perguntas Pós-Tarefa & Desempenho Epistêmico** | `10 min` | [task-scenarios.md](task-scenarios.md) | Avalia compreensão de incerteza, lacunas e não-causalidade separadamente da confiança percebida. |
| **5. Encerramento & Registro Imediato** | `5 min` | [observation-sheet.md](observation-sheet.md) | Separação rígida entre citação literal (`Fato observado`) e interpretação (`Inferência`). |

---

## 3. Métricas Obrigatórias do `Bloco 4` (Sem Substituição por Opinião)

Toda sessão registrada em [observation-sheet.md](observation-sheet.md) deve medir objetivamente `8` dimensões:
1. **Taxa de conclusão por tarefa** (`Autônoma L0`, `Com estímulo neutro L1` ou `Falha / L2`).
2. **Tempo de conclusão** (em segundos, por tarefa).
3. **Erros e desvios de navegação** (caminho tomado, rotas erradas, uso ou ignorância do retorno contextual).
4. **Necessidade de intervenção do moderador** (`L0` = `0`, `L1` = lembrete neutro após `> 120s`, `L2` = assistência direta que reprova autonomia).
5. **Compreensão real dos indicadores** (ex.: `AIH != pessoa`, `MUNIC_RES vs MUNIC_MOV`, `2026*` parcial, `SNIS != SINISA`, `GM = Não != 0%`).
6. **Interpretação de incerteza e limitações** (ex.: `p >= 0,05` sem efeito nulo, potência prospectiva `22,1%`, bloqueio `6/8` em `M5`, exclusão de ranking único em `M2`).
7. **Capacidade de localizar fontes, fórmulas e métodos** (Ficha `11` campos e módulo `M8`).
8. **Confiança percebida e dificuldades relatadas** (escala complementar pós-tarefa — jamais usada para compensar erro conceitual `RUI-*`).

---

## 4. Integração com Acessibilidade Assistiva (`Bloco 5`) e Segurança (`Bloco 6`)

- **Tecnologia assistiva:** protocolo detalhado em [assistive-accessibility-matrix.md](assistive-accessibility-matrix.md) cobrindo `NVDA`, `ORCA` e `VoiceOver` (`Documentado` / `Pendente de Validação`).
- **Segurança de publicação:** especificação HTTP (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`) e checklist pós-deploy em [publication-security-spec.md](publication-security-spec.md) (`Documentado` / sem deploy nesta fase).

---

## 5. Estrutura Obrigatória dos Artefatos de Saída da Homologação (`Bloco 7`)

Ao término das sessões reais (fase futura `H-02` / execução empírica), os resultados consolidados devem gerar em `evaluations/homologation/`:
1. **Relatório consolidado por arquétipo (`ARQ-01`..`ARQ-04`)** — amostra real executada, taxas de sucesso, falhas conceituais e divergências entre arquétipos.
2. **Matriz de tarefas (`T-01`..`T-10`) e resultados observados** — consolidação quantitativa das `8` métricas por tarefa.
3. **Registro de problemas e severidade** — codificação `S1..S4` e `P0..P2` conforme [severity-and-priority-rubric.md](severity-and-priority-rubric.md).
4. **Evidências anonimizadas** — excertos de logs por código `H01-PXX`, separando transcrição literal e inferência.
5. **Recomendações priorizadas** — ajustes de texto, UX, acessibilidade ou contratos aprovados antes da abertura.
6. **Parecer de homologação** — aprovado / aprovado com restrições / reprovado segundo [acceptance-criteria.md](acceptance-criteria.md).
7. **Lista objetiva das condições restantes para publicação pública** — incluindo fechamento do `Bloco 5` (`NVDA`/`ORCA`/`VoiceOver`) e `Bloco 6` (`P0` headers HTTP).
