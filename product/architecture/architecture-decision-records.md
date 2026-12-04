# Architecture Decision Records (ADRs) — IARA Data Hub (PD-04)

> **Governança:** Cada ADR registra decisão fundamentada em [technology-assessment.md](technology-assessment.md), explicando alternativas rejeitadas, riscos residuais e **condições objetivas para revisão**. Classificação epistêmica de todos os ADRs abaixo: **`Documentado`** (pendentes de implementação nas fases futuras de [implementation-roadmap.md](implementation-roadmap.md)).

---

### `ADR-001`: Arquitetura Híbrida Desacoplada (*Local-First Analytics + Public Immutable Bundle*)
- **Status:** Proposta aprovada em nível de arquitetura (`Documentado`).
- **Contexto:** `KW-08.5`/`08.6` mantém `34` arquivos locais/pesados sob `Option C` (`72,26 MB`) enquanto `73` artefatos seguros (`~14,6 MB`, sendo `< 1 MB` processados públicos) alimentam a consulta pública sem risco `SDC`.
- **Decisão:** Separar fisicamente o **Plano Local (`iara-hub`)** do **Plano Web Público (somente leitura sobre release bundle imutável `SHA-256`)**, sem conexão de rede ou banco da Web para o ambiente local.
- **Alternativas rejeitadas:** Monólito Web executando processamento sobre `.dbc` em nuvem (alto risco `Option C`/privacidade e custo); aplicativo desktop exclusivo (impede acesso Web de `ARQ-02`/`ARQ-04`).
- **Justificativa:** Zera o risco de exposição direta de microdados `SIH-RD` na Web e preserva custo mínimo de hospedagem.
- **Riscos:** Defasagem temporal entre coleta local e publicação Web caso o fluxo de release não seja cadenciado.
- **Condições para revisão:** Necessidade comprovada de ingestão em tempo real sub-diária ou acesso autenticado institucional a microdados na nuvem (exigindo nova revisão ética/LGPD).

### `ADR-002`: Camada de Serviços — *Static Contract Bundle* (MVP) com Evolução `FastAPI` (Fase 2/3)
- **Status:** Proposta (`Documentado`).
- **Contexto:** O volume processado público da RMB (`8` municípios, `2017–2026*`) cabe inteiro em menos de `1 MB`, com atualização mensal/anual.
- **Decisão:** Adotar no MVP **contratos JSON/CSV/TopoJSON versionados estáticos (`/data/v1/{version}/...`)** e prever **API Read-Only `FastAPI` + `Pydantic` + `DuckDB`** na Fase 2/3 mantendo exatamente os mesmos schemas de resposta.
- **Alternativas rejeitadas:** `FastAPI + DuckDB` desde o dia 1 (complexidade de servidor sem ganho de volume no MVP); `Django/Node + PostgreSQL` (sobrecarga operacional).
- **Justificativa:** Menor incremento vertical viável, cache imutável em CDN e paridade 100% offline.
- **Riscos:** Tentação de colocar lógica de cálculo ou filtros combinatórios pesados no navegador caso a base cresça antes de ativar a API.
- **Condições para revisão:** Payload público ultrapassar `10 MB` comprimidos, surgimento de consultas ad-hoc semanais/intraurbanas ou expansão para dezenas/centenas de municípios do Pará.

### `ADR-003`: Armazenamento Analítico — `DuckDB` In-Process + `Parquet` Local & Snapshots Públicos Assinados
- **Status:** Proposta (`Documentado`).
- **Contexto:** `ADR-0001` registra restrição de memória local (`~1,5–1,8 GiB` livres); a camada Web não exige escrita concorrente.
- **Decisão:** Usar `Parquet` + `DuckDB` embutido no ambiente local `iara-hub` e distribuir snapshots JSON/CSV públicos estáticos na Web.
- **Alternativas rejeitadas:** `PostgreSQL + PostGIS` no MVP (consumo contínuo de RAM e administração de SGBD); `SQLite + SpatiaLite` (inferior a `Parquet/DuckDB` em leitura colunar).
- **Justificativa:** Altíssima velocidade analítica com baixa pegada de memória e zero daemon persistente.
- **Riscos:** Ausência de controle transacional multiusuário caso múltiplos operadores editem simultaneamente no futuro.
- **Condições para revisão:** Entrada de fluxos concorrentes multiusuário com escrita ou consultas espaciais complexas em escala estadual (`Fase 3`).

### `ADR-004`: Stack Frontend — `TypeScript + React + Vite` (Build Estático SPA)
- **Status:** Proposta (`Documentado`).
- **Contexto:** `PD-02`/`PD-03` exigem estado compartilhado persistente (`COMP-02/03/04/18`), interações sincronizadas em `M2`/`M6`/`M7`, `WCAG 2.1 AA` estrito e funcionamento offline/CDN.
- **Decisão:** Adotar `TypeScript + React + Vite` gerando artefato estático portátil (`dist/`), estilizado por tokens CSS semânticos de [design-system-v1.md](../ux-ui/design-system-v1.md).
- **Alternativas rejeitadas:** `Streamlit/Dash` (baixa acessibilidade, requer servidor Python ativo); `Next.js SSR` (complexidade de servidor desnecessária); `Astro + Islands` (maior atrito para estado reativo compartilhado entre `8` módulos analíticos).
- **Justificativa:** Equilíbrio ótimo entre tipagem forte de contratos, maturidade `WCAG` e portabilidade estática.
- **Riscos:** Tamanho do bundle JS se bibliotecas forem importadas sem *tree-shaking* / *code-splitting*.
- **Condições para revisão:** Se o produto migrar para portal predominantemente editorial estático com raras visualizações interativas, ou se surgir exigência estrita de SSR dinâmico.

### `ADR-005`: Visualização Científica — `Apache ECharts` (SVG + `decal` + `aria`) + Tabela Irmã `COMP-11`
- **Status:** Proposta (`Documentado`).
- **Contexto:** `PD-02`/`PD-03` exigem hachuras não cromáticas (`2026* parcial`, lacunas), desconexão automática em nulos (`connectNulls: false` para `IBGE 2023` e quebra `SNIS | SINISA`), `IC95%` e tabela acessível equivalente (`HEUR-09`).
- **Decisão:** Usar `Apache ECharts` com renderizador **SVG**, módulo de padrões `decal` e suporte `aria`, pareado obrigatoriamente com tabela HTML semântica (`COMP-11`).
- **Alternativas rejeitadas:** `D3.js bruto` (alto esforço de manutenção); `Plotly.js` (bundle pesado e acessibilidade rígida); `Vega-Lite` (menor flexibilidade de hachuras combinadas e painéis `M6`).
- **Justificativa:** Suporta nativamente padrões texturais `WCAG` e renderização vetorial nítida sem bloquear leitura assistiva.
- **Riscos:** Uso do renderizador Canvas padrão quebraria nitidez de texto/DOM acessível — deve ser travado em `renderer: 'svg'` nas especificações.
- **Condições para revisão:** Necessidade de renderizar dezenas de milhares de pontos simultâneos por usuário na Fase 3 (exigindo avaliação híbrida SVG/Canvas com tabela separada).

### `ADR-006`: Geoprocessamento Territorial — Pré-Processamento Local (`GeoPandas` → `TopoJSON` `< 50 KB`) + Vetor Sem Tiles Externos
- **Status:** Proposta (`Documentado`).
- **Contexto:** O território validado atual compreende exatamente `8` municípios da RMB; mapas exigem hachura limpa (`EXCLUIDO_IES0001_AUSENTE` e `6/8` sem `INMET`), offline-readiness e zero poluição de mapa de ruas.
- **Decisão:** Simplificar malhas oficiais IBGE localmente para `TopoJSON` (`cod_ibge_7` como chave) e renderizar polígonos vetoriais puros com hachura `decal` sem depender de servidores de tiles externos.
- **Alternativas rejeitadas:** `Leaflet + OpenStreetMap` (falha offline, exige exceção `CSP` externa e adiciona ruído visual); `MapLibre GL + TileServer` (overkill para `8` polígonos).
- **Justificativa:** Leveza extrema, 100% compatível com `CSP` rígida e contraste geográfico cristalino.
- **Riscos:** Insuficiente caso a Fase 3 adote setores censitários/bairros de Belém com milhares de polígonos.
- **Condições para revisão:** Aprovação científica e `SDC` de desagregação intraurbana ou cobertura estadual completa (`MapLibre GL JS` passa a ser candidato).

### `ADR-007`: Motor de Processamento — Evolução Modular do `iara-hub` em `Python 3.11+` (`uv`)
- **Status:** Proposta (`Documentado` sobre núcleo `Validado` em `projects/kw-07/` e `projects/kw-08/`).
- **Contexto:** Coletores, decodificador `dbc_explode.c`, modelos `NB2-HAC`/`GLSAR(2)` (`statsmodels`), auditorias e testes já existem em Python `uv`.
- **Decisão:** Unificar progressivamente os fluxos `KW-04..KW-08` em submódulos internos do `iara-hub` (`ingest`, `harmonize`, `explanatory`, `sdc_gate`, `release_bundle`) preservando o arquivo declarativo `pipeline.toml` e modo `default_offline = true`.
- **Alternativas rejeitadas:** Migração para `dbt + Cloud DW` ou `Spark/Airflow` (incompatíveis com local-first, `.dbc` e RAM `1,5–1,8 GiB`).
- **Justificativa:** Custo zero de reescrita e continuidade integral dos testes existentes.
- **Riscos:** Acoplamento entre scripts legados e novas funções de release se não houver fronteira clara de módulos.
- **Condições para revisão:** Volume estadual anual múltiplo excedendo capacidade de processamento de um único nó local em menos de `15` minutos.

### `ADR-008`: Controle de Acesso — Web Pública Aberta (`SDC k >= 5`) + RBAC Git/CI para Operação
- **Status:** Proposta (`Documentado`).
- **Contexto:** Os `4` públicos primários (`ARQ-01..04`) consomem dados públicos sanitizados; apenas `ARQ-05` promove snapshots.
- **Decisão:** Não implementar autenticação de usuário final na Web Pública do MVP; controlar governança de publicação via branch protegida, revisão obrigatória e chaves/tokens exclusivamente no Git/CI.
- **Alternativas rejeitadas:** OAuth2/login para leitura pública (atrito para cidadãos e gestores); login Web para acessar microdados `Option C` (risco crítico `SDC`).
- **Justificativa:** Minimiza coleta de dados pessoais (LGPD) e elimina vetores de ataque de sessão na aplicação Web.
- **Riscos:** Se no futuro houver área restrita de pesquisadores para microdados, exigirá plataforma segregada com termo de responsabilidade.
- **Condições para revisão:** Decisão institucional formal exigindo portal autenticado para pesquisa controlada (`OPEN-PD04`).

### `ADR-009`: CI/CD e Integração Contínua — `GitHub Actions` com Portão SDC *Fail-Closed*
- **Status:** Proposta (`Documentado`).
- **Contexto:** O laboratório exige reprodutibilidade em clone limpo e bloqueio absoluto contra exposição de arquivos `Option C` ou células `< 5`.
- **Decisão:** Estruturar pipelines declarativos (desenhados para `GitHub Actions`, mantendo scripts CLI executáveis localmente para independência de runner) que executam `pytest`, verificação de allowlist `Option C`, Portão SDC, validação de schema JSON, build estático e auditoria `WCAG` antes de qualquer deploy.
- **Alternativas rejeitadas:** Execução apenas manual em máquina local (propensa a erro humano); servidor Jenkins dedicado (manutenção desnecessária).
- **Justificativa:** Garante que nenhum PR ou tag publique dados sem passar no mesmo conjunto de invariantes em ambiente limpo.
- **Riscos:** Dependência de minutos de runner gratuito caso testes reidratem arquivos pesados no CI — mitigado rodando CI principal em modo clone limpo (`73` artefatos versionados).
- **Condições para revisão:** Migração do repositório Git para plataforma institucional interna (`GitLab CI` / *self-hosted runner*).

### `ADR-010`: Hospedagem e Publicação Web — CDN Estática HTTPS Portátil
- **Status:** Proposta (`Documentado`).
- **Contexto:** O artefato Web final é composto apenas de arquivos estáticos (`HTML/JS/CSS` + `JSON/TopoJSON` `< 2 MB` totais).
- **Decisão:** Publicar como pacote estático imutável sobre HTTPS/CDN com cabeçalhos de segurança (`CSP`, `HSTS`, `nosniff`), compatível com qualquer provedor estático ou servidor institucional (`Nginx`/CDN pública) sem acoplamento proprietário.
- **Alternativas rejeitadas:** VPS gerenciada manualmente; PaaS de contêineres com banco gerenciado.
- **Justificativa:** Custo próximo de zero, alta resiliência, rollback instantâneo e zero manutenção de sistema operacional em nuvem.
- **Riscos:** Limitações de tamanho máximo de arquivo em provedores estáticos caso o catálogo cresça muito além de `100 MB`.
- **Condições para revisão:** Ativação da `API Read-Only FastAPI` na Fase 2/3 (`ADR-002`), que exigirá hospedagem stateless para o serviço Python.
