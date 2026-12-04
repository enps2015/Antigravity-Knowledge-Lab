# IARA Data Hub Web (`apps/web`)

Aplicação Web estática do **IARA Data Hub — Água, Saneamento & Saúde na Amazônia**, construída com **TypeScript + React + Vite + Apache ECharts (`SVG` + `decal` + `LabelLayout`) + `TopoJSON`**.

## Arquitetura Implementada (`RC-MVP`)

- **Consumo Somente Leitura:** lê exclusivamente o **Public Release Bundle** aprovado pelo Portão SDC em `public/data/latest-release.json` e `public/data/v1/{release_id}/` (sem backend ativo e sem acesso a arquivos locais `Option C`).
- **8 Módulos Ativos (`M1`–`M8`):**
  - `M1` Visão Geral (`/`): storytelling introdutório recolhível (`ProjectStoryHero`), panorama territorial (`TerritoryPanorama`: Paisagem Satélite ilustrativa ↔ Malha Oficial IBGE + População Censo 2022), KPIs e série 2017–2026*.
  - `M2` Inteligência Territorial (`/territorio`): 4 cenários (`A`–`D`), subamostra `SINISA 2024 (n=5)` e mapa coroplético IBGE.
  - `M3` Saúde (`/saude`): série `SIH-RD` / `TabNet CID-10 A00–A09`, ponte pública e supressão `SDC k >= 5`.
  - `M4` Saneamento (`/saneamento`): contraste `Censo 2022` vs `SNIS` vs `SINISA 2024` e separação de declaração negativa `GM 2024 = Não`.
  - `M5` Clima (`/clima`): cobertura real `INMET` (`2/8` municípios com estação local A201/A202) e registro de omissão hidrológica `ANA/SNIRH`.
  - `M6` Laboratório Científico (`/laboratorio`): correlação em 4 lags com Holm-Bonferroni, `72` especificações NB2 e sensibilidade `LOO`.
  - `M7` Dados & Qualidade (`/dados-qualidade`): matriz de cobertura `8×10`, portão SDC e rastreabilidade de hashes.
  - `M8` Evidências & Métodos (`/evidencias-metodos`): matriz de evidências separada, protocolos científicos, glossário, gerador de citações e encerramento do percurso (`StoryTrail`).
- **Identidade, Temas & Cartografia:**
  - Temas Claro (*Pedra Mineral Fosca*) e Escuro (*Córtex Noturno*) com alternador minimalista em `GlobalHeader`, marca própria IARA e reatividade ECharts via `hooks/useResolvedTheme.ts`.
  - Cartografia `M1`/`M2`/`M5` unificada em `echartsMapCore.ts` sobre `rmb-8mun.topojson` (IBGE Malhas v3, `EPSG:4326`, incluindo Barcarena via LC 164/2023) com proporção equatorial, escala `20 km` e seta norte.

## Comandos Locais

```bash
# Gerar e auditar o Public Release Bundle pelo Portão SDC a partir da raiz do repo:
uv run --project projects/kw-07 --no-sync python -m iara_hub build-release --json

# Dentro de apps/web/:
npm run typecheck
npm test
npm run build
npm run preview
```
