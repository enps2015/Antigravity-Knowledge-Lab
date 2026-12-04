# Segmentação de Usuários e Arquétipos Funcionais — IARA Data Hub

> **Nota Epistêmica:** Os quatro públicos principais refletem decisões pré-aprovadas no escopo do **PD-01**. Em observância estrita às regras do laboratório ([AGENTS.md](../../AGENTS.md)), **não foram criadas personas fictícias com biografias inventadas**. Todas as descrições de dores operacionais, preferências de formato e barreiras cognitivas atribuídas aos perfis constituem **`Hipótese — pendente validação empírica`** conforme o protocolo em [user-validation-plan.md](user-validation-plan.md), enquanto as restrições de dados e capacidades locais disponíveis no repositório constituem **`Fato documentado`**.

---

## 1. Visão Geral da Segmentação

O IARA Data Hub atende **quatro arquétipos primários** (alinhados aos públicos aprovados do produto) e **um arquétipo secundário transversal** responsável pela curadoria, integridade e operação híbrida entre o laboratório local e a camada Web pública.

| ID | Arquétipo Funcional | Papel no Ecossistema IARA | Ambiente Principal (`Hipótese`) | Módulos Prioritários |
| :--- | :--- | :--- | :--- | :--- |
| **`ARQ-01`** | **Pesquisador / Cientista** | Investigação epidemiológica, climática e sanitária; auditoria de modelos e reprodutibilidade | **Híbrido (Web + Laboratório Local)** | Saúde (`M3`), Clima (`M5`), Saneamento (`M4`), Lab Científico (`M6`), Dados & Qualidade (`M7`), Evidências & Métodos (`M8`) |
| **`ARQ-02`** | **Gestor Público / Tomador de Decisão** | Priorização territorial de investimentos, vigilância municipal/estadual e defesa técnica de políticas | **Web** (com recebimento de notas técnicas) | Visão Geral (`M1`), Inteligência Territorial (`M2`), Saneamento (`M4`), Saúde (`M3`), Evidências & Métodos (`M8`) |
| **`ARQ-03`** | **Estudante / Educador** | Ensino de métodos quantitativos, saúde coletiva, engenharia sanitária e estudos amazônicos (PBL) | **Web** (e Lab Local em pesquisa avançada) | Visão Geral (`M1`), Dados & Qualidade (`M7`), Evidências & Métodos (`M8`), Lab Científico (`M6`) |
| **`ARQ-04`** | **Sociedade Civil / Organizações / Jornalismo** | Controle social, transparência pública, apuração baseada em dados e incidência territorial | **Web** | Visão Geral (`M1`), Inteligência Territorial (`M2`), Saneamento (`M4`), Saúde (`M3`), Evidências & Métodos (`M8`) |
| **`ARQ-05`** | **Curador / Operador do Laboratório IARA** | Execução do `iara-hub`, auditoria `SHA-256`, controle `SDC k >= 5` e publicação local → Web | **Laboratório Local** + Admin Web | Dados & Qualidade (`M7`), Evidências & Métodos (`M8`), Capacidade Transversal Adm/Operação |

---

## 2. Detalhamento dos Arquétipos Funcionais

### 2.1 `ARQ-01` — Pesquisador / Cientista
- **Perfil funcional:** Pesquisadores de pós-graduação, docentes, epidemiologistas de vigilância, hidrólogos, climatologistas e cientistas de dados atuando em saúde ambiental, saneamento e território amazônico.
- **Competências típicas (`Hipótese`):** Leitura fluida de séries temporais, regressões de contagem (`Poisson`, `NB2`), medidas de incerteza (`IC95%`, valores-p ajustados), diagramas diagnósticos (`ACF`, `PACF`, `Cook D`) e reprodução em linha de comando ou planilhas estruturadas (`CSV`/`JSON`).
- **Objetivos principais (`Hipótese`):**
  - Reutilizar séries harmonizadas da RMB (`2017–2026*`) sem repetir o trabalho de reconciliação `IBGE`/`SNIS`/`SINISA`/`SIH-RD`/`INMET`.
  - Verificar exatamente como cada variável foi filtrada, agregada e testada antes de citar ou estender análises.
  - Auditar análises inconclusivas (`70/72` modelos NB2 nulos) e avaliar lacunas (`6/8` municípios sem INMET, ausência `ANA`) para propor novos estudos.
- **Dificuldades presumidas (`Hipótese`):** Desconfiança de painéis "caixa-preta" sem fórmula explícita; perda de semanas limpando arquivos `.dbc` do DATASUS e decifrando mudanças de código `SNIS -> SINISA`; risco de viés ecológico por `n = 8`.
- **Contexto de utilização:** Sessões investigativas longas em desktop; alterna consulta rápida na **Web** com reprodução determinística e inspeção de manifestos no **Laboratório Local** ([projects/kw-07/README.md](../../projects/kw-07/README.md)).
- **Necessidade de transparência metodológica:** Máxima — exige acesso integral aos `11` campos metodológicos, dicionários de variáveis, matrizes de sensibilidade (`LOO`, `72` especificações) e links para scripts/protocolos reprodutíveis.

### 2.2 `ARQ-02` — Gestor Público / Tomador de Decisão
- **Perfil funcional:** Secretários municipais/estaduais, coordenadores de vigilância epidemiológica, técnicos de planejamento urbano/saneamento, reguladores e auditores públicos ligados à Região Metropolitana de Belém e ao Estado do Pará.
- **Competências típicas (`Hipótese`):** Alta familiaridade com gestão orçamentária, indicadores administrativos (`SNIS`/`SINISA`), fluxo assistencial (`AIH`) e tomada de decisão sob restrição de recursos; menor disponibilidade de tempo para destrinchar testes econométricos (`GLSAR`, `HAC`).
- **Objetivos principais (`Hipótese`):**
  - Identificar onde concentrar ações de saneamento ou vigilância em saúde considerando diferentes critérios (déficit censitário, taxa relativa pediátrica/SUS-dependente, volume absoluto ou cegueira de dados).
  - Diferenciar internações de moradores (`MUNIC_RES`) do atendimento prestado pelos hospitais do município (`MUNIC_MOV`) para planejar rede assistencial e pactuação intermunicipal.
  - Produzir justificativas técnicas rastreáveis para planos municipais de saneamento, relatórios de gestão ou captação de recursos.
- **Dificuldades presumidas (`Hipótese`):** Pressão por um "ranking único" simplificado que ignore divergências metodológicas; confusão recorrente entre `SINISA 2024` ausente (`3` municípios sem prestador formal) e cobertura domiciliar real do `Censo 2022`; risco de comparar anos completos com `2026*` parcial.
- **Contexto de utilização:** Consultas episódicas em reuniões técnicas (desktop ou tablet) na camada **Web**, demandando resumos comparativos objetivos e exportação de sínteses prontas para anexar em notas técnicas.
- **Necessidade de transparência metodológica:** Orientada à defensabilidade institucional — precisa enxergar claramente fonte oficial, período completo vs parcial, denominador e limitações que protegem o gestor de interpretações contestáveis.

### 2.3 `ARQ-03` — Estudante / Educador
- **Perfil funcional:** Estudantes de graduação e pós-graduação e docentes/tutores de áreas como Saúde Coletiva, Engenharia Sanitária e Ambiental, Estatística, Geografia, Jornalismo e Ciência de Dados aplicada.
- **Competências típicas (`Hipótese`):** Em formação — variam de iniciantes em leitura de taxas e gráficos epidemiológicos a aprendizes avançados de análise de dados buscando casos reais documentados.
- **Objetivos principais (`Hipótese`):**
  - Compreender na prática como dados públicos reais brasileiros funcionam — incluindo armadilhas reais como quebra `SNIS -> SINISA`, ausência de estimativa `IBGE 2023`, superdispersão e viés de atraso de faturamento hospitalar (`DT_INTER` vs `ANO_CMPT`).
  - Usar conjuntos públicos limpos (`kw08_5_*_public.*`, `iara_panel_v2_rmb_2017_2026.csv`) e suas fichas metodológicas em aulas, TCCs e atividades de aprendizagem baseada em projetos (PBL).
- **Dificuldades presumidas (`Hipótese`):** Materiais didáticos tradicionais usam dados artificiais "perfeitos"; portais oficiais entregam tabelas desconexas sem explicar por que um modelo falha ou por que um indicador não deve ser misturado com outro.
- **Contexto de utilização:** Laboratórios de ensino, salas de aula e estudo individual via **Web**, com possibilidade de clonar o repositório no **Laboratório Local** em disciplinas avançadas de engenharia de dados.
- **Necessidade de transparência metodológica:** Pedagógica — exige explicação clara do *porquê* por trás de cada fórmula, denominador, dado ausente e distinção conceitual (`AIH != pessoa`, `Fato != Inferência`).

### 2.4 `ARQ-04` — Sociedade Civil / Organizações / Jornalismo de Dados
- **Perfil funcional:** Integrantes de ONGs socioambientais, movimentos comunitários por água e saneamento, conselhos municipais de saúde, observatórios cidadãos e jornalistas investigativos cobrindo a Amazônia urbana.
- **Competências típicas (`Hipótese`):** Domínio contextual do território e das desigualdades locais; grau variado de letramento quantitativo (médio a baixo em estatística avançada, alto senso crítico sobre qualidade do serviço público).
- **Objetivos principais (`Hipótese`):**
  - Consultar indicadores compreensíveis de água, esgoto e internações no próprio município ou em comparação com vizinhos da RMB.
  - Verificar se uma manchete ou discurso oficial ("a chuva causou aumento de doenças" ou "o município tem 0% de esgoto segundo novo cadastro") encontra respaldo real nas bases públicas.
  - Citar números oficiais com precisão, data de corte e link para a fonte primária sem cometer erros conceituais graves.
- **Dificuldades presumidas (`Hipótese`):** Jargão técnico (`AIH`, `NB2`, `IES0001`, `SDC`), barreiras de acesso em interfaces tabulares antigas (`TabNet`) e tendência natural a atribuir causalidade direta a correlações visuais.
- **Contexto de utilização:** Acesso direto e gratuito via **Web** em notebook ou celular (`mobile`), buscando leitura editorial acessível conectada às evidências originais.
- **Necessidade de transparência metodológica:** Comunicacional e verificável — exige tradução em linguagem clara acompanhada de avisos explícitos ("o que este número significa" e "o que ele NÃO prova") e citação direta da fonte oficial.

### 2.5 `ARQ-05` — Curador / Operador do Laboratório IARA (Secundário Transversal)
- **Perfil funcional:** Responsável técnico pela manutenção contínua do repositório `Antigravity-Knowledge-Lab`, execução do orquestrador `iara-hub`, atualização de safras anuais/mensais (`IBGE`, `SINISA`, `SIH-RD`, `INMET`) e governança de publicação.
- **Competências típicas (`Fato documentado` em `KW-07`/`KW-08`):** Domínio de Python (`uv`), CLI `iara-hub`, manifestos `SHA-256`, regras de `AGENTS.md`, `Option C` e controle de divulgação estatística `SDC k >= 5`.
- **Objetivos principais:**
  - Verificar integridade determinística (`iara-hub verify`, suítes `pytest`) antes de atualizar snapshots públicos.
  - Garantir que nenhum arquivo local/individual (`Option C`) ou célula `< 5` reconstruível seja promovido para a camada Web pública.
  - Documentar novas fontes (ex.: futura retomada `ANA/SNIRH` ou fechamento `SIH 2026`) no nível epistêmico correto (`Exercitado` vs `Validado`).
- **Contexto de utilização:** Ambiente **Laboratório Local** + interface administrativa/operacional de conferência de publicação.

---

## 3. Matriz Comparativa: Arquétipos × Implantação Híbrida × Profundidade

| Arquétipo | Camada Web Pública (Agregados SDC `k >= 5`) | Camada Laboratório Local (`iara-hub` + `Option C`) | Nível de Detalhe Requerido | Principal Risco de Uso Indevido a Mitigar |
| :--- | :--- | :--- | :--- | :--- |
| **`ARQ-01` Pesquisador** | Uso intenso (exploração, séries, matrizes de robustez, exportação) | Uso avançado (reexecução completa, inspeção microdados autorizados) | Completo (tabelas, estatísticas de ajuste, códigos, fórmulas) | Sobreinterpretar `p < 0,05` isolados (`2/72`) ou extrapolar `A201`/`A202` |
| **`ARQ-02` Gestor Público** | Uso primário (síntese territorial, cenários A–D, fluxo `RES x MOV`) | Uso eventual via equipe técnica | Executivo + ficha defensável (`Fonte`, `Período`, `Limitações`) | Tratar um cenário como ranking único ou `IES0001` ausente como `0%` |
| **`ARQ-03` Estudante / Educador** | Uso primário (estudo guiado, leitura de lacunas e métodos) | Uso opcional em disciplinas/PBL avançados | Progressivo (editorial didático + detalhamento técnico acessível) | Tratar `640` linhas long como `640` observações independentes |
| **`ARQ-04` Sociedade / Jornalismo** | Uso exclusivo | Não aplicável | Editorial claro + caixa "O que significa / O que não prova" | Equiparar `AIH` a pessoas doentes ou afirmar causalidade climática |
| **`ARQ-05` Curador / Operador** | Apenas auditoria pós-publicação | Uso primário (`status`, `verify`, `run`, SDC gate) | Operacional/técnico (`SHA-256`, manifestos, logs SDC) | Publicar artefato local `git_tracked: false` ou permitir reconstrução `< 5` |
