# Critérios Objetivos de Aceitação da Homologação (`H-01`) — IARA Data Hub

> **Regra Inviolável (`Bloco 4`):** **Satisfação subjetiva ou elogio estético nunca substitui desempenho observável, acurácia interpretativa ou acessibilidade real.** Uma nota `5/5` acompanhada de interpretação causal equivocada (`RUI-02`) conta como falha crítica da interface.

---

## 1. Critérios Quantitativos e Qualitativos para Encerramento Positivo da Homologação

| Dimensão | Métrica Objetiva | Limiar Mínimo de Aprovação (`Pass`) | Condição de Reprovação / Retorno à Ajustes |
| :--- | :--- | :--- | :--- |
| **Conclusão Funcional (`T-01`..`T-10`)** | Taxa de conclusão autônoma (`L0 + L1` sem `L2`) | `>= 75%` em cada tarefa crítica nos arquétipos aplicáveis | Qualquer tarefa com falha recorrente ou necessidade de `L2 >= 30%`. |
| **Fidelidade Epistêmica (`RUI-01..08`)** | Taxa de erros conceituais graves pós-tarefa sem autocorreção | **`<= 25%`** em cada um dos riscos críticos (`RUI-01`, `RUI-02`, `RUI-03`, `RUI-04`, `RUI-05`, `RUI-06`) por arquétipo | Taxa `> 25%` indica falha informacional do rótulo/visualização (exige ajuste `P0` de UX antes da publicação). |
| **Localização de Métodos & Fontes (`T-08`)** | Tempo mediano e sucesso na abertura da Ficha `11` campos e `M8` | Mediana **`< 60s`** para localizar fonte/fórmula/limitação em `>= 75%` dos participantes | Usuário não encontra origem dos dados ou desiste sem `L2`. |
| **Continuidade Contextual (`T-09`)** | Preservação de `territorio`, `periodo`, `modo` e retorno | `0` perdas silenciosas de estado na amostra observada | Dessincronia de filtro ou rota quebrada (`S2`/`P0`). |
| **Acessibilidade Assistiva (`Bloco 5`)** | Execução real da matriz em `NVDA`, `ORCA` e `VoiceOver` | Fluxo teclado + leitura compreensível de tabelas/estados/gráficos nos `8` módulos sem `S1`/`S2` bloqueante | Qualquer bloqueio sem alternativa textual ou armadilha de foco (`P0`). |
| **Segurança de Publicação (`Bloco 6`)** | Auditoria HTTP pós-deploy no host definitivo | `100%` dos headers (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`/`frame-ancestors`, `Referrer-Policy`) presentes em `curl -sI` + `0` `.map` / `Option C` | Publicação pública bloqueada até aplicação de `P0-2`. |
| **Defeitos Críticos / Altos (`P0`)** | Contagem aberta ao final da rodada | **`0` defeitos `S1` ou `P0` em aberto** | Existência de `>= 1` item `P0` aberto impede aprovação plena. |

---

## 2. Possíveis Pareceres Finais de Saída (`Bloco 7`)

Ao concluir as sessões reais, o parecer final deverá declarar estritamente uma entre três decisões:
1. **APROVADO PARA PUBLICAÇÃO PÚBLICA:** todos os critérios acima cumpridos em `ARQ-01`..`ARQ-04`, `Bloco 5` (`NVDA`/`ORCA`/`VoiceOver`) verificado em ambiente real e `Bloco 6` aplicado/auditado em produção.
2. **APROVADO COM RESSALVAS / RESTRITO A AJUSTES PONTUAIS (`H-02`):** conclusão autônoma atingida em `>= 3/4` arquétipos, zero `S1`, porém pendências `P0`/`P1` localizadas (ex.: ajuste de microcópia em um alerta ou fechamento de `1` leitor de tela) exigindo reteste direcionado antes de abrir ao público geral.
3. **REPROVADO / RETORNAR A REDESIGN:** `RUI-* > 25%` em tarefas essenciais ou bloqueio estrutural em acessibilidade/navegação.
