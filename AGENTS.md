# AGENTS.md — Regras de Rigor Epistêmico e Governança do Laboratório

Este arquivo é a **Fonte Única de Verdade (SSOT)** para agentes e colaboradores operando no repositório `Antigravity-Knowledge-Lab`. Outros documentos do projeto devem referenciar estas regras em vez de duplicá-las.

---

## 1. Taxonomia Epistêmica Obrigatória (4 Níveis)

Toda capacidade, ferramenta, métrica ou conclusão registrada no laboratório deve ser classificada de acordo com exatamente quatro níveis:

| Nível | Definição operacional | Critério de evidência exigido |
| :--- | :--- | :--- |
| **Disponível** | Ferramenta, pacote ou recurso identificado no ambiente local ou declarado na sessão. | Presença observada no `PATH`, lista de pacotes, manifesto ou declaração da interface. |
| **Documentado** | Funcionalidade descrita em documentação técnica inspecionada. | Leitura direta de documentação local ou fonte primária citada. |
| **Exercitado** | Funcionalidade efetivamente executada em ambiente real durante uma missão. | Execução real observada com comando/chamada e saída preservada. |
| **Validado** | Resultado conferido por evidência independente. | Reexecução, asserção programática, verificação cruzada ou auditoria independente do gerador. |

### Regras epistêmicas invioláveis

1. **Proibição de salto classificatório:** nunca classificar uma ferramenta ou funcionalidade como **Validado** (nem como funcionalmente operacional) apenas por constar em definição, documentação ou declaração anterior.
2. **Separação estrita de proveniência:** registros e relatórios devem separar explicitamente:
   - declarações anteriores e contexto documental;
   - resultados observados originalmente;
   - verificações independentes executadas posteriormente;
   - lacunas de evidência em aberto.
3. **Proibição de fabricação:** nunca inventar saídas de comando, métricas, logs, resultados de testes, arquivos ou fontes bibliográficas. Se uma saída foi truncada ou não foi preservada, registrar a lacuna explicitamente em vez de reconstruí-la por inferência.
4. **Distinção Fato vs. Inferência vs. Hipótese:** qualquer extrapolação, interpretação ou suposição deve ser rotulada explicitamente como inferência ou hipótese.

---

## 2. Escopo, Isolamento e Restrições de Segurança

1. **Fronteira de escrita:** todas as criações e edições de arquivos devem ocorrer exclusivamente dentro da raiz do workspace (`<workspace-root>`). Não modificar arquivos externos nem acessar outros projetos.
2. **Proibição de mutações globais:** não alterar configurações globais do Antigravity, `~/.gitconfig`, pacotes Python globais, plugins ou servidores MCP sem autorização explícita.
3. **Operações externas:** não executar chamadas de rede, pesquisas web, downloads, `git remote` ou `git push` sem autorização expressa da missão.
4. **Disciplina arquitetural (YAGNI):** não criar subdiretórios adicionais além da estrutura aprovada (`docs/`, `sources/`, `knowledge/`, `projects/`, `evaluations/`) sem necessidade demonstrável e justificada.
5. **Preservação de evidências:** nunca sobrescrever ou apagar registros históricos de missões anteriores (`evaluations/`); novas auditorias devem preservar ou complementar evidências anteriores de forma rastreável.

---

## 3. Privacidade e Sanitização de Artefatos

Antes de gravar qualquer arquivo versionado no repositório:

1. **Não registrar dados pessoais ou identificadores de máquina:** nunca incluir hostname, nome de usuário do sistema operacional, nome pessoal completo, endereço de e-mail, tokens, senhas ou chaves privadas.
2. **Caminhos relativos:** utilizar caminhos relativos à raiz do repositório sempre que possível (por exemplo, `docs/rubric-v1.md` em vez de caminhos absolutos com diretórios pessoais). Quando for estritamente necessário citar uma localização externa abstrata, usar marcadores genéricos como `<workspace-root>` ou `<user-home>`.

---

## 4. Portão de Proteção Pré-Commit

Antes de executar `git add -A` (ou qualquer comando equivalente de staging) e `git commit`:

1. **Listar candidatos:** inspecionar todos os arquivos novos ou modificados (`git status --untracked-files=all --short`).
2. **Varredura de conteúdo sensível:** verificar ausência de segredos, credenciais, tokens, chaves privadas, e-mails, nomes pessoais, hostnames e caminhos absolutos pessoais.
3. **Conferência de escopo:** confirmar 1-para-1 que todos os arquivos pertencem estritamente ao escopo autorizado da missão.
4. **Regra de parada imediata:** caso seja encontrado qualquer arquivo inesperado, dado pessoal, credencial ou risco fora de escopo, **interromper antes de `git add -A`** e apresentar as evidências ao responsável pelo laboratório.

---

## 5. Critério de Conclusão de Missão

Nenhuma missão pode ser declarada concluída sem que:

- todos os testes de verificação previstos tenham sido efetivamente executados;
- as evidências independentes tenham sido registradas (conforme [docs/rubric-v1.md](docs/rubric-v1.md));
- o commit (quando aplicável) tenha sido conferido e o estado final do repositório Git esteja limpo.
