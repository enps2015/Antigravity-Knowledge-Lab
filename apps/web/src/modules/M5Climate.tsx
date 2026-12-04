import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { AccessibleChart } from "../components/AccessibleChart";
import { ClimateCoverageMap } from "../components/ClimateCoverageMap";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EditorialContrastBox } from "../components/EditorialContrastBox";
import { KpiCard } from "../components/KpiCard";
import { ReturnBreadcrumb } from "../components/ReturnBreadcrumb";
import { EpistemicBadge, StateBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import type { EChartsCoreOption } from "../components/echartsCore";
import { useAppContext } from "../context/AppContext";
import { fetchClimate, fetchTopoJson } from "../services/bundleClient";
import type { ClimateData, ReleaseEnvelope } from "../types/contracts";

type ClimateTab = "estacoes" | "externas" | "ana";
type StationFocus = "BOTH" | "A201" | "A202";

export function M5Climate() {
  const { territory, setTerritory, periodScope, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<ClimateData> | null>(null);
  const [topoJson, setTopoJson] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<ClimateTab>("estacoes");
  const [stationFocus, setStationFocus] = useState<StationFocus>("BOTH");

  useEffect(() => {
    let active = true;
    Promise.all([fetchClimate(), fetchTopoJson()])
      .then(([clim, topo]) => {
        if (!active) return;
        setEnvelope(clim);
        setTopoJson(topo);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M5 Clima");
      });
    return () => {
      active = false;
    };
  }, []);

  const selectedCoverage = useMemo(
    () => envelope?.data.municipal_coverage_status.find((m) => m.cod_ibge_7 === territory) ?? null,
    [envelope, territory]
  );

  if (error) {
    return (
      <div className="container">
        <p className="card" role="alert">
          Erro ao carregar M5 Clima: {error}
        </p>
      </div>
    );
  }
  if (!envelope) {
    return (
      <div className="container">
        <p className="card">Carregando módulo M5 Clima (Estações INMET &amp; Sonda ANA/SNIRH)...</p>
      </div>
    );
  }

  const { data, transparency_card } = envelope;
  const stA201 = data.local_stations.find((s) => s.codigo_estacao === "A201")!;
  const stA202 = data.local_stations.find((s) => s.codigo_estacao === "A202")!;
  const effectiveFocus: StationFocus =
    territory === "1501402" ? "A201" : territory === "1502400" ? "A202" : stationFocus;

  const alerts: AlertItem[] = [
    {
      id: "m5-coverage",
      title: "Cobertura local restrita a 2/8 municípios (Belém A201 e Castanhal A202 = 63,12% pop.)",
      detail:
        "Os outros 6 municípios (36,88% pop.) não possuem estação INMET local. É estritamente proibido extrapolar chuva ou temperatura de A201/A202 para eles.",
      auditPath: "/dados-qualidade",
    },
    {
      id: "m5-quality-ana",
      title: "Corte de qualidade >= 80%, 2026* parcial e ANA/SNIRH omitida (sem causalidade/previsão)",
      detail:
        "A201 teve meses <80% (2022-06, 2025-12) e 16 anomalias térmicas <15C em 2020; A202 teve <80% em 2021-2023. ANA retornou HTTP 401/403/404/500 e permanece EXTERNAL_UNAVAILABLE.",
      auditPath: "/dados-qualidade",
    },
  ];

  const years = stA201.series.map((r) => (r.ano_incompleto ? `${r.ano}*` : String(r.ano)));
  const precipSeries: Array<Record<string, unknown>> = [];
  const tempSeries: Array<Record<string, unknown>> = [];

  if (effectiveFocus === "BOTH" || effectiveFocus === "A201") {
    precipSeries.push({
      name: "A201 Belém — Precipitação (mm)",
      type: "bar",
      data: stA201.series.map((r) =>
        r.ano_incompleto
          ? {
              value: r.precip_anual_mm.value,
              itemStyle: {
                color: "#E69F00",
                decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
              },
            }
          : { value: r.precip_anual_mm.value, itemStyle: { color: "#0F4C5C" } }
      ),
    });
    tempSeries.push({
      name: "A201 Belém — Completude (%)",
      type: "line",
      itemStyle: { color: "#0F4C5C" },
      data: stA201.series.map((r) => r.precip_completude_pct),
      markLine: { data: [{ yAxis: 80, name: "Corte mínimo 80%" }], lineStyle: { color: "#B91C1C", type: "dashed" } },
    });
  }
  if (effectiveFocus === "BOTH" || effectiveFocus === "A202") {
    precipSeries.push({
      name: "A202 Castanhal — Precipitação (mm)",
      type: "bar",
      data: stA202.series.map((r) =>
        r.ano_incompleto || !r.valido_80pct
          ? {
              value: r.precip_anual_mm.value,
              itemStyle: {
                color: r.ano_incompleto ? "#E69F00" : "#94A3B8",
                decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
              },
            }
          : { value: r.precip_anual_mm.value, itemStyle: { color: "#0072B2" } }
      ),
    });
    tempSeries.push({
      name: "A202 Castanhal — Completude (%)",
      type: "line",
      itemStyle: { color: "#0072B2" },
      data: stA202.series.map((r) => r.precip_completude_pct),
    });
  }

  const precipChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: years },
    yAxis: { type: "value", name: "mm" },
    series: precipSeries,
  };

  const completenessChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: years },
    yAxis: { type: "value", name: "% horas válidas", min: 0, max: 100 },
    series: tempSeries,
  };

  const activeStationsList =
    effectiveFocus === "A201" ? [stA201] : effectiveFocus === "A202" ? [stA202] : [stA201, stA202];

  const isUncoveredMunSelected = Boolean(selectedCoverage && !selectedCoverage.has_local_station);

  return (
    <section className="container" aria-label="Módulo 5 Clima">
      <ReturnBreadcrumb />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <h1 style={{ marginBottom: "4px" }}>M5 — Clima (Estações INMET A201/A202 &amp; Sonda ANA)</h1>
          <p className="editorial-prose" style={{ marginTop: 0 }}>
            Recorte: <strong>{selectedCoverage ? selectedCoverage.municipio : "RMB (2/8 com estação local)"}</strong> | Período global:{" "}
            <span className="mono">{periodScope}</span>.
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ficha Universal de Transparência (11 campos)
          </button>
        </div>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M5" />

      <EditorialContrastBox shows={data.editorial_contrast.shows} doesNotProve={data.editorial_contrast.does_not_prove} />

      <section style={{ marginTop: "16px" }} aria-label="KPIs de cobertura climática e hidrologia">
        <div className="grid-4">
          <KpiCard
            label="Estações INMET Locais RMB"
            value={data.coverage_summary.stations_local_count}
            state="VALID"
            unit="de 8 municípios (A201 e A202)"
            period="2017-2026* parcial"
            note={`${data.coverage_summary.pop_covered_pct}% da pop. RMB coberta; não representa toda a RMB`}
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Municípios Sem Estação Local"
            value={6}
            state="MISSING_NO_STATION"
            unit="de 8 (36,88% da pop.)"
            period="Estrutural"
            note="Ananindeua, Marituba, Benevides, Sta Bárbara, Sta Izabel, Barcarena"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="A201 (2025 / 2026* Jan-Out)"
            value={3090.2}
            state="VALID"
            unit="mm em 2025 (91,27% compl.)"
            period="2026* 3.263,2 mm* (10m)"
            note="2022-06 e 2025-12 excluídos (<80%); 16 anomalias térmicas <15C em 2020"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Hidrologia ANA / SNIRH"
            value={null}
            state={data.ana_hydrology_status.state}
            unit="Omitida neste ciclo"
            period="Sonda KW-08"
            note="Nível: Exercitado — usable_data_obtained=false (HTTP 401/403/404/500)"
            transparencyCard={transparency_card}
          />
        </div>
      </section>

      {isUncoveredMunSelected && selectedCoverage && (
        <article
          className="card"
          role="region"
          aria-label="Aviso de município sem estação meteorológica local"
          style={{ marginTop: "16px", borderLeft: "4px solid var(--accent-missing)" }}
        >
          <h2 style={{ marginTop: 0 }}>
            {selectedCoverage.municipio}: <StateBadge state="MISSING_NO_STATION" />
          </h2>
          <p className="editorial-prose">
            <strong>{selectedCoverage.extrapolation_policy}</strong> Nenhuma série pluviométrica ou térmica atribuída a{" "}
            {selectedCoverage.municipio} é exibida.
          </p>
          <p className="tabular-nums" style={{ marginBottom: "8px" }}>
            Referência apenas geométrica: estação mais próxima = <strong>{selectedCoverage.nearest_local_station}</strong> (
            {selectedCoverage.nearest_station_distance_km} km da sede; A201 = {selectedCoverage.distance_to_a201_km} km | A202 ={" "}
            {selectedCoverage.distance_to_a202_km} km).
          </p>
          <button type="button" className="btn" onClick={() => setTerritory("RMB")}>
            Voltar seleção para RMB (visualizar estações A201 e A202)
          </button>
        </article>
      )}

      <div style={{ marginTop: "16px" }}>
        <ClimateCoverageMap
          topoJson={topoJson}
          municipalities={data.municipal_coverage_status}
          selectedCod={territory}
          onSelectMunicipality={setTerritory}
        />
      </div>

      <div className="card" style={{ marginTop: "16px", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "12px", alignItems: "center" }}>
        <div role="tablist" aria-label="Abas do módulo Clima" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" role="tab" aria-selected={tab === "estacoes"} className={`btn ${tab === "estacoes" ? "btn-primary" : ""}`} onClick={() => setTab("estacoes")}>
            Estações Locais (A201 &amp; A202)
          </button>
          <button type="button" role="tab" aria-selected={tab === "externas"} className={`btn ${tab === "externas" ? "btn-primary" : ""}`} onClick={() => setTab("externas")}>
            Referências Externas PA (Não RMB)
          </button>
          <button type="button" role="tab" aria-selected={tab === "ana"} className={`btn ${tab === "ana" ? "btn-primary" : ""}`} onClick={() => setTab("ana")}>
            Hidrologia ANA/SNIRH (Omitida)
          </button>
        </div>

        {tab === "estacoes" && !isUncoveredMunSelected && (
          <div role="group" aria-label="Selecionar estação local INMET" style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
            <button type="button" className={`btn ${effectiveFocus === "BOTH" ? "btn-primary" : ""}`} onClick={() => setStationFocus("BOTH")}>
              A201 + A202
            </button>
            <button type="button" className={`btn ${effectiveFocus === "A201" ? "btn-primary" : ""}`} onClick={() => setStationFocus("A201")}>
              A201 Belém
            </button>
            <button type="button" className={`btn ${effectiveFocus === "A202" ? "btn-primary" : ""}`} onClick={() => setStationFocus("A202")}>
              A202 Castanhal
            </button>
          </div>
        )}
      </div>

      {tab === "estacoes" && !isUncoveredMunSelected && (
        <div className="stack-grid">
          <div className="grid-2">
            <AccessibleChart
              title="Precipitação Observada nas Estações Locais (2017-2026*)"
              unitSubtitle="mm/ano observados apenas em A201 e A202 (hachura = <80% ou 2026* Jan-Out parcial)"
              summaryText="Séries observadas nas duas estações INMET situadas dentro da RMB. Não comparar diretamente 2026* (10m) contra anos fechados (12m) nem atribuir valores aos 6 municípios sem estação."
              option={precipChartOption}
              columns={[
                { key: "est", label: "Estação" },
                { key: "ano", label: "Ano" },
                { key: "mm", label: "Precipitação (mm)", numeric: true },
                { key: "comp", label: "Completude (%)", numeric: true },
                { key: "temp", label: "Temp. Limpa (C)", numeric: true },
              ]}
              rows={activeStationsList.flatMap((st) =>
                st.series.map((r) => ({
                  est: `${st.codigo_estacao} (${st.municipio})`,
                  ano: r.ano_incompleto ? `${r.ano}*` : r.ano,
                  mm: formatTypedMetric(r.precip_anual_mm.value, r.precip_anual_mm.state),
                  comp: `${r.precip_completude_pct}%`,
                  temp: formatTypedMetric(r.temp_media_c_limpa.value, r.temp_media_c_limpa.state),
                }))
              )}
            />

            <AccessibleChart
              title="Completude Horária (%) e Corte de Qualidade >= 80%"
              unitSubtitle="% de registros horários válidos (8.760 h/ano; corte >= 80%)"
              summaryText="Auditoria de completude horária em A201 e A202. Castanhal (A202) ficou abaixo de 80% entre 2021 e 2023; Belém (A201) teve exclusões mensais em 2022-06 e 2025-12."
              option={completenessChartOption}
              columns={[
                { key: "est", label: "Estação" },
                { key: "ano", label: "Ano" },
                { key: "comp", label: "Precip. Compl. (%)", numeric: true },
                { key: "umid", label: "Umid. Compl. (%)", numeric: true },
                { key: "val", label: "Apta >=80%?" },
                { key: "nota", label: "Nota de Qualidade" },
              ]}
              rows={activeStationsList.flatMap((st) =>
                st.series.map((r) => ({
                  est: st.codigo_estacao,
                  ano: r.ano_incompleto ? `${r.ano}*` : r.ano,
                  comp: `${r.precip_completude_pct}%`,
                  umid: `${r.umid_completude_pct}%`,
                  val: r.valido_80pct ? "Sim" : "Não (<80%)",
                  nota: r.quality_note,
                }))
              )}
            />
          </div>

          {readingMode === "analitico" && (
            <article className="card">
              <h2 style={{ marginTop: 0 }}>Metadados e Anomalias das Estações Locais (Modo Analítico)</h2>
              <ul>
                {activeStationsList.map((st) => (
                  <li key={st.codigo_estacao}>
                    <strong>
                      {st.codigo_estacao} — {st.nome} ({st.municipio})
                    </strong>
                    : lat <span className="mono">{st.latitude}</span>, lon <span className="mono">{st.longitude}</span> ({st.distancia_sede_km} km da sede).{" "}
                    {st.excluded_months_lt80_note}
                  </li>
                ))}
              </ul>
            </article>
          )}
        </div>
      )}

      {tab === "externas" && (
        <article className="card" style={{ marginTop: "20px" }}>
          <h2 style={{ marginTop: 0 }}>Estações INMET Externas no Pará (Somente Referência de Distância — Não Aplicáveis à RMB)</h2>
          <p className="editorial-prose">
            Estações como Soure (80,96 km) e Cametá (140,83 km) tiveram <strong>0,0% de completude horária</strong> em 2025/2026*; isso indica falha total de coleta (<code>MISSING_COLLECTION_FAIL</code>) e <strong>jamais</strong> significa 0 mm de chuva.
          </p>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Estação</th>
                  <th scope="col">Mun. RMB + Próx.</th>
                  <th scope="col" className="num">Dist. Belém (km)</th>
                  <th scope="col" className="num">Compl. 2025 (%)</th>
                  <th scope="col" className="num">Chuva 2025 (mm)</th>
                  <th scope="col" className="num">Compl. 2026* (%)</th>
                  <th scope="col" className="num">Chuva 2026* (mm)</th>
                  <th scope="col">Uso na RMB</th>
                </tr>
              </thead>
              <tbody>
                {data.external_reference_stations.map((ext) => (
                  <tr key={ext.codigo_estacao}>
                    <td>
                      <strong className="mono">{ext.codigo_estacao}</strong> — {ext.estacao} ({ext.uf})
                    </td>
                    <td>
                      {ext.municipio_rmb_mais_proximo} ({ext.distancia_rmb_min_km} km)
                    </td>
                    <td className="num">{ext.distancia_belem_km}</td>
                    <td className="num">{ext.completude_2025_pct ?? "N/A"}%</td>
                    <td className="num">
                      {ext.precip_2025_mm.state === "MISSING_COLLECTION_FAIL" ? (
                        <StateBadge state="MISSING_COLLECTION_FAIL" />
                      ) : (
                        `${ext.precip_2025_mm.value} mm`
                      )}
                    </td>
                    <td className="num">{ext.completude_2026_pct ?? "N/A"}%</td>
                    <td className="num">
                      {ext.precip_2026_parcial_mm.state === "MISSING_COLLECTION_FAIL" ? (
                        <StateBadge state="MISSING_COLLECTION_FAIL" />
                      ) : (
                        `${ext.precip_2026_parcial_mm.value} mm*`
                      )}
                    </td>
                    <td>
                      <span className="badge badge-missing">Não aplicável à RMB</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      )}

      {tab === "ana" && (
        <article className="card" style={{ marginTop: "20px" }}>
          <h2 style={{ marginTop: 0 }}>
            Auditoria de Hidrologia ANA / SNIRH <StateBadge state={data.ana_hydrology_status.state} />{" "}
            <EpistemicBadge level={data.ana_hydrology_status.epistemic_level} />
          </h2>
          <p className="editorial-prose">{data.ana_hydrology_status.conclusion}</p>
          <p>
            <strong>usable_data_obtained:</strong> <code>{String(data.ana_hydrology_status.usable_data_obtained)}</code> |{" "}
            <strong>Verificado em:</strong> <span className="mono">{data.ana_hydrology_status.checked_at}</span>
          </p>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Endpoint Testado</th>
                  <th scope="col" className="num">HTTP Status</th>
                  <th scope="col">Dados Utilizáveis?</th>
                  <th scope="col" className="num">Payload (bytes)</th>
                </tr>
              </thead>
              <tbody>
                {data.ana_hydrology_status.probes.map((pr) => (
                  <tr key={pr.endpoint_id}>
                    <td className="mono">{pr.endpoint_id}</td>
                    <td className="num">{pr.http_status}</td>
                    <td>{String(pr.usable_data)}</td>
                    <td className="num">{pr.body_bytes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Guardrails e navegação contextual de M5">
        <h2 style={{ marginTop: 0 }}>Guardrails Climáticos e Navegação Contextual</h2>
        <ul>
          {data.guardrails.map((g) => (
            <li key={g}>{g}</li>
          ))}
        </ul>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginTop: "12px" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/saude", "M5")}>
            Explorar M3 Saúde (sem causalidade)
          </Link>
          <Link className="btn" to={buildModuleUrl("/saneamento", "M5")}>
            Explorar M4 Saneamento
          </Link>
          <Link className="btn" to={buildModuleUrl("/territorio", "M5")}>
            Ver Cenário D em M2
          </Link>
          <Link className="btn" to={buildModuleUrl("/dados-qualidade", "M5")}>
            Auditar Cobertura em M7
          </Link>
          <Link className="btn" to={buildModuleUrl("/laboratorio?aba=lags", "M5")}>
            Ver Chuva A201 nos Modelos M6
          </Link>
          <Link className="btn" to={buildModuleUrl("/evidencias-metodos?aba=matriz", "M5")}>
            Matriz de Evidências em M8
          </Link>
        </div>
      </section>

      <StoryTrail chapter={5} />
    </section>
  );
}
