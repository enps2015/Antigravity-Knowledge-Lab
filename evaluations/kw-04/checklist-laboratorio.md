# Checklist Geral do Laboratório e Controle da Missão KW-04

Este arquivo mantém o estado auditado e versionável de todas as missões do `Antigravity-Knowledge-Lab` e dos entregáveis específicos da **Missão KW-04**, em conformidade com [AGENTS.md](../../AGENTS.md) e [docs/rubric-v1.md](../../docs/rubric-v1.md).

---

## 1. Checklist Geral do Laboratório (`KW-01`–`KW-06`)

- [x] **KW-01** — Concluída *(Reconhecimento inicial e diagnóstico preservados em [evaluations/kw-01-baseline.md](../kw-01-baseline.md))*
- [x] **KW-02** — Concluída, commit `28ee5a7c76b87e13a5edd2c2579f76e739191b69` *(Fundação Git, `AGENTS.md`, `docs/adr-0001-lab-architecture.md`, `docs/rubric-v1.md`, testes V1–V6)*
- [x] **KW-03** — Concluída, commit `5265445da87237ac5e89decd46b87ad167796bca` *(Levantamento exploratório estruturado, mapa de evidências, dossiê RMB, Red-Team Rodada 2 `17/18`)*
- [x] **KW-04** — Concluída, commit `a81131db71dbc744b85cc6adb102d249a16defb2` *(Diagnóstico empírico dos dados do IARA Data Hub, Política Híbrida Opção C, suíte `12/12` e Red-Team Rodada 3 `17/18` `APROVADO PARA COMMIT`)*
- [ ] **KW-05** — Planejada *(Pipeline reproduzível de ingestão/reconstrução oficial e baselines estatísticos sob portão Go/No-Go)*
- [ ] **KW-06** — Planejada *(Avaliação crítica consolidada e documentação técnica final)*

---

## 2. Checklist Interno da Missão KW-04

### Blocos e Entregáveis
- [x] **Bloco 1 — Inventário e recuperação das bases:** busca local em `<workspace-root>` registrando ausência de `data/iara/iara_municipios_rmb.csv`; coleta leve (`5,30 MiB` rede HTTP + `1,78 MiB` cache PDF = `7,08 MiB` payloads) de `42` artefatos catalogados sob **Política Híbrida (Opção C: `24` versionáveis + `18` CSVs INMET fora do Git)** em [sources/kw-04/source-inventory.md](../../sources/kw-04/source-inventory.md), [ingestion-log.json](../../sources/kw-04/ingestion-log.json) e [metadata-manifest.json](../../sources/kw-04/metadata-manifest.json).
- [x] **Bloco 2 — Ingestão e estruturação:** ambiente isolado `uv` (`projects/kw-04/pyproject.toml`, `uv.lock`, `.venv/` fora do Git), arquitetura em [projects/kw-04/ingestion-architecture.md](../../projects/kw-04/ingestion-architecture.md), plano de processamento/reconstrução e reidratação INMET em [projects/kw-04/processing-plan.md](../../projects/kw-04/processing-plan.md) e dicionário em [knowledge/kw-04/data-dictionary.md](../../knowledge/kw-04/data-dictionary.md).
- [x] **Bloco 3 — Diagnóstico de qualidade:** execução real via [run_diagnostics.py](../../projects/kw-04/scripts/run_diagnostics.py) gerando `data/kw-04/derived/` e análise das 12 dimensões em [knowledge/kw-04/quality-diagnostic.md](../../knowledge/kw-04/quality-diagnostic.md) e [territorial-temporal-compatibility.md](../../knowledge/kw-04/territorial-temporal-compatibility.md).
- [x] **Bloco 4 — Viabilidade epidemiológica e estatística:** relatório em [knowledge/kw-04/epidemiological-diagnostic.md](../../knowledge/kw-04/epidemiological-diagnostic.md) e matriz em [projects/kw-04/feasibility-matrix.md](../../projects/kw-04/feasibility-matrix.md).
- [x] **Testes reproduzíveis (`pytest`) e Auditoria de Qualidade:** suíte expandida [test_kw04_integrity.py](../../projects/kw-04/tests/test_kw04_integrity.py) cobrindo Política Híbrida, clone limpo e integridade INMET (`12 passed` local / `11 passed, 1 skipped` clone limpo simulado) em [quality-audit.md](quality-audit.md).
- [x] **Auditoria Red-Team Independente (Rodada 3) e Portão Pré-Commit:** Rodada 1 (`15/18`, **REPROVADO**) e Rodada 2 (`17/18`, **superada**); Auditoria Final identificou `14/18` (`M1–M4`, `m1–m8`, **REPROVADO**); após correções integrais sob Política Híbrida (Opção C) e suíte `12/12` (`11/11 + 1 skip` em clone limpo), reavaliação independente da **Rodada 3** obteve **`17 / 18` (`APROVADO PARA COMMIT`, `0` críticos/maiores, `1` menor não bloqueante `m-R3-1`)** em [red-team-and-evaluation.md](red-team-and-evaluation.md). Commit local concluído (`a81131db71dbc744b85cc6adb102d249a16defb2`, `48` arquivos).
- [x] **Commit local KW-04 (`a81131db71dbc744b85cc6adb102d249a16defb2`):** staging explícito dos `48` arquivos autorizados e commit executado sem `push` (`18` CSVs INMET preservados localmente e ignorados pelo Git). *(Nota: esta atualização de checklist ocorreu pós-commit conforme Bloco 6, permanecendo pendente para o próximo commit.)*

### Pendências Abertas Herdadas para KW-05
1. Fornecimento eventual ou confirmação oficial da substituição definitiva de `data/iara/iara_municipios_rmb.csv` via reconstrução oficial (`8 × 9 = 72` linhas e corte histórico `7 × 9 = 63` linhas).
2. Extração filtrada (8 municípios RMB) dos valores numéricos anuais do `SINISA` (`SINISA_Resultados_Ref2023.zip`, `18,93 MiB`) e do histórico `SNIS` (`2017–2022`).
3. Obtenção da série populacional intercensitária reconciliada do IBGE (`Notas Metodológicas 01/2023` e `01/2024`) cobrindo `2017–2023`.
4. Verificação eventual de `SIH-RD .dbc` ou satélite climático (`CHIRPS`/`ERA5`) apenas se demanda científica da KW-05 justificar o custo volumétrico.
