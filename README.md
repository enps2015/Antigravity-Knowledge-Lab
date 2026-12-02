# Antigravity-Knowledge-Lab

Laboratório experimental de **Aprendizado Baseado em Projetos (Project-Based Learning)** dedicado a investigar, exercitar e validar objetivamente capacidades de trabalho com conhecimento (*Knowledge Work*) no ambiente Antigravity.

## Competências-alvo

- Pesquisa científica e tecnológica com rastreabilidade de fontes.
- Engenharia de dados local e reprodutível.
- Inteligência Artificial e avaliação empírica (*evals*).
- Gestão do conhecimento (*Docs-as-Code*).
- Produção de documentação técnica auditável.
- Análise crítica de informações e controle epistêmico.

## Estrutura simplificada do repositório

```text
.
├── README.md                          # Visão geral, regras de contorno e checklist do laboratório
├── AGENTS.md                          # Fonte única de verdade (SSOT) de rigor epistêmico e governança
├── .gitignore                         # Exclusões para ambientes efêmeros, caches e segredos
├── docs/
│   ├── adr-0001-lab-architecture.md   # Registro de decisões arquiteturais iniciais (ADR-0001)
│   └── rubric-v1.md                   # Rubrica objetiva v1 de avaliação dos entregáveis
├── sources/                           # Materiais de entrada brutos e imutáveis (kw-03-search-log.md)
├── knowledge/                         # Conhecimento sintetizado (kw-03-evidence-matrix.md, kw-03-research-dossier.md)
├── projects/                          # Projetos práticos isolados e reproduzíveis (PBL)
└── evaluations/
    ├── kw-01-baseline.md              # Baseline auditado do ambiente e evidências preservadas da KW-01
    └── kw-03-adversarial-review.md    # Auditoria adversarial independente e escore da KW-03
```

> **Princípio YAGNI:** novos subdiretórios dentro de `docs/`, `sources/`, `knowledge/`, `projects/` ou `evaluations/` só devem ser criados quando houver necessidade demonstrável em uma missão específica.

## Taxonomia epistêmica obrigatória (4 níveis)

Toda ferramenta, funcionalidade ou afirmação técnica neste laboratório é classificada estritamente em quatro níveis independentes (regras completas em [AGENTS.md](AGENTS.md)):

1. **Disponível:** ferramenta ou recurso identificado no ambiente local ou declarado na interface da sessão.
2. **Documentado:** funcionalidade descrita em documentação técnica inspecionada.
3. **Exercitado:** funcionalidade efetivamente executada em ambiente real durante uma missão.
4. **Validado:** resultado conferido por evidência independente (reexecução, asserção programática ou verificação cruzada).

Nenhuma funcionalidade deve ser classificada como **Validado** apenas por existir em definição, documentação ou declaração anterior.

## Restrições operacionais do laboratório

- Alterações restritas ao diretório raiz deste repositório (`<workspace-root>`).
- Nenhuma modificação em configurações globais do agente, `~/.gitconfig`, pacotes Python globais, plugins ou MCPs.
- Nenhuma operação externa (rede, downloads, web, `git remote`, `git push`) sem autorização explícita por escopo.
- Preservação integral de evidências anteriores e bloqueio pré-commit contra vazamento de segredos, credenciais ou dados pessoais.

## Documentos de referência

- Regras operacionais e rigor epistêmico: [AGENTS.md](AGENTS.md)
- Decisões arquiteturais iniciais: [docs/adr-0001-lab-architecture.md](docs/adr-0001-lab-architecture.md)
- Rubrica de avaliação v1: [docs/rubric-v1.md](docs/rubric-v1.md)
- Baseline inicial auditado (KW-01 / KW-02): [evaluations/kw-01-baseline.md](evaluations/kw-01-baseline.md)
- Log de buscas controlado (KW-03): [sources/kw-03-search-log.md](sources/kw-03-search-log.md)
- Matriz de evidências e fluxo de seleção exploratório (KW-03): [knowledge/kw-03-evidence-matrix.md](knowledge/kw-03-evidence-matrix.md)
- Dossiê técnico-científico RMB (KW-03): [knowledge/kw-03-research-dossier.md](knowledge/kw-03-research-dossier.md)
- Revisão adversarial e avaliação v1 (KW-03): [evaluations/kw-03-adversarial-review.md](evaluations/kw-03-adversarial-review.md)

## Checklist geral do laboratório

- [x] **KW-01 — Reconhecimento inicial e diagnóstico** *(Evidências preservadas e auditadas em [evaluations/kw-01-baseline.md](evaluations/kw-01-baseline.md))*
- [x] **KW-02 — Fundação do laboratório** *(Concluída com evidências V1–V6; commit `28ee5a7c76b87e13a5edd2c2579f76e739191b69`, árvore limpa)*
- [ ] **KW-03 — Pesquisa científica/tecnológica e análise crítica** *(Em revisão pré-commit: levantamento exploratório estruturado, matriz de evidências, dossiê técnico, revisão adversarial e testes de integridade executados; aguardando autorização para commit)*
- [ ] **KW-04 — Pipeline local de engenharia de dados e notebooks** *(Pendente)*
- [ ] **KW-05 — Avaliação crítica de workflows e rigor de IA (Evals)** *(Pendente)*
- [ ] **KW-06 — Produção e publicação de documentação técnica consolidada** *(Pendente)*
