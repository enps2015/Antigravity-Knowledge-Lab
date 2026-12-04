import { useEffect, useId, useMemo, useRef, useState } from "react";
import { feature } from "topojson-client";
import { applyRmbMapOverlay, echarts, RMB_COS_LAT0 } from "./echartsMapCore";
import { cssVar, useResolvedTheme } from "../hooks/useResolvedTheme";
import type { TerritorialMunicipality } from "../types/contracts";

interface TerritorialMapProps {
  topoJson: Record<string, unknown> | null;
  municipalities: TerritorialMunicipality[];
  scenario: "A" | "B" | "C" | "D";
  sinisaOnlyMode: boolean;
  excludedCods: string[];
  geometryNote: string;
  selectedCod: string;
  onSelectMunicipality: (cod: string) => void;
}

export function TerritorialMap({
  topoJson,
  municipalities,
  scenario,
  sinisaOnlyMode,
  excludedCods,
  geometryNote,
  selectedCod,
  onSelectMunicipality,
}: TerritorialMapProps) {
  const mapRef = useRef<HTMLDivElement | null>(null);
  const [showTable, setShowTable] = useState(false);
  const tableId = useId();
  const themeKey = useResolvedTheme();

  const excludedSet = useMemo(() => new Set(excludedCods), [excludedCods]);

  const seriesData = useMemo(() => {
    return municipalities.map((m) => {
      const isExcluded = sinisaOnlyMode && excludedSet.has(m.cod_ibge_7);
      const val = isExcluded ? null : m.scores[scenario];
      return {
        name: m.municipio,
        cod_ibge_7: m.cod_ibge_7,
        value: val,
        excluded: isExcluded,
        itemStyle: isExcluded
          ? {
              areaColor: cssVar("--map-excluded", "#E2E8F0"),
              decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [4, 4], rotation: Math.PI / 4 },
            }
          : undefined,
      };
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [municipalities, scenario, sinisaOnlyMode, excludedSet, themeKey]);

  useEffect(() => {
    const el = mapRef.current;
    if (!el || !topoJson || typeof window === "undefined") return;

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
        aria: { enabled: true, decal: { show: true } },
        tooltip: {
          trigger: "item",
          backgroundColor: tooltipBg,
          borderColor: border,
          borderWidth: 1,
          textStyle: { color: textColor },
        },
        visualMap: {
          min: 0,
          max: 1,
          left: "left",
          bottom: 10,
          text: ["Maior escore no cenário", "Menor escore"],
          textStyle: { color: mutedColor },
          inRange: {
            color: [cssVar("--map-low", "#D1E4E3"), cssVar("--map-mid", "#3E9990"), cssVar("--map-high", "#0E5A56")],
          },
          calculable: false,
        },
        series: [
          {
            name: `Cenário ${scenario}`,
            type: "map",
            map: "rmb_8mun",
            roam: false,
            aspectScale: RMB_COS_LAT0,
            selectedMode: "single",
            itemStyle: { borderColor: stroke, borderWidth: 1.4, areaColor: cssVar("--map-low", "#D1E4E3") },
            emphasis: {
              itemStyle: { borderColor: textColor, borderWidth: 2 },
              label: { color: textColor, fontWeight: 700 },
            },
            select: { itemStyle: { borderColor: textColor, borderWidth: 2.4 } },
            label: {
              show: true,
              fontSize: 11,
              color: textColor,
              textBorderColor: stroke,
              textBorderWidth: 3,
            },
            labelLayout: { hideOverlap: true },
            data: seriesData,
          },
        ],
      });

      applyRmbMapOverlay(instance, el, mutedColor, border);

      instance.on("click", (params) => {
        const datum = params.data as { cod_ibge_7?: string } | null | undefined;
        if (datum?.cod_ibge_7) {
          onSelectMunicipality(datum.cod_ibge_7);
        }
      });
    } catch {
      // Fallback silencioso para headless DOM sem medicao SVG
    }

    return () => {
      try {
        instance?.dispose();
      } catch {
        // ignore dispose
      }
    };
  }, [topoJson, scenario, seriesData, onSelectMunicipality, themeKey]);

  return (
    <section className="card" aria-label={`Mapa territorial RMB - Cenário ${scenario}`}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "8px" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.125rem" }}>
            Mapa Territorial RMB — Cenário {scenario} {sinisaOnlyMode ? "(Subamostra SINISA n=5)" : "(8/8 completo)"}
          </h2>
          <p style={{ margin: "4px 0", fontSize: "0.8125rem", color: "var(--text-secondary)" }}>
            <strong>Proveniência da geometria:</strong> {geometryNote}
          </p>
        </div>
        <button
          type="button"
          className="btn"
          aria-expanded={showTable}
          aria-controls={tableId}
          onClick={() => setShowTable((prev) => !prev)}
        >
          {showTable ? "Ocultar tabela do mapa" : "Ver tabela acessível"}
        </button>
      </div>

      {sinisaOnlyMode && (
        <p className="badge badge-missing" style={{ marginBottom: "8px" }}>
          Hachura = EXCLUIDO_IES0001_AUSENTE (Benevides, Sta Bárbara, Sta Izabel — nunca plotado como 0%)
        </p>
      )}

      <div
        ref={mapRef}
        role="img"
        aria-label={`Mapa dos 8 municípios da RMB no Cenário ${scenario}`}
        style={{ width: "100%", height: "380px" }}
      />

      <div style={{ marginTop: "8px", display: "flex", flexWrap: "wrap", gap: "6px" }} aria-label="Seleção rápida no mapa">
        {municipalities.map((m) => {
          const isExcluded = sinisaOnlyMode && excludedSet.has(m.cod_ibge_7);
          return (
            <button
              key={m.cod_ibge_7}
              type="button"
              className={`btn ${selectedCod === m.cod_ibge_7 ? "btn-primary" : ""}`}
              onClick={() => onSelectMunicipality(m.cod_ibge_7)}
            >
              {m.municipio}
              {isExcluded ? " (EXCLUÍDO GM24)" : ` (${m.scores[scenario].toFixed(2)})`}
            </button>
          );
        })}
      </div>

      {showTable && (
        <div id={tableId} className="table-scroll" style={{ marginTop: "12px" }}>
          <table className="sci-table">
            <thead>
              <tr>
                <th scope="col">Código IBGE</th>
                <th scope="col">Município</th>
                <th scope="col" className="num">Escore Cenário {scenario}</th>
                <th scope="col" className="num">Posição</th>
                <th scope="col">Status SINISA 2024</th>
              </tr>
            </thead>
            <tbody>
              {municipalities.map((m) => {
                const isExcluded = sinisaOnlyMode && excludedSet.has(m.cod_ibge_7);
                return (
                  <tr key={m.cod_ibge_7}>
                    <td className="mono">{m.cod_ibge_7}</td>
                    <td>{m.municipio}</td>
                    <td className="num">{isExcluded ? "EXCLUIDO_IES0001_AUSENTE" : m.scores[scenario].toFixed(4)}</td>
                    <td className="num">{isExcluded ? "N/A (n=5)" : `${m.positions[scenario]}o`}</td>
                    <td>{isExcluded ? "Sem prestador formal (GM 2024)" : "Respondente IES0001"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
