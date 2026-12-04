# Arquitetura Técnica de Referência — IARA Data Hub (PD-04)

> **Classificação Epistêmica ([AGENTS.md](../../AGENTS.md)):** Este documento é **`Documentado`** (especificação arquitetural para orientar a construção futura). O núcleo local existente `iara-hub` (`projects/kw-07/`) e as bases/controles `KW-08.6` são **`Validado`** em seu escopo atual; a futura camada Web pública e o pipeline de empacotamento automatizado permanecem **`Documentado`** até implementação e validação programática.

---

## 1. Visão Arquitetural e Princípios Fundamentais

O **IARA Data Hub — Água, Saneamento & Saúde na Amazônia** adota uma **arquitetura híbrida desacoplada (*Local-First Analytics + Public Immutable Release Bundle*)** desenhada para conciliar cinco restrições inegociáveis herdadas de `KW-04..KW-08.6` e `PD-01..PD-03`:

1. **Fronteira estrita de privacidade e `Option C` (`KW-08.5`/`08.6`):** os `34` arquivos locais/pesados (`.dbc` DATASUS, CSVs individuais `SIH-RD`, CSVs horários `INMET` e tabelas com células `< 5`) **nunca saem do ambiente local** nem entram no build Web.
2. **Separação Cálculo ≠ Apresentação ≠ Interpretação:** nenhum cálculo epidemiológico ou estatístico pesado ocorre no navegador do usuário; a camada Web renderiza snapshots pré-calculados, auditados e carimbados com a Ficha Universal de `11` campos (`RF-TR-01..11`).
3. **Baixo consumo de recursos (`ADR-0001`):** ambiente local opera dentro da restrição histórica de RAM (`~1,5–1,8 GiB` livres) via processamento colunar/embutido em lote (`Python 3.11+` + `DuckDB`/`Parquet`), evitando servidores pesados permanentes.
4. **Honestidade epistêmica por design (`RUI-01..08`):** ausência de dado (`EST-04..09`), zero observado real (`EST-03`), ano parcial (`2026*`, `EST-06`) e supressão estatística (`SDC k >= 5`, `EST-10`) são campos tipados de primeira classe nos contratos de dados, nunca valores omitidos ou interpolados silenciosamente.
5. **Paridade offline e pública:** o mesmo pacote público versionado (`< 1 MB` no recorte RMB atual) alimenta o portal Web estático (com evolução opcional para API *read-only* na Fase 2/3) e a verificação determinística no laboratório local.

---

## 2. Arquitetura Lógica em Seis Camadas

| Camada | Nome Lógico | Responsabilidades Principais | Limites Estritos |
| :---: | :--- | :--- | :--- |
| **L1** | **Fontes Oficiais Externas** | Proveniência primária (`IBGE SIDRA/Estimativas`, `SNSA SNIS/SINISA/GM`, `DATASUS SIH-RD/TabNet`, `INMET A201/A202`, `ANS`; `ANA/SNIRH` marcada indisponível `HTTP 401/404/500`). | Somente leitura sob modo controlado (`--allow-network` explícito); zero dependência em tempo real da UI Web. |
| **L2** | **Ingestão, Decodificação & Manifesto Local** | Aquisição declarativa (`collect_*.py`), decodificação `.dbc` (`dbc_explode.c`), checagem `SHA-256` e classificação `Option C` (`git_tracked: true/false`). | Roda exclusivamente no **Ambiente Local**; dados brutos pesados nunca vão para o repositório Git ou CDN Web. |
| **L3** | **Armazenamento & Harmonização Analítica** | Padronização de chaves (`cod_ibge_7`/`6`, `7 vs 8`), painéis (`v2 8×10`, `640` long / `80×31` wide), regimes `SNIS` vs `SINISA`, séries `DT_INTER` e análises explicativas `NB2`/`LOO` (`DuckDB`/`Parquet`/`pandas`/`statsmodels`). | Proibido interpolar `IBGE 2023`, emendar `IN056 -> IES0001`, extrapolar `INMET` para `6/8` mun. ou treinar modelos preditivos. |
| **L4** | **Validação Científica & Portão SDC** | Suítes `pytest` (`KW-04/05/07/08`), verificação de invariantes (`0` real vs nulo), supressão primária/complementar (`k >= 5`), auditoria cruzada anti-reconstrução (`KW-08.6`) e bloqueio de `LOCAL_ONLY_EXCLUSIONS`. | Falha em qualquer regra aborta o pipeline (*fail-closed*) e impede geração de release Web. |
| **L5** | **Contratos & Empacotamento de Release** | Geração do **Public Release Bundle** versionado (`JSON/CSV/TopoJSON` + `manifest-public.json` `SHA-256` + Ficha `11` campos embutida); na Fase 2/3, exposição equivalente por API `FastAPI` *read-only*. | Somente payloads aprovados na `L4`; imutável após assinatura por versão. |
| **L6** | **Apresentação Híbrida (`Web + Lab Local`)** | Aplicação Web pública (`TypeScript + React + Vite`, `Apache ECharts SVG/Decal`, `TopoJSON`, `COMP-01..18`, modos `Editorial Guiada` e `Analítica Completa`) + CLI/painel local `iara-hub`. | Zero lógica de modelo estatístico no cliente; zero exposição de dados não sanitizados. |

---

## 3. Arquitetura Física e Fluxo Ponta a Ponta

A arquitetura física divide-se em três planos isolados descritos em detalhe em [hybrid-deployment-architecture.md](hybrid-deployment-architecture.md) e ilustrados em [architecture-diagrams.md](architecture-diagrams.md):

1. **Plano Local (`Estação/Laboratório IARA`):** executa o `iara-hub` (`Python >= 3.11`, ambientes `uv`), armazena os `34` arquivos locais `Option C` (`72,26 MB`), realiza decodificação/modelagem e gera apenas artefatos agregados públicos rastreáveis (`73` versionados `~14,6 MB`, sendo `< 1 MB` em `data/kw-08/processed/`).
2. **Plano CI/CD (`Esteira Automatizada`):** sobre clone limpo (sem os `34` arquivos `Option C`), executa `pytest`, validação de contratos JSON, Portão SDC automatizado, build estático Web e auditoria de acessibilidade antes de promover a publicação.
3. **Plano Web Público (`CDN Estática HTTPS`):** serve o bundle Web (`HTML/JS/CSS` + `TopoJSON` `< 50 KB` + `data/v1/{version}/*.json`) em cache imutável. **Não há servidor de banco ativo nem túnel de rede para o ambiente local no MVP.**

### 3.1 Fluxo completo de dados (`Fontes → Interface`)
`Fontes Oficiais` → **(1) Ingestão Offline-First Local** (`--allow-network`, SHA-256 bruto) → **(2) Armazenamento `Option C`** (`Parquet`/CSV local protegido no `.gitignore`) → **(3) Transformação & Modelagem Explicativa** (`iara_panel_v2`, matrizes `M2`/`M6`, pontes `SIH`) → **(4) Validação & Portão SDC** (`k >= 5` + supressão complementar + auditoria cruzada + bloqueio `LOCAL_ONLY`) → **(5) Public Release Bundle** (`JSON` com `data` + `metadata_11_fields` + `state_flags`) → **(6) Build & CDN HTTPS** → **(7) Interface Dual (`M1..M8`)** respeitando `EST-01..10`.

---

## 4. Responsabilidades, Dependências e Pontos de Falha

| Componente | Responsabilidade Central | Dependências Críticas | Pontos de Falha & Estratégia de Recuperação |
| :--- | :--- | :--- | :--- |
| **Coletores Oficiais (`collect_*.py`)** | Baixar/extrair bases com log e hash | `FTP DATASUS`, `INMET`, `SIDRA`, `SNSA` | **Falha externa (`ANA HTTP 401/404/500`, timeout):** registro formal em `*_probe.json`, modo `offline` por padrão com reidratação determinística via `metadata-manifest.json`. |
| **Orquestrador `iara-hub` (`projects/kw-07`)** | Executar estágios sequenciais com snapshot em memória e `pipeline.toml` | `Python 3.11+`, `.venv` `kw-04`/`kw-05` | **Erro em subprocesso:** rollback em bloco `finally` para arquivos históricos; **limite declarado contra `SIGKILL`:** recuperação oficial via `git checkout -- <caminho>` e conferência `SHA-256` ([projects/kw-07/README.md](../../projects/kw-07/README.md)). |
| **Portão SDC & Auditoria (`sdc_gate`)** | Garantir `k >= 5`, zero vazamento cruzado e zero arquivo `Option C` | `disclosure_control_log.json`, lista `LOCAL_ONLY_EXCLUSIONS` | **Detecção de risco `< 5` ou arquivo local:** aborta build e publicação (*fail-closed*); exige correção e novo hash de auditoria. |
| **Public Release Bundle & CDN** | Entregar contratos `JSON/TopoJSON` imutáveis por versão | `CI/CD` aprovado + `CDN HTTPS` | **Erro de deploy ou regressão UI:** rollback instantâneo apontando manifesto `latest-release.json` para o hash da versão anterior íntegra (cache imutável preservado). |
| **Aplicação Web Dual (`COMP-01..18`)** | Renderizar os `8` módulos preservando guardrails e acessibilidade `WCAG AA` | Bundle JSON válido + `TopoJSON` IBGE | **Falha de rede/corrupção no cliente (`EST-02`):** exibição clara sem confundir com lacuna científica (`EST-04..09`), opção de recarregar e consulta ao manifesto `M7`. |

---

## 5. Tradução Técnica da Experiência e Apresentação (Frente F)

As diretrizes de [visual-direction.md](../ux-ui/visual-direction.md), [design-system-v1.md](../ux-ui/design-system-v1.md), [interaction-and-state-model.md](../ux-ui/interaction-and-state-model.md) e [accessibility-and-responsive-guidelines.md](../ux-ui/accessibility-and-responsive-guidelines.md) traduzem-se nos seguintes requisitos técnicos vinculantes de engenharia frontend:

1. **Estado Global Sincronizado (`ContextStore` + Query String):** mantém `territorio` (`cod_ibge_7` ou `RMB`), `modo` (`editorial` | `analitico`) e `origem_retorno` (`COMP-18`) sincronizados na URL compartilhável (`navigation-model.md`).
2. **Motor de Renderização Dual (`Editorial Guiada` vs `Analítica Completa`):** controla densidade visual, visibilidade do quadro `"O que mostra / O que não afirma"` (`COMP-10`) e expansão inicial de tabelas, consumindo o **mesmo objeto de dados e os mesmos guardrails**.
3. **Tokens Semânticos CSS & Contraste `WCAG 2.1 AA`:** tokens v1 convertidos em variáveis CSS tipadas (`color.*`, `typography.*`, `space.*`), `tabular-nums` obrigatório em tabelas/KPIs e padrões SVG/hachuras (`decal`) em todo elemento com restrição/ausência (nunca apenas cor).
4. **Acessibilidade Estrutural Obrigatória:** todo gráfico (`Apache ECharts` em modo **SVG** com módulo `aria`) e todo mapa (`TopoJSON`) gera automaticamente tabela HTML semântica (`scope="col"/"row"`, `COMP-11`) acessível via botão irmão `"Ver tabela acessível"` (`HEUR-09`), além de gestão de foco na abertura/fechamento de `COMP-04` (Ficha `11` campos) e `COMP-07` (Glossário).
5. **Renderização Tipada de Estados (`EST-01..10`):** os envelopes de dados carregam `state_flags` explícitas para que nenhum componente renderize `null` como `0` nem converta `EST-04/05/07/09/10` em erro genérico de rede (`EST-02`).
6. **Responsividade em 4 Breakpoints:** `>= 1280px`, `1024–1279px`, `768–1023px` e `< 768px`, fixando `COMP-02` e `COMP-03` sempre visíveis no mobile (`HEUR-02`), usando `COMP-17` consolidado (`HEUR-01`) e convertendo tabelas amplas de `M2`/`M3`/`M6` em cartões empilhados no mobile (`HEUR-10`).
