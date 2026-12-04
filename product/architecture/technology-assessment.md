# Avaliação Comparativa e Seleção Tecnológica — IARA Data Hub (PD-04)

> **Governança (PD-04 §2.5 e §3-B):** Nenhuma tecnologia é selecionada por popularidade. Cada domínio avalia **pelo menos três alternativas tecnicamente relevantes** segundo **nove critérios objetivos** em escala `1` (muito baixo/desfavorável) a `5` (excelente/muito favorável), refletindo as restrições reais do laboratório (`~1,5–1,8 GiB` RAM livre local, payload público `< 1 MB`, modo híbrido Local + Web, `WCAG 2.1 AA`, zero dependência de servidor pesado no MVP). Classificação: **`Documentado`**.

---

## 1. Critérios Objetivos de Avaliação (9 Dimensões)

1. **`C1` Adequação aos requisitos:** suporte a camada dual, estados `EST-01..10`, `SDC`, `WCAG 2.1 AA`, Ficha `11` campos.
2. **`C2` Maturidade e manutenção:** estabilidade do ecossistema e longevidade sem reescritas frequentes.
3. **`C3` Custo operacional:** custo zero ou mínimo no MVP (sem servidor de BD/container obrigatório na Web).
4. **`C4` Curva de aprendizado:** aderência às competências já existentes no laboratório (`Python` + stack Web padrão).
5. **`C5` Desempenho:** tempo de resposta, consumo de RAM local e carregamento em rede modesta amazônica.
6. **`C6` Segurança:** menor superfície de ataque, compatibilidade com `CSP` estrita e isolamento `Option C`.
7. **`C7` Portabilidade:** execução offline, deploy sem vendor lock-in e reprodutibilidade em clone limpo.
8. **`C8` Complexidade operacional:** simplicidade de CI/CD, backups, monitoramento e rollbacks.
9. **`C9` Compatibilidade híbrida:** simetria e paridade semântica entre `iara-hub` local e Web pública.

---

## 2. Matrizes Comparativas por Camada

### 2.1 Frontend e Interface Web (`ADR-004`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total (`45`) | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **TypeScript + React + Vite (Static SPA)** | `5` | `5` | `5` | `4` | `5` | `5` | `5` | `5` | `5` | **`44`** | Estado compartilhado fluido entre `M1..M8` (`COMP-02/03/04/18`), `WCAG` forte e build 100% estático portátil |
| **Astro + Islands (JS parcial)** | `4` | `4` | `5` | `4` | `5` | `5` | `5` | `4` | `4` | `40` | Excelente para conteúdo editorial estático, mas exige orquestração extra para estado cruzado intenso (`M2`/`M6`/`M7`) |
| **Next.js (SSR / Full-Stack Node)** | `5` | `5` | `3` | `4` | `4` | `4` | `3` | `2` | `3` | `33` | Introduz runtime Node desnecessário para dados estáticos `< 1 MB`, aumentando custo e superfície operacional |
| **Streamlit / Dash (Python UI)** | `2` | `4` | `2` | `5` | `2` | `3` | `3` | `2` | `4` | `27` | Exige servidor Python ativo Web, controle limitado de `WCAG 2.1 AA`, responsividade mobile e layout customizado `COMP-04/17/18` |

### 2.2 Visualização Científica (`ADR-005`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Apache ECharts (SVG + `decal` + `aria`)** | `5` | `5` | `5` | `4` | `5` | `5` | `5` | `5` | `5` | **`44`** | Hachuras `decal` nativas (`2026*`, ausências), `connectNulls: false` (`IBGE 2023`, `SNIS\|SINISA`), barras `IC95%` (`custom`), módulo `aria` |
| **Vega-Lite (Gramática declarativa JSON)** | `4` | `4` | `5` | `4` | `4` | `5` | `5` | `4` | `5` | `40` | Muito boa reprodutibilidade declarativa, mas customização de hachuras acessíveis combinadas + interações `M6` complexas é mais rígida |
| **D3.js bruto (SVG customizado)** | `5` | `5` | `5` | `2` | `5` | `5` | `5` | `2` | `4` | `38` | Máxima flexibilidade, porém eleva muito custo de construção/manutenção e risco de regressão `WCAG` |
| **Plotly.js** | `4` | `4` | `5` | `4` | `3` | `4` | `4` | `4` | `4` | `36` | Bundle pesado para mobile/conexões lentas e menor controle fino de acessibilidade tabular/hachuras |

### 2.3 Backend e Camada de Serviços / API (`ADR-002`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Static Contract Bundle (MVP) + FastAPI Read-Only (Fase 2/3)** | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | **`45`** | Payload atual `< 1 MB`, cadência mensal/anual, zero servidor no MVP e migração transparente para `FastAPI` quando escala exigir |
| **FastAPI + DuckDB Read-Only desde o Dia 1** | `5` | `5` | `3` | `5` | `4` | `4` | `4` | `3` | `4` | `37` | Tecnicamente sólida, porém superdimensionada para `8` municípios e `< 1 MB` no MVP |
| **Django / Node + PostgreSQL REST/GraphQL** | `4` | `5` | `2` | `3` | `4` | `3` | `3` | `2` | `3` | `29` | Complexidade operacional e custo injustificados para dados públicos somente leitura de baixa frequência |

### 2.4 Banco de Dados e Armazenamento Analítico (`ADR-003`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **DuckDB (in-process) + Parquet (Local) & JSON/CSV Assinados (Web)** | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | **`45`** | Zero daemon de banco (respeita `1,5–1,8 GiB` RAM), SQL analítico rápido sobre `.dbc`/INMET locais e portabilidade absoluta |
| **PostgreSQL + PostGIS** | `5` | `5` | `2` | `4` | `4` | `4` | `3` | `2` | `3` | `32` | Excelente para multiusuário transacional/espacial pesado; reservado apenas se a Fase 3 tiver escrita concorrente ou joins espaciais estaduais |
| **SQLite + SpatiaLite** | `4` | `5` | `5` | `4` | `4` | `5` | `5` | `4` | `4` | `40` | Leve, mas `Parquet` + `DuckDB` tem melhor desempenho vetorial e compatibilidade direta com `pandas`/`Arrow` |

### 2.5 Processamento e Transformação de Dados (`ADR-007`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Python 3.11+ (`uv`) / Evolução Modular `iara-hub`** | `5` | `5` | `5` | `5` | `4` | `5` | `5` | `5` | `5` | **`44`** | Aproveita 100% do pipeline validado (`KW-04..08`), `dbc_explode.c`, `statsmodels` (`NB2-HAC`) e `pytest` |
| **dbt Core + Cloud Data Warehouse** | `2` | `4` | `2` | `3` | `4` | `2` | `2` | `2` | `1` | `22` | Quebra o princípio Local-First ao exigir Warehouse externo e não executa decodificação `.dbc` nem `NB2`/`GLSAR` |
| **Apache Spark + Airflow** | `2` | `4` | `1` | `2` | `2` | `3` | `2` | `1` | `2` | `19` | Inviável para a restrição de RAM (`1,5–1,8 GiB`) e desproporcional ao volume da RMB |

### 2.6 Geoprocessamento e Visualização Territorial (`ADR-006`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GeoPandas local → `TopoJSON` (`< 50 KB`) + SVG/ECharts Geo** | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | **`45`** | Zero dependência de tiles externos, funcionamento offline 100%, hachuras nítidas e tabela acessível sincronizada |
| **Leaflet + Tiles Externos (OSM)** | `3` | `5` | `4` | `4` | `4` | `4` | `3` | `4` | `3` | `34` | Depende de servidor de tiles de terceiros (quebra offline/CSP rígida) e agrega ruído de mapa de ruas para `8` polígonos municipais |
| **MapLibre GL + TileServer / PostGIS** | `5` | `4` | `2` | `2` | `4` | `4` | `3` | `2` | `3` | `29` | Excelente para milhares de setores censitários/bairros na Fase 3, mas excessivo para `8` municípios no MVP |

### 2.7 Autenticação e Autorização (`ADR-008`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Web Pública Sem Login (`SDC k >= 5`) + RBAC Git/CI para `ARQ-05`** | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | `5` | **`45`** | Acesso imediato a `ARQ-01..04`, zero armazenamento de PII de usuários, controle rigoroso de publicação na branch protegida |
| **OAuth2 / OIDC para Usuários da Web Pública** | `2` | `5` | `3` | `3` | `4` | `4` | `3` | `2` | `3` | `29` | Cria barreira desnecessária para sociedade civil, educadores e gestores consultarem dados públicos agregados |
| **Portal Autenticado Servindo Dados Não Suprimidos na Web** | `1` | `3` | `2` | `2` | `3` | `1` | `2` | `1` | `1` | `16` | Viola `DEC-PD01-08` e amplia criticamente o risco `SDC` / `Option C` ao expor microdados hospitalares fora do ambiente local |

### 2.8 CI/CD, Qualidade e Hospedagem Web (`ADR-009` e `ADR-010`)
| Alternativa | `C1` | `C2` | `C3` | `C4` | `C5` | `C6` | `C7` | `C8` | `C9` | Total | Síntese |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GitHub Actions + Hospedagem Estática HTTPS/CDN Portátil** | `5` | `5` | `5` | `4` | `5` | `5` | `5` | `5` | `5` | **`44`** | Automação declarativa em clone limpo, integração nativa do Portão SDC no PR/release e artefato `dist/` portátil sem lock-in de nuvem |
| **GitLab CI + Container PaaS** | `4` | `5` | `3` | `4` | `4` | `4` | `4` | `3` | `4` | `35` | Sólida, porém manter container gerenciado para servir `< 1 MB` estático gera custo e operação extra |
| **Build Manual Local + VPS Auto-Gerenciada** | `3` | `3` | `3` | `4` | `4` | `2` | `3` | `2` | `3` | `27` | Risco de erro humano sem portão CI automatizado e carga de manutenção de sistema operacional/TLS em VPS |
