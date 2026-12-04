# Arquitetura UX/UI do IARA Data Hub — PD-02

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este documento traduz a definição de produto da **PD-01** em uma arquitetura de experiência independente de tecnologia (sem seleção de frameworks, bancos de dados ou provedores). Premissas sobre compreensão e usabilidade pelos usuários permanecem classificadas como **`Hipótese — a validar via Concept Validation Kit`** ([concept-validation-kit.md](concept-validation-kit.md)).

---

## 1. Consolidação Formal da Linha de Base do Produto

A arquitetura UX/UI da **PD-02** preserva integralmente todas as decisões já estabelecidas na **PD-01** e na fundação científica **KW-01 a KW-08.7**:

| Pilar Consolidado | Definição de Linha de Base | Proveniência Principal |
| :--- | :--- | :--- |
| **Público Misto Inegociável** | Atende simultaneamente os `4` públicos primários (`ARQ-01` Pesquisador, `ARQ-02` Gestor Público, `ARQ-03` Estudante/Educador, `ARQ-04` Sociedade/Jornalismo) + `ARQ-05` Curador/Operador. **É proibido estreitar o produto exclusivamente para pesquisadores ou gestores.** | [user-segments-and-archetypes.md](../discovery/user-segments-and-archetypes.md) |
| **Implantação Híbrida** | **Laboratório Local (`iara-hub` + `Option C`)** executa pipelines, manifestos `SHA-256` e microdados locais; **Camada Web Pública** entrega exploração interativa estritamente sobre agregados públicos `SDC k >= 5` (`kw08_5_*_public.*`). | [product-discovery-charter.md](../discovery/product-discovery-charter.md), [kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md) |
| **Identidade do Produto** | **Científica, tecnológica e editorial** — une auditabilidade estatística e clareza jornalística/didática sem sensacionalismo nem caixa-preta. | [product-discovery-charter.md](../discovery/product-discovery-charter.md) |
| **Oito Módulos + Transversal** | `M1` Visão Geral, `M2` Inteligência Territorial, `M3` Saúde, `M4` Saneamento, `M5` Clima, `M6` Laboratório Científico, `M7` Dados & Qualidade, `M8` Evidências & Métodos + Capacidades Transversais (`Adm/Operação` e `Transparência 11 campos`). | [functional-requirements.md](../discovery/functional-requirements.md) |
| **Transparência Metodológica Transversal** | Todo resultado exibido permite compreender, quando aplicável: `Fonte`, `Período`, `Território`, `Unidade`, `Denominador`, `Fórmula`, `Cobertura`, `Dados ausentes`, `Transformações`, `Versão` e `Limitações` (`RF-TR-01..11`). | [functional-requirements.md](../discovery/functional-requirements.md) |
| **Experiência Dual Integrada** | Modos **`Editorial Guiada`** e **`Analítica Completa`** compartilham a mesma rota, os mesmos números e os mesmos guardrails científicos, variando apenas a densidade progressiva e o resumo interpretativo. | [information-architecture.md](../discovery/information-architecture.md), [product-discovery-decisions.md](../discovery/product-discovery-decisions.md) (`DEC-PD01-06`) |

### 1.1 Registro de Proveniência e Lacuna Documental
Conforme verificado na abertura da PD-01 ([product-discovery-charter.md](../discovery/product-discovery-charter.md), §3.2) e mantido na PD-02:
- **Fato documentado:** os documentos históricos `Product Brief v1.0` e `Plano Diretor UX/UI Engineering` **não existem** no workspace `Antigravity-Knowledge-Lab`.
- **Decisão operacional (`DEC-PD01-01`):** a linha de base formal da PD-02 utiliza exclusivamente os `12` artefatos da `PD-01` e as evidências científicas/técnicas `KW-01..KW-08.7`, mantendo a lacuna registrada para eventual reconciliação futura pelo proprietário do produto (`OPEN-01` / `OPEN-UX-01`).

---

## 2. Arquitetura da Experiência em Três Pilares (Triangulação)

A experiência do usuário nunca permite consumir um indicador isolado do seu contexto territorial ou metodológico. Toda interface organiza-se por **triangulação obrigatória**:

```mermaid
flowchart TD
    Base["Linha de Base Hibrida IARA v2 (SDC k>=5 Web / Option C Local)"] --> Bar["Barra Global Persistente: Territorio RMB + Modo Dual (Editorial / Analitica) + Versao"]
    Bar --> P1["Pilar 1: Exploracao Territorial (M1 Visao Geral + M2 Inteligencia Territorial)"]
    Bar --> P2["Pilar 2: Investigacao Setorial e Cientifica (M3 Saude, M4 Saneamento, M5 Clima, M6 Lab Cientifico)"]
    Bar --> P3["Pilar 3: Transparencia de Evidencias (M7 Dados & Qualidade + M8 Evidencias & Metodos)"]

    P1 <-->|"Filtro municipal e fluxos RES x MOV"| P2
    P2 <-->|"Ficha 11 campos + Nivel Epistemico"| P3
    P3 <-->|"Explicacao de lacunas, SDC e nao-ranking"| P1
```

---

## 3. Experiência Dual: `Editorial Guiada` vs. `Analítica Completa`

Para atender o **público misto** sem criar dois sistemas desconexos nem diluir o rigor científico (`DEC-PD01-06`), todas as páginas operam sobre um **Alternador Global de Densidade (`COMP-03`)**:

| Dimensão | Modo `Editorial Guiada` | Modo `Analítica Completa` |
| :--- | :--- | :--- |
| **Públicos que mais se beneficiam (`Hipótese`)** | `ARQ-04` (Sociedade/Jornalismo), `ARQ-03` (Estudantes iniciantes), entrada executiva de `ARQ-02` (Gestores) | `ARQ-01` (Pesquisadores), técnicos de `ARQ-02`, educadores avançados (`ARQ-03`), `ARQ-05` |
| **Texto inicial do bloco** | Quadro **"O que os dados mostram"** vs **"O que não é possível afirmar"** em linguagem direta e siglas expandidas | Síntese técnica direta com estatísticas de ajuste (`IRR`, `IC95%`, `p_Holm`, `Cook D`, `Ljung-Box`) |
| **Tabelas e gráficos** | Cartões comparativos e visualizações com anotações diretas das quebras e avisos principais | Tabelas científicas completas com colunas de cobertura, `var/mean`, normalizações (`min-max`, `z-score`, `rank`) e todos os `4` lags simultâneos |
| **Ficha Universal (`11` campos)** | Exibe `4` campos essenciais visíveis (`Fonte`, `Período`, `Unidade`, `Limitações`) + botão "Ver ficha completa (`11` campos)" | Permite fixar a gaveta ou expandir todos os `11` campos e chaves `SHA-256` / comandos `iara-hub` lado a lado |
| **O que NUNCA muda entre modos** | Mesmos números, mesmos guardrails (`AIH != pessoa`, `2026* parcial`, `IES0001` jamais `0%`, sem ranking único, status `inconclusivo` em Belém e `SDC k >= 5`) | Idem — zero relaxamento científico em qualquer modo |

---

## 4. Hierarquia Visual e Anatomia Padrão das Telas (6 Zonas)

Independentemente do módulo (`M1..M8`), a hierarquia visual segue rigorosamente seis zonas ordenadas de leitura para reduzir atrito cognitivo e proteger contra leituras enviesadas (`RUI-01..08`):

1. **Zona 1 — Cabeçalho Global e Contexto Persistente (`COMP-01` + `COMP-02`):** navegação primária dos `8` módulos, seletor territorial RMB (`8` municípios + consolidado), alternador `Editorial Guiada / Analítica Completa`, acesso ao glossário e selo de versão/fronteira Web `SDC k >= 5`.
2. **Zona 2 — Cabeçalho de Módulo e Classificação Epistêmica:** título, pergunta central respondida pela tela, selo epistêmico (`Validado`, `Inconclusivo`, `Exercitado`, `Documentado`) e escopo temporal.
3. **Zona 3 — Controles Locais e Faixa de Alertas Epistêmicos Dinâmicos:** filtros específicos do módulo acoplados a banners de contexto (`2026* parcial`, `IBGE 2023 ausente`, `3 sem IES0001`, `6/8 sem INMET`, `ANA indisponível`). Alertas críticos precedem os números.
4. **Zona 4 — Área Editorial Dual e Visualização Principal:** síntese **"O que mostra / O que não prova"** seguida do mapa, gráfico comparativo ou matriz científica.
5. **Zona 5 — Evidência Tabular e Ficha Universal de Transparência (`COMP-04`):** tabela auditável equivalente ao gráfico + acesso em `1` clique aos `11` campos de transparência (`RF-TR-01..11`) e exportação com metadados embutidos.
6. **Zona 6 — Triangulação e Próximo Passo Investigativo:** links contextuais preservando filtros rumo aos módulos complementares (`M2`, `M3`, `M4`, `M5`, `M6`, `M7`, `M8`).

---

## 5. Arquitetura da Ficha Universal de Transparência (`11` Campos)

Em vez de relegar a metodologia a um PDF externo, a **Ficha Universal de Transparência (`COMP-04`)** funciona como componente transversal padrão em toda a interface:

- **Gatilho padronizado:** ícone + rótulo explícito **"Como este resultado foi produzido"** presente em todo cartão KPI, tabela, gráfico e mapa.
- **Camada 1 (Resumo imediato em `4` âncoras):** `Fonte`, `Período`, `Unidade`, `Limitações críticas` — suficiente para leitura rápida de `ARQ-02` e `ARQ-04` sem sair do contexto visual.
- **Camada 2 (Painel/Gaveta completa de `11` campos):** expande `Território`, `Denominador`, `Fórmula`, `Cobertura`, `Dados ausentes`, `Transformações` e `Versão` (`SHA-256` do artefato público no manifesto).
- **Ações na gaveta:** (a) abrir verbete correspondente no glossário (`M8`); (b) inspecionar lacuna/arquivo fonte em `M7`; (c) copiar bloco de citação auditável já contendo período, unidade e limitações.

---

## 6. Relação Funcional entre os Oito Módulos e o Laboratório Local

| Módulo | Papel na Arquitetura UX/UI | Origem Principal de Dados Públicos (`Web SDC k >= 5`) | Papel do Laboratório Local (`iara-hub` / `Option C`) |
| :--- | :--- | :--- | :--- |
| **`M1` Visão Geral** | Porta de entrada mista; panorama RMB; contrato de expectativas | `iara_panel_v2_rmb_2017_2026.csv`, `kw08_coverage_matrix.csv`, `kw08_5_*_public.json` | Gera o snapshot validado e dashboard offline local |
| **`M2` Inteligência Territorial** | Comparação multicenário `A–D` e sensibilidade `n=8 / n=5` | `kw08_3_territorial_*`, `kw08_3_prioritization_*`, `kw08_4_territorial_sensitivity_*` | Recomputa cenários e testes de invariância |
| **`M3` Saúde** | Vigilância `SIH/TabNet A00–A09`, fluxo `RES x MOV`, perfil `SDC` | `kw08_5_sih_*_public.*`, `iara_panel_v2_*` | Mantém `21` `.dbc` + `3` CSVs individuais locais (`Option C`) |
| **`M4` Saneamento** | `Censo 2022` + `SNIS` vs `SINISA` separados + `3` `GM 2024 = Não` | `kw08_1_snis_sinisa_comparability_*`, `sinisa_2024_rmb_*`, `iara_panel_v2_*` | Audita PDFs/De-Para ACERTAR e glossários SNSA |
| **`M5` Clima** | `INMET A201/A202`, `6/8` sem estação, sonda `ANA` omitida | `climate_completeness_*`, `inmet_pa_rmb_*`, `ana_availability_probe.json` | Reidrata `18+2` CSVs horários locais e sondas externas |
| **`M6` Laboratório Científico** | `58m/64m`, `4` lags + `Holm`, `72` `NB2`, `Cook D`, `LOO n=8` | `kw08_2_belem_*`, `kw08_2_sanitation_loo*`, `kw08_3_explanatory_*`, `kw08_4_nb2_*` | Executa simulações, regride modelos e checa estabilidade |
| **`M7` Dados & Qualidade** | Raio-X de cobertura, taxonomia `221` ausências, `SDC` e `SHA-256` | `kw08_2_missing_*`, `kw08_5_disclosure_control_log.json`, `metadata-manifest.json` | Roda `iara-hub verify`, suítes `pytest` e portão `SDC` |
| **`M8` Evidências & Métodos** | Protocolo `4` desenhos, matriz `4` níveis, glossário e citação | `kw08_3_evidence_review_separated.csv`, `kw08-4-iara-scientific-protocol.md` | Preserva histórico auditado `KW-01..KW-08` e `AGENTS.md` |
