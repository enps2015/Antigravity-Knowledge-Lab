# Decisões, Classificação Epistêmica e Rastreabilidade — PD-04

> **Governança ([AGENTS.md](../../AGENTS.md) e PD-04 §6):** Consolida todas as decisões técnicas tomadas (`DEC-PD04-01..12`), classifica explicitamente cada capacidade segundo os **quatro níveis epistêmicos (`Disponível`, `Documentado`, `Exercitado`, `Validado`)**, lista pendências para aprovação e mapeia a rastreabilidade integral **`KW-08 → PD-01 → PD-02 → PD-03 → PD-04`**.

---

## 1. Resumo das Decisões Técnicas (`DEC-PD04-01` a `DEC-PD04-12`)

| ID | Decisão Arquitetural | ADR Relacionado | Reversibilidade | Impacto Principal |
| :--- | :--- | :---: | :---: | :--- |
| **`DEC-PD04-01`** | Separar fisicamente **Plano Local (`iara-hub` + `Option C`)** de **Plano Web Público (Release Bundle imutável `SDC k >= 5`)** sem retorno de rede. | `ADR-001` | Baixa (regra estrutural de segurança) | Elimina exposição de `34` arquivos locais na Web e mantém custo mínimo. |
| **`DEC-PD04-02`** | Adotar **Static Contract Bundle (JSON/CSV/TopoJSON)** no MVP (`< 1 MB`) com evolução prevista para **API `FastAPI` + `DuckDB`** apenas ao cruzar gatilho de escala (`> 10 MB` ou consultas semanais/intraurbanas). | `ADR-002` | Alta (mesmos schemas JSON) | Viabiliza entrega enxuta do MVS sem servidor contínuo. |
| **`DEC-PD04-03`** | Adotar **`DuckDB` in-process + `Parquet`** localmente para análises/harmonizações respeitando o teto de `~1,5–1,8 GiB` RAM livre. | `ADR-003` | Alta | Evita daemon PostgreSQL permanente mantendo velocidade colunar. |
| **`DEC-PD04-04`** | Selecionar **`TypeScript + React + Vite`** (build estático SPA) com *code-splitting* por módulo `M1..M8` e tokens CSS v1. | `ADR-004` | Média (antes do build Fase 4) | Estado global fluido (`COMP-02/03/04/18`) e suporte sólido `WCAG 2.1 AA`. |
| **`DEC-PD04-05`** | Selecionar **`Apache ECharts` em modo `SVG` + módulo `decal` + `aria`** pareado à tabela acessível `COMP-11`. | `ADR-005` | Média | Hachuras acessíveis nativas (`2026*`, ausências) e `connectNulls: false`. |
| **`DEC-PD04-06`** | Pré-processar malhas IBGE localmente em **`TopoJSON` (`< 50 KB`, `8` mun.)** para mapa vetorial offline sem tiles externos. | `ADR-006` | Alta (`MapLibre` na Fase 3 se intraurbano) | Zero dependência externa e compatibilidade com `CSP` estrita. |
| **`DEC-PD04-07`** | Manter **`Python 3.11+` (`uv`) / `iara-hub`** como motor único de ingestão, modelagem explicativa, Portão SDC e geração de bundle. | `ADR-007` | Baixa | Reaproveita 100% do código e testes validados `KW-04..KW-08`. |
| **`DEC-PD04-08`** | Manter Web Pública **sem login de usuário final** (apenas `SDC k >= 5`) e controle operacional via **RBAC Git/CI**. | `ADR-008` | Média | Aderência à LGPD (zero cookies/PII) e zero atrito para os `4` públicos. |
| **`DEC-PD04-09`** | Tratar `SDC k >= 5` como piso mínimo, exigindo **4 barreiras** (primária, complementar, auditoria cruzada `% × denom.` e revisão residual) integradas ao CI (`GitHub Actions`). | `ADR-009` | Baixa (obrigatória) | Impede regressões do tipo `V1..V4` resolvidas na `KW-08.6`. |
| **`DEC-PD04-10`** | Usar **CDN estática HTTPS portátil** com `CSP`/`HSTS`, `latest-release.json` (TTL curto) e bundles versionados imutáveis. | `ADR-010` | Alta (sem vendor lock-in) | Rollback instantâneo e portabilidade entre provedores/servidores. |
| **`DEC-PD04-11`** | Impor **contratos tipados `{ value, state }`** para distinguir `0` real de `7` categorias de lacuna/parcial/SDC e exigir `transparency_card` (`11` campos) em todo payload. | `Frente D` | Baixa | Evita que a UI converta limitações científicas em aparente precisão. |
| **`DEC-PD04-12`** | Iniciar construção pelo **MVS (`M1` + `M2` + núcleo `M7` + Portão SDC)** antes de expandir para os `8` módulos completos nas Ondas `5B`/`5C`. | `Frente H` | Alta | Valida arquitetura e testes reais cedo com menor risco. |

---

## 2. Classificação Epistêmica Formal dos Itens da PD-04 (`AGENTS.md`)

Em cumprimento estrito à regra da Seção 6 (*"Não confundir documentação arquitetural com implementação funcional"*):

| Artefato / Capacidade no Ecossistema IARA | Nível Epistêmico Real | Evidência que Sustenta o Nível |
| :--- | :---: | :--- |
| Pipeline local `KW-04`/`KW-05`, painéis Gold, `iara-hub` v0.7.0 (`KW-07`) e base/auditoria `SDC k >= 5` (`KW-08.6`) | **`Validado`** | Executados, conferidos por `SHA-256` e verificados por `pytest` (`test_kw04`, `test_kw05`, `test_kw07`, `test_kw08`). |
| Sonda externa hidrológica `ANA/SNIRH` (`HTTP 401/404/500`) e walkthroughs internos `PD-03` sobre especificações | **`Exercitado`** | Logs de sonda em `sources/kw-08/ana_availability_probe.json` e inspeção documental registrada em `ux-validation-results.md`. |
| Arquitetura técnica `PD-04` (`technical-architecture.md`, `ADRs 001..010`, contratos JSON, Portão CI, `React+Vite+ECharts`, roadmap `7` fases) | **`Documentado`** | Especificados integralmente nesta missão `PD-04`; **ainda não codificados nem executados em ambiente real**. |
| Evolução futura `FastAPI + DuckDB` (Fase 2/3) e infraestrutura CDN de produção | **`Documentado`** *(tecnologia `Disponível` no ecossistema)* | Selecionadas por critérios comparativos; aguardam autorização e implementação. |
| Validação de conceito com usuários reais (`HIP-01..10`) e aprovação da Direção Visual v1 | **`Não Validado`** *(kit **`Documentado`**)* | Aguarda recrutamento e execução empírica autorizada (`OPEN-PD03-02` / `OPEN-PD04-02`). |

---

## 3. Questões em Aberto para Decisão/Autorização (`OPEN-PD04-01` a `OPEN-PD04-06`)

| ID | Questão Pendente | Fase Impactada | Responsável |
| :--- | :--- | :--- | :--- |
| **`OPEN-PD04-01`** | Aprovação formal das decisões técnicas `ADR-001..010` e do recorte de **MVS** (`M1` + `M2` + `M7`) como primeira entrega de construção. | Fase 1 de Implementação | Proprietário do Produto / Tech Lead |
| **`OPEN-PD04-02`** | Definição da ordem entre **construir MVS em Staging para validação empírica real** vs rodar primeiro `concept-validation-kit.md` com protótipo estático leve (`OPEN-PD03-02/03`). | Fase 5A / Fase 7 | Proprietário do Produto |
| **`OPEN-PD04-03`** | Escolha do provedor concreto de **CDN estática HTTPS e plataforma CI** compatível com `ADR-009` e `ADR-010` (ex.: ambiente institucional vs provedor público gratuito). | Fase 2 & Fase 6 | Proprietário / Infraestrutura |
| **`OPEN-PD04-04`** | Reconciliação ou dispensa formal dos documentos externos ausentes (`Product Brief v1.0` e `Plano Diretor UX/UI`) e definição de licença/chancela editorial (`OPEN-05`). | Pré-Publicação (Fase 6) | Proprietário do Produto |
| **`OPEN-PD04-05`** | Estratégia de longo prazo sobre fontes omitidas: credenciamento institucional `ANA/SNIRH` e expansão além da RMB (`Fase 3`). | Pós-MVP (`Fase 2/3`) | Coordenação Científica |
| **`OPEN-PD04-06`** | Autorização de encaminhamento Git para as pendências acumuladas (`KW-08` docs pós-commit, `PD-01`, `PD-02`, `PD-03`, `PD-04`). | Governança Git | Responsável pelo Laboratório |

---

## 4. Matriz de Rastreabilidade Integral (`KW-08 → PD-01 → PD-02 → PD-03 → PD-04`)

| Domínio / Eixo | `KW-04..KW-08` (Dados & Rigor) | `PD-01` (Produto) | `PD-02` & `PD-03` (UX/UI) | `PD-04` (Arquitetura & Plano) |
| :--- | :--- | :--- | :--- | :--- |
| **Governança Híbrida & `SDC`** | `Option C` (`34` locais / `73` Git), `kw08-5`, `kw08-6` (`V1..V4`) | `DEC-PD01-08`, `RF-T-01..04`, `JTBD-14/15` | `EST-10`, `TELA-M7` | [hybrid-deployment-architecture.md](hybrid-deployment-architecture.md), [security-and-privacy-architecture.md](security-and-privacy-architecture.md), `ADR-001/008/009` |
| **Contratos, Lacunas & `11` Campos** | `kw08_2_missing_data_taxonomy`, `iara_panel_v2`, `sinisa_2024` | `RF-TR-01..11`, `PROB-01..05` | `COMP-04`, `EST-03..09`, `HEUR-06/07/12` | [data-contracts-and-governance.md](data-contracts-and-governance.md), `DEC-PD04-11` |
| **Arquitetura de Software & Módulos (`M1..M8`)** | `projects/kw-07/`, `kw08_3`/`kw08_4`, `kw08_5_*_public.*` | `functional-requirements.md`, `mvp-definition.md` | `wireflows.md`, `full-module-wireflows.md`, `prototype-specifications.md` | [technical-architecture.md](technical-architecture.md), [architecture-diagrams.md](architecture-diagrams.md), [application-and-api-architecture.md](application-and-api-architecture.md), `ADR-002..007` |
| **Design System, Acessibilidade & Responsividade** | `fig01..fig11` | `information-architecture.md` (§6) | `visual-direction.md`, `design-system-v1.md`, `heuristic-evaluation.md` (`COMP-01..18`) | [technical-architecture.md](technical-architecture.md) (§5), `ADR-004/005/006`, [engineering-and-operations-blueprint.md](engineering-and-operations-blueprint.md) |
| **Roadmap, Riscos & Validação** | `kw08-final-closure-report.md` (§12) | `product-roadmap.md`, `user-validation-plan.md` | `concept-validation-kit.md`, `ux-validation-results.md` | [implementation-roadmap.md](implementation-roadmap.md), [architecture-risk-register.md](architecture-risk-register.md), [pd04-decisions.md](pd04-decisions.md), [checklist-pd04.md](../../evaluations/pd-04/checklist-pd04.md) |
