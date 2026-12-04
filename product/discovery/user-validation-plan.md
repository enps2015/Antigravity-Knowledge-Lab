# Plano de Validação com Usuários Reais — IARA Data Hub

> **Aviso Epistêmico Obrigatório (`AGENTS.md` e PD-01 §7):** **Nenhuma entrevista, pesquisa de campo ou teste de usabilidade com usuários reais foi realizada até o momento.** Todo este documento constitui um **protocolo de pesquisa planejado (`Documentado`)** para validar ou refutar empiricamente as hipóteses **`HIP-01` a `HIP-10`** antes do congelamento de interfaces e desenvolvimento frontend. Nenhum dado de entrevista foi simulado ou fabricado.

---

## 1. Hipóteses Prioritárias a Validar (`HIP-01` a `HIP-10`)

| ID | Hipótese Comportamental / de Produto | Arquétipo(s) | Critério Objetivo de Confirmação (`Pass`) | Sinal de Refutação / Pivô Necessário |
| :--- | :--- | :--- | :--- | :--- |
| **`HIP-01`** | Gestores públicos conseguem priorizar territórios usando os **`4` cenários (`A–D`)** sem exigir um ranking único `0..10`, quando entendem o critério de cada cenário. | `ARQ-02` | `>= 75%` dos gestores testados escolhem e justificam uma prioridade territorial coerente citando qual cenário adotaram e uma ressalva associada. | Maioria rejeita os `4` cenários, exige nota única ou escolhe um cenário acreditando ser "o ranking geral". |
| **`HIP-02`** | A **Ficha de Transparência (`11` campos)** em divulgação progressiva aumenta confiança sem causar paralisia cognitiva em perfis não acadêmicos. | `ARQ-01`, `ARQ-02`, `ARQ-04` | Pesquisadores localizam fórmula/denominador em `< 60s`; leitores gerais não abandonam a tarefa nem relatam confusão com termos técnicos na camada padrão. | Usuários não encontram origem/fórmula ou relatam sobrecarga impedindo completar a leitura principal. |
| **`HIP-03`** | Rótulos e avisos contextuais evitam a leitura errônea de **`AIH` como pessoas únicas** e de **`2026*` parcial como queda real de casos**. | `ARQ-02`, `ARQ-03`, `ARQ-04` | `>= 80%` dos participantes explicam corretamente nas tarefas que o número conta internações SUS (não pessoas) e recusam comparar volume de `2026*` com `2025`. | Participantes concluem "menos gente ficou doente em 2026" ou "X pessoas adoeceram". |
| **`HIP-04`** | A separação **`IES0001` ausente (`GM 2024 = Não`) vs `Censo 2022`** impede que usuários interpretem Benevides/Santa Bárbara/Santa Izabel como tendo `0%` de cobertura domiciliar. | `ARQ-02`, `ARQ-04` | `>= 80%` interpretam corretamente "sem prestador formal declarado" em contraste com as fossas/soluções medidas no `Censo 2022`. | Participantes leem ausência no `SINISA 2024` como `0%` de saneamento no domicílio. |
| **`HIP-05`** | Cada público precisa de um **formato de saída específico** (tabelas `CSV` + protocolo para `ARQ-01`; resumo defensável para `ARQ-02`; roteiro didático para `ARQ-03`; texto/citação verificável para `ARQ-04`). | Todos | Identificação clara de qual artefato exportável cada arquétipo realmente usou ou usaria em fluxos reais recentes. | Descoberta de formato único suficiente ou rejeição completa dos formatos propostos. |
| **`HIP-06`** | Pesquisadores avançados valorizam a **fronteira híbrida (Web para exploração + `iara-hub` local para reprodução)** em vez de dependerem apenas de notebooks/arquivos soltos. | `ARQ-01`, `ARQ-03` | Pesquisadores apontam interesse real ou fluxo existente compatível com reprodução CLI/repositório além da consulta Web. | Forte resistência ao uso local, indicando necessidade de maior autossuficiência de pacotes na Web. |
| **`HIP-07`** | Leitores distinguem corretamente resultado **`inconclusivo` (`NB2` Belém)** de "prova de que a chuva não tem efeito". | `ARQ-01`, `ARQ-02`, `ARQ-04` | `>= 75%` parafraseiam corretamente que "os dados e modelos atuais não sustentam conclusão firme (por amostra curta/lacunas)", sem afirmar prova de efeito zero ou causalidade. | Maioria afirma "está provado que chuva não influencia diarreia" ou continua atribuindo causalidade à chuva. |
| **`HIP-08`** | A separação **`MUNIC_RES` vs `MUNIC_MOV`** é compreendida como fluxo hospitalar intermunicipal (`177` não residentes atendidos na RMB). | `ARQ-02`, `ARQ-04` | Participantes explicam por que Belém tem mais internações atendidas (`MOV`) do que de moradores (`RES`). | Confusão persistente tratando `MOV` como risco ambiental local de Belém. |
| **`HIP-09`** | O bloco **"Dados Ausentes vs Zeros Reais"** (`M7`) reduz suspeitas infundadas de falha técnica quando `IBGE 2023` ou `ANA` aparecem indisponíveis. | `ARQ-01`, `ARQ-02`, `ARQ-03` | Usuários identificam que `IBGE 2023` e `ANA` são limitações oficiais documentadas e não bug da ferramenta. | Usuários interpretam lacunas sinalizadas como sistema quebrado ou incompleto por erro local. |
| **`HIP-10`** | Educadores (`ARQ-03`) veem utilidade prática direta no IARA como estudo de caso real de **dados imperfeitos e rigor científico (PBL)**. | `ARQ-03` | Docentes identificam disciplina, módulo ou atividade concreta em que utilizariam os conjuntos `public` e `M7`/`M8`. | Materiais julgados complexos demais para o nível dos alunos sem guias passo a passo adicionais. |

---

## 2. Perfis de Participantes e Estratégia de Recrutamento

A amostra qualitativa inicial recomendada visa **diversidade funcional na Amazônia/RMB** antes de escalar testes quantitativos (`n` sugerido por ciclo exploratório: **`12` a `16` participantes**, `3–4` por arquétipo primário):

| Arquétipo | Perfil Alvo Real para Recrutamento | Critério de Inclusão | Cuidados Éticos / LGPD |
| :--- | :--- | :--- | :--- |
| **`ARQ-01` Pesquisadores (`3–4`)** | Docentes/pós-graduandos em Saúde Coletiva, Epidemiologia, Engenharia Sanitária ou Climatologia/Estatística | Experiência prévia usando `DATASUS`, `IBGE`, `SNIS/SINISA` ou `INMET` nos últimos `12` meses | TCLE explícito; anonimização de instituição e nome nos registros de pesquisa |
| **`ARQ-02` Gestores Públicos (`3–4`)** | Técnicos ou coordenadores de vigilância epidemiológica, secretarias municipais/estaduais de saneamento ou planejamento na RMB/Pará | Participação em decisões de planejamento, relatórios de gestão ou monitoramento territorial | Separar opinião técnica pessoal de posição oficial de órgão; zero gravação não autorizada |
| **`ARQ-03` Estudantes / Educadores (`3–4`)** | Docentes e estudantes de graduação/pós na área ambiental/saúde | Ter cursado ou ministrado disciplina envolvendo análise de dados ou saúde pública | Participação voluntária sem vínculo avaliativo/nota acadêmica |
| **`ARQ-04` Sociedade / Jornalismo (`3–4`)** | Jornalistas de dados/locais e integrantes de ONGs ou conselhos ligados a saneamento e território na RMB | Produção recente de reportagem, nota técnica comunitária ou incidência baseada em dados públicos | Evitar participantes apenas com vínculo técnico acadêmico disfarçado de público geral |

---

## 3. Roteiros de Entrevista Semiestruturada (Perguntas Não Indutivas)

> **Regra de Ouro:** Nunca perguntar *"Você usaria um painel com 11 campos de transparência?"* ou *"Você acha importante separar SNIS de SINISA?"* (perguntas indutivas geram falsos positivos). Focar em **experiências passadas concretas**, fricções reais e artefatos usados no trabalho cotidiano.

### 3.1 Bloco Comum de Abertura (todos os arquétipos — 10 min)
1. *"Conte sobre a última vez em que você precisou responder a uma pergunta envolvendo saúde, saneamento, água ou território usando dados públicos. Como você começou?"*
2. *"Quais fontes você consultou e onde travou ou teve que improvisar?"*
3. *"Quando você olha para um número publicado em um portal ou relatório, o que faz você confiar — ou desconfiar — daquele dado?"*
4. *"Lembra de alguma situação em que um dado faltando ou diferente do esperado mudou a conclusão do seu trabalho? Como você descobriu isso?"*

### 3.2 Perguntas Específicas por Arquétipo (15–20 min)
- **`ARQ-01` (Pesquisadores):**
  - *"Na sua última análise com dados do DATASUS, IBGE ou INMET, quais etapas consumiram mais tempo antes da modelagem?"*
  - *"Quando um resultado estatístico dá não significativo ou instável, como você costuma decidir o que reportar e com que nível de detalhe?"*
- **`ARQ-02` (Gestores Públicos):**
  - *"Na última reunião ou documento em que precisou justificar onde priorizar recursos ou ações entre municípios, quais critérios pesaram mais e quem questionou os números?"*
  - *"Como vocês lidam na prática quando dois relatórios diferentes apontam municípios diferentes como prioridade?"*
- **`ARQ-03` (Estudantes / Educadores):**
  - *"Qual foi a maior dificuldade que você (ou seus alunos) encontrou ao trabalhar pela primeira vez com bases reais brasileiras em vez de planilhas prontas de livro?"*
  - *"O que costuma tornar um conjunto de dados realmente utilizável dentro do tempo de uma disciplina ou TCC?"*
- **`ARQ-04` (Sociedade Civil / Jornalismo):**
  - *"Na última apuração ou debate comunitário sobre saneamento ou doenças de veiculação hídrica, o que foi mais difícil de confirmar ou explicar para o público?"*
  - *"O que costuma gerar mais confusão quando números oficiais de hospitais ou saneamento vão parar em matérias ou redes sociais?"*

---

## 4. Testes de Conceito com Tarefas Práticas (`20–25 min`)

Na fase inicial de **UX/UI Engineering** (usando protótipos de baixa/média fidelidade sem dados pessoais e sem revelar previamente as "respostas certas"), cada participante executará `4` tarefas observadas em voz alta (*think-aloud*):

| Tarefa | Cenário Apresentado ao Participante | O que Observamos (Métricas de Validação) | Hipótese Testada |
| :--- | :--- | :--- | :--- |
| **Tarefa 1 — Prioridade sem Ranking Único** | *"Suponha que sua equipe precise decidir prioridades entre os `8` municípios da RMB olhando a tela de Inteligência Territorial. Qual município você destacaria e por quê?"* | Verifica se o usuário percebe os `4` cenários (`A–D`), nota a mudança de `Belém`/`Barcarena` e usa o critério correto em vez de inventar ranking único. | `HIP-01`, `HIP-08` |
| **Tarefa 2 — Lacuna vs Zero Real (`SINISA` e `2026*`)** | *"Olhando os dados de Benevides e a série de internações `2025` vs `2026*`, o que você diria sobre o esgoto em Benevides e sobre a evolução das internações em `2026`?"* | Verifica se lê `GM 2024 = Sem prestador declarado` + `Censo 2022` (sem dizer `0%`), e se bloqueia comparação direta `2026* (9m)` vs `2025 (12m)`. | `HIP-03`, `HIP-04`, `HIP-09` |
| **Tarefa 3 — Auditoria da Origem (`11` campos)** | *"Alguém pediu para você confirmar de onde saiu esta taxa de internação e quais são suas restrições antes de publicá-la. Onde você busca essa informação?"* | Tempo até encontrar a Ficha de Transparência, compreensão de `AIH != pessoa` e nível de conforto com a quantidade de texto exibido. | `HIP-02`, `HIP-05` |
| **Tarefa 4 — Resultado Inconclusivo em Belém** | *"Um colega viu o gráfico inicial dizendo que chuva e internações em Belém têm correlação positiva (`p = 0,0074`). Navegando pela tela do Laboratório Científico / Evidências, que conclusão você levaria para ele?"* | Verifica se o participante identifica a perda de significância após ajuste (`70/72 NB2 p >= 0,05`, `Holm`) e explica como `inconclusivo` (nem causal nem prova de efeito zero). | `HIP-07`, `HIP-10` |

---

## 5. Critérios de Sucesso da Rodada e Protocolo de Registro de Evidências

### 5.1 Critérios para avanço pós-validação
- Nenhuma tarefa crítica (`RUI-01`, `RUI-04`, `RUI-05`, `RUI-03`) pode ter taxa de erro grave superior a **`25%`** após iteração do protótipo; caso ocorra, o design informacional dos avisos/camadas deve ser revisado antes do código frontend.
- Pelo menos `3` dos `4` arquétipos devem demonstrar conclusão autônoma das tarefas de leitura sem explicação verbal do facilitador.

### 5.2 Evidências a coletar e rigor epistêmico (`AGENTS.md`)
Para cada sessão conduzida futuramente, registrar de forma anonimizada em diretório de avaliação apropriado (`evaluations/`):
1. Perfil funcional (`ARQ-*`), modo de uso habitual e contexto real relatado;
2. Transcrição/notas factuais separando **citação literal observada** de **interpretação do pesquisador**;
3. Taxa de sucesso, erros conceituais espontâneos (`RUI-*`) e tempo por tarefa de conceito;
4. Matriz atualizada de status das hipóteses `HIP-01..10`, promovendo apenas o que tiver evidência empírica observada de **`Hipótese`** para **`Exercitado`** (rodada piloto) ou **`Validado`** (critério atingido com amostra e revisão cruzada).
