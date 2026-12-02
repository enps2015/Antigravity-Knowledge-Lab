# Checklist da Missão KW-06 — Documentação Consolidada do IARA Data Hub

## 1. Cobertura dos 14 tópicos obrigatórios (Seção 2.2)

- [x] **1. Visão geral e objetivos do IARA Data Hub:** [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md) (§1)
- [x] **2. Problema de pesquisa e contexto amazônico:** [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md) (§2)
- [x] **3. Arquitetura lógica e fluxo de dados:** [architecture-and-pipeline-guide.md](../../docs/kw-06/architecture-and-pipeline-guide.md) (§1)
- [x] **4. Fontes, proveniência e metodologia de aquisição:** [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md) (§1)
- [x] **5. Dicionário de dados e modelo analítico:** [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md) (§2)
- [x] **6. Pipeline de ingestão, processamento e geração dos painéis:** [architecture-and-pipeline-guide.md](../../docs/kw-06/architecture-and-pipeline-guide.md) (§2)
- [x] **7. Qualidade, integridade, rastreabilidade e governança:** [data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md) (§3)
- [x] **8. Metodologia estatística e baselines:** [results-and-limitations-report.md](../../docs/kw-06/results-and-limitations-report.md) (§1)
- [x] **9. Resultados e interpretação científica:** [results-and-limitations-report.md](../../docs/kw-06/results-and-limitations-report.md) (§2)
- [x] **10. Limitações, vieses, riscos e restrições de inferência:** [results-and-limitations-report.md](../../docs/kw-06/results-and-limitations-report.md) (§3)
- [x] **11. Reprodutibilidade: ambiente, dependências e comandos:** [reproducibility-and-evals-guide.md](../../docs/kw-06/reproducibility-and-evals-guide.md) (§1)
- [x] **12. Testes, Evals e critérios de validação:** [reproducibility-and-evals-guide.md](../../docs/kw-06/reproducibility-and-evals-guide.md) (§2)
- [x] **13. Guia operacional para manutenção e atualização:** [architecture-and-pipeline-guide.md](../../docs/kw-06/architecture-and-pipeline-guide.md) (§3)
- [x] **14. Roadmap técnico e científico:** [iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md) (§4)

## 2. Entregáveis e governança da KW-06 (Seções 2.3–2.5)

- [x] **Fechamento prévio da KW-05:** staging explícito (`31` arquivos) e commit `dfb123e180a9bd3818ecb23d67694a40c8554c0d` concluídos sem push, com atualização em [README.md](../../README.md) e [checklist-kw05.md](../kw-05/checklist-kw05.md).
- [x] **Documento técnico principal do IARA:** [docs/kw-06/iara-technical-dossier.md](../../docs/kw-06/iara-technical-dossier.md)
- [x] **Guia de arquitetura e pipeline:** [docs/kw-06/architecture-and-pipeline-guide.md](../../docs/kw-06/architecture-and-pipeline-guide.md)
- [x] **Guia de dados e proveniência:** [docs/kw-06/data-and-provenance-guide.md](../../docs/kw-06/data-and-provenance-guide.md)
- [x] **Relatório consolidado de resultados e limitações:** [docs/kw-06/results-and-limitations-report.md](../../docs/kw-06/results-and-limitations-report.md)
- [x] **Guia de reprodução dos experimentos:** [docs/kw-06/reproducibility-and-evals-guide.md](../../docs/kw-06/reproducibility-and-evals-guide.md)
- [x] **Checklist KW-06 e atualização do README:** [evaluations/kw-06/checklist-kw06.md](checklist-kw06.md) e [README.md](../../README.md)
- [x] **Verificação integrada pós-redação:** validação de links/privacidade/whitespace/LF, regressão KW-04 (`12/12`), Evals KW-05 (`10/10`) e clone limpo simulado (`11 passed, 1 skipped`).
- [x] **Bloco corretivo final pós-inspeção:** corrigidos os `5` achados (nomes reais em `data/kw-04/derived/`, contagem `29`/`33`/`18` no Mermaid, separação `pyproject.toml` vs `uv.lock` com `pandas` transitivo, terminologia `SIR`/`RTI`/`AIH`/`A00–A09` + salvaguardas epidemiológicas, e normalização estrita da taxonomia epistêmica em 4 níveis); links, manifestos, higiene Git e preservação de `dfb123e` revalidados. Documentação **pronta para commit**.
- [ ] **Commit local KW-06:** pendente revisão e autorização específica do responsável pelo laboratório.
