import { useEffect, useMemo, useRef, useState } from "react";
import { feature } from "topojson-client";
import satelliteImgUrl from "../assets/rmb-satellite-ref.jpg";
import { useAppContext } from "../context/AppContext";
import { cssVar, useResolvedTheme } from "../hooks/useResolvedTheme";
import { fetchTopoJson } from "../services/bundleClient";
import type { OverviewMunicipality } from "../types/contracts";
import { applyRmbMapOverlay, echarts, RMB_COS_LAT0 } from "./echartsMapCore";

const PIN_BY_COD: Record<string, number> = {
  "1501303": 1, // Barcarena
  "1501402": 2, // Belem
  "1500800": 3, // Ananindeua
  "1504422": 4, // Marituba
  "1501501": 5, // Benevides
  "1506351": 6, // Santa Barbara do Para
  "1506500": 7, // Santa Izabel do Para
  "1502400": 8, // Castanhal
};

interface TerritoryPanoramaProps {
  municipalities: OverviewMunicipality[];
}

export function TerritoryPanorama({ municipalities }: TerritoryPanoramaProps) {
  const { territory, setTerritory, readingMode } = useAppContext();
  const [mapView, setMapView] = useState<"satellite" | "ibge">("satellite");
  const [topoJson, setTopoJson] = useState<Record<string, unknown> | null>(null);
  const mapRef = useRef<HTMLDivElement | null>(null);
  const themeKey = useResolvedTheme();

  const sorted = useMemo(
    () =>
      [...municipalities].sort(
        (a, b) => (b.pop_censo_2022.value ?? 0) - (a.pop_censo_2022.value ?? 0)
      ),
    [municipalities]
  );

  const maxPop = useMemo(
    () => Math.max(...sorted.map((m) => m.pop_censo_2022.value ?? 0), 1),
    [sorted]
  );

  useEffect(() => {
    if (mapView !== "ibge" || topoJson) return;
    let active = true;
    fetchTopoJson()
      .then((res) => {
        if (active) setTopoJson(res);
      })
      .catch(() => {
        // mantem fallback gracioso se malha nao carregar
      });
    return () => {
      active = false;
    };
  }, [mapView, topoJson]);

  useEffect(() => {
    const el = mapRef.current;
    if (mapView !== "ibge" || !el || !topoJson || typeof window === "undefined") return;

    let instance: ReturnType<typeof echarts.init> | null = null;
    try {
      const topoObjects = (topoJson as { objects?: Record<string, unknown> }).objects;
      if (topoObjects && topoObjects.rmb_municipalities) {
        const geo = feature(topoJson as never, topoObjects.rmb_municipalities as never);
        echarts.registerMap("rmb_8mun", geo as never);
      }

      const textColor = cssVar("--text-primary", "#162033");
      const mutedColor = cssVar("--map-scale", "#2B394F");
      const stroke = cssVar("--map-stroke", "#DCE2E9");
      const border = cssVar("--border-strong", "#7A8A9E");
      const tooltipBg = cssVar("--tooltip-bg", "rgba(236, 240, 244, 0.96)");

      instance = echarts.init(el, undefined, { renderer: "svg" });
      instance.setOption({
        aria: { enabled: true },
        tooltip: {
          trigger: "item",
          backgroundColor: tooltipBg,
          borderColor: border,
          borderWidth: 1,
          textStyle: { color: textColor },
          formatter: (params: unknown) => {
            const p = params as { name?: string; value?: number };
            const val = typeof p.value === "number" ? p.value.toLocaleString("pt-BR") : "-";
            return `${p.name ?? ""}: ${val} hab. (Censo 2022)`;
          },
        },
        visualMap: {
          min: 20000,
          max: 1310000,
          left: "left",
          bottom: 8,
          text: ["Maior pop.", "Menor"],
          textStyle: { color: mutedColor },
          inRange: {
            color: [cssVar("--map-low", "#D1E4E3"), cssVar("--map-mid", "#3E9990"), cssVar("--map-high", "#0E5A56")],
          },
          calculable: false,
        },
        series: [
          {
            name: "População Censo 2022",
            type: "map",
            map: "rmb_8mun",
            roam: false,
            aspectScale: RMB_COS_LAT0,
            selectedMode: "single",
            itemStyle: { borderColor: stroke, borderWidth: 1.4 },
            emphasis: {
              itemStyle: { borderColor: textColor, borderWidth: 2 },
              label: { color: textColor, fontWeight: 700 },
            },
            label: {
              show: true,
              fontSize: 11,
              color: textColor,
              textBorderColor: stroke,
              textBorderWidth: 3,
              formatter: (p: { name?: string; data?: { pin?: number } }) =>
                p.data?.pin ? `${p.data.pin}. ${p.name}` : p.name ?? "",
            },
            labelLayout: { hideOverlap: true },
            data: sorted.map((m) => ({
              name: m.municipio,
              cod_ibge_7: m.cod_ibge_7,
              pin: PIN_BY_COD[m.cod_ibge_7],
              value: m.pop_censo_2022.value ?? 0,
              selected: territory === m.cod_ibge_7,
            })),
          },
        ],
      });

      applyRmbMapOverlay(instance, el, mutedColor, border);

      instance.on("click", (params) => {
        const datum = params.data as { cod_ibge_7?: string } | null | undefined;
        if (datum?.cod_ibge_7) {
          setTerritory(territory === datum.cod_ibge_7 ? "RMB" : datum.cod_ibge_7);
        }
      });
    } catch {
      // Fallback para ambiente sem suporte SVG completo
    }

    return () => {
      try {
        instance?.dispose();
      } catch {
        // ignore dispose
      }
    };
  }, [mapView, topoJson, sorted, territory, setTerritory, themeKey]);

  if (readingMode !== "editorial") return null;

  return (
    <section className="card panorama-card" aria-label="Panorama territorial e população da RMB">
      <div className="panorama-header">
        <div>
          <span className="story-eyebrow">Observatório Territorial · Pará, Brasil</span>
          <h2 className="panorama-title">Região Metropolitana de Belém — 8 municípios em uma só paisagem</h2>
        </div>

        <div className="panorama-switch" role="group" aria-label="Modo de visualização do território">
          <button
            type="button"
            className="tab-btn"
            aria-pressed={mapView === "satellite"}
            onClick={() => setMapView("satellite")}
          >
            Paisagem Satélite
          </button>
          <button
            type="button"
            className="tab-btn"
            aria-pressed={mapView === "ibge"}
            onClick={() => setMapView("ibge")}
          >
            Malha Oficial IBGE
          </button>
        </div>
      </div>

      <div className="panorama-grid">
        <div className="panorama-visual">
          {mapView === "satellite" ? (
            <figure className="panorama-figure">
              <div className="satellite-frame">
                <img
                  src={satelliteImgUrl}
                  alt="Mapa ilustrativo de satélite dos 8 municípios da Região Metropolitana de Belém numerados de 1 a 8"
                  className="satellite-img"
                />
              </div>
              <figcaption className="panorama-caption">
                Ilustração territorial de paisagem (imagem de satélite de referência com pins 1–8 correspondentes à lista
                ao lado). Composição meramente ilustrativa — para geometria oficial e análises espaciais, alterne para{" "}
                <strong>Malha Oficial IBGE</strong> ou acesse M2/M5.
              </figcaption>
            </figure>
          ) : (
            <figure className="panorama-figure">
              <div
                ref={mapRef}
                role="img"
                aria-label="Mapa vetorial oficial IBGE dos 8 municípios da RMB coloridos por população"
                className="ibge-panorama-canvas"
              />
              <figcaption className="panorama-caption">
                Malha Municipal Digital IBGE (API v3 · EPSG:4326), incluindo Barcarena (LC 164/2023). Clique em qualquer
                polígono para filtrar o painel por município.
              </figcaption>
            </figure>
          )}
        </div>

        <aside className="panorama-ranking" aria-label="População por município no Censo 2022">
          <div className="panorama-ranking-head">
            <div>
              <h3>População por Município</h3>
              <p>Censo Demográfico 2022 · IBGE</p>
            </div>
            {territory !== "RMB" && (
              <button type="button" className="btn kpi-action" onClick={() => setTerritory("RMB")}>
                Ver todos (8)
              </button>
            )}
          </div>

          <ul className="pop-list">
            {sorted.map((m) => {
              const pop = m.pop_censo_2022.value ?? 0;
              const pct = Math.max(2, Math.round((pop / maxPop) * 100));
              const pin = PIN_BY_COD[m.cod_ibge_7];
              const isSelected = territory === m.cod_ibge_7;
              return (
                <li key={m.cod_ibge_7}>
                  <button
                    type="button"
                    className={`pop-row${isSelected ? " active" : ""}`}
                    aria-pressed={isSelected}
                    onClick={() => setTerritory(isSelected ? "RMB" : m.cod_ibge_7)}
                  >
                    <div className="pop-row-top">
                      <span className="pop-mun">
                        <span className="pin-badge" aria-hidden="true">
                          {pin}
                        </span>
                        <span>{m.municipio}</span>
                      </span>
                      <span className="pop-num tabular-nums">{pop.toLocaleString("pt-BR")}</span>
                    </div>
                    <div className="pop-bar-track" aria-hidden="true">
                      <div className="pop-bar-fill" style={{ width: `${pct}%` }} />
                    </div>
                  </button>
                </li>
              );
            })}
          </ul>

          <div className="panorama-total">
            <span className="panorama-total-label">População somada dos 8 municípios</span>
            <strong className="panorama-total-val">2,37 milhões de habitantes</strong>
          </div>
        </aside>
      </div>
    </section>
  );
}
