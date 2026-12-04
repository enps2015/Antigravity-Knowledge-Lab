![Capa editorial do IARA Data Hub](docs/media/iara-readme-cover.svg)

<div align="center">

# IARA Data Hub

### Água, Saneamento & Saúde na Amazônia

**Um observatório territorial para explorar dados públicos, compreender desigualdades e examinar evidências sobre saneamento, saúde e clima na Região Metropolitana de Belém — PA.**

[Aplicação e código](apps/web/) · [Arquitetura](product/architecture/) · [Identidade visual](product/design/) · [Evidências e métodos](product/) · [Relatório da release](evaluations/release/release-01-report.md)

</div>

---

## Sobre o projeto

O **IARA Data Hub** integra e apresenta informações públicas de diferentes sistemas para apoiar a leitura territorial de questões relacionadas à água, ao saneamento, à saúde e ao clima na Região Metropolitana de Belém (RMB).

O projeto parte de um problema concreto: decisões territoriais frequentemente dependem de bases que possuem períodos, metodologias, unidades de análise e níveis de cobertura diferentes. O IARA organiza essas informações e torna explícito **o que os dados mostram, como cada resultado foi produzido e onde estão seus limites**.

Mais do que reunir indicadores em um painel, o IARA busca oferecer uma experiência de exploração acompanhada de transparência metodológica, rastreabilidade e cautela na interpretação.

> **Princípio central:** explorar os dados e compreender como cada resultado foi produzido — sem transformar ausência de informação em zero, associação em causalidade ou indicador administrativo em medida epidemiológica que ele não representa.

## O que você encontra

| Módulo | Conteúdo |
|---|---|
| **M1 — Visão Geral** | Apresentação do observatório, panorama territorial, indicadores integrados e percurso de exploração. |
| **M2 — Inteligência Territorial** | Cenários comparativos para examinar desigualdades entre os municípios, sem impor um ranking universal. |
| **M3 — Saúde** | Indicadores e séries do SIH/DATASUS, com distinção entre município de residência e município de atendimento. |
| **M4 — Saneamento** | Informações do Censo 2022, SNIS e SINISA, preservando diferenças metodológicas e declarações negativas. |
| **M5 — Clima** | Cobertura observacional do INMET e limitações espaciais das estações disponíveis. |
| **M6 — Laboratório Científico** | Modelos, análises de sensibilidade, diagnósticos e protocolos científicos auditáveis. |
| **M7 — Dados & Qualidade** | Cobertura, ausências, zeros reais, proveniência e controles de divulgação. |
| **M8 — Evidências & Métodos** | Protocolos, glossário, referências, transparência e limites de interpretação. |

A interface oferece dois modos complementares: **Editorial Guiada**, para percorrer os achados com contexto, e **Analítica Completa**, para examinar mais detalhes e escolhas metodológicas.

## Prévia da aplicação

As imagens abaixo são capturas reais da versão candidata pública, não mockups.

### Visão geral e identidade visual

<p align="center">
  <img src="evaluations/pd-09/screenshots/final-mvp/f01-m1-light-desktop-1440x900.png" alt="IARA Data Hub — visão geral no tema claro" width="88%">
</p>

<p align="center">
  <img src="evaluations/pd-09/screenshots/f03-m1-dark-desktop-1440x900.png" alt="IARA Data Hub — visão geral no tema escuro" width="88%">
</p>

### Inteligência territorial e cartografia

<p align="center">
  <img src="evaluations/pd-09/screenshots/f06-m2-light-desktop-full.png" alt="Módulo de inteligência territorial com cartografia oficial" width="78%">
</p>

A cartografia municipal utiliza a malha do IBGE, com os oito municípios considerados na composição atual da RMB, incluindo Barcarena. A paisagem de satélite exibida na abertura tem finalidade ilustrativa; a camada cartográfica oficial é identificada separadamente na aplicação.

### Saúde, saneamento e qualidade dos dados

<p align="center">
  <img src="evaluations/pd-09/screenshots/f14-m3-light-desktop-1440x900.png" alt="Módulo M3 — Saúde" width="88%">
</p>

<p align="center">
  <img src="evaluations/pd-09/screenshots/f18-m4-light-desktop-1440x900.png" alt="Módulo M4 — Saneamento" width="88%">
</p>

<p align="center">
  <img src="evaluations/pd-09/screenshots/f23-m7-light-desktop-1440x900.png" alt="Módulo M7 — Dados e Qualidade" width="88%">
</p>

O conjunto completo de **27 capturas**, com temas claro e escuro, páginas completas e estados específicos, está no [índice de evidências visuais](evaluations/pd-09/screenshots/final-mvp/INDEX.md).

## Território e fontes de dados

A versão atual concentra-se na Região Metropolitana de Belém, composta por oito municípios:

- Belém
- Ananindeua
- Marituba
- Benevides
- Santa Bárbara do Pará
- Santa Izabel do Pará
- Castanhal
- Barcarena

O produto trabalha com fontes públicas e suas respectivas limitações, incluindo:

- **IBGE:** Censo Demográfico e malhas territoriais.
- **DATASUS / SIH:** registros administrativos de internações.
- **SNIS e SINISA:** informações de saneamento, respeitando a descontinuidade metodológica entre sistemas.
- **INMET:** observações meteorológicas nas estações com cobertura disponível.
- **ANA / SNIRH:** fontes hidrológicas cuja disponibilidade e integração são registradas como limitações quando não utilizáveis.

A cobertura não é uniforme entre municípios, fontes e períodos. A aplicação apresenta essas lacunas em vez de preencher silenciosamente valores ausentes ou extrapolar observações locais para todo o território.

## Rigor científico e limites de interpretação

O IARA foi concebido para apoiar exploração e formulação de perguntas, não para produzir conclusões causais ou diagnósticos individuais.

Algumas salvaguardas importantes:

- Registros do SIH representam **AIHs aprovadas**, não pessoas únicas nem incidência populacional.
- Os códigos CID-10 A00–A09 não devem ser tratados automaticamente como confirmação de transmissão hídrica.
- Município de residência e município de atendimento são dimensões distintas.
- Valores ausentes, declarações negativas, supressões e zeros reais são tratados separadamente.
- SNIS e SINISA não são concatenados como se fossem uma série metodologicamente homogênea.
- Cobertura limitada de estações meteorológicas não autoriza extrapolação climática para municípios sem estação.
- Correlações e modelos exploratórios não demonstram causalidade.
- Resultados públicos passam por controles de divulgação e proteção de dados; arquivos locais restritos (Option C) não fazem parte do bundle público.

Cada indicador deve ser interpretado à luz de sua fonte, período, território, unidade, denominador, fórmula, cobertura, transformações e limitações. A aplicação incorpora uma ficha de transparência para apoiar essa leitura.

## Arquitetura e tecnologias

A aplicação Web é estática e somente de leitura. Ela consome um **Public Release Bundle** previamente produzido e aprovado pelo portão de controle de divulgação (SDC Gate). Não possui conexão ativa com microdados locais ou banco operacional no navegador.

| Camada | Tecnologias / responsabilidade |
|---|---|
| Interface | React 18, TypeScript e Vite |
| Visualização | Apache ECharts em SVG, com recursos de acessibilidade |
| Cartografia | TopoJSON e malhas municipais oficiais do IBGE |
| Contratos | JSON Schema compartilhado em `packages/iara-contracts/` |
| Processamento e bundle | Python, `iara-hub`, DuckDB e Parquet no fluxo local |
| Governança | Portão SDC, manifesto de release, hashes e testes automatizados |
| Publicação Web | Arquivos estáticos, somente leitura |

### Fluxo de publicação de dados

```text
Fontes públicas
     │
     ▼
Aquisição, validação e transformação local
     │
     ▼
Contratos + verificações de qualidade
     │
     ▼
SDC Gate — barreiras de divulgação
     │
     ▼
Public Release Bundle aprovado
     │
     ▼
Aplicação Web estática (somente leitura)
```

O bundle público atualmente documentado utiliza o identificador `2026-12-kw08-6`. Sua aprovação no SDC Gate não significa que todas as fontes possuam cobertura completa ou que os resultados tenham validação epidemiológica externa; significa que o conjunto passou pelas barreiras de divulgação implementadas e documentadas para essa release.

## Executar localmente

### Requisitos

- Node.js compatível com o lockfile do projeto e npm.
- Python e [uv](https://docs.astral.sh/uv/) para executar o pipeline de dados.
- Git.

### 1. Obter o repositório

```bash
git clone https://github.com/enps2015/Antigravity-Knowledge-Lab.git
cd Antigravity-Knowledge-Lab
```

### 2. Reconstruir e auditar o bundle público

A partir da raiz do repositório:

```bash
uv run --project projects/kw-07 --no-sync python -m iara_hub build-release --json
```

Esse comando executa o fluxo local de geração do release bundle. Consulte a documentação do orquestrador antes de alterar fontes ou parâmetros.

### 3. Instalar dependências e executar a aplicação

```bash
cd apps/web
npm ci
npm run typecheck
npm test
npm run build
npm run preview
```

Para desenvolvimento com recarga automática:

```bash
npm run dev
```

A aplicação de produção gerada fica em `apps/web/dist/`.

## Estrutura do repositório

```text
.
├── AGENTS.md                 # Governança, rigor epistêmico e regras operacionais
├── apps/
│   └── web/                  # Aplicação IARA Data Hub (React + TypeScript + Vite)
├── packages/
│   └── iara-contracts/       # Contratos e schemas compartilhados
├── projects/
│   ├── kw-04/                # Diagnóstico e integridade
│   ├── kw-05/                # Evals científicas
│   └── kw-07/                # Orquestrador iara-hub e SDC Gate
├── product/
│   ├── architecture/         # Arquitetura técnica
│   ├── design/               # Identidade visual e sistema de design
│   ├── discovery/            # Discovery e requisitos
│   ├── homologation/         # Manifestos e critérios de release
│   └── ux-ui/                # Fluxos e especificações de experiência
├── sources/                  # Fontes, proveniência e materiais de referência
├── knowledge/                # Sínteses e conhecimento estruturado
└── evaluations/              # Evidências, testes, auditorias e relatórios
```

## Estado atual e próximos passos

**Release-01 publicada no GitHub.** O código, a documentação e as evidências da versão candidata estão versionados na branch `main`.

| Frente | Estado |
|---|---|
| Oito módulos da aplicação | Implementados |
| Temas claro e escuro | Implementados |
| Cartografia oficial IBGE | Integrada |
| Bundle público e SDC Gate | Aprovado para a release documentada |
| Testes automatizados e build | Aprovados na RELEASE-01 |
| Capturas e documentação visual | 27 capturas indexadas |
| Homologação empírica com participantes | Pendente |
| Testes com leitores de tela reais | Pendente |
| Deploy público permanente | Próxima etapa |

A publicação do código no GitHub **não equivale ao deploy da aplicação nem à homologação com usuários**. A próxima etapa é configurar hospedagem estática, validar os cabeçalhos de segurança e abrir uma rodada comunitária de avaliação do MVP.

## Governança, privacidade e uso responsável

Este repositório mantém documentação de proveniência, testes, manifestos e controles para evitar a publicação acidental de microdados ou arquivos locais restritos. Não adicione credenciais, dados pessoais, microdados individuais ou arquivos classificados como Option C.

A aprovação de um bundle é específica à versão e aos controles documentados. Antes de produzir uma nova release, execute novamente o pipeline, o SDC Gate e as verificações de integridade.

Consulte [AGENTS.md](AGENTS.md), [o manifesto RC-MVP](product/homologation/rc-mvp-manifest.md) e [o relatório RELEASE-01](evaluations/release/release-01-report.md) para os detalhes operacionais.

## Autoria

**Eric Pimentel**  
Embaixador Estudantil Google Brasil 2026 · Belém–PA

Projeto independente de caráter informacional, acadêmico e exploratório. A menção à participação no programa de embaixadores identifica a autoria e não implica patrocínio, endosso ou manutenção do projeto pelo Google.

---

<div align="center">

**IARA Data Hub — observar o território, compreender os dados e explicitar os limites da evidência.**

[Repositório](https://github.com/enps2015/Antigravity-Knowledge-Lab) · [Relatório RELEASE-01](evaluations/release/release-01-report.md) · [Capturas da aplicação](evaluations/pd-09/screenshots/final-mvp/INDEX.md)

</div>
