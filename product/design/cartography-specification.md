# Especificação Cartográfica Final — RMB (`8` Municípios · IBGE & Paisagem)

> **Status:** **Implementado e ativo em `M1`, `M2` e `M5` (`apps/web/src/components/`)**. Unifica a cartografia oficial do IBGE nos módulos interativos (`TerritorialMap.tsx` e `ClimateCoverageMap.tsx`) e integra a visão territorial ilustrativa com alternador no módulo inicial (`TerritoryPanorama.tsx`).

---

## 1. Proveniência Geográfica Oficial (`IBGE` + `LC Estadual 164/2023`)

- **Bundle vetorial servido em produção:** `apps/web/public/data/v1/2026-12-kw08-6/rmb-8mun.topojson`, derivado da fonte primária `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson` (`39.669 B`, SHA-256 `f4cd213e4a077c1ffc077d1a7c5a099bb2abb7f7044dd4f2b2604d67e800139f`, `SIRGAS 2000 / WGS84 · EPSG:4326`).
- **Peças vetoriais complementares de referência (`Bloco 6`):** [rmb-8mun-official-dark.svg](cartography/rmb-8mun-official-dark.svg) (`25.560 B`) e [rmb-8mun-official-light.svg](cartography/rmb-8mun-official-light.svg) (`25.562 B`).

| Município | Código IBGE (`7` díg.) | Ingresso RMB | População Censo 2022 | Área (`km²`) | Pino Satélite (`M1`) | Papel Típico no Hub |
| :--- | :---: | :---: | ---: | ---: | :---: | :--- |
| **Belém** | `1501402` | `1995` | `1.303.403` | `1.059,466` | `2` | `1º` Demanda Absoluta (Cen. C); Estação `INMET A201` |
| **Ananindeua** | `1500800` | `1995` | `478.778` | `190,581` | `3` | Núcleo urbano denso (`Sem estação INMET`) |
| **Marituba** | `1504422` | `1995` | `111.785` | `103,214` | `4` | Menor área territorial; hachura espacial anti-colisão |
| **Benevides** | `1501501` | `1995` | `63.567` | `187,826` | `5` | `GM 2024 = Não` (excluído em subamostra `SINISA n=5`) |
| **Santa Bárbara do Pará** | `1506351` | `2010` | `21.087` | `278,154` | `6` | `GM 2024 = Não` (`SINISA n=5` + `Sem estação INMET`) |
| **Santa Izabel do Pará** | `1506500` | `2010` | `73.019` | `717,662` | `7` | `1º` Carga Relativa AIH (Cen. B); `GM 2024 = Não` |
| **Castanhal** | `1502400` | `2011` | `192.256` | `1.029,300` | `8` | Eixo leste; Estação `INMET A202` |
| **Barcarena** | `1501303` | `2023` (`LC 164/2023`) | `126.650` | `1.310,338` | `1` | Maior área territorial; `1º` Déficit San. (Cen. A) |

---

## 2. Unificação Cartográfica em Produção (`echartsMapCore.ts`, `M2` e `M5`)

O núcleo compartilhado [echartsMapCore.ts](../../apps/web/src/components/echartsMapCore.ts) registra `MapChart`, `GraphicComponent`, `VisualMapComponent` e `LabelLayout` e exporta os parâmetros equatoriais aplicados uniformemente em [TerritorialMap.tsx](../../apps/web/src/components/TerritorialMap.tsx) (`M2`), [ClimateCoverageMap.tsx](../../apps/web/src/components/ClimateCoverageMap.tsx) (`M5`) e no modo IBGE de [TerritoryPanorama.tsx](../../apps/web/src/components/TerritoryPanorama.tsx) (`M1`):

- **Correção equatorial de aspecto (`aspectScale = cos(-1,3594°) ≈ 0,99972`):** preserva a relação real entre largura Leste-Oeste e extensão Norte-Sul na linha do Equador.
- **Escala geodésica e orientação norte (`applyRmbMapOverlay`):** calcula em tempo real a extensão em pixels de `20 km` via `convertToPixel` na latitude de referência `-1,3594°` e desenha barra de `20 km` + seta `N` sobre o canvas SVG sem depender de dimensões fixas de tela.
- **Legibilidade em núcleo denso:** aplica contorno de contraste (`textBorderColor: var(--map-stroke)`, `textBorderWidth: 3`) e `labelLayout: { hideOverlap: true }` para impedir amontoamento entre `Belém`, `Ananindeua`, `Marituba` e `Benevides` (os botões abaixo dos mapas mantêm acesso explícito a todos os `8` municípios, inclusive quando rótulos internos densos são ocultados por `LabelLayout`, comportamento confirmado nas capturas `f05`–`f09`).
- **Hachura obrigatória de incompletude:** polígonos ausentes (`SINISA n=5` em `M2`; `6/8` municípios `Sem estação` em `M5`) recebem preenchimento `--map-excluded` com padrão diagonal `decal` — nunca `0%`.

---

## 3. Panorama Híbrido no Módulo Inicial (`TerritoryPanorama.tsx` em `M1`)

Atendendo à necessidade de situar visualmente o usuário leigo na paisagem estuarina de Belém sem abrir mão do rigor cartográfico:
1. **Modo `Paisagem Satélite` (padrão editorial em `M1`):** apresenta recorte limpo da ilustração territorial fornecida pelo autor ([rmb-satellite-ref.jpg](../../apps/web/src/assets/rmb-satellite-ref.jpg), `664×393 px`, `101.182 B`, SHA-256 `6726d7618fed`), mantendo pinos `1`–`8` sincronizados à lista viva de População Censo 2022 ao lado, acompanhada de legenda explícita de que se trata de **composição ilustrativa imprópria para medições espaciais**.
2. **Modo `Malha Oficial IBGE` (alternância imediata):** renderiza no mesmo quadro o mapa vetorial oficial `rmb-8mun.topojson` colorido por população Censo 2022, com filtros interativos nos dois sentidos (lista ↔ polígono).
