# Diagramas de Arquitetura — IARA Data Hub (PD-04)

> **Escopo:** Este documento apresenta a visão visual estruturada da arquitetura técnica através de cinco diagramas complementares (Modelo C4 — Contexto, Contêineres, Componentes — além de Fluxo de Dados/SDC e Sequência de Promoção Segura Local → Web). Classificação epistêmica: **`Documentado`**.

---

## 1. Diagrama de Contexto (C4 Nível 1)

```mermaid
flowchart TB
    P1["ARQ-01 Pesquisadores / Cientistas"]
    P2["ARQ-02 Gestores Publicos"]
    P3["ARQ-03 Estudantes / Educadores"]
    P4["ARQ-04 Sociedade / Jornalismo"]
    P5["ARQ-05 Curador / Operador Lab"]

    IARA["IARA Data Hub (Hibrido: Lab Local iara-hub + Web Publica SDC k>=5)"]

    F1["IBGE (SIDRA / Estimativas / Malhas)"]
    F2["SNSA / MCID (SNIS / SINISA / GM)"]
    F3["DATASUS (SIH-RD .dbc / TabNet)"]
    F4["INMET (Estacoes A201 / A202) & ANS"]
    F5["ANA / SNIRH HydroWeb (Indisponivel 401/404/500 - Omitida)"]

    P1 -->|"Explora Web e reproduz CLI local"| IARA
    P2 -->|"Consulta M1..M8 e exporta notas"| IARA
    P3 -->|"Usa camadas didaticas e pacotes publicos"| IARA
    P4 -->|"Consulta modo Editorial Guiado"| IARA
    P5 -->|"Opera pipeline, audita SHA-256 e libera snapshots"| IARA

    F1 -->|"Coleta offline-first controlada"| IARA
    F2 -->|"Coleta offline-first controlada"| IARA
    F3 -->|"Coleta offline-first controlada"| IARA
    F4 -->|"Coleta offline-first controlada"| IARA
    F5 -.->|"Sonda Exercitada - fora do fluxo produtivo"| IARA
```

---

## 2. Diagrama de Contêineres e Fronteira Híbrida (C4 Nível 2)

```mermaid
flowchart LR
    subgraph Local ["PLANO LOCAL (Estacao IARA - Confidencial / Option C)"]
        L1["Orquestrador CLI iara-hub (Python 3.11+ uv)"]
        L2["Armazenamento Local Option C (34 arquivos 72,2 MB: .dbc, SIH indiv., INMET)"]
        L3["Engine Analitica Local (DuckDB + Parquet + statsmodels + GeoPandas)"]
        L4["Portao SDC & Auditoria Cruzada (k>=5, complementares, sha256)"]
        L1 --> L2
        L2 --> L3
        L3 --> L4
    end

    subgraph CI ["PLANO CI/CD (Build & Quality Gates - Clone Limpo)"]
        C1["GitHub Actions: pytest KW-04..08 + Allowlist Option C"]
        C2["Validador de Contratos JSON + Build Static Web (Vite)"]
        C3["Auditoria WCAG AA & Guardrails E2E"]
        C1 --> C2 --> C3
    end

    subgraph Web ["PLANO WEB PUBLICO (Somente Leitura - Sem Banco Ativo no MVP)"]
        W1["CDN Estática HTTPS (Public Release Bundle < 1 MB + TopoJSON)"]
        W2["SPA Web IARA (React + TypeScript + Apache ECharts SVG/Decal)"]
        W3["Fase 2/3 Opcional: API Read-Only FastAPI + DuckDB sobre Parquet publico"]
        W1 --> W2
        W3 -.->|"Evolucao futura com mesmos contratos"| W2
    end

    L4 -->|"Exporta APENAS artefatos *_public.* + manifest-sha256"| C1
    C3 -->|"Publica snapshot imutavel assinado"| W1
```

---

## 3. Diagrama de Componentes (C4 Nível 3)

```mermaid
flowchart TB
    subgraph HubLocal ["Nucleo Local (Evolucao iara-hub)"]
        Ing["Ingest & DBC Decoder (collect_* / dbc_explode)"]
        Harm["Harmonizer (Chaves IBGE, SNIS/SINISA, DT_INTER)"]
        Sci["Explanatory & LOO Runner (NB2-HAC, Holm, Cen. A-D)"]
        Gate["SDC Gate & Manifest Signer (k>=5 + Cross-Audit)"]
        Pack["Release Bundle Builder (Contratos JSON + 11 Campos + TopoJSON)"]
        Ing --> Harm --> Sci --> Gate --> Pack
    end

    subgraph WebApp ["Aplicacao Web Dual (M1..M8)"]
        Store["ContextStore (territorio + modo editorial/analitico + COMP-18)"]
        Fetcher["Immutable Bundle Client + Schema Guard (EST-01/02)"]
        Shell["App Shell (COMP-01/02/03 + COMP-17 Alertas Consolidados)"]
        Mods["8 Modulos (M1..M8) + COMP-11/12/13 Tabelas, ECharts & Mapas"]
        Drawer["TransparencyDrawer COMP-04 (11 campos) + Glossario COMP-07 + Export COMP-16"]
        Fetcher --> Store --> Shell --> Mods --> Drawer
    end

    Pack -->|"Bundle versionado imutavel via CI"| Fetcher
```

---

## 4. Fluxo Completo de Dados, Qualidade e Controle SDC

```mermaid
flowchart LR
    Src["Fontes Brutas (.dbc, .csv.gz, .xls, PDF)"] --> Dec["Decodificacao & Tipagem Local"]
    Dec --> RawOptC["Camada Option C Local (git_tracked: false)"]
    RawOptC --> Panel["Harmonizacao v2 (8x10, 640 long / 80x31 wide)"]
    RawOptC --> Clin["Agregacao Clinica SIH-RD"]
    Clin --> Prim["Supressao Primaria (celulas 1..4 -> suprimido)"]
    Prim --> Comp["Supressao Complementar & Reagrupamento CID-10 / Municipios"]
    Comp --> Cross["Auditoria Cruzada JSON/CSV/SVG/MD (0 vazamentos por % x denom.)"]
    Panel --> Val["Quality Gates (IBGE 2023 nulo, 0 real != nulo, SNIS != SINISA)"]
    Cross --> Bundle["Public Release Bundle (73 manifestados / kw08_5_*_public.*)"]
    Val --> Bundle
    Bundle --> UI["Interface Web Dual (EST-03..10 + Ficha 11 Campos)"]
```

---

## 5. Sequência de Promoção Segura Local → Web

```mermaid
sequenceDiagram
    participant Op as ARQ-05 Curador
    participant Hub as iara-hub Local
    participant Gate as Portao SDC & Evals
    participant CI as CI/CD Pipeline
    participant CDN as Web Publica CDN

    Op->>Hub: Executa pipeline offline + modelagem + build bundle
    Hub->>Gate: Submete derivados + logs + disclosure_control_log
    Gate->>Gate: Verifica k>=5, complementares, cruzamento e bloqueio Option C
    alt Falha em qualquer regra SDC ou SHA-256
        Gate-->>Op: Bloqueio imediato (fail-closed) + relatorio de vetor
    else Aprovado integralmente (0 vazamentos, 100% SHA-256)
        Gate-->>Op: Assina release manifest publico
        Op->>CI: Submete commit/PR versionado (somente artefatos seguros)
        CI->>CI: Roda pytest em clone limpo + schema + build Vite + WCAG
        CI->>CDN: Publica bundle imutavel /data/v1/{version}/
    end
```
