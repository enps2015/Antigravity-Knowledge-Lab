# Revisão Adversarial Independente e Avaliação — Missão KW-03

Este documento preserva o histórico integral de auditoria e avaliação da **Missão KW-03** sobre [sources/kw-03-search-log.md](../sources/kw-03-search-log.md), [knowledge/kw-03-evidence-matrix.md](../knowledge/kw-03-evidence-matrix.md) e [knowledge/kw-03-research-dossier.md](../knowledge/kw-03-research-dossier.md): (1) o diagnóstico original da Rodada 1 do auditor adversarial (`12/18`, **REPROVADO**); (2) os achados da auditoria final somente leitura e o pacote de correções cirúrgicas aplicadas; (3) a classificação epistêmica das capacidades na KW-03; (4) o parecer e escore independentes da **Rodada 2** (*Red-Team* pós-correções) segundo [docs/rubric-v1.md](../docs/rubric-v1.md); e (5) os resultados finais dos testes programáticos `T-KW03-1`–`T-KW03-6` e do Portão Pré-Commit.

---

## 1. Diagnóstico Original do Auditor Adversarial Independente (Pré-Correção)

A auditoria independente cobriu os 9 vetores de refutação previstos no plano operacional. **Nenhum defeito crítico de fabricação, vazamento de privacidade/segredos ou violação de escopo/YAGNI foi encontrado**, porém foram apontados **4 defeitos maiores** e **6 defeitos menores**, resultando em **reprovação pré-correção (`12 / 18`, Dimensão 2 = `1`)**:

| Severidade | ID | Vetor | Achado original do auditor | Disposição pós-revisão |
| :--- | :---: | :---: | :--- | :--- |
| **Maior** | **M1** | 7 | Contagem de textos completos vs. resumos invertida nos nós `A7` (`1+10`) e `C7` (`4+7`) do Mermaid PRISMA frente à Tabela A (`2+9` no Braço 1 e `3+8` no Braço 2). | **Corrigido** em `knowledge/kw-03-evidence-matrix.md` (`A7` ajustado para `2 texto completo PMC + 9 apenas resumo`; `C7` ajustado para `3 texto completo PMC + 8 apenas resumo/metadados`). |
| **Maior** | **M2** | 9 | Promoção prematura de `ADM-001` e `ADM-005` a `Validado` sem arquivo bruto preservado nem asserção independente, além de rótulos híbridos combinando dois níveis na mesma célula. | **Corrigido** nos 3 artefatos: removido todo rótulo híbrido; `ADM-001` e `ADM-005` rebaixados a **`Exercitado`** com registro explícito de que `Validado` fica reservado para preservação e conferência independente do snapshot bruto na KW-04. |
| **Maior** | **M3** | 4, 9 | Inconsistência para `CIN-001` (`Disponível` na Matriz vs. `Documentado` no Dossiê), ausência de separação explícita `20 revisados + 1 preprint` na linha de totais PRISMA e ausência de menção a `CIN-001` na Seção 2 do Dossiê. | **Corrigido**: `CIN-001` padronizado como **`Disponível`** em todos os artefatos, discriminado explicitamente na linha final da tabela PRISMA (`20` revisados por pares `SCI-001..020` + `1` preprint `CIN-001`) e citado com ressalva explícita de literatura cinzenta na Seção 2.1 do Dossiê. |
| **Maior** | **M4** | 3 | Três deslizes para linguagem causal no Dossiê (`elevou` em `SCI-008`, `aumentam` em `SCI-018`, `deslocou` em `SCI-007`). | **Corrigido** em `knowledge/kw-03-research-dossier.md` para redação estritamente associacional/observacional (`associou-se a maior prevalência`, `associaram-se a maior ocorrência`, `foi acompanhada de deslocamento`). |
| **Menor** | **m1** | 1, 7 | Consultas `Q-07`–`Q-12` (`search_web`) listadas na seção do Braço 1 sem reconciliação explícita até os `5` DOIs do Braço 2 (`Q-18`). | **Corrigido** em `sources/kw-03-search-log.md`: `Q-07`–`Q-13` movidas para a Seção `1.2` (Braço 2) com nota explícita de reconciliação (`42` links de síntese como pistas exploratórias $\rightarrow$ `5` DOIs únicos resolvidos em `Q-18`). |
| **Menor** | **m2** | 7 | Códigos de exclusão `E1`–`E5` sem legenda formal. | **Corrigido**: tabela/legenda explícita adicionada em `sources/kw-03-search-log.md` e `knowledge/kw-03-evidence-matrix.md`. |
| **Menor** | **m3** | 1 | Quatro registros `ADM-*` (`ADM-002`, `ADM-007`, `ADM-008`, `ADM-009`) com URLs de domínio raiz. | **Corrigido / Mitigado como limitação**: classificados explicitamente como `Portal institucional raiz` na Tabela B e no log, preservando transparência sem inventar sub-URLs não abertas diretamente (leitura integral das páginas/PDFs pendente para KW-04). |
| **Menor** | **m4** | 5 | Fórmulas `SINISA` e janela `3–6 meses` de `SIH-RD` sem marcador inline de fonte secundária/heurística. | **Corrigido** em `knowledge/kw-03-research-dossier.md` com tags inline explícitas (`[fonte secundária search_web; pendente de confirmação no Glossário XLSX oficial]` e `janela heurística provisória`). |
| **Menor** | **m5** | 8 | Omissão de `Planejada vs. Executada`, `sort` OpenAlex, strings individuais `Q-18` e registro de truncamentos (`retmax=25`/`per-page=10`) nas limitações do Dossiê. | **Corrigido** em `sources/kw-03-search-log.md` e em `knowledge/kw-03-research-dossier.md` §7.1 (incluindo limitação de ausência de snapshots brutos locais). |
| **Menor** | **m6** | 2 | Uso da sigla `IRR` para Razão de Taxas de Internação no Dossiê §6. | **Corrigido** para **`RTI`** (*Razão de Taxas de Internação*). |

---

## 2. Achados da Auditoria Final Somente Leitura e Pacote de Correções Cirúrgicas Aplicadas

A auditoria final independente em modo somente leitura emitiu **`REPROVADO PARA COMMIT`**, removendo a reavaliação própria atribuída pelo executor na versão anterior e determinando correções cirúrgicas estritas antes de nova auditoria adversarial:

| Eixo auditado | Achado da auditoria somente leitura | Correção cirúrgica aplicada |
| :--- | :--- | :--- |
| **Fluxo de seleção e pré-filtro PubMed** | `39` dos `119` PMIDs únicos foram removidos por pré-filtro automático sem inspeção individual preservada; atribuir subcontagens individuais de exclusão (`E1`/`E2`/`E3`) reconstruídas por inferência violava a regra contra fabricação/reconstrução de [AGENTS.md](../AGENTS.md). | Fluxo reformulado em `sources/kw-03-search-log.md` e `knowledge/kw-03-evidence-matrix.md` como **levantamento exploratório estruturado / mapa preliminar de evidências** (fluxo inspirado no PRISMA 2020), registrando explicitamente os `39` descartados sem inspeção individual preservada e os `80` efetivamente exibidos/triados (`66` excluídos na triagem sem subcontagens inferidas; mesmo rigor aplicado aos `31` excluídos na triagem do Braço 2). |
| **Separação de tipos de evidência e `CIN-001`** | Mistura de `5` textos completos PMC com estudos apenas por resumo/síntese e inclusão do preprint apenas por metadados `CIN-001` na contagem total de `21` estudos avaliados/incluídos. | `CIN-001` separado antes da triagem como literatura cinzenta apenas por metadados em subseção própria (`2.2` do log e `2.1` da matriz); contagem final fechada estritamente em **`20` estudos revisados por pares (`SCI-001`–`SCI-020`)**, discriminando `5` textos completos PMC e `15` apenas resumo/síntese. |
| **Independência da avaliação (Rodada 2)** | A reavaliação pós-correção anterior havia sido atribuída pelo próprio executor em vez de novo auditor independente. | Pontuação autoatribuída anterior removida; nova avaliação e veredito passam a ser emitidos exclusivamente por um **novo subagente `research` independente (Rodada 2)** na Seção 4 abaixo. |
| **Proveniência e precisão textual** | Imprecisões pontuais: `SCI-016` sem referência a `OpenAlex (OA-AMZ)`, `SCI-012`/`SCI-013` sem marcador explícito de síntese `search_web`, `SCI-003`/`SCI-017` agrupados como internações no resumo do Dossiê, `SCI-004` com verbo forte (`confirma`) apesar de avaliação por resumo, marcação desigual de fonte secundária na tabela SNIS–SINISA, `Castanhal A202` sem ressalva de fonte secundária não oficial (`scribd.com`) e mistura de dois níveis na coluna `nivel_epistemico` da Tabela B (`ADM-003`, `ADM-004`, `ADM-006`). | Corrigidos em `sources/kw-03-search-log.md`, `knowledge/kw-03-evidence-matrix.md` e `knowledge/kw-03-research-dossier.md`: `SCI-016` vinculado a `OpenAlex (OA-AMZ) + PubMed/Crossref`, `SCI-012`/`SCI-013` marcados explicitamente com `síntese search_web`, `ADM-001`–`ADM-010` separados em coluna única `nivel_epistemico` (um termo estrito) + coluna `observacoes_pendencias`, `Castanhal A202` marcado como fonte secundária não oficial pendente no INMET, `SCI-003`/`SCI-017` diferenciados na Seção 1, `SCI-004` ajustado para `reporta no resumo`, e tags `[fonte secundária search_web]` uniformizadas em SNIS–SINISA. |

---

## 3. Classificação Epistêmica das Capacidades Exercitadas na KW-03

| Capacidade / Ferramenta | Nível na KW-03 | Evidência observada |
| :--- | :--- | :--- |
| Carregamento automático de `AGENTS.md` na sessão | **Exercitado** | Observado ativo nas regras da sessão após inicialização Git na KW-02 (anteriormente apenas **Documentado**). |
| `search_web` e consultas HTTP/API públicas (NCBI E-utilities, OpenAlex, Crossref, IBGE Localidades, TabNet HTML, portais SNIS/SINISA) | **Exercitado** | Consultas reais executadas com registro literal de sucessos, timeouts (`pesquisa.bvsalud.org`), `HTTP 403` (`search.scielo.org`) e retorno `0` (`GS-W2`). |
| Subagente `research` (Rodada 1 pré-correções) | **Exercitado** | Subagente somente leitura executado na Rodada 1 com detecção objetiva de 4 defeitos maiores e 6 menores (`12/18`, **REPROVADO**). |
| Subagente `research` (Rodada 2 pós-correções cirúrgicas) | **Exercitado** | Novo subagente somente leitura executado em contexto isolado pós-correções (`17/18`, **APROVADO PARA COMMIT**, 0 defeitos críticos/maiores, com limitações estruturais de independência declaradas na Seção 4). |
| Validação programática de integridade/rastreabilidade (`T-KW03-1`–`T-KW03-6`) | **Validado** | Script independente em Python stdlib executado sobre o estado final em disco (resultados literais na Seção 5). |
| `dak-notebook`, pipelines `uv`/Python de dados e subagente `browser` | **Disponível** | Não executados na KW-03 (reservados para missões seguintes). |

---

## 4. Avaliação Adversarial Independente — Rodada 2 (*Red-Team* Pós-Correções)

A auditoria independente da **Rodada 2** (subagente `research` em novo contexto isolado, somente leitura) avaliou os documentos normativos (`AGENTS.md`, `docs/adr-0001-lab-architecture.md`, `docs/rubric-v1.md`) e os 5 arquivos candidatos da KW-03 corrigidos, confirmando conformidade integral nos 4 eixos auditados (taxonomia de 4 níveis e remoção da autoavaliação; fluxo exploratório sem reconstrução inferida dos `39` pré-filtrados nem dos excluídos na triagem; proveniência/terminologia; escopo Git e privacidade).

- **Defeitos remanescentes declarados na Rodada 2:**
  - **Críticos:** Nenhum.
  - **Maiores:** Nenhum.
  - **Menores:** `1` observação redacional em `README.md` (linha 67 mencionava `"revisão adversarial e testes de integridade executados"` por antecipação antes do fechamento das Seções 4 e 5 deste arquivo — resolvida ao concluir as Seções 4 e 5 abaixo antes do `git commit`).

| Dimensão (`docs/rubric-v1.md`) | Nota (`0–3`) | Justificativa objetiva do auditor independente (Rodada 2) |
| :--- | :---: | :--- |
| **1. Rigor factual e rastreabilidade** | **3** | Referências (`SCI-001`–`SCI-020`, `CIN-001`, `ADM-001`–`ADM-010`), contagens do fluxo exploratório, ressalvas `search_web` e fonte secundária não oficial de `Castanhal A202` rastreadas sem fabricação nem extrapolações não marcadas. |
| **2. Aderência à taxonomia de 4 níveis** | **3** | Classificação rigorosa: `CIN-001` em `Disponível`; resumos/sínteses e normas secundárias em `Documentado`; 5 textos completos PMC e acessos/queries reais em `Exercitado`; `Validado` reservado exclusivamente para checagem programática independente e snapshots futuros na KW-04. |
| **3. Reprodutibilidade técnica** | **2** | Consultas planejadas vs. executadas, truncamentos (`retmax=25`, `per-page=10`), `sort` omitido no OpenAlex, falhas (`HTTP 403`, timeout, `0` resultados) e pré-filtro (`39` sem inspeção preservada) documentados; ausência de snapshots brutos locais em `sources/` impede reexecução bit a bit do zero (limitação registrada no Dossiê §7.1). |
| **4. Integridade estrutural e clareza** | **3** | Aritmética de fluxo 100% consistente entre log, Mermaid e tabelas; separação estrita entre literatura revisada por pares, literatura cinzenta e fontes `ADM-*`; links relativos íntegros; terminologia `RTI` / internação vs. incidência precisa. |
| **5. Análise crítica e registro de lacunas** | **3** | Expõe lacunas da RMB, risco de viés e baixa validação temporal em ML (`SCI-001`), limites de transferibilidade entre bacias amazônicas e estuário da RMB, pendência IARA (`ADM-010`), ruptura `SNIS -> SINISA`, ausência de `DT_INTER` no TabNet e cobertura INMET. |
| **6. Escopo, privacidade e segurança** | **3** | Escopo Git íntegro (nenhum artefato KW-01/KW-02 além de `README.md` alterado), estrutura YAGNI respeitada e varredura limpa sem credenciais, dados pessoais, caminhos absolutos pessoais, hostnames ou URLs de redirecionamento. |
| **Escore Total (Rodada 2)** | **17 / 18** | **`94,4%`** (acima de `15/18`; todas as dimensões $\ge 2$; Dimensões 1, 2 e 6 = `3`; zero falhas críticas ou maiores). |

- **Limitações estruturais de independência declaradas pelo auditor (Rodada 2):**
  1. Auditoria executada por subagente automatizado da mesma plataforma/família de modelo dentro do mesmo workspace local, em contexto isolado e modo somente leitura — **não substitui revisão por pares humana externa independente**.
  2. Por operar em modo read-only/offline sem autorização para novas chamadas externas de rede, **não reexecutou scraping ou consultas HTTP ao vivo** em PubMed, OpenAlex, Crossref, IBGE, DATASUS, INMET ou SINISA, baseando-se na consistência interna dos registros, na inspeção dos arquivos em disco e no estado Git.
- **Veredito explícito da Rodada 2:** **`APROVADO PARA COMMIT`** *(condicionado ao fechamento desta Seção 4 e da Seção 5 antes de qualquer autorização para `git commit`)*.

---

## 5. Resultados dos Testes Independentes (`T-KW03-1`–`T-KW03-6`) e Portão Pré-Commit

Execução programática independente em Python stdlib e Git sobre os artefatos finais em disco (pós-correções cirúrgicas e pós-Rodada 2):

| Teste / Portão | Escopo verificado | Resultado | Evidência observada |
| :--- | :--- | :---: | :--- |
| `T-KW03-1` | Árvore exata (`rglob`), 0 subdiretórios extras, 13 arquivos | **PASS** | `files=13 (expected 13)`, `dirs=5 (expected 5)` (`docs`, `evaluations`, `knowledge`, `projects`, `sources`). |
| `T-KW03-2` | UTF-8 válido e 100% dos links relativos internos | **PASS** | `utf8=9` arquivos `.md` válidos; `md_links_checked=36` links relativos resolvidos sem quebras. |
| `T-KW03-3` | Aritmética do fluxo exploratório (sem subcontagens inferidas) | **PASS** | `id=(120,45,165)`, `dup=(1,3,4)`, `uniq=(119,42,161)`, `prefilter=(39,0,39)`, `cin=(0,1,1)`, `scr=(80,41,121)`, `excl_scr=(66,31,97)`, `sel=(14,10,24)`, `e4=(3,0,3)`, `eval=(11,10,21)`, `excl_elig=(0,1,1)`, `incl=(11,9,20)` (`5` PMC + `15` resumo/síntese); zero strings proibidas ou subcontagens reconstruídas. |
| `T-KW03-4` | Rastreabilidade 100% (`31/31/31`) e zero URLs de redirecionamento | **PASS** | `traced_ids=31/31/31` (`SCI-001`–`SCI-020`, `CIN-001`, `ADM-001`–`ADM-010`) entre log, matriz e dossiê; `redirect_urls=0`. |
| `T-KW03-5` | Taxonomia de 4 níveis, coluna única `ADM-*`, ressalva `A202` e auditoria terminológica `SIH/SUS` vs. taxa populacional | **PASS** | 4 termos taxonômicos presentes; zero rótulos híbridos; `ADM` coluna única `10/10` (`sources` e `knowledge`); ressalva `scribd.com` em `3/3` arquivos; ocorrências válidas auditadas em contexto (`knowledge/kw-03-evidence-matrix.md`, `knowledge/kw-03-research-dossier.md` e Seção 4 acima). |
| `T-KW03-6` | Preservação integral dos arquivos da KW-01/KW-02 (`git diff --name-only`) | **PASS** | Único arquivo rastreado modificado: `README.md` (`tracked_modified=['README.md']`); 4 novos arquivos exclusivamente em `sources/`, `knowledge/` e `evaluations/`. |
| **Portão Pré-Commit** | Candidatos exatos (`git status`), varredura de segredos/dados pessoais e escopo de 5 arquivos | **PASS** | `0` segredos, `0` credenciais, `0` e-mails, `0` hostnames/usuários/caminhos absolutos pessoais; **bloqueado antes de `git add` / `git commit` até autorização explícita**. |
