# Dossiê Técnico-Científico — Integração entre Saneamento, Saúde Pública (`A00–A09`), Clima, Ciência de Dados e IA na Região Metropolitana de Belém

Este dossiê consolida a síntese científica e os protocolos técnicos da **Missão KW-03**, ancorados exclusivamente nos registros auditados em [sources/kw-03-search-log.md](../sources/kw-03-search-log.md) e na matriz de evidências [knowledge/kw-03-evidence-matrix.md](kw-03-evidence-matrix.md), em conformidade com [AGENTS.md](../AGENTS.md) e [docs/rubric-v1.md](../docs/rubric-v1.md).

---

## 1. Resumo Executivo e Posicionamento Epistêmico

1. **Achado central sobre a literatura da RMB (lacuna empírica severa):** Embora existam evidências consistentes no Brasil e na Amazônia ligando precariedade de saneamento e variabilidade climática a diarreia infantil, morbidade e internações hospitalares (`SCI-003` em DALYs/morbidade/mortalidade GBD; `SCI-009`, `SCI-010`, `SCI-016` em internações `SIH/SUS`; `SCI-017` em taxas de vigilância/saúde em `<5 anos`), a produção empírica **específica para os municípios da Região Metropolitana de Belém (RMB)** encontrada neste levantamento exploratório é escassa, predominantemente descritiva ou restrita à capital Belém (`SCI-012`, `SCI-013`), sem estudos longitudinais integrando simultaneamente todos os municípios da RMB, dados meteorológicos de solo, transição SNIS/SINISA e modelos preditivos validados temporalmente.
2. **Achado crítico sobre Machine Learning em diarreia:** A revisão sistemática mais recente (`SCI-001`, texto completo lido) demonstra que a expansão recente de modelos preditivos/ML vem acompanhada de lacunas metodológicas graves — `5/15` modelos individuais apresentaram alto risco de viés no PROBAST e apenas `3/19` estudos populacionais realizaram validação temporal verdadeira fora da amostra (*out-of-sample*). Portanto, a estratégia analítica deste laboratório adota **controle progressivo de complexidade**, sem presumir aplicabilidade automática de ML complexo ou DLNM.
3. **Classificação epistêmica na KW-03:**
   - **Validado:** nenhum indicador de campo da KW-03 foi promovido a `Validado` antes da execução e conferência independente final (os registros `ADM-001` e `ADM-005` permanecem em `Exercitado` até que seus snapshots brutos e validações independentes sejam preservados). A checagem de integridade estrutural e rastreabilidade dos artefatos produzidos na KW-03 recebe validação programática em [evaluations/kw-03-adversarial-review.md](../evaluations/kw-03-adversarial-review.md).
   - **Exercitado:** buscas em PubMed/OpenAlex/Crossref/`search_web` (`Q-01`–`Q-19`), leitura de 5 textos completos PMC (`SCI-001`, `SCI-002`, `SCI-018`, `SCI-019`, `SCI-020`), requisição direta à API do IBGE (`ADM-001`), análise direta do HTML do TabNet SIH/SUS (`ADM-005`), checagem HTTP dos portais SNIS/SINISA e cabeçalho PDF DATASUS (`ADM-003`, `ADM-004`, `ADM-006`) e busca negativa do dataset IARA (`ADM-010`).
   - **Documentado:** sínteses científicas baseadas em resumo/síntese (`SCI-003`–`SCI-017`), normas estaduais históricas da RMB (`ADM-002`), dicionários/equivalências SNIS–SINISA (`ADM-003`), leiaute de microdados SIH-RD `DT_INTER` (`ADM-006`), revisões intercensitárias IBGE (`ADM-008`), cobertura INMET (`ADM-009`) e os protocolos operacionais especificados neste dossiê para execução futura na KW-04.
   - **Disponível (não exercitado na KW-03):** preprint `CIN-001` (apenas metadados listados em OpenAlex, sem resumo/método inspecionado), pipelines locais em Python/`uv`, MCP `dak-notebook` e modelos estatísticos/ML executados em dados reais.

---

## 2. Síntese Crítica da Literatura Científica (Camadas 1, 2 e 3)

### 2.1 Camada 1 — Evidência Territorial na RMB e Estado do Pará
- **Vulnerabilidade sanitária e hidrológica na RMB (`SCI-012`, `SCI-013`):** Estudos locais apontam déficit histórico de esgotamento sanitário em Belém e exposição crítica de bairros ribeirinhos/baixadas sujeitos a marés e transbordamento de canais (`SCI-012`, detalhes territoriais oriundos de síntese `search_web`), além de persistência de internações e óbitos por DRSAI entre 2007 e 2016 (`SCI-013`, síntese `search_web` e resumo/metadados). **Limitação crítica:** `SCI-012` e `SCI-013` foram avaliados apenas por resumo/síntese `search_web` (`Avaliação incompleta`, sem leitura do PDF integral), e `SCI-013` apresenta desenho ecológico descritivo sem ajuste multivariado para renda, clima ou cobertura suplementar.
- **Evidência complementar no Pará e Amazônia (`SCI-014`, `SCI-015`, `SCI-016`, `SCI-017`, `SCI-008`; mais `CIN-001` à parte):** Em Santarém/PA (`SCI-014`), dados de vigilância (`SIVEP-DDA`, distinto do SIH/SUS) examinaram DDAs em `<5 anos` frente a chuva e temperatura; em Rio Branco/AC (`SCI-016`), regressões Poisson e Binomial Negativa mensais (`2000–2013`) associaram internações SIH/SUS ao nível do Rio Acre (`RT=1,07`, IC95%: 1,04–1,10), com queda secular de 14% e maior vulnerabilidade em `<1 ano`; no Acre rural (`SCI-008`), a ausência de água da rede pública associou-se a maior prevalência domiciliar de diarreia em `<5 anos`; na Região Norte (`SCI-015`), análises ecológicas descreveram correlação inversa entre cobertura de esgoto tratado e taxas de hospitalização/mortalidade hídrica. Identificou-se ainda, fora dos `20` estudos incluídos, o preprint `CIN-001` sobre variabilidade climática e doenças hídricas em Manaus/AM (sinalizado apenas por metadados como literatura cinzenta preliminar, sem avaliação de método ou resultados por ausência de revisão por pares e de inspeção do texto). **Risco de extrapolação:** a dinâmica hidrológica de grandes rios da Amazônia Ocidental (`SCI-016`, `SCI-017`) difere da dinâmica estuarina, de macrodrenagem urbana e de marés da RMB, impedindo transposição numérica direta.

### 2.2 Camada 2 e 3 — Mecanismos Clima–Saneamento–Diarreia e Evidência Internacional
- **Mecanismo de concentração-diluição e não linearidade (`SCI-018`, `SCI-004`):** A meta-análise `SCI-018` (`111` estudos, texto completo) sustenta a hipótese de concentração-diluição: chuvas extremas após períodos secos associaram-se a maior ocorrência de diarreia (`IRR=1,26`, IC95%: 1,05–1,51), enquanto chuvas extremas após períodos úmidos tenderam a associação inversa não significativa (`IRR=0,911`, IC95%: 0,771–1,08), e diarreias bacterianas/parasitárias exibiram padrão distinto do rotavírus. O estudo multicêntrico `SCI-004` (`904` localidades em `39` países, incluindo Brasil) reporta no resumo (`[apenas resumo]`) curvas não lineares em U, J e V entre precipitação semanal e morbidade diarreica.
- **Modificação de efeito pelo saneamento e estação (`SCI-002`, `SCI-019`, `SCI-020`, `SCI-011`):** `SCI-002` (texto completo) mostra que intervenções de WASH associam-se a maior redução relativa de risco na estação seca (`33%`) do que na estação chuvosa (`18%`), indicando que a infraestrutura precisa resistir a eventos de chuva intensa. `SCI-019` (texto completo, embora com confiança AMSTAR-2 `Baixa` devido à heterogeneidade $I^2=86\%$ e restrição ao inglês) sugere modificação de efeito da chuva por condições precárias de água/esgotamento. No Brasil, `SCI-020` (texto completo, Mariana/MG, 2023) observou taxas `27%` menores na estação seca e `21%` maiores em sistemas híbridos de água tratada/bruta, ainda que sob alto risco de viés por janela de 1 ano em município único.
- **Efeito estrutural da vacinação e mudanças seculares (`SCI-007`, `SCI-010`, `SCI-009`):** `SCI-007` descreve que a introdução da vacina contra rotavírus no Brasil (2006) foi acompanhada de deslocamento nos picos sazonais de internações e óbitos infantis por diarreia, com padrão atenuado em regiões equatoriais — exigindo estratificação por faixa etária (`<5 anos` vs. demais idades). `SCI-010` ilustra o uso de Binomial Negativa com efeitos fixos municipais e desfecho de controle negativo (causas externas) sobre dados do SIH/SUS.

### 2.3 Evidência sobre Ciência de Dados e Machine Learning em Saúde Hídrica
- **Lacuna crítica de validação temporal (`SCI-001`):** Entre 38 estudos preditivos avaliados por `SCI-001` (2000–2025), apenas `3` de `19` modelos populacionais realizaram validação temporal verdadeira *out-of-sample*, prevalecendo diagnósticos *in-sample*.
- **Escala amostral em ML (`SCI-005`, `SCI-006`):** Trabalhos que aplicaram DLNM+GAM (`SCI-005`) ou XGBoost+SHAP (`SCI-006`) apoiaram-se em séries extensas e densas (ex.: `183 condados × 19 anos` mensais em `SCI-006`). Em um recorte metropolitano brasileiro de `7–8` municípios com saneamento anual, não há base empírica para presumir estabilidade de modelos de alta capacidade sem testar primeiro baselines estatísticos simples.

---

## 3. Composição Territorial da RMB e Pendência do Dataset IARA

### 3.1 Composição Legal Atual vs. Histórica da RMB (`ADM-001`, `ADM-002`)

A pesquisa na API oficial do IBGE (`ADM-001`, nível **Exercitado**) observou a composição atual vigente de **8 municípios**, enquanto fontes institucionais paraenses (`ADM-002`, nível **Documentado**) descrevem quatro fases legislativas distintas:

| Município | Código IBGE (7 dígitos, `ADM-001`) | Código SIH/SNIS (6 dígitos) | Marco de ingresso documentado (`ADM-002`) | Período aproximado de vigência legal |
| :--- | :---: | :---: | :--- | :--- |
| Belém (sede) | `1501402` | `150140` | Lei Complementar Estadual nº `027/1995` (19/10/1995) | `1995–atual` |
| Ananindeua | `1500800` | `150080` | LC nº `027/1995` (19/10/1995) | `1995–atual` |
| Marituba | `1504422` | `150442` | LC nº `027/1995` (19/10/1995) | `1995–atual` |
| Benevides | `1501501` | `150150` | LC nº `027/1995` (19/10/1995) | `1995–atual` |
| Santa Bárbara do Pará | `1506351` | `150635` | LC nº `072/2010` (20/04/2010) | `2010–atual` |
| Santa Izabel do Pará | `1506500` | `150650` | LC nº `072/2010` (20/04/2010) | `2010–atual` |
| Castanhal | `1502400` | `150240` | LC nº `076/2011` (28/12/2011) | `2011/2012–atual` |
| Barcarena | `1501303` | `150130` | LC nº `164/2023` (05/04/2023) | `2023–atual` |

> **Regra territorial obrigatória:** não se deve presumir que os sete municípios históricos (pré-2023) ou os oito atuais representam a RMB homogênea em toda a série histórica. Em análises futuras (KW-04), o painel municipal deverá distinguir explicitamente: (a) **coorte territorial fixa** (ex.: os 8 municípios atuais acompanhados retrospectivamente para evitar saltos artificiais no agregado metropolitano) e (b) **recorte legal vigente em cada ano** (quando reportar totais oficiais da RMB). Além disso, os textos integrais das LCs estaduais (`ADM-002`) devem ser conferidos diretamente no portal da ALEPA na KW-04.

### 3.2 Situação do Dataset IARA (`ADM-010`) — Pendência Formal Aberta

A busca pública controlada (`ADM-010`) não localizou nenhum dataset intitulado **IARA** referente a saneamento e saúde na Região Metropolitana de Belém (foram identificados apenas projetos homônimos não relacionados, como a plataforma *IAra* de vigilância da malária no Amazonas e o projeto federal *IARA-SAUDE*), e não há arquivo do IARA em `sources/`. Em cumprimento estrito às regras de rigor epistêmico, **nenhum município, código ou indicador foi atribuído ao dataset do IARA**, ficando formalmente registrada como **pendência aberta para a KW-04** a verificação de correspondência entre os municípios do arquivo IARA (quando fornecido ou apontado pelo responsável do laboratório) e os 8 códigos IBGE da tabela acima.

---

## 4. Protocolo Epidemiológico CID-10 `A00–A09`

### 4.1 Delimitação do Agravo e Distinção Inviolável Internação $\ne$ Incidência (`ADM-007`)
- O agrupamento **CID-10 `A00–A09` (Doenças infecciosas intestinais)** compreende: `A00` Cólera; `A01` Febres tifoide e paratifoide; `A02` Outras infecções por *Salmonella*; `A03` Shiguelose; `A04` Outras infecções intestinais bacterianas; `A05` Outras intoxicações alimentares bacterianas; `A06` Amebíase; `A07` Outras doenças intestinais por protozoários; `A08` Infecções intestinais virais, outras e as não especificadas; e `A09` Diarreia e gastroenterite de origem infecciosa presumível (`ADM-007`).
- **Regra epistemológica inviolável:** os registros do **SIH/SUS** refletem exclusivamente **Autorizações de Internação Hospitalar (AIHs)** financiadas pelo SUS (`ADM-005`, `ADM-006`). **Internação hospitalar não equivale a incidência populacional**, pois exclui casos assintomáticos, casos leves/ambulatoriais, subnotificação e internações financiadas exclusivamente por planos privados ou pagamento direto, além de contabilizar reinternações do mesmo indivíduo. Todos os indicadores derivados do SIH/SUS serão denominados estritamente **contagem de internações** ou **taxa de internação hospitalar por `A00–A09`**.

### 4.2 Verificação Documental de `DT_INTER` e Adaptação Temporal (`ADM-005`, `ADM-006`)
A inspeção direta do formulário ao vivo do **TabNet SIH/SUS para o Pará (`nrpa.def`, `ADM-005`)** demonstrou empiricamente:
- **No TabNet agregado:** a interface disponibiliza **4 variáveis temporais de agregação mensal ou anual** (`Ano/mês processamento`, `Ano processamento`, `Ano/mês atendimento`, `Ano atendimento`), porém **não expõe a data diária `DT_INTER`**.
- **Nos microdados reduzidos (`SIH-RD`, arquivos `.dbc`, `ADM-006`):** a variável diária `DT_INTER` (`AAAAMMDD`) existe nos registros individuais, porém os arquivos mensais são publicados por competência de processamento (`ANO_CMPT`/`MES_CMPT`), exigindo leitura de competências posteriores para capturar AIHs faturadas com atraso.

**Adaptação operacional prevista para a KW-04:**
1. *Cenário preferencial (microdados `SIH-RD` disponíveis):* filtrar `IDENT = 1` (AIH normal, evitando duplicidade de longa permanência a confirmar em `ADM-006`), `DIAG_PRINC` em `A00–A09`, `MUNIC_RES` pertencente à RMB (município de residência, evitando o viés hospitalocêntrico de Belém) e agregar temporalmente por `DT_INTER`, descartando uma janela final provisória (heurística inicial de `3–6 meses`, a calibrar empiricamente na KW-04 pela curva de atraso de processamento).
2. *Cenário de contingência (uso exclusivo de TabNet agregado):* utilizar obrigatoriamente **`Ano/mês atendimento`** / **`Ano atendimento`** (jamais processamento isolado para alinhamento climático), registrando explicitamente a ausência de resolução diária (`DT_INTER`), a impossibilidade de auditar readmissões/longa permanência em nível individual e a necessidade de excluir os últimos meses por incompletude de processamento.

### 4.3 Qualidade de Codificação e Padronização Etária Condicionada
- **Proporção de `A09`:** calcular rotineiramente `A09 / (A00–A09)` por município e ano para medir o peso de diagnósticos etiológicos inespecíficos.
- **Padronização direta por idade (condicionada):** a padronização direta (população-padrão a definir em `docs/` na KW-04) **não será aplicada cegamente**. Antes, executa-se diagnóstico de **contagens pequenas e instabilidade** (percentual de estratos município $\times$ faixa etária $\times$ ano com contagem $<5$ ou zero, e razão erro-padrão/taxa via intervalos exatos de Poisson/Fay-Feuer).
- **Alternativas previstas quando a desagregação etária for insuficiente ou instável:**
  1. Taxas específicas por **grandes grupos etários** prioritários (`< 5 anos` vs. `>= 5 anos`, eventualmente `< 5`, `5–59`, `>= 60`), coerentes com a concentração infantil vista em `SCI-007` e `SCI-016`;
  2. **Padronização indireta (SIR — Razão de Internação Padronizada)**, mais estável em municípios menores como Santa Bárbara do Pará e Benevides;
  3. **Agregação temporal ampliada** (anual ou trienal/plurianual) para comparações intermunicipais;
  4. Apresentação conjunta de **contagens absolutas + taxa bruta com intervalo de confiança** e alerta explícito de instabilidade estatística.
- **Choques estruturais obrigatórios:** controle/estratificação para o período COVID-19 (`2020–2022`), cobertura da saúde suplementar (ANS) e período pós-vacina rotavírus (`2006+`, `SCI-007`).

---

## 5. Estratégia de Integração de Dados (`SNIS/SINISA`, `SIH/SUS`, `IBGE`, `INMET`)

### 5.1 Transição `SNIS` $\rightarrow$ `SINISA` e Tabela de Correspondência (`ADM-003`, `ADM-004`, `ADM-008`)

Com base nos portais oficiais (`ADM-003`, `ADM-004`, acesso `HTTP 200` exercitado) e sínteses documentais secundárias (`search_web`, pendentes de conferência integral nos glossários oficiais na KW-04), o **SNIS** encerrou seu ciclo histórico com a coleta de `2023` referente ao **ano-base `2022`**, sendo substituído pelo **SINISA** (coleta iniciada em `2024` para o **ano de referência `2023`** `[fonte secundária search_web]`), estruturado em cinco módulos separados (*Gestão Municipal, Abastecimento de Água, Esgotamento Sanitário, Resíduos Sólidos e Águas Pluviais*).

| Domínio | Código SNIS (legado) | Código SINISA (novo) | Classificação de correspondência | Diferença metodológica documentada e regra de integração |
| :--- | :--- | :--- | :--- | :--- |
| **Água — Atendimento Total** | `IN055` | `IAG0001` | **Equivalência parcial / diferença de denominador** | Mede % da população total atendida com rede de água, mas segundo síntese de documentação técnica (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`) o SINISA usa `DFE0001` alinhado ao Censo 2022 / metodologia simplificada SNSA (`(GTA0001+GTA0002)/DFE0001`), enquanto o SNIS refletia projeções anteriores. Exige verificação da série retroativa oficial antes de comparar valores pontuais. |
| **Água — Atendimento Urbano** | `IN023` | `IAG0002` | **Equivalência parcial / diferença de recorte** | Distinção urbana/rural formalizada no SINISA frente a cadastros comerciais heterogêneos no SNIS (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`). |
| **Água — Perdas na Distribuição** | `IN049` | `IAG2013` | **Equivalência parcial (a verificar no dicionário XLSX)** | Preserva conceito de perdas na distribuição, sujeito a regras de consistência/auditoria do Projeto ACERTAR (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`). |
| **Esgoto — Atendimento Total** | `IN056` | `IES0001` | **Diferença metodológica relevante (risco de ruptura)** | No SNIS, `IN056` referenciava frequentemente o universo de municípios atendidos *com água*; no SINISA (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`), `IES0001` referencia o universo efetivo de *esgotamento sanitário* (`(GTE0001+GTE0002)/DFE0001`). **Proibida concatenação direta sem recálculo ou justificativa documental.** |
| **Esgoto — Tratamento vs. Água Consumida** | `IN046` | `IES1008` | **Equivalência parcial / mudança de captação** | Mudanças em medições diretas em ETEs vs. estimativas paramétricas antigas documentadas no Projeto ACERTAR (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`). |
| **Esgoto — Tratamento vs. Coletado** | `IN016` | `IES1009` | **Equivalência parcial / mudança de captação** | Mesma cautela de alteração de regra de medição e elegibilidade municipal (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]`). |
| **Variáveis sem correspondência direta** | Diversas variáveis contábeis/operacionais SNIS | Classificadas como **"Não aplicável" (`N/A`)** no Projeto ACERTAR | **Impossibilidade de comparação** | **Proibido concatenar.** Manter séries estritamente separadas por regime (`sistema = SNIS \| SINISA`) e triangular com os Censos IBGE `2010` e `2022` (`ADM-008`) (`[classificação De-Para via fonte secundária search_web; pendente de verificação na planilha oficial]`). |

> **Pendência documental para KW-04:** baixar e inspecionar diretamente os arquivos oficiais *Glossário de Indicadores* e planilhas *De-Para* publicados no portal SINISA (`ADM-003`) para confirmar 100% das fórmulas em todos os 8 municípios da RMB antes de gerar variáveis analíticas.

### 5.2 Cobertura Meteorológica (`INMET`, `ADM-009`) e Demográfica (`IBGE`, `ADM-008`)
- **INMET na RMB (`ADM-009`):** Em Belém há referência documentada à estação automática **`A201`** (em operação desde `19/01/2003`) e à estação convencional **`82191`** (séries históricas no BDMEP); identificou-se também menção ao código de Castanhal (**`A202`**), porém oriunda de **fonte secundária não oficial** (`scribd.com` via `search_web`, pendente de verificação no catálogo oficial do INMET na KW-04). Os demais municípios da RMB não contam necessariamente com estação própria no INMET, e séries horárias/diárias apresentam falhas (`null`/`-9999`). Portanto, na KW-04 será obrigatório confirmar os códigos no catálogo oficial do INMET, auditar a completude diária/mensal de `A201`, `82191` e eventual `A202` (limiar mínimo sugerido $\ge 80\%$ de dias válidos por mês/ano antes de agregar) e registrar explicitamente o erro potencial de atribuição espacial ao representar municípios vizinhos por estações de Belém/Castanhal (eventualmente testando sensibilidade com dados de satélite apenas como verificação secundária, conforme prática vista em `SCI-017`).
- **IBGE (`ADM-008`):** Utilizar a série populacional reconciliada pós-Censo 2022 (Notas Metodológicas `01/2023` e `01/2024`, cobrindo `2000–2022` e estimativas recentes) para evitar saltos artificiais no denominador das taxas em 2022.

### 5.3 Compatibilidade de Granularidade Temporal (Proibição de Mensalização Artificial)

| Fonte | Granularidade nativa | Uso autorizado na integração | Prática estritamente proibida |
| :--- | :--- | :--- | :--- |
| **SNIS / SINISA** | Anual (ano-ref.) | Painel anual (`município × ano`) ou estrato estrutural fixo contextual | **Proibido** repetir valor anual como variação dinâmica mensal ou interpolar meses artificialmente |
| **IBGE** | Anual (estimativas) / Decenal (Censos) | Denominadores anuais; triangulação estrutural `2010` e `2022` | **Proibido** inventar séries mensais de saneamento domiciliar entre censos |
| **SIH/SUS** | Diária (`DT_INTER` RD) ou Mensal (`Ano/mês atendimento` TabNet) | Agregação anual (Análise Principal) e mensal (Análise Complementar 1) | **Proibido** misturar processamento financeiro tardio com mês climático sem janela de corte |
| **INMET** | Horária / Diária | Agregação anual/sazonal (Análise Principal) e mensal sob critério de completude (Análise Complementar 1) | **Proibido** imputar séries longas ausentes sem documentar fração de `missingness` |

**Desenho integrador em três níveis compatíveis:**
1. **Análise Principal (Painel Anual — Município $\times$ Ano):** cruza saneamento anual (dentro de séries SNIS/SINISA documentadamente comparáveis e com variável indicadora de regime), população anual IBGE, internações anuais `A00–A09` (`SIH/SUS`) e métricas climáticas anuais/sazonais sumarizadas do INMET (ex.: precipitação total anual, precipitação do trimestre mais chuvoso, contagem de dias acima de limiar extremo de chuva). Garante compatibilidade temporal genuína entre todas as variáveis.
2. **Análise Complementar 1 (Série Mensal Clima $\leftrightarrow$ Saúde `A00–A09`):** integra INMET mensal (respeitando completude mínima) com internações mensais por `DT_INTER` / `Ano-mês atendimento`, **sem mensalizar indicadores anuais de saneamento** (saneamento ou município entra apenas como efeito fixo/estrato estrutural contextual).
3. **Análise Complementar 2 (Triangulação Censitária `2010` e `2022`):** confronta indicadores domiciliares do universo dos Censos IBGE (`2010` e `2022`) com médias plurianuais de taxas de internação `A00–A09` (ex.: triênios centrados em 2010 e 2022), validando a consistência frente às limitações autodeclaratórias do SNIS/SINISA.

---

## 6. Estratégia Analítica e de Machine Learning em 4 Estágios (Controle de Complexidade)

> **Princípio orientador:** os estágios abaixo formam um **protocolo condicionado por portões de viabilidade** (a executar na KW-04/KW-05). **Não** se assume previamente aplicabilidade de `DLNM`, `GLMM`, `XGBoost` ou `SHAP`, e **não** se promete desempenho preditivo sem validação empírica.

### Estágio 1 — Diagnóstico de Viabilidade dos Dados (Portão Obrigatório)
Quantificar na KW-04 antes de ajustar qualquer modelo:
- Dimensões reais: número de municípios (`M`, ex.: 8 atuais vs. painel histórico), extensão temporal comparável (`T`) e tamanho amostral total (`N = M × T`) nos recortes anual e mensal;
- Percentual de valores ausentes por município/ano no SNIS/SINISA e por estação/mês no INMET;
- Distribuição das contagens de internações `A00–A09` (proporção de zeros, variância/média, concentração em `A09`, estabilidade por faixa etária);
- Colinearidade entre indicadores sanitários e climáticos e disponibilidade de covariáveis de controle (ANS, COVID-19).

### Estágio 2 — Formulação Epidemiológica Descritiva e Exploratória
- Séries temporais por município da RMB e grandes grupos etários (`<5 anos` vs. `>=5 anos`, ou outros estratos viáveis), com detecção visual e descritiva de tendência secular, sazonalidade, choques (`2020–2022`) e descontinuidades territoriais/SNIS–SINISA;
- Cálculo de taxas brutas, taxas específicas e avaliação de viabilidade para padronização direta ou indireta (Seção 4.3);
- Análise exploratória de autocorrelação temporal (`ACF`/`PACF`) e disparidades intermunicipais (e.g. Belém vs. demais municípios da RMB).

### Estágio 3 — Modelos Estatísticos de Referência (Parcimoniosos)
- **Linha de base estatística obrigatória:** modelos lineares generalizados de contagem parcimoniosos (**Poisson**, **Quasi-Poisson** ou **Binomial Negativo** com `offset(log(população))`), controlando tendência temporal, sazonalidade (na série mensal), indicador de pandemia e efeitos municipais.
- **Escalonamento estritamente condicional:** técnicas avançadas como **GLMM** (efeitos mistos), **DLNM** (defasagens não lineares distribuídas) ou modelagem espacial **só serão consideradas** se o Estágio 1 confirmar extensão temporal, completude climática diária/semanal ou número de unidades espaciais compatível com seus graus de liberdade.
- **Interpretação estrita:** todos os parâmetros expressam **associações ecológicas** (Razão de Taxas de Internação — `RTI` associada), jamais comprovação causal.

### Estágio 4 — Machine Learning Estritamente Condicional (Go/No-Go)
- **Critério de admissão (*go/no-go*):** só testar modelos de ML se houver volume de observações suficiente para **validação temporal estrita fora da amostra** (*expanding/rolling origin CV* — proibido *K-fold* aleatório) sem colapso por *overfitting*. Um painel anual de `7–8` municípios ao longo de `10–15` anos (`N ≈ 70–120`) em geral **não** suporta modelos não lineares de alta variância; nesse caso, o protocolo interrompe no Estágio 3 e registra o achado honestamente.
- **Comparação obrigatória com baselines simples:** qualquer modelo candidato (começando por regressão regularizada `Ridge`/`ElasticNet` com defasagens antes de eventualmente testar modelos baseados em árvores) só tem utilidade demonstrada se superar consistentemente *Naive* sazonal, média histórica e GLM de referência em métricas adequadas (`MAE`, `RMSE`, `Poisson Deviance`) sob validação cronológica.
- **Interpretabilidade condicional:** eventual uso de importância por permutação ou `SHAP` (se algum modelo de ML for viável e válido) deve ser interpretado exclusivamente como contribuição preditiva condicional no conjunto testado, nunca como efeito causal nem evidência etiológica.

---

## 7. Limitações Identificadas e Recomendações Objetivas para a KW-04

### 7.1 Principais Limitações Herdadas da KW-03
1. **Escassez de estudos primários na RMB completa:** literatura local focada sobretudo na capital Belém (`SCI-012`, `SCI-013`), exigindo cautela ao generalizar achados da Amazônia Ocidental (`SCI-016`, `SCI-017`) ou de outros estados (`SCI-010`, `SCI-020`).
2. **Acesso parcial a textos completos, pré-filtro e truncamento de consultas:** apenas `5/20` estudos revisados por pares incluídos tiveram texto completo XML inspecionado na KW-03 (`SCI-001`, `SCI-002`, `SCI-018`, `SCI-019`, `SCI-020`), permanecendo `15/20` apenas por resumo/síntese (além de `CIN-001`, mantido fora dos `20` apenas por metadados); no Braço 1, `39/119` PMIDs únicos do PubMed foram removidos por pré-filtro automático por palavras-chave sem inspeção individual preservada; e os retornos das APIs foram limitados operacionalmente por paginação (`retmax=25` no PubMed em `Q-01`, `Q-04` e `Q-05`; `per-page=10` no OpenAlex em `Q-14`–`Q-17`), enquanto bloqueio `HTTP 403` em `search.scielo.org`, timeout em `pesquisa.bvsalud.org` e zero resultados no recorte restrito de ML no Google Scholar restringiram a inspeção integral de artigos brasileiros abertos que exigirão leitura direta em PDF na KW-04.
3. **Ausência de snapshots brutos locais e pendência do dataset IARA (`ADM-010`):** nesta etapa não foram salvos arquivos brutos JSON/HTML/PDF em `sources/` (apenas o log estruturado), e a ausência de arquivo/fonte do IARA impede verificar cobertura municipal real até entrega ou indicação oficial.
4. **Riscos estruturais nas bases públicas:** transição `SNIS` $\rightarrow$ `SINISA` (`IN056` $\rightarrow$ `IES0001`), ausência de `DT_INTER` no TabNet agregado (`ADM-005`), concentração espacial do INMET em Belém (`A201`/`82191`) e eventual `Castanhal A202` (código ainda pendente de confirmação oficial no INMET, oriundo de fonte secundária não oficial), e revisão populacional pós-Censo 2022 (`ADM-008`).

### 7.2 Recomendações Executáveis para a Missão KW-04
1. **Resolver pendências documentais antes de escrever código de modelagem:** (a) confirmar origem/arquivo do dataset **IARA** e cruzar códigos IBGE com os 8 municípios da RMB; (b) baixar o *Glossário de Indicadores* e a tabela *De-Para* oficiais do **SINISA** (`ADM-003`) e ler os textos integrais das LCs estaduais (`ADM-002`) e do PDF `Morb_geral_loc_res_2008.pdf` (`ADM-006`).
2. **Adotar microdados `SIH-RD` se resolução submensal ou auditoria individual for necessária:** caso contrário, iniciar o pipeline em TabNet usando **`Ano/mês atendimento`** / **`Ano atendimento`** com corte de atraso de processamento documentado.
3. **Criar ambiente Python isolado com `uv` em `projects/` (respeitando ~1,5 GiB RAM livre):** sem instalar bibliotecas no Python global; armazenar contratos de esquema e relatórios de qualidade (*missingness*, zeros, proporção `A09`, completude INMET) antes de ajustar qualquer modelo.
4. **Executar rigorosamente o Estágio 1 (viabilidade) antes de qualquer regressão ou ML:** deixar que o tamanho amostral real, a completude climática e a comparabilidade `SNIS/SINISA` determinem até qual estágio analítico é cientificamente legítimo avançar.
