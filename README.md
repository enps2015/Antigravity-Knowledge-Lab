<div align="center">

![IARA Data Hub — capa editorial]( https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/docs/media/iara-readme-cover.svg )

# IARA DATA HUB

### Água, Saneamento & Saúde na Amazônia

**Um observatório territorial para explorar dados públicos, investigar desigualdades e compreender evidências sobre saneamento, saúde e clima na Região Metropolitana de Belém — Pará, Brasil.**

[Explorar o projeto](#o-observatório) · [Ver os módulos](#oito-módulos-uma-visão-integrada) · [Arquitetura](#arquitetura) · [Executar localmente](#executar-localmente) · [Evidências visuais](#por-dentro-do-iara)

</div>

---

## O observatório

O **IARA Data Hub** é uma plataforma de exploração e transparência de dados públicos dedicada às relações territoriais entre água, saneamento, saúde e clima na Amazônia.

O projeto nasce de um desafio real: informações essenciais para compreender um território estão distribuídas em sistemas diferentes, com escalas, períodos, unidades de análise, metodologias e níveis de cobertura que nem sempre coincidem. Reunir indicadores é apenas o começo. É necessário mostrar **de onde vêm os dados, como os resultados foram produzidos, o que pode ser comparado e onde a evidência deixa de sustentar uma conclusão**.

O IARA organiza esse percurso em uma experiência que combina narrativa editorial, análise territorial, laboratório científico e documentação metodológica.

**Não é apenas um dashboard. É uma interface para explorar evidências sem esconder suas limitações.**

## O território em foco

A versão atual tem como recorte a Região Metropolitana de Belém (RMB), no Pará, com oito municípios:

| Município | Município | Município | Município |
|---|---|---|---|
| Belém | Ananindeua | Marituba | Benevides |
| Santa Bárbara do Pará | Santa Izabel do Pará | Castanhal | Barcarena |

A cartografia municipal utiliza malhas oficiais do IBGE. A aplicação distingue a representação cartográfica oficial de imagens de paisagem usadas apenas como recurso ilustrativo.

## Por dentro do IARA

As imagens abaixo são capturas da aplicação em execução, hospedadas diretamente neste repositório. Clique nas imagens para abrir a versão original.

### 01 — Visão geral: contexto antes dos indicadores

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f01-m1-light-desktop-1440x900.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f01-m1-light-desktop-1440x900.png" alt="M1 — Visão Geral do IARA Data Hub, tema claro" width="100%"></a>

### 02 — Inteligência territorial: comparar sem fabricar um ranking universal

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f06-m2-light-desktop-full.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f06-m2-light-desktop-full.png" alt="M2 — Inteligência Territorial, cenários e cartografia municipal" width="84%"></a>

### 03 — Saúde: distinguir residência, atendimento e registro administrativo

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f14-m3-light-desktop-1440x900.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f14-m3-light-desktop-1440x900.png" alt="M3 — Saúde, indicadores e séries do SIH" width="100%"></a>

### 04 — Saneamento: preservar as diferenças entre Censo, SNIS e SINISA

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f18-m4-light-desktop-1440x900.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f18-m4-light-desktop-1440x900.png" alt="M4 — Saneamento, indicadores e fontes" width="100%"></a>

### 05 — Clima: cobertura observacional explícita

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f08-m5-light-desktop-full.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f08-m5-light-desktop-full.png" alt="M5 — Clima, estações INMET e cobertura territorial" width="84%"></a>

### 06 — Laboratório científico: modelos, diagnósticos e limites

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f10-m6-dark-desktop-full.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f10-m6-dark-desktop-full.png" alt="M6 — Laboratório Científico no tema escuro" width="84%"></a>

### 07 — Dados & Qualidade: a ausência também precisa ser explicada

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f23-m7-light-desktop-1440x900.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f23-m7-light-desktop-1440x900.png" alt="M7 — Dados e Qualidade" width="100%"></a>

### 08 — Evidências & Métodos: rastreabilidade e transparência

<a href="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f11-m8-light-desktop-full.png"><img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/evaluations/pd-09/screenshots/final-mvp/f11-m8-light-desktop-full.png" alt="M8 — Evidências e Métodos" width="84%"></a>

**Galeria completa:** [27 capturas, temas claro e escuro, desktop e mobile, com índice e hashes SHA-256](evaluations/pd-09/screenshots/final-mvp/INDEX.md).

## Oito módulos, uma visão integrada

| Módulo | O que permite explorar |
|---|---|
| **M1 · Visão Geral** | Contextualização do observatório, panorama territorial, indicadores e percurso guiado. |
| **M2 · Inteligência Territorial** | Cenários comparativos e padrões espaciais entre municípios, sem ranking universal. |
| **M3 · Saúde** | Séries e indicadores derivados de registros do SIH/DATASUS, com distinção entre residência e atendimento. |
| **M4 · Saneamento** | Censo 2022, SNIS e SINISA, com diferenças de período, metodologia e declaração preservadas. |
| **M5 · Clima** | Séries observadas, estações INMET e limitações de cobertura espacial. |
| **M6 · Laboratório Científico** | Modelos exploratórios, lags, correções de multiplicidade, diagnósticos e análises de sensibilidade. |
| **M7 · Dados & Qualidade** | Matriz de cobertura, ausências, zeros reais, proveniência e controles de divulgação. |
| **M8 · Evidências & Métodos** | Protocolos, glossário, referências, fichas de transparência e limites de interpretação. |

A experiência oferece dois modos complementares:

- **Editorial Guiada:** apresenta contexto, perguntas e achados em uma sequência compreensível.
- **Analítica Completa:** amplia o acesso a detalhes, recortes, indicadores e evidências metodológicas.

Os modos compartilham os mesmos dados e salvaguardas científicas.

## Fontes, integração e transparência

O projeto trabalha com fontes públicas, mantendo a proveniência e as limitações de cada sistema:

- **IBGE:** Censo Demográfico e malhas territoriais oficiais.
- **DATASUS / SIH:** registros administrativos de internações.
- **SNIS / SINISA:** informações de saneamento, sem tratar a transição metodológica como continuidade automática.
- **INMET:** observações meteorológicas nas estações com cobertura disponível.
- **ANA / SNIRH:** fontes hidrológicas cuja disponibilidade e integração são registradas explicitamente quando não utilizáveis.

Cada indicador deve ser interpretado considerando fonte, período, território, unidade, denominador, fórmula, cobertura, dados ausentes, transformações, versão e limitações. A **Ficha Universal de Transparência** reúne esses elementos.

## Rigor científico: o que o IARA não afirma

A plataforma é informacional, acadêmica e exploratória. Não é ferramenta de diagnóstico individual, vigilância epidemiológica em tempo real ou previsão operacional.

Alguns limites essenciais:

- Registros do SIH representam **AIHs aprovadas**, não pessoas únicas nem incidência populacional.
- CID-10 A00–A09 não confirma, por si só, transmissão hídrica.
- Município de residência (`MUNIC_RES`) e município de atendimento (`MUNIC_MOV`) são dimensões diferentes.
- Ausência de declaração, ausência estrutural, supressão, período parcial e zero real não são equivalentes.
- SNIS e SINISA possuem diferenças metodológicas que impedem concatenação ingênua.
- Estações meteorológicas não cobrem uniformemente os oito municípios; não se extrapola observação local como se fosse medição municipal.
- Correlação, regressão e modelos exploratórios não demonstram causalidade.
- Resultados estatísticos devem ser lidos junto com tamanho amostral, incerteza, poder, diagnósticos e sensibilidade.

O IARA procura tornar visível não apenas o resultado, mas também a fronteira entre **dado observado, inferência, hipótese e aquilo que ainda não pode ser afirmado**.

## Arquitetura

A aplicação Web é estática e somente de leitura. Ela consome um **Public Release Bundle** previamente gerado e aprovado pelo portão de controle de divulgação (SDC Gate). O navegador não acessa microdados locais nem bases operacionais.

```text
Fontes públicas
      │
      ▼
Aquisição e processamento local
(Python · iara-hub · DuckDB · Parquet)
      │
      ▼
Contratos, qualidade e proveniência
(JSON Schema · testes · manifestos)
      │
      ▼
SDC Gate
(barreiras de divulgação · supressão · revisão)
      │
      ▼
Public Release Bundle
(agregados autorizados · hashes · versão)
      │
      ▼
IARA Data Hub Web
(React · TypeScript · Vite · ECharts · TopoJSON)
```

### Stack tecnológica

| Camada | Tecnologia / função |
|---|---|
| Frontend | React 18, TypeScript e Vite |
| Visualização | Apache ECharts, SVG e recursos de acessibilidade |
| Cartografia | TopoJSON e malhas oficiais IBGE |
| Contratos | JSON Schema em `packages/iara-contracts/` |
| Processamento local | Python, `iara-hub`, DuckDB e Parquet |
| Qualidade e privacidade | Testes automatizados, SDC Gate e manifestos SHA-256 |
| Web | Bundle estático, somente leitura |

O bundle público documentado nesta release utiliza `release_id = 2026-12-kw08-6`. A aprovação do SDC Gate atesta a passagem pelas barreiras de divulgação implementadas para aquela versão; não significa cobertura integral das fontes nem validação epidemiológica externa.

## Executar localmente

### Requisitos

- Git
- Node.js e npm compatíveis com o lockfile
- Python e [uv](https://docs.astral.sh/uv/) para o pipeline local de dados

### 1. Clonar

```bash
git clone https://github.com/enps2015/Antigravity-Knowledge-Lab.git
cd Antigravity-Knowledge-Lab
```

### 2. Gerar e auditar o bundle público

A partir da raiz:

```bash
uv run --project projects/kw-07 --no-sync python -m iara_hub build-release --json
```

### 3. Instalar, testar e executar a aplicação

```bash
cd apps/web
npm ci
npm run typecheck
npm test
npm run build
npm run preview
```

Para desenvolvimento:

```bash
npm run dev
```

O build de produção é gerado em `apps/web/dist/`.

## Estrutura do repositório

```text
.
├── AGENTS.md                  # Governança e rigor epistêmico
├── apps/web/                  # Aplicação React + TypeScript + Vite
├── packages/                  # Contratos compartilhados
├── projects/                  # Pipeline, integridade e orquestrador iara-hub
├── product/                   # Discovery, UX/UI, arquitetura e homologação
├── sources/                   # Fontes e proveniência
├── knowledge/                 # Sínteses e conhecimento estruturado
└── evaluations/                # Testes, auditorias, capturas e relatórios
```

## Estado da release

| Entrega | Situação documentada |
|---|---|
| Oito módulos M1–M8 | Implementados |
| Temas claro e escuro | Implementados |
| Malha municipal oficial IBGE | Integrada |
| Bundle público | Aprovado pelo SDC Gate para a versão identificada |
| Testes automatizados e build | Aprovados na RELEASE-01 |
| Evidências visuais | 27 capturas indexadas |
| Homologação empírica com participantes | Pendente |
| Testes com leitores de tela reais | Pendente |
| Deploy público permanente | Próxima etapa |

**Importante:** publicar o código no GitHub não equivale a disponibilizar o serviço na Internet. O MVP ainda precisa de deploy, validação pós-publicação e homologação empírica com usuários.

## Governança e uso responsável

Não publique credenciais, dados pessoais, microdados individuais ou arquivos classificados como Option C. A política híbrida mantém arquivos restritos no ambiente local; somente agregados autorizados e sanitizados podem compor o bundle Web.

Antes de cada nova release, execute novamente o pipeline, o SDC Gate, os testes e a verificação do manifesto. A aprovação é específica para a versão examinada.

Documentos de referência:
- [AGENTS.md — governança e rigor epistêmico](AGENTS.md)
- [Arquitetura técnica](product/architecture/)
- [Identidade visual e redesign](product/design/visual-identity-proposal.md)
- [Manifesto criptográfico RC-MVP](product/homologation/rc-mvp-manifest.md)
- [Relatório RELEASE-01](evaluations/release/release-01-report.md)
- [Índice das capturas reais](evaluations/pd-09/screenshots/final-mvp/INDEX.md)

---

## Autoria

<div align="center">

<img src="https://raw.githubusercontent.com/enps2015/Antigravity-Knowledge-Lab/main/apps/web/src/assets/avatar-author.png" alt="Avatar de Eric Pimentel" width="112" style="border-radius:50%">

### Eric Pimentel

**Embaixador Estudantil Google Brasil 2026**  
Belém — Pará — Brasil

[![LinkedIn](https://img.shields.io/badge/LinkedIn-eric--np--santos-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/eric-np-santos/)
[![Instagram](https://img.shields.io/badge/Instagram-eric.n.pimentel-E4405F?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/eric.n.pimentel/)
[![Facebook](https://img.shields.io/badge/Facebook-eric.n.pimentel-0866FF?style=for-the-badge&logo=facebook&logoColor=white)](https://www.facebook.com/eric.n.pimentel/)
[![GitHub](https://img.shields.io/badge/GitHub-enps2015-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/enps2015)

*Projeto independente de caráter informacional, acadêmico e exploratório. A identificação do autor como Embaixador Estudantil Google Brasil 2026 não implica patrocínio, endosso ou manutenção do projeto pelo Google.*

</div>

---

<div align="center">

**IARA Data Hub**  
*Observar o território. Compreender os dados. Explicitar os limites da evidência.*

[Repositório oficial](https://github.com/enps2015/Antigravity-Knowledge-Lab) · [Galeria completa](evaluations/pd-09/screenshots/final-mvp/INDEX.md) · [Relatório da release](evaluations/release/release-01-report.md)

</div>
