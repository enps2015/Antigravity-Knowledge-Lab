# ADR-0001: Arquitetura Inicial e Governança Epistêmica do Laboratório

- **Status:** Aceita (KW-02)
- **Contexto temporal:** Fundação do laboratório (`Antigravity-Knowledge-Lab`)
- **Referências relacionadas:** [AGENTS.md](../AGENTS.md), [rubric-v1.md](rubric-v1.md), [kw-01-baseline.md](../evaluations/kw-01-baseline.md)

## Contexto

O `Antigravity-Knowledge-Lab` tem como objetivo investigar e demonstrar, por meio de Aprendizado Baseado em Projetos (PBL), capacidades reais de pesquisa, engenharia de dados, IA, gestão do conhecimento, documentação técnica e análise crítica.

Durante a revisão técnica da missão KW-01, identificou-se que:
1. A mistura entre recursos apenas listados/documentados e funcionalidades efetivamente testadas compromete a validade experimental.
2. Estruturas de diretórios muito profundas na fase inicial introduzem complexidade prematura sem demanda comprovada.
3. O ambiente local possui restrição relevante de memória disponível (~1,5–1,8 GiB livres de 11 GiB totais) e não possui bibliotecas analíticas instaladas no Python global.

## Decisões Arquiteturais

### 1. Estrutura plana de cinco diretórios sem subdiretórios prematuros
- **Decisão:** adotar na raiz apenas `README.md`, `AGENTS.md`, `.gitignore` e os cinco diretórios `docs/`, `sources/`, `knowledge/`, `projects/` e `evaluations/`.
- **Alternativas descartadas:** criar imediatamente subárvores detalhadas (`docs/adr/`, `knowledge/concepts/`, `.agents/rules/`, `.agents/skills/`, `workflows/`).
- **Consequências:** reduz atrito cognitivo e evita diretórios vazios especulativos (*YAGNI*). Subdiretórios serão criados apenas quando houver necessidade demonstrável em missões futuras.

### 2. `AGENTS.md` como Fonte Única de Verdade (SSOT) na raiz
- **Decisão:** concentrar regras operacionais, fronteiras de segurança, sanitização e taxonomia epistêmica em [AGENTS.md](../AGENTS.md).
- **Alternativas descartadas:** espalhar cópias de regras em múltiplos arquivos Markdown ou criar `.agents/rules/` antes de validar a governança básica em texto simples.
- **Consequências:** facilita manutenção, evita contradições entre documentos e prepara o terreno para testar futuramente se o runtime carrega `AGENTS.md` automaticamente em novas sessões.

### 3. Taxonomia epistêmica obrigatória de 4 níveis e separação de proveniência
- **Decisão:** todo relatório e registro de baseline classifica capacidades em **Disponível**, **Documentado**, **Exercitado** e **Validado**, mantendo separados declarações anteriores, observações originais, verificações independentes e lacunas explícitas.
- **Alternativas descartadas:** rótulos binários ("funciona / não funciona") ou promoção automática de documentação para capacidade validada.
- **Consequências:** impede viés de confirmação e torna auditável exatamente o que foi comprovado por evidência independente.

### 4. Versionamento local *Docs-as-Code* com sanitização e portão pré-commit
- **Decisão:** inicializar repositório Git local na branch `main` sem `remote`, aplicando sanitização de dados pessoais/identificadores de host e portão de verificação antes de `git add -A`.
- **Alternativas descartadas:** registrar outputs brutos contendo hostname, usuário, e-mail ou caminhos absolutos pessoais.
- **Consequências:** garante portabilidade, privacidade e rastreabilidade via histórico Git desde a fundação.

### 5. Isolamento futuro de dependências por projeto via `uv`
- **Decisão:** manter o Python global do sistema intacto e utilizar ambientes isolados via `uv` dentro de cada projeto específico em `projects/` quando houver demanda em missões futuras.
- **Alternativas descartadas:** `pip install` global de pacotes analíticos ou criação imediata de ambiente virtual sem projeto ativo.
- **Consequências:** preserva a estabilidade do sistema operacional e respeita a restrição de memória e a regra de não instalar pacotes globalmente.
