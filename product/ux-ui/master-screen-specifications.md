# Especificação das Quatro Telas-Mestras e Fluxos dos Outros Quatro Módulos

> **Escopo:** Este documento detalha a especificação estrutural e funcional das **`4` Telas-Mestras prioritárias** (`TELA-M1` Visão Geral, `TELA-M2` Inteligência Territorial, `TELA-M6` Laboratório Científico, `TELA-M7` Dados & Qualidade) e especifica os **fluxos funcionais completos dos outros `4` módulos** (`M3` Saúde, `M4` Saneamento, `M5` Clima, `M8` Evidências & Métodos). Todos os dados citados são `Fato documentado` nas saídas públicas `KW-08.5`/`KW-08.6` e `KW-04`/`KW-05`.

---

## Parte I — Especificação das Quatro Telas-Mestras

### 1. `TELA-M1` — Visão Geral (`M1`)

- **Objetivo da tela:** Acolher os `4` públicos primários sem hierarquia excludente, apresentar o panorama validado da RMB (`8` municípios, `2017–2026*`), explicitar desde a entrada os limites do que os dados permitem afirmar e encaminhar para exploração territorial, setorial ou científica.
- **Usuários e `JTBDs` relacionados:** `ARQ-01`, `ARQ-02`, `ARQ-03`, `ARQ-04` (e `ARQ-05` para conferência de snapshot); `JTBD-05`, `JTBD-09`, `JTBD-12`, `JTBD-13`.
- **Estrutura de conteúdo (`6` zonas):**
  1. Cabeçalho Global (`COMP-01`) + Barra de Contexto (`COMP-02`) com Seletor RMB (`8` municípios) + Toggle Dual (`COMP-03` `Editorial Guiada / Analítica Completa`).
  2. Cabeçalho editorial da RMB: escopo (`2.370.545` hab. no Censo `2022`, `8` municípios desde `2023`), data/versão do snapshot (`IARA v2 / KW-08.6`).
  3. Faixa de Alertas Globais (`COMP-06`): `IBGE 2023` ausente oficial, `2026* parcial (Jan–Set)`, `INMET` limitado a `2/8` municípios, `ANA/SNIRH` omitida (`HTTP 401/404/500`).
  4. Cartões KPI com ressalvas + Quadro Dual **"O que os dados mostram hoje"** vs **"O que não é possível afirmar"**.
  5. Grade de entrada para os `8` módulos + Atalhos por pergunta-chave (`JTBD`) preservando o município selecionado.
  6. Rodapé com Ficha de Transparência do Panorama (`COMP-04`, `11` campos) e link direto para `M8` (Glossário) e `M7` (Qualidade).
- **Componentes (`COMP-*`):** `COMP-01` Cabeçalho Global, `COMP-02` Barra Persistente, `COMP-03` Toggle Dual, `COMP-04` Ficha Universal `11` campos, `COMP-05` Selos Epistêmicos (`4` níveis), `COMP-06` Banners de Limitação/Estado, `COMP-07` Popover de Glossário, `COMP-08` Cartão KPI com gatilho de proveniência, `COMP-09` Mapa Contextual Simplificado RMB.
- **Interações:** Filtrar município no seletor global (recalcula os cartões KPI para o município mantendo contexto RMB); alternar `Editorial Guiada / Analítica Completa`; expandir Ficha `11` campos; clicar em termo com ícone de glossário (`AIH`, `SINISA`, `SDC k >= 5`); navegar para `M2..M8` carregando o território escolhido.
- **Estados (`EST-*`):** `EST-01` (Carregamento), `EST-02` (Erro técnico), `EST-04` (`IBGE 2023` ausente), `EST-06` (`2026*` parcial), `EST-07` (`6/8` sem INMET), `EST-09` (`ANA` indisponível).
- **Navegação de entrada e saída:**
  - *Entrada:* acesso raiz `/visao-geral` ou clique em "Início" em qualquer módulo.
  - *Saída:* para `M2..M8` via grade de módulos, cliques no mapa RMB ou cartões de perguntas guiadas.
- **Regras científicas invioláveis:** (1) nenhum KPI de saúde usa o termo "pessoas doentes" (sempre **`AIH aprovada SUS`**); (2) totais de `2026*` (`9` meses) aparecem separados dos anos fechados (`2017–2025`) com badge `ano_incompleto`; (3) nenhum CTA promete "previsão de surtos" ou "ranking único da RMB".
- **Critérios de aceitação:**
  - Todo visitante enxerga na primeira dobra o escopo (`8` municípios da RMB), a versão ativa e os limites de `2026*`/`IBGE 2023`/`ANA`.
  - Alternar `Editorial Guiada` ↔ `Analítica Completa` altera explicação e densidade sem mudar nenhum número nem remover guardrails.

---

### 2. `TELA-M2` — Inteligência Territorial (`M2`)

- **Objetivo da tela:** Permitir comparar os `8` municípios da RMB segundo **quatro cenários explícitos (`A–D`)**, evidenciando como prioridades variam conforme critério, fonte de saneamento (`Censo 2022` vs `SINISA 2024`) e método de normalização — impedindo o falso conforto de um ranking único absoluto.
- **Usuários e `JTBDs` relacionados:** `ARQ-02` (Gestores), `ARQ-01` (Pesquisadores), `ARQ-04` (Sociedade/Jornalismo), `ARQ-03` (Estudantes); `JTBD-01`, `JTBD-02`, `JTBD-11`.
- **Estrutura de conteúdo:**
  1. Barra Global (`COMP-01..03`) + Controles locais de comparação (`COMP-14`): seletor de cenários visíveis (`Todos A–D lado a lado` [padrão] ou destaque `A` / `B` / `C` / `D`), seletor de base de saneamento (`Censo 2022 n=8` vs `SINISA 2024 n=5`), seletor de escala de referência (`min-max`, `z-score`, `rank`).
  2. Faixa de Alertas (`COMP-06`): aviso permanente *"Não existe ranking único universal de vulnerabilidade com `n = 8` municípios"* e aviso condicional quando `SINISA 2024` está ativo (`3` municípios excluídos por `IES0001` ausente em `GM 2024`).
  3. Painel Multicenário: visualização comparativa (`COMP-12` Gráfico de Perfis / `fig10`) + **Mapa Temático por Cenário (`COMP-13`)** mostrando `Barcarena`, `Belém`, `Santa Izabel`, `Benevides`, etc. com hachura explícita em excluídos `SINISA`.
  4. **Matriz de Sensibilidade Territorial (`COMP-11` Tabela Científica):** exibe as `8` linhas municipais com pontuação em `A`, `B`, `C`, `D`, amplitude de variação intra-cenário (`Benevides: 4 pos`) e entre cenários (`Belém: 7 pos`), e coluna explícita `Subamostra SINISA 2024 (n=5)`.
  5. Ficha Lateral/Inferior do Município Selecionado (ex.: `RES vs MOV`, vigência legal `Barcarena >= 2023`, status `INMET`/`IES0001`) + Ficha de Transparência (`11` campos) e exportação multicenário com ressalva embutida (`COMP-16`).
- **Componentes (`COMP-*`):** `COMP-04` Ficha `11` campos, `COMP-05` Selos Epistêmicos, `COMP-06` Alertas, `COMP-11` Tabela Científica de Sensibilidade, `COMP-12` Gráfico Multicenário, `COMP-13` Mapa Municipal RMB com hachura `n=5`, `COMP-14` Filtros de Cenário/Fonte/Escala, `COMP-16` Exportador com Carimbo Metodológico.
- **Interações:** Alternar fonte `Censo 2022 (8/8)` ↔ `SINISA 2024 (n=5)` (observando instantaneamente o reposicionamento de `Castanhal` para `1º` de `5` e o status `EXCLUIDO_IES0001_AUSENTE` nos `3` municípios); clicar em município na tabela/mapa para fixar comparação com outro município; abrir Ficha `11` campos do cenário ativo.
- **Estados (`EST-*`):** `EST-01`, `EST-02`, `EST-05` (`3` sem `IES0001` marcados em `SINISA 2024`), `EST-07` (cobertura `INMET` no Cenário `D`), `EST-10` (nota de vigência legal `7` pré-2023 vs `8` desde `2023`).
- **Navegação de entrada e saída:**
  - *Entrada:* menu `Inteligência Territorial` ou clique em território/cenário a partir de `M1`.
  - *Saída:* para `M3` (detalhar `MUNIC_RES` vs `MUNIC_MOV`), `M4` (inspecionar `Censo 2022` vs `GM 2024 = Não`), `M7` (entender lacunas do Cenário `D`), `M8` (gerar nota técnica/citação).
- **Regras científicas invioláveis:** (1) proibido ocultar os demais cenários ao focar em um cenário (`A`, `B`, `C` ou `D`); (2) em `SINISA 2024`, `Benevides`, `Santa Bárbara do Pará` e `Santa Izabel do Pará` nunca exibem `0%`, sempre `EXCLUIDO_IES0001_AUSENTE`; (3) explicar explicitamente `Barcarena (1501303)` com `vigencia_legal_inicio = 2023`.
- **Critérios de aceitação:**
  - Usuário consegue comparar os `4` cenários sem precisar exportar CSV externo.
  - Matriz exibe variação exata de `Belém` (`8º` em A/D vs `1º` em C) e `Benevides` (`4` posições intra-A).

---

### 3. `TELA-M6` — Laboratório Científico (`M6`)

- **Objetivo da tela:** Expor de forma transparente, replicável e antiviés as evidências explicativas do IARA — demonstrando por que a correlação bruta chuva–AIH em Belém (`rho = 0,3480, p = 0,0074`) **não resistiu aos ajustes empregados** e por que a análise transversal `n = 8` possui potência insuficiente — evitando interpretação causal ou seleção pós-hoc por `p-valor`.
- **Usuários e `JTBDs` relacionados:** `ARQ-01` (Pesquisadores), `ARQ-03` (Estudantes/Educadores), `ARQ-02` (Gestores técnicos), `ARQ-04` (Leitura guiada do veredito científico); `JTBD-03`, `JTBD-04`, `JTBD-09`.
- **Estrutura de conteúdo:**
  1. Barra Global + Navegação interna em `3` bancadas + `1` painel normativo:
     - **Bancada 1:** Série Mensal Explicativa de Belém (`58m` vs `64m`, `4` lags + `Holm-Bonferroni`).
     - **Bancada 2:** Diagnósticos Temporais e Grade Completa `72 NB2` (`ACF`/`PACF`, `Ljung-Box lag 6 & 12`, `Cook D`).
     - **Bancada 3:** Sensibilidade Ecológica Transversal (`n = 8` / `n = 5`, potência `22,1%` e `LOO`).
     - **Painel 4 (fixo):** Desenhos Proibidos / Não Ajustados neste Ciclo.
  2. Em modo **`Editorial Guiado`**, cada bancada inicia com um cartão **"Resultado: Inconclusivo — O que isso significa"** diferenciando *"não resistiu aos ajustes"* de *"prova de efeito zero"*.
  3. Visualizações principais (`COMP-12`): contraste **Correlação Original vs Ajustada nos `4` Lags (`fig08`)**, **Decomposição & Resíduos (`fig06`/`fig07`)**, **IRR com `IC95%` dos Modelos `NB2` (`fig11`)** e tabela filtrável das `72` especificações (`kw08_4_nb2_stability_diagnostics.csv`).
  4. Ficha de Transparência (`11` campos, `COMP-04`) com fórmula `NB2`, offset `log(pop/100k)`, termos de controle (`t_idx`, `is_pos_2022_nivel`, harmônicos, `log(AIH_{t-1})`), risco `Nickell-Hurwicz` e link de reprodução no `iara-hub`.
- **Componentes (`COMP-*`):** `COMP-04`, `COMP-05` Selo **`Inconclusivo`** / **`Não avaliável`**, `COMP-06` Banner de Risco Metodológico (`Cook D 2023-01 = 0,9326`, `Ljung-Box lag 12 = 0,0168`), `COMP-11` Tabelas Científicas (`4` lags, `72` `NB2`, `LOO`), `COMP-12` Gráficos com `IC95%` e linha nula (`IRR = 1`), `COMP-14` Filtros de Bancada (`58m`/`64m`, sensibilidade `sem 2023`, `sem top-2 influentes`), `COMP-15` Indicadores de Incerteza/Potência.
- **Interações:** Alternar janela `58m` (`KW-05`) ↔ `64m` (`KW-08`); alternar especificação (`OLS HAC`, `GLSAR(2)`, `NB2 HAC`, `NB2 Dinâmico`) vendo **sempre os `4` lags (`0..3`) e `p_Holm` juntos**; ativar sensibilidade "Sem `2023`" (observando `phi` subir para `0,5306` e retorno da autocorrelação `p = 0,0098`) ou "Sem top-2 influentes" (`2023-01` e `2024-01`); explorar `LOO` por indicador de saneamento × taxa (`Bruta`, `SUS-Dep`, `<5`).
- **Estados (`EST-*`):** `EST-01`, `EST-02`, `EST-04` (sensibilidade removendo `2023` por ausência IBGE), `EST-07` (aviso se usuário trouxe município diferente de Belém pela barra global).
- **Navegação de entrada e saída:**
  - *Entrada:* menu `Laboratório Científico` ou links contextuais de `M1`, `M3` (série Belém) e `M5` (`A201`).
  - *Saída:* `M7` (inspecionar `IBGE 2023` e falhas horárias `A201`), `M8` (protocolo `kw08-4-iara-scientific-protocol.md` e separação de evidências).
- **Regras científicas invioláveis:** (1) proibido filtrar ou destacar um único `lag` com `p < 0,05` (`2/72`) ocultando os outros `3` lags e `p_Holm`; (2) exibir sempre `Ljung-Box lag 12` ao lado de `lag 6`; (3) explicar `70/72 p >= 0,05` sem chamar de "prova de efeito nulo"; (4) manter explícito que modelos transversais em `n = 8` e séries nos `6` municípios sem INMET não foram ajustados por inviabilidade científica.
- **Critérios de aceitação:**
  - Todos os `4` lags (`0..3`) aparecem simultaneamente na tabela e no gráfico `Original vs Ajustado`.
  - Qualquer especificação dinâmica exibe aviso de `Nickell-Hurwicz` e estado do `Ljung-Box lag 12`.

---

### 4. `TELA-M7` — Dados & Qualidade (`M7`)

- **Objetivo da tela:** Tornar totalmente auditáveis a cobertura espaço-temporal (`8 × 10`), a distinção entre **ausência de dado** e **zero observado real**, as reconciliações `SIH-RD`, os hashes `SHA-256` e as regras de proteção à privacidade (`Option C` e `SDC k >= 5`) que governam a fronteira Local → Web.
- **Usuários e `JTBDs` relacionados:** `ARQ-01` (Pesquisadores), `ARQ-05` (Curadores/Operadores), `ARQ-03` (Estudantes/Educadores), `ARQ-02` (Gestores); `JTBD-05`, `JTBD-06`, `JTBD-14`, `JTBD-15`, `JTBD-16`.
- **Estrutura de conteúdo:**
  1. Barra Global + Navegação em `5` abas internas:
     - **Aba 1 (`Cobertura 8×10`):** matriz calor `município × ano × domínio` (`kw08_coverage_matrix.csv`).
     - **Aba 2 (`Ausências vs Zeros Reais`):** taxonomia de `221` eventos em `4` categorias (`112` estruturais, `63` estação, `44` declaração, `2` coleta) contrastada com `zeros observados reais` (`9` células de `0` AIH local + `46`/`59` `DIAS_PERM == 0`).
     - **Aba 3 (`Dicionário & Granularidade`):** metadados da matriz wide (`80 × 31`) e long (`640` linhas + aviso explícito de que não são `640` observações independentes).
     - **Aba 4 (`Reconciliação SIH & Privacidade SDC`):** ponte pública `2.425 = 2.248 + 177`, `30/30` auditorias públicas `CONFERIDO_EXATO`, regra `SDC k >= 5` (`kw08_5_disclosure_control_log.json`) e lista transparente `Publicável na Web (73 no manifesto) vs Restrito ao Lab Local Option C (34 arquivos)`.
     - **Aba 5 (`Downloads Públicos & Lab Local iara-hub`):** catálogo para download seguro com tamanho em bytes e `SHA-256`, além de comandos de reprodução para `iara-hub`.
  2. Ficha de Transparência (`COMP-04`) e ligação direta para `M8`.
- **Componentes (`COMP-*`):** `COMP-04`, `COMP-05` Selos Epistêmicos, `COMP-06` Alertas, `COMP-11` Tabelas Científicas / Catálogo `SHA-256`, `COMP-14` Filtros de Fonte e Categoria de Ausência, `COMP-15` Indicadores de Completude e Selo `SDC k >= 5`, `COMP-16` Download Público Seguro (apenas artefatos `git_tracked: true`).
- **Interações:** Filtrar matriz por fonte (`IBGE`, `SNIS`, `SINISA`, `SIH`, `INMET`, `ANA`) ou categoria de ausência; clicar numa célula ausente para abrir justificativa da fonte oficial; copiar `SHA-256` ou comando `iara-hub verify` / `run`; baixar CSV/JSON público aprovado.
- **Estados (`EST-*`):** Todos os `10` estados (`EST-01..10`) são documentados e exemplificados nesta tela como centro de auditoria do sistema.
- **Navegação de entrada e saída:**
  - *Entrada:* menu `Dados & Qualidade`, deep-link de qualquer badge de lacuna em `M1..M6` ou link na Ficha de Transparência.
  - *Saída:* retorno para o módulo de origem preservando filtros ou salto para `M8` (Protocolo e Glossário).
- **Regras científicas e de privacidade invioláveis:** (1) zero link ou endpoint para artefatos listados em `LOCAL_ONLY_EXCLUSIONS` (`34` arquivos locais/pesados); (2) zeros reais e ausências usam símbolos visuais e rótulos semanticamente incompatíveis com confusão; (3) registrar explicitamente que a reconstrução local a partir do zero depende da reidratação dos `.dbc` e CSVs horários originais.
- **Critérios de aceitação:**
  - Usuário consegue distinguir em uma única tabela os `4` tipos de ausência e `0` real.
  - Nenhum artefato restrito por `Option C` ou célula clínica `< 5` aparece listado como arquivo baixável na Web.

---

## Parte II — Fluxos Funcionais dos Outros Quatro Módulos (`M3`, `M4`, `M5`, `M8`)

*(Conforme PD-02 §4, estes quatro módulos têm seus fluxos funcionais completos especificados aqui para orientar implementação e navegação, sem wireflow visual detalhado nesta etapa.)*

### 5. Fluxo Funcional de `M3` — Saúde (`SIH-RD / TABNET A00–A09`)

1. **Entrada e contextualização:** Recebe `territorio` da barra global + aviso fixo *"Unidade = `AIH aprovada SUS` (não pessoa única / não incidência populacional)"*.
2. **Escolha de perspectiva (`RES` vs `MOV`) e período:**
   - Usuário alterna `Residência (MUNIC_RES)` ↔ `Local do Atendimento (MUNIC_MOV)`.
   - No recorte `2025–2026*`, exibe a **Ponte Pública `2.425 = 2.248 (RES RMB) + 177 (não residentes na RMB)`** e decomposição `2.204 intra-RMB + 44 outros municípios do Pará`.
   - Ao selecionar `2026*`, trava automaticamente qualquer botão de "variação `%` direta contra `2025`" (`EST-06`: `9` competências vs `12`).
3. **Exploração clínica agregada sob `SDC k >= 5`:** Exibe perfil público `2025` vs `2026*` (`<5` anos `52,73%` / `48,28%`, sexo, permanência mediana `3,0` dias preservando zeros reais `DIAS_PERM == 0`, óbitos hospitalares `23` / `15` com nota `!= letalidade populacional`, `VAL_TOT != custo econômico total` e subgrupos `A09`, `A08`, `A04` + `Outros CID-10 específicos` reagrupados e urgência `>99%` em `2026*` sob `EST-10`).
4. **Inspeção de atraso de processamento (`DT_INTER` vs `ANO_CMPT`):** Demonstra o fechamento até `lag = 3` meses (`92,6%` das `188` AIHs tardias `2024->2025`) e explica a cauda provisória `2026-07..09`.
5. **Saídas:** Ficha `11` campos (`COMP-04`), tabela de taxas (`bruta`, `SUS-Dep`, `<5`, respeitando `IBGE 2023` nulo) e salto para `M6` (série de Belém) ou `M7` (auditoria `30/30` e `SDC`).

### 6. Fluxo Funcional de `M4` — Saneamento (`Censo 2022`, `SNIS`, `SINISA`)

1. **Entrada e escolha de eixo:** Usuário escolhe `Água`, `Esgoto` ou `Comparabilidade De-Para ACERTAR` mantendo filtro de município.
2. **Fluxo em `3` camadas separadas (bloqueio de emenda):**
   - *Camada A (`Censo 2022`, `8/8` completo):* base domiciliar oficial de rede de água, esgoto ligado e fossa rudimentar.
   - *Camada B (`SNIS 2017–2022`):* `IN055`, `IN056`, `IN046` com marcação clara de `não resposta / formulário simplificado` em municípios menores.
   - *Camada C (`SINISA 2023–2024`):* `IAG0001`, `IES0001`, `IES2003` separados por divisor visual explícito de quebra de regime (`IN056 != IES0001`).
3. **Desvio obrigatório para os `3` municípios `GM 2024 = Não`:** Quando o recorte inclui `Benevides`, `Santa Bárbara do Pará` ou `Santa Izabel do Pará` em `IES0001`, o fluxo exibe o estado `EST-05` (*"Declaração negativa institucional de prestador formal — nunca `0%`"*) e oferece atalho direto para a Camada A (`Censo 2022`) para mostrar a cobertura domiciliar real.
4. **Consulta De-Para (`ACERTAR`):** Em clique em qualquer código (`IAG0001`, `IES0001`), abre fórmula literal, status de equivalência e Ficha `11` campos.
5. **Saídas:** Salto para `M2` (Cenário `A` e subamostra `n = 5`) ou `M7` (taxonomia `ausência de declaração`).

### 7. Fluxo Funcional de `M5` — Clima (`INMET` + Status `ANA`)

1. **Verificação automática de território na entrada:**
   - Se `Belém` → carrega série `A201` (`mm`, completude horária `>= 80%`) marcando `2022-06` e `2025-12` como `EST-08` (`falha de coleta`) e `2020` com alerta da anomalia térmica (`linhas 1682–1699`, `< 15 °C`).
   - Se `Castanhal` → carrega `A202` destacando completude histórica reduzida (`53,87%` em `2021`, `57,31%` em `2022`, `78,96%` em `2023`).
   - Se qualquer dos **`6` demais municípios** (`Ananindeua`, `Marituba`, `Benevides`, `Santa Bárbara`, `Santa Izabel`, `Barcarena`) → aciona estado `EST-07` (`Sem estação INMET local`), exibindo distâncias de referência (`A201`, `A202`, `A213 Tomé-Açu 127 km`, `A227 Soure 81 km` com `0%` chuva em `2026`, `A236 Cametá 141 km` com `0%`) e **bloqueando** séries sintéticas.
2. **Período `2026*` parcial:** Total parcial de `A201` (`Jan–Out`) é exibido exclusivamente como acumulado parcial (`EST-06`), nunca comparado com anos de `12` meses.
3. **Cartão fixo de Hidrologia (`ANA / SNIRH`):** Exibe sempre `EST-09` (`Indisponível neste ciclo / Nível Exercitado / HTTP 401/404/500`), detalhando por que cotas fluviais e marés seguem como **variável omitida**.
4. **Saídas:** Salto para `M6` (uso de `A201` nos modelos de Belém) ou `M7` (payload da sonda `ana_availability_probe.json`).

### 8. Fluxo Funcional de `M8` — Evidências & Métodos

1. **Entrada e busca epistêmica:** Usuário escolhe entre `Matriz de Evidências Separadas`, `Protocolo Científico (4 Desenhos)`, `Glossário Conceitual` ou `Gerador de Citação e Pacote Resumo`.
2. **Fluxo de leitura da Matriz Separada:** Filtra por natureza do achado (`Integridade de Dados`, `Estrutura Descritiva`, `Evidência Epidemiológica`, `Lacuna Externa`) e nível epistêmico (`Disponível`, `Documentado`, `Exercitado`, `Validado`), evitando que achados robustos de reconciliação sejam lidos como confirmação causal ambiental.
3. **Fluxo do Protocolo Científico:** Para cada um dos `4` desenhos (`A` Ecológico, `B` Hospitalar `SIH-RD`, `C` Série Belém, `D` Vulnerabilidade Territorial), exibe lado a lado **Pergunta → Inferência Permitida → Proibição Metodológica**.
4. **Fluxo de Glossário & Citação (`COMP-07` + `COMP-08`):** Permite buscar qualquer termo (`AIH`, `NB2`, `Holm-Bonferroni`, `Nickell-Hurwicz`, `SDC k >= 5`, `SNIS/SINISA`) e gerar bloco de citação formatado para uso científico, nota técnica de gestor, material didático ou reportagem já contendo versão, período e limitações.
