# Guia do Moderador (`H-01`) — Condução Neutra e Sem Indução

> **Regra Central:** O moderador **observa a interface e a cognição do participante sem ensiná-lo durante a tarefa**. Se o usuário errar a interpretação de `AIH`, `SINISA`, `p >= 0,05` ou `2026*`, **isso é evidência crítica do produto**, não falha do usuário — nunca corrija antecipadamente nem dê dicas do tipo *"clique em Ficha de Transparência"* ou *"veja o alerta amarelo ali em cima"*.

---

## 1. Preparação Técnica Antes de Cada Sessão

1. Confirmar que o ambiente candidato `RC-H01` está ativo e saudável (`http://127.0.0.1:5173/` em homologação local ou URL controlada equivalente, sem modificações fora do congelamento).
2. Limpar parâmetros residuais na URL antes de começar (`/` em estado inicial padrão: `RMB Completa`, `2017-2026*`, `Editorial Guiada`).
3. Desativar extensões pessoais de tradução automática no navegador de teste e manter console/rede disponíveis apenas para o moderador anotar eventuais falhas técnicas sem distrair o participante.
4. Confirmar assinatura do TCLE e atribuição do código anonimizado `H01-PXX-ARQYY` ([consent-and-privacy.md](consent-and-privacy.md)).

---

## 2. Roteiro Padronizado de Abertura (`5 min`)

Ler em tom neutro (adaptando ao protocolo *think-aloud*):
> *"Estamos avaliando um sistema experimental chamado IARA Data Hub, não você. Não existem respostas certas esperadas da sua parte — queremos descobrir onde a ferramenta ajuda, onde confunde e quais números podem induzir a interpretações erradas. Por favor, pense em voz alta dizendo o que está procurando, o que entendeu e quando algo parecer estranho ou difícil. Enquanto você realiza as tarefas, eu não vou dar pistas; só interferirei se houver algum bloqueio total para podermos seguir para a próxima etapa."*

---

## 3. Escada Estrita de Intervenção do Moderador (`L0` / `L1` / `L2`)

| Nível | Quando Aplicar | Frase Neutra Permitida | Impacto na Métrica |
| :---: | :--- | :--- | :--- |
| **`L0`** | Participante avança por conta própria | *"O que você está observando aqui?"* / *"Como você explicaria esse resultado?"* | **Autônomo** |
| **`L1`** | Silêncio longo ou travamento sem saber o próximo passo (`> 120s`) | *"O que você esperaria encontrar agora nesta tela para responder à pergunta?"* (sem apontar componente ou menu) | **Estímulo neutro** (anotar timestamp) |
| **`L2`** | Bloqueio insuperável (`> 240s` ou desistência explícita) | *"Para podermos testar o restante da tela, vamos abrir [módulo/aba] agora."* | **Intervenção assistida — tarefa marcada como NÃO autônoma** |

---

## 4. Proibições Absolutas Durante a Moderação

- **Proibido** citar antecipadamente nomes exatos de botões, abas, badges ou termos metodológicos que o usuário deveria descobrir sozinho (ex.: não dizer *"procure a aba Grade 72"*, *"abra a Ficha de 11 campos"* ou *"note que Benevides tem declaração negativa"*).
- **Proibido** perguntar de forma indutiva no debriefing (*"Você achou bom separar SNIS e SINISA?"*). Substituir por: *"Houve algum ponto nesta tela em que você ficou em dúvida sobre como os anos se comparam?"*
- **Proibido** justificar comportamentos ou minimizar confusões dizendo *"ah, é porque 2026 ainda não acabou"* antes das perguntas pós-tarefa.

---

## 5. Perguntas Neutras de Encerramento Pós-Sessão (`5 min`)

1. *"Qual parte das telas você considerou mais clara para explicar a outra pessoa?"*
2. *"Em algum momento você sentiu que um número dizia uma coisa, mas depois mudou de ideia lendo outro texto da página? Qual?"*
3. *"Se você precisasse citar ou usar uma dessas informações hoje no seu trabalho/estudo, o que ainda faltaria ou traria insegurança?"*
4. *"Numa escala de 1 a 5, qual a sua confiança ao explicar o principal achado encontrado — e por quê?"* (Anotar separadamente da taxa real de acerto).
