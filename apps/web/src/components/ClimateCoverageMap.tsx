import { useEffect, useId, useMemo, useRef, useState } from "react";
import { feature } from "topojson-client";
import { applyRmbMapOverlay, echarts, RMB_COS_LAT0 } from "./echartsMapCore";
import { cssVar, useResolvedTheme } from "../hooks/useResolvedTheme";
import { StateBadge } from "./StateBadge";
import type { ClimateData } from "../types/contracts";

interface ClimateCoverageMapProps {
  topoJson: Record<string, unknown> | null;
  municipalities: ClimateData["municipal_coverage_status"];
  selectedCod: string;
  onSelectMunicipality: (cod: string) => void;
}

export function ClimateCoverageMap({
  topoJson,
  municipalities,
  selectedCod,
  onSelectMunicipality,
}: ClimateCoverageMapProps) {
  const mapRef = useRef<HTMLDivElement | null>(null);
  const [showTable, setShowTable] = useState(false);
  const tableId = useId();
  const themeKey = useResolvedTheme();

  const seriesData = useMemo(
    () =>
      municipalities.map((m) => ({
        name: m.municipio,
        cod_ibge_7: m.cod_ibge_7,
        value: m.has_local_station ? 1 : 0,
        station: m.station_code ?? "SEM_ESTACAO",
        itemStyle: m.has_local_station
          ? { areaColor: cssVar("--map-high", "#0E5A56") }
          : {
              areaColor: cssVar("--map-excluded", "#C5CED9"),
              decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [4, 4], rotation: Math.PI / 4 },
            },
      })),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [municipalities, themeKey]
  );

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
          formatter: (params: unknown) => {
            const p = params as { name?: string; data?: { station?: string } };
            const st = p?.data?.station === "SEM_ESTACAO" ? "Sem estação INMET local (proibida extrapolação)" : `Estação local ${p?.data?.station}`;
            return `${p?.name ?? ""}: ${st}`;
          },
        },
        series: [
          {
            name: "Cobertura INMET RMB",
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
      // Fallback para ambiente headless sem SVG completo
    }

    return () => {
      try {
        instance?.dispose();
      } catch {
        // ignore dispose
      }
    };
  }, [topoJson, seriesData, onSelectMunicipality, themeKey]);

  const provenance =
    (topoJson?.metadata as { geometry_provenance?: string } | undefined)?.geometry_provenance ??
    "Malha municipal oficial IBGE (API Malhas v3)";

  return (
    <section className="card" aria-label="Mapa de cobertura real INMET na RMB">
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "8px" }}>
        <div>
          <h2 style={{ margin: 0, fontSize: "1.125rem" }}>Mapa de Cobertura Real INMET RMB (2/8 com estação local)</h2>
          <p style={{ margin: "4px 0", fontSize: "0.8125rem", color: "var(--text-secondary)" }}>
            <strong>Proveniência da geometria:</strong> {provenance}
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

      <p className="badge badge-missing" style={{ marginBottom: "8px" }}>
        Hachura = MISSING_NO_STATION (6/8 municípios sem estação — 36,88% pop.; extrapolação proibida)
      </p>

      <div
        ref={mapRef}
        role="img"
        aria-label="Mapa dos 8 municípios da RMB mostrando cobertura INMET apenas em Belém A201 e Castanhal A202"
        style={{ width: "100%", height: "360px" }}
      />

      <div style={{ marginTop: "8px", display: "flex", flexWrap: "wrap", gap: "6px" }} aria-label="Seleção rápida de cobertura climática">
        {municipalities.map((m) => (
          <button
            key={m.cod_ibge_7}
            type="button"
            className={`btn ${selectedCod === m.cod_ibge_7 ? "btn-primary" : ""}`}
            onClick={() => onSelectMunicipality(m.cod_ibge_7)}
          >
            {m.municipio} ({m.has_local_station ? m.station_code : "SEM ESTAÇÃO"})
          </button>
        ))}
      </div>

      {showTable && (
        <div id={tableId} className="table-scroll" style={{ marginTop: "12px" }}>
          <table className="sci-table">
            <thead>
              <tr>
                <th scope="col">Código IBGE</th>
                <th scope="col">Município</th>
                <th scope="col">Estação Local</th>
                <th scope="col">Estado</th>
                <th scope="col" className="num">Dist. estação mais próx. (km)</th>
                <th scope="col">Política Epistêmica</th>
              </tr>
            </thead>
            <tbody>
              {municipalities.map((m) => (
                <tr key={m.cod_ibge_7}>
                  <td className="mono">{m.cod_ibge_7}</td>
                  <td>{m.municipio}</td>
                  <td>{m.station_code ?? "Nenhuma"}</td>
                  <td>
                    <StateBadge state={m.coverage_state.state} />
                  </td>
                  <td className="num">
                    {m.nearest_station_distance_km} ({m.nearest_local_station})
                  </td>
                  <td>{m.extrapolation_policy}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
