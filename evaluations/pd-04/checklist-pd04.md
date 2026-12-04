# Checklist da Missão PD-04 — Technical Architecture & Implementation Blueprint

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este checklist acompanha continuamente a execução da **PD-04**. Toda documentação arquitetural produzida nesta missão possui classificação epistêmica **`Documentado`** (não confundir com código de produção **`Validado`**). Bases `KW-08.6` e orquestrador local `KW-07` herdados mantêm seus respectivos níveis auditados.

---

## 1. Pré-Condições, Restrições e Preservação (§1 e §2)

- [x] **Leitura integral do acervo prévio:** inspecionados `KW-07`/`KW-08` ([pipeline.toml](../../projects/kw-07/config/pipeline.toml), [metadata-manifest.json](../../sources/kw-08/metadata-manifest.json), [kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json), [kw08-4-iara-scientific-protocol.md](../../knowledge/kw-08/kw08-4-iara-scientific-protocol.md), [kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md)), `PD-01`, `PD-02` e `PD-03`. *(Nível: `Documentado` / `Validado` na origem)*
- [x] **Preservação absoluta de artefatos e Git:** zero alterações em `KW-08`, `PD-01`, `PD-02` e `PD-03`; zero implementação de backend/frontend/infra; zero `git add`, `commit` ou `push`. *(Nível: `Validado`)*
- [x] **Proteção de privacidade documental:** zero dados restritos (`Option C` ou células `< 5`) copiados ou linkados nos documentos arquiteturais. *(Nível: `Documentado`)*

---

## 2. Entregáveis Obrigatórios em `product/architecture/` (§4)

| # | Artefato | Frentes Cobertas | Status | Nível Epistêmico |
| :-: | :--- | :--- | :---: | :---: |
| `1` | [technical-architecture.md](../../product/architecture/technical-architecture.md) | Frentes A & F | `[x]` | `Documentado` |
| `2` | [architecture-diagrams.md](../../product/architecture/architecture-diagrams.md) | Frente A | `[x]` | `Documentado` |
| `3` | [technology-assessment.md](../../product/architecture/technology-assessment.md) | Frente B | `[x]` | `Documentado` |
| `4` | [architecture-decision-records.md](../../product/architecture/architecture-decision-records.md) | Frente B (`ADR-001..010`) | `[x]` | `Documentado` |
| `5` | [hybrid-deployment-architecture.md](../../product/architecture/hybrid-deployment-architecture.md) | Frente C (`Local/Web & SDC`) | `[x]` | `Documentado` |
| `6` | [data-contracts-and-governance.md](../../product/architecture/data-contracts-and-governance.md) | Frente D (`5` domínios + `11` campos) | `[x]` | `Documentado` |
| `7` | [application-and-api-architecture.md](../../product/architecture/application-and-api-architecture.md) | Frentes E & F (`8` módulos + UX) | `[x]` | `Documentado` |
| `8` | [security-and-privacy-architecture.md](../../product/architecture/security-and-privacy-architecture.md) | Frentes C & G | `[x]` | `Documentado` |
| `9` | [engineering-and-operations-blueprint.md](../../product/architecture/engineering-and-operations-blueprint.md) | Frente G (`Repo, Testes, CI/CD, Ops`) | `[x]` | `Documentado` |
| `10` | [implementation-roadmap.md](../../product/architecture/implementation-roadmap.md) | Frente H (`MVS + 7 Fases`) | `[x]` | `Documentado` |
| `11` | [architecture-risk-register.md](../../product/architecture/architecture-risk-register.md) | Transversal (`RISK-ARQ-01..14`) | `[x]` | `Documentado` |
| `12` | [pd04-decisions.md](../../product/architecture/pd04-decisions.md) | Consolidação & Rastreabilidade | `[x]` | `Documentado` |

---

## 3. Verificações Finais Obrigatórias (§5)

- [x] **Consistência inter-documentos, links relativos, Mermaid e zero dados `Option C`:** verificados os `13` arquivos da `PD-04` e `5` blocos Mermaid sem erros estruturais, sem links quebrados e sem referências `Option C` expostas (`hybrid-deployment-architecture.md` e `security-and-privacy-architecture.md` ajustados para `<user-home>`). *(Nível: `Validado`)*
- [x] **Suíte `test_kw04_integrity.py` (UTF-8, LF, EOF, links relativos, privacidade):** **`12/12 passed`** (`100%` dos links e higiene documental validados). *(Nível: `Validado`)*
- [x] **Suíte `test_kw08_integrity.py` (`KW-08` manifestos, `SDC k >= 5`, clone limpo):** **`7/7 passed`** confirmando integridade científica e isolamento `Option C` preservados. *(Nível: `Validado`)*
- [x] **Higiene e estado Git (`git diff --check`, staging vazio, preservação de pendências anteriores):** zero staging, zero commit, zero push e preservação integral de `KW-08`, `PD-01`, `PD-02` e `PD-03`. *(Nível: `Validado`)*
- [ ] **Implementação de produção, validação real com usuários (`OPEN-PD03-02`) e commit Git:** fora do escopo da `PD-04` (itens futuros dependentes de autorização).
