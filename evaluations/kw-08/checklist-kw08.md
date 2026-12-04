# Checklist de Missão — KW-08

**Missão:** Fechamento local KW-07 + Aquisição real de dados oficiais (IBGE, SINISA 2024, DATASUS SIH-RD `.dbc`, INMET PA, sonda ANA) + Integração Analítica IARA `v2` (`2017–2026`)
**Base de Governança:** [AGENTS.md](../../AGENTS.md)

| Bloco | Item | Status | Nível Epistêmico | Evidência Principal |
| :--- | :--- | :---: | :---: | :--- |
| **A** | Commit local KW-07 (`16` arquivos, sem push) | Concluído | Validado | Commit `862a2db4553768913a3502487605318b1e1dbbd3` |
| **B1** | Inventário auditado KW-04/KW-05 (`51` arquivos) | Concluído | Validado | [sources/kw-08/baseline-data-inventory.json](../../sources/kw-08/baseline-data-inventory.json) |
| **B2** | IBGE Estimativas 2024, 2025 e 2026 (`9` arquivos) | Concluído | Validado | [data/kw-08/interim/ibge_estimativas_2024_2026_revisoes_rmb.csv](../../data/kw-08/interim/ibge_estimativas_2024_2026_revisoes_rmb.csv) |
| **B3** | SINISA 2025 (ano-ref 2024) + De-Para ACERTAR | Concluído | Validado | [data/kw-08/interim/sinisa_2024_rmb_consolidado.csv](../../data/kw-08/interim/sinisa_2024_rmb_consolidado.csv) |
| **B4** | DATASUS SIH-RD `.dbc` (`RDPA2501..2609`, `21` arquivos) | Concluído | Validado | [data/kw-08/interim/sih_rd_pa_cobertura_competencia_municipio.csv](../../data/kw-08/interim/sih_rd_pa_cobertura_competencia_municipio.csv) |
| **B5** | INMET 2025–2026 PA completo + distâncias RMB | Concluído | Validado | [data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv](../../data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv) |
| **B6** | Sonda de disponibilidade ANA/SNIRH HydroWeb | Concluído | Exercitado | [sources/kw-08/ana_availability_probe.json](../../sources/kw-08/ana_availability_probe.json) |
| **C** | Manifesto híbrido Option C (`97` arquivos) + `.gitignore` | Concluído | Validado | [sources/kw-08/metadata-manifest.json](../../sources/kw-08/metadata-manifest.json) |
| **D** | Painel IARA `v2` (`80 × 76`), matriz e sumário | Concluído | Validado | [data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv](../../data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv) |
| **E** | Consolidação científica KW-08.1 (reconciliação SIH, comparabilidade SNIS/SINISA, matriz 640 linhas, EDA, 5 SVG, correção clone KW-07) | Concluído | Validado | [knowledge/kw-08/kw08-1-scientific-consolidation-report.md](../../knowledge/kw-08/kw08-1-scientific-consolidation-report.md) |
| **F** | Validação estatística e robustez KW-08.2 (auditoria matriz wide, Belém STL/ACF/PACF/HAC/GLSAR/MBB, LOO saneamento, taxonomia ausentes, matriz evidências, 3 SVG) | Concluído | Validado | [knowledge/kw-08/kw08-2-statistical-robustness-report.md](../../knowledge/kw-08/kw08-2-statistical-robustness-report.md) |
| **G** | Estratégia analítica e modelagem explicativa KW-08.3 (revisão KW-08.2, perfil epidemiológico AIH, cenários territoriais, NB2/Poisson-HAC Belém, plano de pesquisa, 3 SVG) | Concluído | Validado | [knowledge/kw-08/kw08-3-analytical-strategy-and-modeling-report.md](../../knowledge/kw-08/kw08-3-analytical-strategy-and-modeling-report.md) |
| **H** | Reconciliação epidemiológica e protocolo IARA KW-08.4 (ponte `2425=2248+177`, auditoria 36/36, estabilidade 72 NB2, sensibilidade territorial, protocolo) | Concluído | Validado | [knowledge/kw-08/kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md) |
| **I** | Fechamento formal e auditoria final KW-08 (`KW-08..KW-08.4`: manifestos, hashes SHA-256, reexecução KW-08.4, consistência documental, regressão 4 suítes e auditoria Git) | Concluído | Validado | [knowledge/kw-08/kw08-final-closure-report.md](../../knowledge/kw-08/kw08-final-closure-report.md) |
| **J** | Hardening de privacidade, controle de divulgação e clone limpo KW-08.5 (exclusão Option C dos 3 CSVs individuais + 4 detalhados `<5`, artefatos seguros `*_public.*`, testes SDC e clone limpo real) | Concluído | Validado | [knowledge/kw-08/kw08-5-privacy-hardening-report.md](../../knowledge/kw-08/kw08-5-privacy-hardening-report.md) |
| **K** | Auditoria final de divulgação cruzada e prontidão de commit KW-08.6 (bloqueio reconstrução por proporções `pct_urgencia`/`pct_lt5_anos`, sanitização JSONs/ponte `107=73+34`, reconciliação `109` candidatos) | Concluído | Validado | [knowledge/kw-08/kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md) |
| **L** | Staging nominal exclusivo e commit local autorizado KW-08.7 (`109` arquivos = `2 M + 107 A`, hash `f03302ff5c9bdbbe25f4c662dc432acda6034c58`, sem push) | Concluído | Validado | [knowledge/kw-08/kw08-7-commit-and-closure-report.md](../../knowledge/kw-08/kw08-7-commit-and-closure-report.md) |

---

## Resultado Verificado das Suítes de Testes e Commit Local (KW-08.6 / KW-08.7)

- **Commit local KW-08 (`main`):** `f03302ff5c9bdbbe25f4c662dc432acda6034c58` (`109` arquivos = `2 M + 107 A`, árvore limpa pós-commit, staging vazio, zero push remoto).
- `projects/kw-08/tests/test_kw08_integrity.py`: **7 passed** (inclui controle de divulgação `<5`, auditoria cruzada JSON/proporções/Markdown e teste real em clone limpo sem os `34` arquivos locais).
- `projects/kw-07/tests/test_kw07_orchestrator.py`: **10 passed**.
- `projects/kw-05/tests/test_kw05_evals.py`: **10 passed**.
- `projects/kw-04/tests/test_kw04_integrity.py`: **12 passed**.
- **Total consolidado pré-commit:** **39/39 passed** (`git diff --cached --check` limpo após ajuste pontual de EOF em `5` arquivos `.md`; revalidado `7/7` KW-08 + `12/12` KW-04 imediatamente antes do commit).
