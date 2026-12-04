# Roadmap Técnico e Plano de Implementação — IARA Data Hub (PD-04)

> **Governança (PD-04 §3-H):** Separa explicitamente as **`7` fases técnicas de construção** e define o **Menor Incremento Vertical (MVS — *Minimum Vertical Slice*)** capaz de demonstrar valor real ponta a ponta mantendo integridade científica, acessibilidade e controle `SDC k >= 5`. Classificação epistêmica deste plano: **`Documentado`**.

---

## 1. Menor Incremento Vertical (MVS — *Minimum Vertical Slice*)

Antes de construir todos os `8` módulos simultaneamente, o **MVS** prova toda a cadeia arquitetural de ponta a ponta com esforço mínimo e valor imediato para o público misto e para os testes de conceito:

- **Fluxo completo do MVS:** `iara-hub` Local (`Portão SDC` + `Release Bundle Builder`) → `CI/CD` (`pytest` + JSON Schema + allowlist `Option C`) → **Camada Web (`Shell COMP-01/02/03/04/17/18`)** servindo **`M1` Visão Geral (`PROTO-M1`)** + **`M2` Inteligência Territorial (`PROTO-M2`, `Cenários A–D` + `TopoJSON` `8` mun.)** + **`M7` Aba de Cobertura, Ausências & SDC (`PROTO-M7`)**, consumindo dados reais públicos da `KW-08.6`.
- **Por que esse é o menor recorte válido:**
  1. Valida o **Portão SDC** e o **Bundle Imutável `SHA-256`** em ambiente real;
  2. Entrega a triangulação completa (`Território M2` ↔ `Panorama M1` ↔ `Auditoria & Transparência M7 + COMP-04`);
  3. Habilita imediatamente execução dos testes reais **`TESTE-01`** e **`TESTE-03`** de [concept-validation-kit.md](../ux-ui/concept-validation-kit.md) em protótipo funcional alimentado por dados verdadeiros.

---

## 2. Roadmap Técnico em Sete Fases Separadas

### Fase 1 — Fundação Técnica
- **Objetivo:** Preparar workspaces de contratos e estrutura modular do pacote sem quebrar `KW-04..KW-08`.
- **Dependências:** Aprovação formal da arquitetura `PD-04` (`ADR-001..010`).
- **Entregáveis:** Diretórios `apps/iara-contracts/` (JSON Schemas de `transparency_card`, `state_flags` e `M1..M8`), `apps/web/` (esqueleto `TypeScript + React + Vite` com tokens v1) e submódulo `release/` em `projects/kw-07/`.
- **Critérios de aceite:** Contratos JSON validam `100%` dos payloads de exemplo da `KW-08.6`; suítes existentes (`KW-04`, `KW-05`, `KW-07`, `KW-08`) permanecem passando sem regressão.
- **Riscos:** Desvio acidental em diretórios históricos `KW-01..KW-08`.
- **Complexidade estimada:** **Baixa–Média** (estrutura bem especificada em `PD-03`/`PD-04`).
- **Critério de conclusão:** *Lint*, typecheck e suítes históricas `100%` verdes em repositório local.

### Fase 2 — Infraestrutura e Automação (CI/CD + Portão SDC)
- **Objetivo:** Automatizar verificação em clone limpo, Portão SDC *fail-closed* e build/deploy de staging.
- **Dependências:** Fase 1 concluída.
- **Entregáveis:** Workflows `ci-verify.yml` e `release-publish.yml`, script automatizado `sdc_gate` (primária `k >= 5` + complementar + cruzamento `% × denom.` + allowlist `Option C`), configuração de cabeçalhos HTTP (`CSP`/`HSTS`).
- **Critérios de aceite:** Injeção simulada de arquivo `Option C` ou célula `< 5` reconstruível em teste falha o pipeline obrigatoriamente; deploy automático funcional em Staging HTTPS.
- **Riscos:** Divergência entre execução local e runner CI (ex.: caminhos relativos ou ausência de `Option C` no clone limpo).
- **Complexidade estimada:** **Média** (exige rigor na auditoria cruzada automatizada).
- **Critério de conclusão:** Pipeline rodando integralmente em clone limpo com `0` avisos de segurança/privacidade.

### Fase 3 — Camada de Dados e Serviços (`Release Bundle` + `TopoJSON`)
- **Objetivo:** Materializar o construtor determinístico do **Public Release Bundle** (`< 1 MB`) a partir dos artefatos validados `KW-08.6` (e preparado para futura evolução `FastAPI` na Fase 2/3 de dados).
- **Dependências:** Fase 1 (contratos) e Fase 2 (Portão SDC).
- **Entregáveis:** Comando `iara-hub build-release`, geração determinística de `overview.json`, `territorial-scenarios.json`, `health-*.json`, `sanitation-*.json`, `climate-*.json`, `lab-*.json`, `quality-*.json`, `methods-*.json`, `rmb-8mun.topojson` (`< 50 KB`) e `public-manifest.json` (`SHA-256`).
- **Critérios de aceite:** Duas execuções consecutivas produzem exatamente os mesmos hashes `SHA-256`; zeros reais (`21` + `46`/`59`) e ausências (`IBGE 2023`, `3` `GM 2024`, `ANA`) preservados sem coerção.
- **Riscos:** Divergência numérica ou arredondamento divergente entre CSVs históricos e JSONs de contrato.
- **Complexidade estimada:** **Média** (conversão tipada e rastreável de múltiplas tabelas).
- **Critério de conclusão:** `100%` dos JSONs aprovados simultaneamente por `JSON Schema` e `SDC Gate`.

### Fase 4 — Componentes Visuais (`Design System v1`: `COMP-01..18` + `EST-01..10`)
- **Objetivo:** Construir a biblioteca interna de componentes reutilizáveis acessíveis (`WCAG 2.1 AA`), gráficos `Apache ECharts` SVG/Decal, mapas `TopoJSON` e Ficha `11` campos.
- **Dependências:** Fase 1 (tokens) e Fase 3 (contratos mockados/reais).
- **Entregáveis:** Biblioteca de UI contendo `COMP-01..18`, wrappers `ECharts` SVG + hachuras + botão `"Ver tabela acessível"`, renderizador tipado dos estados `EST-01..10` e suporte completo a `Editorial Guiada / Analítica Completa`.
- **Critérios de aceite:** Contraste `>= 4,5:1` / `>= 3,0:1` validado; navegação integral por teclado (`COMP-04` e `COMP-07` com foco restaurado); codificação não cromática em `2026*` e ausências.
- **Riscos:** Uso inadvertido de Canvas em vez de SVG ou perda de legibilidade tabular no mobile `< 768px`.
- **Complexidade estimada:** **Média–Alta** (acessibilidade estrita de gráficos, mapas hachurados e responsividade mobile).
- **Critério de conclusão:** Suíte automatizada de acessibilidade (`axe`) e testes unitários de componentes `100%` aprovados.

### Fase 5 — Implementação dos Oito Módulos (`MVS` → `Setoriais` → `Científico/Métodos`)
- **Objetivo:** Construir as `8` rotas/módulos integrados com persistência de contexto territorial e modo dual.
- **Ordem incremental obrigatória dentro da Fase 5:**
  - *Onda 5A (MVS):* `M1` Visão Geral + `M2` Inteligência Territorial + núcleo de `M7` Dados & Qualidade.
  - *Onda 5B (Domínios Setoriais):* `M3` Saúde (`RES x MOV`, `SDC`, `2026*`) + `M4` Saneamento (`3` camadas + `GM 2024`) + `M5` Clima (`A201`/`A202`, `6/8` hachurados, `ANA` omitida).
  - *Onda 5C (Rigor & Síntese):* `M6` Laboratório Científico (`4` lags juntos, `72 NB2`, `Cook D`, `LOO`) + `M8` Evidências & Métodos (`4` desenhos, matriz separada, glossário e gerador de citação) + conclusão integral de `M7`.
- **Dependências:** Fases 3 e 4 concluídas.
- **Entregáveis:** `8` módulos integrados com rotas compartilháveis, `COMP-17` e `COMP-18` funcionais.
- **Critérios de aceite:** Todos os `16` walkthroughs `JTBD-01..16` reproduzíveis no navegador com os valores exatos da `KW-08.6`.
- **Riscos:** Desalinhamento de microcopy ou regras científicas (`RUI-01..08`) ao conectar componentes.
- **Complexidade estimada:** **Alta** (regras científicas ricas em `M2`, `M3` e `M6`).
- **Critério de conclusão:** Todos os `8` módulos operacionais em Staging consumindo o Release Bundle real.

### Fase 6 — Segurança, Privacidade e Publicação Web
- **Objetivo:** Executar *hardening* HTTP, auditoria final anti-reconstrução `SDC` e promover a primeira release de produção imutável.
- **Dependências:** Fase 5 concluída em Staging.
- **Entregáveis:** Política `CSP`/`HSTS` aplicada na CDN, inspeção manual e automática de zero arquivos `Option C` no pacote publicado, guia operacional de rollback e publicação de `v1.0` em Produção CDN (somente após autorização).
- **Critérios de aceite:** Zero alertas de `CSP`/Vazamento; relatório público de `disclosure_control_log.json` idêntico ao servido em `/data/v1/`.
- **Riscos:** Configuração incorreta de cache CDN (`latest-release.json` com cache longo demais impedindo rollback).
- **Complexidade estimada:** **Baixa–Média**.
- **Critério de conclusão:** Verificação de segurança e integridade `SHA-256` aprovada em ambiente público controlado.

### Fase 7 — Homologação, Acessibilidade e Validação Empírica com Usuários Reais
- **Objetivo:** Validar empiricamente as hipóteses `HIP-01..10` com representantes reais (`ARQ-01..04`), auditar `WCAG 2.1 AA` manual e aprovar direção visual definitiva.
- **Dependências:** MVS (Fase 5A) para piloto antecipado ou Fase 6 (Staging) para homologação integral + autorização de recrutamento (`OPEN-PD03-02`).
- **Entregáveis:** Relatório empírico real promovendo hipóteses em `ux-validation-results.md`, backlog de ajustes UX/visual pós-campo e aprovação formal de identidade visual definitiva.
- **Critérios de aceite:** Metas do `concept-validation-kit.md` atingidas (`>= 75%`–`80%` `Pass` por tarefa; taxa de erro crítico `RUI <= 25%`; zero falhas bloqueantes `WCAG AA`).
- **Riscos:** Refutação de alguma premissa visual (ex.: necessidade de ajuste na densidade de `COMP-04` ou `M6`), exigindo iteração pontual na Fase 4/5.
- **Complexidade estimada:** **Média** (coordenação com participantes reais e síntese rigorosa).
- **Critério de conclusão:** Aprovação final de produto e abertura segura da evolução pós-MVP (safras `SIH 2026` fechadas, eventual `FastAPI` Fase 2).
