# Rubrica de Severidade e Prioridade (`H-01`) — IARA Data Hub

> **Princípio de Governança:** Em um hub científico-editorial público, **erros epistêmicos e metodológicos induzidos pela interface** recebem a mesma gravidade alta/crítica de falhas técnicas ou de privacidade, independentemente da satisfação estética relatada pelo participante.

---

## 1. Escala de Severidade (`S1` a `S4`)

| Nível | Designação | Critério Técnico, Funcional ou Epistêmico | Exemplos Concretos no Contexto IARA |
| :---: | :--- | :--- | :--- |
| **`S1`** | **Crítico (Bloqueante)** | Vazamento de dados `Option C`/PII/célula `< 5`; falha de carregamento/exceção que impede concluir fluxo principal; ou **erro sistêmico (`>= 40%` na amostra)** em que a tela induz conclusão científica oposta às evidências ou bloqueia acesso via leitor de tela sem alternativa. | Exposição de dado não autorizado; armadilha de foco sem saída no Drawer; maioria dos participantes concluir `"chuva não afeta diarreia"` ou `"Benevides tem 0% de esgoto"`. |
| **`S2`** | **Alto** | Tarefa crítica não concluída de forma autônoma (`L2`), perda de contexto entre módulos, erro conceitual `RUI-01..08` acima do teto (`> 25%` em um arquétipo), ausência de leitura aceitável em `NVDA`/`ORCA`/`VoiceOver`, ou header de segurança `P0` ausente em deploy. | Quebra de filtro territorial/temporal na navegação; tabela/gráfico ilegível em leitor de tela; taxa de confusão `2026* vs 2025` em `> 25%` de `ARQ-02`/`ARQ-04`. |
| **`S3`** | **Médio** | Usuário completa a tarefa de modo autônomo ou com estímulo neutro (`L1`), porém sofre fricção relevante, hesitação prolongada (`> 90s`), confusão reversível de nomenclatura ou desconforto visual em tela estreita. | Dificuldade inicial para distinguir abas de `M6`; texto longo exigindo mais rolagem antes do gráfico; dúvida temporária entre `SNIS` e `SINISA`. |
| **`S4`** | **Baixo** | Ajuste cosmético, microcópia editorial, sugestão de conveniência ou débito técnico isolado sem impacto em precisão científica, acessibilidade ou conclusão da tarefa. | Ajuste fino de espaçamento, ordenação secundária de botões ou limpeza final de arquivo órfão pós-aceite. |

---

## 2. Matriz de Priorização (`P0`, `P1`, `P2`)

| Severidade | Frequência Alta (`>= 2` arquétipos ou `>= 25%`) | Frequência Pontual (`1` ocorrência / isolada) | Regra de Desbloqueio |
| :---: | :---: | :---: | :--- |
| **`S1` Crítico** | **`P0`** | **`P0`** | **Bloqueia encerramento positivo da homologação e qualquer publicação pública.** |
| **`S2` Alto** | **`P0`** | **`P1`** *(sobe para **`P0`** se for `AT`, SDC ou `RUI-02/03/04/05`)* | **`P0` bloqueia publicação pública; `P1` exige plano com prazo.** |
| **`S3` Médio** | **`P1`** | **`P2`** | Mitigável em rodada de refinamento pós-homologação controlada. |
| **`S4` Baixo** | **`P2`** | **`P2`** | Backlog de melhoria contínua sem bloqueio. |
