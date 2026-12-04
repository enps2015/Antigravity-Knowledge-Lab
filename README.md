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
│   ├── rubric-v1.md                   # Rubrica objetiva v1 de avaliação dos entregáveis
│   └── kw-06/                         # Documentação técnica consolidada do IARA Data Hub (KW-06)
├── sources/                           # Materiais de entrada, manifestos, sondas e malhas IBGE (kw-03..kw-08, pd-06/)
├── knowledge/                         # Conhecimento sintetizado e sínteses científicas (kw-03..kw-08)
├── projects/                          # Projetos reproduzíveis, orquestrador e Portão SDC (kw-04/, kw-05/, kw-07/)
├── packages/                          # Contratos JSON Schema compartilhados do IARA Data Hub (iara-contracts/)
├── apps/                              # Aplicação Web estática IARA Data Hub em React + TypeScript + Vite (apps/web/)
├── product/                           # Discovery, UX/UI, arquitetura, auditoria, design/identidade e homologação (PD-01..PD-09, H-01..H-02)
├── data/                              # Política Híbrida (Opção C): agregados públicos versionados e microdados/brutos excluídos no .gitignore
└── evaluations/
    ├── kw-01-baseline.md              # Baseline auditado do ambiente e evidências preservadas da KW-01
    ├── kw-03-adversarial-review.md    # Auditoria adversarial independente e escore da KW-03
    ├── kw-04/                         # Auditoria, Red-Team e checklist da KW-04
    ├── kw-05/                         # Auditoria de Evals e checklist da KW-05
    ├── kw-06/                         # Checklist e verificação da documentação consolidada (KW-06)
    ├── kw-07/                         # Checklist e evidências do orquestrador operacional (KW-07)
    ├── kw-08/                         # Auditoria de aquisição, reconciliação SIH-RD e privacidade (KW-08)
    ├── pd-01/ .. pd-09/               # Registros de discovery, UX/UI, arquitetura, implantação e redesign final
    └── homologation/                  # Checklists e relatórios de preparação de homologação controlada (H-01 / H-02)
```

> **Princípio YAGNI:** os subdiretórios técnicos (`kw-04`..`kw-08`, `pd-01`..`pd-09`, `apps/`, `packages/`, `product/`, `evaluations/homologation/`) foram estruturados apenas mediante escopo formal aprovado em cada fase.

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

## Execução local rápida (IARA Data Hub Web & Bundle)

As instruções detalhadas da aplicação web estão em [apps/web/README.md](apps/web/README.md). Resumo executivo a partir da raiz do repositório:

```bash
# 1. Reconstruir e auditar o Public Release Bundle pelo Portão SDC (somente dados públicos, zero Option C)
uv run --project projects/kw-07 --no-sync python -m iara_hub build-release --json

# 2. Instalar dependências (primeira execução) e verificar TypeScript, testes e build em apps/web/
cd apps/web
npm ci
npm run typecheck
npm test
npm run build
npm run preview
```

## Documentos de referência

- Regras operacionais e rigor epistêmico: [AGENTS.md](AGENTS.md)
- Decisões arquiteturais iniciais: [docs/adr-0001-lab-architecture.md](docs/adr-0001-lab-architecture.md)
- Rubrica de avaliação v1: [docs/rubric-v1.md](docs/rubric-v1.md)
- Baseline inicial auditado (KW-01 / KW-02): [evaluations/kw-01-baseline.md](evaluations/kw-01-baseline.md)
- Log de buscas controlado (KW-03): [sources/kw-03-search-log.md](sources/kw-03-search-log.md)
- Matriz de evidências e fluxo de seleção exploratório (KW-03): [knowledge/kw-03-evidence-matrix.md](knowledge/kw-03-evidence-matrix.md)
- Dossiê técnico-científico RMB (KW-03): [knowledge/kw-03-research-dossier.md](knowledge/kw-03-research-dossier.md)
- Revisão adversarial e avaliação v1 (KW-03): [evaluations/kw-03-adversarial-review.md](evaluations/kw-03-adversarial-review.md)
- Inventário, arquitetura e viabilidade IARA (KW-04): [sources/kw-04/source-inventory.md](sources/kw-04/source-inventory.md), [projects/kw-04/ingestion-architecture.md](projects/kw-04/ingestion-architecture.md), [projects/kw-04/processing-plan.md](projects/kw-04/processing-plan.md), [projects/kw-04/feasibility-matrix.md](projects/kw-04/feasibility-matrix.md)
- Diagnósticos de qualidade, compatibilidade e epidemiologia (KW-04): [knowledge/kw-04/data-dictionary.md](knowledge/kw-04/data-dictionary.md), [knowledge/kw-04/quality-diagnostic.md](knowledge/kw-04/quality-diagnostic.md), [knowledge/kw-04/territorial-temporal-compatibility.md](knowledge/kw-04/territorial-temporal-compatibility.md), [knowledge/kw-04/epidemiological-diagnostic.md](knowledge/kw-04/epidemiological-diagnostic.md)
- Auditoria, Red-Team e checklist geral (KW-04): [evaluations/kw-04/quality-audit.md](evaluations/kw-04/quality-audit.md), [evaluations/kw-04/red-team-and-evaluation.md](evaluations/kw-04/red-team-and-evaluation.md), [evaluations/kw-04/checklist-laboratorio.md](evaluations/kw-04/checklist-laboratorio.md)
- Inventário, protocolo, pipeline e Evals (KW-05): [sources/kw-05/source-inventory.md](sources/kw-05/source-inventory.md), [projects/kw-05/evaluation-protocol.md](projects/kw-05/evaluation-protocol.md), [evaluations/kw-05/evals-audit.md](evaluations/kw-05/evals-audit.md), [evaluations/kw-05/checklist-kw05.md](evaluations/kw-05/checklist-kw05.md)
- Diagnósticos, dicionário e baselines estatísticos (KW-05): [knowledge/kw-05/data-dictionary.md](knowledge/kw-05/data-dictionary.md), [knowledge/kw-05/quality-and-demography-diagnostic.md](knowledge/kw-05/quality-and-demography-diagnostic.md), [knowledge/kw-05/statistical-baselines-report.md](knowledge/kw-05/statistical-baselines-report.md), [knowledge/kw-05/limitations-and-risks-matrix.md](knowledge/kw-05/limitations-and-risks-matrix.md)
- Documentação consolidada do IARA Data Hub (KW-06): [docs/kw-06/iara-technical-dossier.md](docs/kw-06/iara-technical-dossier.md), [docs/kw-06/architecture-and-pipeline-guide.md](docs/kw-06/architecture-and-pipeline-guide.md), [docs/kw-06/data-and-provenance-guide.md](docs/kw-06/data-and-provenance-guide.md), [docs/kw-06/results-and-limitations-report.md](docs/kw-06/results-and-limitations-report.md), [docs/kw-06/reproducibility-and-evals-guide.md](docs/kw-06/reproducibility-and-evals-guide.md), [evaluations/kw-06/checklist-kw06.md](evaluations/kw-06/checklist-kw06.md)
- Pacote operacional, configuração declarativa e checklist (KW-07): [projects/kw-07/README.md](projects/kw-07/README.md), [projects/kw-07/config/pipeline.toml](projects/kw-07/config/pipeline.toml), [evaluations/kw-07/checklist-kw07.md](evaluations/kw-07/checklist-kw07.md)
- Aquisição, reconciliação SIH-RD e privacidade (KW-08): [evaluations/kw-08/checklist-kw08.md](evaluations/kw-08/checklist-kw08.md), [knowledge/kw-08/kw08-7-commit-and-closure-report.md](knowledge/kw-08/kw08-7-commit-and-closure-report.md)
- Produto IARA Data Hub & Redesign Público (`PD-01`–`PD-09` / `RC-MVP`): [apps/web/README.md](apps/web/README.md), [product/homologation/rc-mvp-manifest.md](product/homologation/rc-mvp-manifest.md), [evaluations/pd-09/pd09-final-report.md](evaluations/pd-09/pd09-final-report.md)
- Fechamento, Versionamento e Publicação (`RELEASE-01`): [evaluations/release/release-01-report.md](evaluations/release/release-01-report.md), [evaluations/release/checklist-release-01.md](evaluations/release/checklist-release-01.md)

## Checklist geral do laboratório

- [x] **KW-01 — Reconhecimento inicial e diagnóstico** *(Concluída; evidências preservadas e auditadas em [evaluations/kw-01-baseline.md](evaluations/kw-01-baseline.md))*
- [x] **KW-02 — Fundação do laboratório** *(Concluída; commit `28ee5a7c76b87e13a5edd2c2579f76e739191b69`, árvore limpa)*
- [x] **KW-03 — Pesquisa científica/tecnológica e análise crítica** *(Concluída; commit `5265445da87237ac5e89decd46b87ad167796bca`, Red-Team Rodada 2 `17/18`)*
- [x] **KW-04 — Diagnóstico empírico dos dados do IARA Data Hub** *(Concluída; commit `a81131db71dbc744b85cc6adb102d249a16defb2`, Política Híbrida Opção C, suíte `12/12` e Red-Team Rodada 3 `17/18` — ver [evaluations/kw-04/checklist-laboratorio.md](evaluations/kw-04/checklist-laboratorio.md))*
- [x] **KW-05 — Pipeline reproduzível, baselines estatísticos e avaliação de rigor (Evals)** *(Concluída; commit `dfb123e180a9bd3818ecb23d67694a40c8554c0d`, Evals `10/10`, regressão KW-04 `12/12` e clone limpo `11 passed / 1 skipped` — ver [evaluations/kw-05/checklist-kw05.md](evaluations/kw-05/checklist-kw05.md))*
- [x] **KW-06 — Produção e publicação de documentação técnica consolidada** *(Concluída; commit `65b6d79a40e1b8e769e9a63bc5eab9b4ccf88984` — ver [evaluations/kw-06/checklist-kw06.md](evaluations/kw-06/checklist-kw06.md))*
- [x] **KW-07 — Implementação e operacionalização do IARA Data Hub** *(Concluída; commit `862a2db`, orquestrador CLI e testes validados)*
- [x] **KW-08 — Aquisição, robustez estatística e controles SDC/Option C** *(Concluída; commit `f03302f`, fechamento em [evaluations/kw-08/checklist-kw08.md](evaluations/kw-08/checklist-kw08.md))*
- [x] **PD-01 a PD-09 — Construção Web, Portão SDC, Auditoria, Redesign & MVP Público (`RC-MVP`)** *(Concluída e consolidada no histórico da branch `main` — ver [evaluations/pd-09/pd09-final-report.md](evaluations/pd-09/pd09-final-report.md))*
- [x] **RELEASE-01 — Fechamento, Acentuação UI, Capturas Complementares (`M3`/`M4`/`M7`) e Push (`origin/main`)** *(Repositório oficial: https://github.com/enps2015/Antigravity-Knowledge-Lab — ver [evaluations/release/release-01-report.md](evaluations/release/release-01-report.md))*
