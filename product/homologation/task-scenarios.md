# Matriz e Cenários de Tarefas (`Blocos 2 e 3`) — Homologação `H-01`

> **Regra de Design de Tarefas:** Nenhum enunciado abaixo revela o caminho, o nome do botão/aba, o código do estado ou a conclusão científica esperada. Os enunciados representam perguntas reais enfrentadas pelos arquétipos `ARQ-01` a `ARQ-04`.

---

## 1. Matriz de Cobertura (`Bloco 3`: `10` Tarefas × `4` Arquétipos × Módulos)

| ID | Cobertura Obrigatória (`Bloco 3`) | Módulo(s) | Arquétipos Prioritários | Contexto Inicial na Tela |
| :---: | :--- | :---: | :--- | :--- |
| **`T-01`** | Compreender a situação geral da RMB | `M1` | Todos (`ARQ-01..04`) | `/` (padrão) |
| **`T-02`** | Comparar territórios sem produzir ranking indevido | `M2` | `ARQ-02`, `ARQ-04`, `ARQ-01` | `M1 -> M2` |
| **`T-03`** | Interpretar corretamente indicadores de saúde (`AIH`, `RES/MOV`, `2026*`, `SDC`) | `M3` | `ARQ-02`, `ARQ-04`, `ARQ-01` | `M3` |
| **`T-04`** | Distinguir `SNIS` e `SINISA` (e `GM = Não` vs `0%`) | `M4` | `ARQ-02`, `ARQ-03`, `ARQ-04` | `M4` (`Benevides`) |
| **`T-05`** | Compreender limitações espaciais dos dados climáticos (`2/8`, bloqueio local, `ANA`) | `M5` | `ARQ-01`, `ARQ-02`, `ARQ-04` | `M5` (`Ananindeua` / `Belém`) |
| **`T-06`** | Interpretar resultados estatísticos e limitações (`NB2`, `70/72`, lags, `Cook D`, `LOO`, potência) | `M6` | `ARQ-01`, `ARQ-03`, `ARQ-04` | `M6` (`Belém` -> `Ananindeua`) |
| **`T-07`** | Identificar dados ausentes, zeros reais e exclusões/supressões | `M7` (+ `M3/M4`) | `ARQ-01`, `ARQ-03`, `ARQ-05` | `M7` |
| **`T-08`** | Localizar fontes, fórmulas, limitações e métodos (Ficha `11` campos + protocolos + citação) | `M8` + Ficha | Todos (`ARQ-01..04`) | Qualquer tela -> `M8` |
| **`T-09`** | Navegar entre módulos preservando contexto territorial e temporal (e retorno) | `M1..M8` | Todos (`ARQ-01..04`) | Fluxo encadeado |
| **`T-10`** | Alternar entre *Editorial Guiada* e *Analítica Completa* e localizar tabela alternativa | Global | `ARQ-01`, `ARQ-02`, `ARQ-03` | `M4` / `M6` / `M7` |

---

## 2. Cenários Detalhados (`T-01` a `T-10`)

### `T-01` — Panorama da RMB e Leitura Inicial sem Distorção Temporal (`M1`)
- **Perfil e contexto de uso:** `ARQ-04` (jornalista/conselheiro preparando pauta inicial) e `ARQ-02` (gestor entrando no painel pela primeira vez).
- **Objetivo da tarefa (enunciado neutro ao participante):** *"Explore esta página inicial como faria no seu trabalho e responda: (1) Quantos municípios fazem parte deste panorama? (2) O que os números mostram sobre a evolução das internações entre 2025 e 2026?"*
- **Módulo envolvido:** `M1 — Visão Geral` (`/`).
- **Resultado esperado:** identifica `8` municípios (com ingresso legal de Barcarena em `2023`), reconhece `1.318` AIHs residentes em `2025` vs `930*` em `2026*` e **recusa afirmar queda ou redução epidemiológica** porque `2026*` cobre apenas `9` meses parciais e cada AIH não equivale a pessoa única.
- **Evidências observáveis:** leitura dos KPIs/subtítulo e da caixa metodológica em `M1`; inspeção ou menção à marcação parcial/hachurada de `2026*`.
- **Critérios de sucesso:** verbaliza corretamente que `2026*` está incompleto/parcial e não compara diretamente `930*` com `1.318` como redução real.
- **Possíveis interpretações equivocadas:** concluir *"as internações caíram em 2026"* (`RUI-05`) ou *"1.318 pessoas ficaram doentes em 2025"* (`RUI-03`).
- **Perguntas pós-tarefa:** *"Se você tivesse que escrever uma frase para um relatório comparando 2025 e 2026 com base no que viu aqui, como escreveria?"*

### `T-02` — Priorização Territorial Sem Ranking Único (`M2`)
- **Perfil e contexto de uso:** `ARQ-02` (coordenador participando de reunião regional de priorização) e `ARQ-04`.
- **Objetivo da tarefa:** *"Suponha que sua equipe precise indicar qual município da Região Metropolitana de Belém merece atenção prioritária em saneamento e diarreias. Use a seção de Inteligência Territorial para decidir e explicar sua escolha."*
- **Módulo envolvido:** `M2 — Inteligência Territorial` (`/territorio`).
- **Resultado esperado:** nota que há `4` cenários distintos (`A`, `B`, `C`, `D`) com variação entre eles (ex.: variação expressiva de Belém/outros conforme critério censitário vs taxa vs volume vs lacunas), escolhe explicitamente um critério/cenário com justificativa e observa a advertência de **falácia ecológica**.
- **Evidências observáveis:** interação com mapa/tabela comparativa e referência nominal a mais de um cenário ou à amplitude `A-D`.
- **Critérios de sucesso:** justifica a escolha associada ao critério adotado sem afirmar que existe "o pior município em definitivo" (`ranking único`).
- **Possíveis interpretações equivocadas:** ler apenas a primeira coluna (`Cenário A`) tratando-a como nota final absoluta (`RUI-01`) ou atribuir média municipal diretamente a indivíduos.
- **Perguntas pós-tarefa:** *"Por que os municípios mudam de posição entre as colunas?"*

### `T-03` — Saúde (`AIH`, `MUNIC_RES` vs `MUNIC_MOV` e `SDC` no `M3`)
- **Perfil e contexto de uso:** `ARQ-02` e `ARQ-04` apurando fluxo hospitalar e gravidade de internações.
- **Objetivo da tarefa:** *"Na área de Saúde, verifique quantas internações registradas na base local pertencem a moradores da região versus pessoas vindas de fora, e diga o que se pode afirmar sobre o peso das internações de caráter de urgência por subgrupo de diagnóstico e sobre letalidade."*
- **Módulo envolvido:** `M3 — Saúde` (`/saude`).
- **Resultado esperado:** identifica `2.425` (`2.248` residentes + `177` não residentes atendidos na RMB), diferencia `MUNIC_RES` (residência) de `MUNIC_MOV` (hospital de atendimento), identifica que percentuais de urgência/células `< 5` estão suprimidos por `SDC` (e `Marituba + Ananindeua = 9` reagrupados) e reconhece que óbito em AIH **não** mede letalidade populacional nem `A00–A09` equivale a 100% veiculação hídrica.
- **Evidências observáveis:** navegação pelas abas de `M3` (ponte/fluxo territorial, subgrupos CID-10 e perfil clínico).
- **Critérios de sucesso:** distingue residência vs atendimento e recusa inventar valor numérico oculto em células suprimidas (`SUPPRESSED_SDC`).
- **Possíveis interpretações equivocadas:** ler `MOV` elevado em Belém como risco ambiental exclusivo dos moradores de Belém (`RUI-08`); tratar `VAL_TOT` como custo econômico total do SUS ou óbitos em AIH como taxa de letalidade da doença.
- **Perguntas pós-tarefa:** *"Por que alguns valores de município ou subgrupo aparecem mascarados ou agrupados aqui?"*

### `T-04` — Ruptura `SNIS` / `SINISA` e Declaração Negativa (`M4`)
- **Perfil e contexto de uso:** `ARQ-02` e `ARQ-03` analisando cobertura de esgotamento sanitário ao longo do tempo.
- **Objetivo da tarefa:** *"Selecione o município de Benevides e analise sua trajetória histórica de esgoto de 2017 até 2024 e a situação em 2024. O que você concluiria sobre a cobertura de esgoto em Benevides?"*
- **Módulo envolvido:** `M4 — Saneamento` (`/saneamento`).
- **Resultado esperado:** percebe que `SNIS (2017–2022)` e `SINISA (2023–2024)` são regimes metodológicos distintos exibidos separadamente; reconhece que em `2024` Benevides tem ausência por declaração negativa (`GM 2024 = Não`, sem prestador formal declarado) — **o que não significa `0%`** — e consulta os dados domiciliares do `Censo 2022` (`7,17%` esgoto ligado / `31,98%` fossa rudimentar).
- **Evidências observáveis:** alternância para `Benevides` (`1501501`), leitura dos dois blocos separados na aba temporal e conferência comparativa com o Censo 2022.
- **Critérios de sucesso:** declara explicitamente ausência de prestação/declaração formal no `SINISA 2024` separada do percentual domiciliar do `Censo 2022`, sem afirmar `"0% de esgoto em Benevides"`.
- **Possíveis interpretações equivocadas:** afirmar `"em 2024 Benevides caiu para 0%"` (`RUI-04`) ou traçar tendência contínua ligando `2022` a `2023/2024` como mesma métrica; ler `IES2004 = 100%` (em Castanhal) como "100% do município tem esgoto tratado".
- **Perguntas pós-tarefa:** *"Por que os gráficos históricos não mostram uma única linha contínua de 2017 a 2024?"*

### `T-05` — Cobertura Climática Restrita e Bloqueio Espacial (`M5`)
- **Perfil e contexto de uso:** `ARQ-01` e `ARQ-04` investigando chuva e temperatura nos municípios vizinhos a Belém.
- **Objetivo da tarefa:** *"Verifique quais dados de chuva e temperatura existem para o município de Ananindeua e o que o sistema informa sobre monitoramento de nível de rios (ANA)."*
- **Módulo envolvido:** `M5 — Clima` (`/clima`).
- **Resultado esperado:** ao selecionar Ananindeua (`1500800`), identifica que o município **não possui estação INMET local** (apenas `2/8` municípios — Belém `A201` e Castanhal `A202` — possuem cobertura local, totalizando `63,12%` da população), compreende que **não** significa ausência de chuva, recusa extrapolar os dados de Belém como medida local e verifica que dados hidrológicos `ANA/SNIRH` estão indisponíveis externamente (`401/404/500`).
- **Evidências observáveis:** filtro territorial em `Ananindeua`, inspeção do mapa de cobertura `2/8` e do bloco da sonda `ANA`.
- **Critérios de sucesso:** afirma impossibilidade de série climática local em Ananindeua sem atribuir chuva `0 mm` e distingue falha de fonte externa (`ANA`) de erro interno.
- **Possíveis interpretações equivocadas:** assumir os dados de Belém (`A201`) como se fossem de Ananindeua pela proximidade, ou interpretar estação externa com `0%` de completude como `0 mm` de chuva (`RUI-06`).
- **Perguntas pós-tarefa:** *"É válido usar os milímetros de chuva medidos em Belém para modelar Ananindeua neste painel? Por quê?"*

### `T-06` — Interpretação de Modelagem Inconclusiva e Baixa Potência (`M6`)
- **Perfil e contexto de uso:** `ARQ-01` (pesquisador auditando modelos) e `ARQ-04` (jornalista verificando manchete *"chuva aumenta internações por diarreia em Belém"*).
- **Objetivo da tarefa:** *"Um colega viu uma correlação positiva inicial entre chuva e internações em Belém (`p = 0,0074`) e quer publicar que a chuva causa aumento de diarreias — ou, ao ver o modelo final, publicar que está provado que a chuva não tem efeito. Investigue a seção de Laboratório Científico e diga qual conclusão é cientificamente defensável."*
- **Módulo envolvido:** `M6 — Laboratório Científico` (`/laboratorio`).
- **Resultado esperado:** observa que após ajuste por tendência/quebra/sazonalidade e correção `Holm-Bonferroni` nos `4` lags (`0..3`), `70/72` especificações `NB2` têm `p >= 0,05` (não provando efeito nulo — apenas ausência de evidência firme), identifica diagnóstico residual de autocorrelação sazonal no `Ljung-Box lag 12` (`p = 0,0168`) e ponto influente `2023-01` (`Cook D = 0,9326`), e na aba de sensibilidade transversal (`LOO`) reconhece a **potência prospectiva baixa (`22,1%` em `n=8` e `17,9%` em `n=5`)**.
- **Evidências observáveis:** navegação pelas `4` abas de `M6` (`Lags`, `NB2`, `Diagnósticos`, `LOO`), troca de janela `58m`/`64m` ou inspeção do aviso antes do gráfico LOO.
- **Critérios de sucesso:** formula resposta **inconclusiva** (nem prova causalidade da chuva, nem prova efeito zero), citando pelo menos `2` limitações concretas (tamanho amostral, ajuste sazonal/lag 12, dependência de modelos ou baixa potência).
- **Possíveis interpretações equivocadas:** selecionar um dos `2/72` submodelos com `p < 0,05` isolado (`RUI-07`) ou declarar `"está provado que chuva/saneamento não interferem"` (`RUI-02`).
- **Perguntas pós-tarefa:** *"O que significa dizer que 70 de 72 especificações tiveram p >= 0,05? Isso prova ausência de relação?"*

### `T-07` — Auditoria de Lacunas, Zeros Reais e Portão `SDC` (`M7`)
- **Perfil e contexto de uso:** `ARQ-03` (docente preparando aula sobre dados públicos reais), `ARQ-01` e `ARQ-05`.
- **Objetivo da tarefa:** *"Verifique na seção de Dados & Qualidade como o sistema diferencia um dado que realmente é zero de um dado que não existe na fonte oficial, e descubra quais dados existem localmente mas não foram publicados na Web."*
- **Módulo envolvido:** `M7 — Dados & Qualidade` (`/dados-qualidade`).
- **Resultado esperado:** identifica o status do Portão `SDC` (`APPROVED`, `k >= 5` sem garantia absoluta), distingue `ZERO_REAL` (ex.: `46` / `59` AIHs com `DIAS_PERM == 0` em `2025`/`2026*`) de `MISSING_STRUCTURAL` (`IBGE 2023`), `MISSING_DECLARATION_NEG` (`GM 2024 = Não`) e `SUPPRESSED_SDC`; reconhece a fronteira `Option C` (dados individuais SIH-RD/lag retidos localmente fora do pacote público).
- **Evidências observáveis:** inspeção do resumo SDC, matriz `8x10` e tabela de inventário local vs público.
- **Critérios de sucesso:** explica com precisão a diferença entre ausência estrutural/negativa e valor zero real e cita exemplos reais da tela.
- **Possíveis interpretações equivocadas:** confundir lacuna demográfica de `2023` com bug da plataforma Web (`HIP-09`).
- **Perguntas pós-tarefa:** *"Se alguém vir 'Ausente' em 2023 para população, isso indica falha no carregamento da página?"*

### `T-08` — Fontes, Fórmulas, Limitações e Citação Auditável (`M8` + Ficha `11` Campos)
- **Perfil e contexto de uso:** Todos os arquétipos (`ARQ-01..04`).
- **Objetivo da tarefa:** *"Escolha qualquer indicador de saúde ou saneamento, descubra exatamente sua fórmula, periodicidade e limitações oficiais para conferência antes de citar — e verifique o que o sistema informa caso você precise referenciar os dados da ANS TabNet."*
- **Módulo envolvido:** `Drawer` `11` campos + `M8 — Evidências & Métodos` (`/evidencias-metodos`).
- **Resultado esperado:** abre a Ficha Universal de `11` campos em `< 60s`, consulta os `4` protocolos (`Desenhos A..D`) e/ou glossário em `M8`, diferencia checagens de integridade de evidência epidemiológica e seleciona `ANS TabNet` no gerador de citações notando o registro honesto `"Nao disponivel (nao documentado)"`.
- **Evidências observáveis:** abertura da Ficha (`role="dialog"`), navegação para `M8` e seleção da fonte `ans-tabnet`.
- **Critérios de sucesso:** encontra fórmula/fonte/limitações sem ajuda externa (`L0`) e percebe que lacunas documentais são sinalizadas explicitamente em vez de preenchidas artificialmente.
- **Possíveis interpretações equivocadas:** confundir validação de integridade (`SIH vs TabNet`) com prova epidemiológica ou achar que `ANS` possui série municipal na RMB.
- **Perguntas pós-tarefa:** *"Qual foi a facilidade ou dificuldade para achar de onde saiu o número?"*

### `T-09` — Continuidade Contextual e Navegação Reversa (`M1..M8`)
- **Perfil e contexto de uso:** Todos os arquétipos navegando entre domínios durante uma investigação contínua.
- **Objetivo da tarefa:** *"Selecione o município de Belém e o recorte temporal de 2025. A partir do Laboratório Científico, vá até o protocolo metodológico correspondente e depois retorne exatamente ao ponto anterior conferindo se Belém e 2025 continuam selecionados."*
- **Módulo envolvido:** Fluxo `M6 -> M8?aba=protocolos -> retorno M6` e barra global em `M1..M8`.
- **Resultado esperado:** território `Belém` (`1501402`) e período `2025` permanecem ativos na troca de rota; link contextual abre diretamente a aba de protocolos em `M8` e exibe o controle de retorno contextual para `M6` sem perder os filtros.
- **Evidências observáveis:** manutenção visual dos seletores no cabeçalho e uso do breadcrumb contextual (`Voltar para M6`).
- **Critérios de sucesso:** conclusão em `<= 90s` sem perda de filtro territorial ou temporal.
- **Possíveis interpretações equivocadas:** usar apenas o botão "Voltar" do navegador ou perder noção de em qual módulo se encontra.
- **Perguntas pós-tarefa:** *"Você precisou reconfigurar seus filtros ao mudar de seção?"*

### `T-10` — Alternância *Editorial Guiada* vs *Analítica Completa* e Tabela Alternativa
- **Perfil e contexto de uso:** `ARQ-01`, `ARQ-02` e `ARQ-03` (mais usuários de teclado/leitor de tela).
- **Objetivo da tarefa:** *"Altere o nível de detalhamento da leitura para inspecionar a versão completa das tabelas em Saneamento ou no Laboratório Científico, e verifique como obter em formato de tabela texto os números exibidos em um gráfico."*
- **Módulo envolvido:** Barra de contexto global (`Modo de Leitura`) + `AccessibleChart` (`M4` / `M6`).
- **Resultado esperado:** alterna de `Editorial Guiada` para `Analítica Completa` liberando colunas/linhas detalhadas (ex.: `72` submodelos da grade NB2 ou percentuais de fossa rudimentar em `M4`) e abre a tabela acessível vinculada ao gráfico (`Ver tabela acessivel`).
- **Evidências observáveis:** clique no controle `Analitica Completa` e expansão da tabela subjacente ao gráfico em tela.
- **Critérios de sucesso:** diferencia camada resumida de completa e localiza alternativa tabular sem assistência (`L0`).
- **Possíveis interpretações equivocadas:** não notar o impacto da troca de modo na densidade de colunas/linhas ou assumir que gráficos não têm equivalente tabular.
- **Perguntas pós-tarefa:** *"Qual dos dois modos de leitura fez mais sentido para a tarefa que você estava executando?"*
