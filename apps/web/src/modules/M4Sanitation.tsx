import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { AccessibleChart } from "../components/AccessibleChart";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EditorialContrastBox } from "../components/EditorialContrastBox";
import { KpiCard } from "../components/KpiCard";
import { ReturnBreadcrumb } from "../components/ReturnBreadcrumb";
import { EpistemicBadge, StateBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import type { EChartsCoreOption } from "../components/echartsCore";
import { useAppContext } from "../context/AppContext";
import { fetchSanitation } from "../services/bundleClient";
import type { ReleaseEnvelope, SanitationData } from "../types/contracts";

type SanitationTab = "snapshot" | "series" | "depara";
type SeriesAxis = "esgoto" | "agua" | "perdas_trat";

export function M4Sanitation() {
  const { territory, setTerritory, periodScope, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<SanitationData> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<SanitationTab>("snapshot");
  const [axis, setAxis] = useState<SeriesAxis>("esgoto");

  useEffect(() => {
    let active = true;
    fetchSanitation()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M4 Saneamento");
      });
    return () => {
      active = false;
    };
  }, []);

  const activeSeriesCod = territory === "RMB" ? "1501402" : territory;

  const selectedSnap = useMemo(
    () => envelope?.data.municipal_snapshot.find((m) => m.cod_ibge_7 === territory) ?? null,
    [envelope, territory]
  );
  const seriesMun = useMemo(
    () =>
      envelope?.data.municipal_series.find((m) => m.cod_ibge_7 === activeSeriesCod) ??
      envelope?.data.municipal_series[0] ??
      null,
    [envelope, activeSeriesCod]
  );

  if (error) {
    return (
      <div className="container">
        <p className="card" role="alert">
          Erro ao carregar M4 Saneamento: {error}
        </p>
      </div>
    );
  }
  if (!envelope || !seriesMun) {
    return (
      <div className="container">
        <p className="card">Carregando módulo M4 Saneamento (Censo 2022, SNIS e SINISA)...</p>
      </div>
    );
  }

  const { data, transparency_card } = envelope;

  const alerts: AlertItem[] = [
    {
      id: "m4-regime",
      title: "Descontinuidade metodológica: SNIS (2017-2022) != SINISA (2023-2024)",
      detail:
        "Proibido concatenar IN056 com IES0001 em linha contínua. Os dois regimes usam denominadores e regras cadastrais distintas (ver aba De-Para ACERTAR).",
      auditPath: "/dados-qualidade",
    },
    {
      id: "m4-gm24",
      title: "GM 2024 = Não em 3 municípios nunca significa 0% domiciliar",
      detail:
        "Benevides, Santa Bárbara do Pará e Santa Izabel do Pará declararam ausência de prestador formal de esgotamento (MISSING_DECLARATION_NEG). O Censo 2022 registra 7,17%, 2,93% e 8,09% com rede/fossa ligada.",
      auditPath: "/dados-qualidade",
    },
  ];

  // Gráfico comparativo Censo 2022 vs SINISA 2024 (nunca converte IES0001 ausente em 0%)
  const snapNames = data.municipal_snapshot.map((m) => m.municipio);
  const snapChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: snapNames, axisLabel: { rotate: 20 } },
    yAxis: { type: "value", name: "Cobertura (%)", max: 100 },
    series: [
      {
        name: "Água Rede (Censo 2022 8/8)",
        type: "bar",
        itemStyle: { color: "#0072B2" },
        data: data.municipal_snapshot.map((m) => m.censo2022_agua_rede_pct.value),
      },
      {
        name: "Água IAG0001 (SINISA 2024 8/8)",
        type: "bar",
        itemStyle: { color: "#0F4C5C" },
        data: data.municipal_snapshot.map((m) => m.sinisa_iag0001_pct.value),
      },
      {
        name: "Esgoto Ligado (Censo 2022 8/8)",
        type: "bar",
        itemStyle: { color: "#E69F00" },
        data: data.municipal_snapshot.map((m) => m.censo2022_esgoto_ligado_pct.value),
      },
      {
        name: "Esgoto IES0001 (SINISA 2024 n=5)",
        type: "bar",
        itemStyle: {
          color: "#009E73",
          decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
        },
        data: data.municipal_snapshot.map((m) => m.sinisa_ies0001_pct.value),
      },
    ],
  };

  // Series separadas fisicamente: SNIS (2017-2022) | SINISA (2023-2024)
  const snisYears = seriesMun.snis_series.map((r) => String(r.ano));
  const sinisaYears = seriesMun.sinisa_series.map((r) => String(r.ano));

  const snisValuesA = seriesMun.snis_series.map((r) =>
    axis === "esgoto"
      ? r.in056_esgoto_total_pct.value
      : axis === "agua"
      ? r.in055_agua_total_pct.value
      : r.in049_perdas_pct.value
  );
  const snisValuesB = seriesMun.snis_series.map((r) =>
    axis === "esgoto"
      ? r.in016_esg_trat_col_pct.value
      : axis === "agua"
      ? r.in023_agua_urbana_pct.value
      : r.in046_esg_trat_agua_pct.value
  );

  const sinisaValuesA = seriesMun.sinisa_series.map((r) =>
    axis === "esgoto"
      ? r.ies0001_esgoto_total_pct.value
      : axis === "agua"
      ? r.iag0001_agua_total_pct.value
      : r.iag2013_perdas_pct.value
  );
  const sinisaValuesB = seriesMun.sinisa_series.map((r) =>
    axis === "esgoto"
      ? r.ies2004_esg_trat_col_pct.value
      : axis === "agua"
      ? r.iag0002_agua_urbana_pct.value
      : r.ies2003_esg_trat_agua_pct.value
  );

  const snisChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: snisYears },
    yAxis: { type: "value", name: "%", max: 100 },
    series: [
      {
        name: axis === "esgoto" ? "SNIS IN056 (Coleta Esgoto)" : axis === "agua" ? "SNIS IN055 (Água Total)" : "SNIS IN049 (Perdas Dist.)",
        type: "line",
        itemStyle: { color: "#0072B2" },
        data: snisValuesA,
      },
      {
        name: axis === "esgoto" ? "SNIS IN016 (Trat. s/ Coletado)" : axis === "agua" ? "SNIS IN023 (Água Urbana)" : "SNIS IN046 (Trat. s/ Água)",
        type: "line",
        itemStyle: { color: "#CC79A7" },
        data: snisValuesB,
      },
    ],
  };

  const sinisaChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: sinisaYears },
    yAxis: { type: "value", name: "%", max: 100 },
    series: [
      {
        name: axis === "esgoto" ? "SINISA IES0001 (Coleta Esgoto)" : axis === "agua" ? "SINISA IAG0001 (Água Total)" : "SINISA IAG2013 (Perdas Dist.)",
        type: "bar",
        itemStyle: { color: "#0F4C5C" },
        data: sinisaValuesA,
      },
      {
        name: axis === "esgoto" ? "SINISA IES2004 (Trat. s/ Coletado)" : axis === "agua" ? "SINISA IAG0002 (Água Urbana)" : "SINISA IES2003 (Trat. s/ Água)",
        type: "bar",
        itemStyle: { color: "#009E73" },
        data: sinisaValuesB,
      },
    ],
  };

  return (
    <section className="container" aria-label="Módulo 4 Saneamento">
      <ReturnBreadcrumb />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <h1 style={{ marginBottom: "4px" }}>M4 — Saneamento (Censo 2022, SNIS &amp; SINISA 2024)</h1>
          <p className="editorial-prose" style={{ marginTop: 0 }}>
            Recorte: <strong>{selectedSnap ? selectedSnap.municipio : "RMB (8 municípios)"}</strong> | Período global:{" "}
            <span className="mono">{periodScope}</span> | Sem ranking único ocultando diferenças de cobertura.
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ficha Universal de Transparência (11 campos)
          </button>
        </div>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M4" />

      <EditorialContrastBox shows={data.editorial_contrast.shows} doesNotProve={data.editorial_contrast.does_not_prove} />

      <section style={{ marginTop: "16px" }} aria-label="Resumo estrutural de saneamento e lacuna financeira">
        <div className="grid-4">
          <KpiCard
            label="Censo 2022 (Domiciliar)"
            value={8}
            state="VALID"
            unit="de 8 municípios completos"
            period="Referência 2022"
            note="Água em rede geral + esgoto ligado + fossa rudimentar"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="SINISA 2024 Água (IAG0001)"
            value={8}
            state="VALID"
            unit="de 8 com prestador declarante"
            period="SINISA 2024"
            note="De 25,53% (Castanhal) a 89,91% (Benevides); perdas IAG2013 de 16,14% a 72,54%"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="SINISA 2024 Esgoto (IES0001)"
            value={5}
            state="MISSING_DECLARATION_NEG"
            unit="de 8 respondentes (n=5)"
            period="GM 2024"
            note="3 municípios declararam ausência de prestador formal (nunca 0%)"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Investimentos Financeiros (FN/DFN)"
            value={null}
            state={data.investments_availability.state}
            unit="Não coletado"
            period="KW-04 / KW-08"
            note={data.investments_availability.note}
            transparencyCard={transparency_card}
          />
        </div>
      </section>

      <div className="card" style={{ marginTop: "16px", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "12px", alignItems: "center" }}>
        <div role="tablist" aria-label="Abas de Saneamento" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" role="tab" aria-selected={tab === "snapshot"} className={`btn ${tab === "snapshot" ? "btn-primary" : ""}`} onClick={() => setTab("snapshot")}>
            Censo 2022 vs SINISA 2024
          </button>
          <button type="button" role="tab" aria-selected={tab === "series"} className={`btn ${tab === "series" ? "btn-primary" : ""}`} onClick={() => setTab("series")}>
            Séries Temporais (SNIS | SINISA)
          </button>
          <button type="button" role="tab" aria-selected={tab === "depara"} className={`btn ${tab === "depara" ? "btn-primary" : ""}`} onClick={() => setTab("depara")}>
            De-Para ACERTAR &amp; GM 2024
          </button>
        </div>

        {tab === "series" && (
          <div role="group" aria-label="Selecionar eixo da série temporal" style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
            <button type="button" className={`btn ${axis === "esgoto" ? "btn-primary" : ""}`} onClick={() => setAxis("esgoto")}>
              Eixo: Esgoto
            </button>
            <button type="button" className={`btn ${axis === "agua" ? "btn-primary" : ""}`} onClick={() => setAxis("agua")}>
              Eixo: Água
            </button>
            <button type="button" className={`btn ${axis === "perdas_trat" ? "btn-primary" : ""}`} onClick={() => setAxis("perdas_trat")}>
              Eixo: Perdas &amp; Tratamento
            </button>
          </div>
        )}
      </div>

      {tab === "snapshot" && (
        <div className="stack-grid">
          <AccessibleChart
            title="Censo 2022 (Domiciliar 8/8) vs SINISA 2024 (Institucional)"
            unitSubtitle="Percentual (%) — lacuna em IES0001 nos 3 mun. GM 2024 = Não não equivale a 0%"
            summaryText="Contraste entre cobertura domiciliar medida pelo Censo 2022 e atendimento institucional informado pelos prestadores ao SINISA 2024. Benevides, Sta Bárbara e Sta Izabel não possuem barra IES0001 por declaração negativa."
            option={snapChartOption}
            columns={[
              { key: "mun", label: "Município" },
              { key: "ag22", label: "Água Censo 22 (%)", numeric: true },
              { key: "iag", label: "IAG0001 (%)", numeric: true },
              { key: "perda", label: "Perdas IAG2013 (%)", numeric: true },
              { key: "esg22", label: "Esgoto Censo 22 (%)", numeric: true },
              { key: "ies", label: "IES0001 (2024)", numeric: true },
            ]}
            rows={data.municipal_snapshot.map((m) => ({
              mun: m.municipio,
              ag22: formatTypedMetric(m.censo2022_agua_rede_pct.value, m.censo2022_agua_rede_pct.state, "%"),
              iag: formatTypedMetric(m.sinisa_iag0001_pct.value, m.sinisa_iag0001_pct.state, "%"),
              perda: formatTypedMetric(m.sinisa_iag2013_perdas_pct.value, m.sinisa_iag2013_perdas_pct.state, "%"),
              esg22: formatTypedMetric(m.censo2022_esgoto_ligado_pct.value, m.censo2022_esgoto_ligado_pct.state, "%"),
              ies: formatTypedMetric(m.sinisa_ies0001_pct.value, m.sinisa_ies0001_pct.state, "%"),
            }))}
          />

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Painel Completo Municipal: Água, Esgoto, Tratamento e Perdas (8/8)</h2>
            <p className="editorial-prose" style={{ marginTop: 0 }}>
              Atenção: quando a coleta de esgoto é residual (ex.: Castanhal <code>IES0001 = 0,72%</code>), <code>IES2004 = 100%</code> reflete apenas o tratamento da fração mínima coletada, não universalização municipal. Por <strong>falácia ecológica</strong>, médias municipais de cobertura não medem exposição individual nos domicílios.
            </p>
            <div className="table-scroll">
              <table className="sci-table">
                <thead>
                  <tr>
                    <th scope="col">Município</th>
                    <th scope="col">Prestador (Água / Esgoto)</th>
                    <th scope="col" className="num">Água Rede Censo 22</th>
                    <th scope="col" className="num">IAG0001 / IAG0002</th>
                    <th scope="col" className="num">Perdas IAG2013</th>
                    <th scope="col" className="num">Esgoto Censo 22</th>
                    <th scope="col" className="num">IES0001 (Coleta)</th>
                    <th scope="col" className="num">IES2003 / IES2004 (Trat.)</th>
                    {readingMode === "analitico" && <th scope="col" className="num">Fossa Rud. Censo 22</th>}
                  </tr>
                </thead>
                <tbody>
                  {data.municipal_snapshot.map((m) => {
                    const isSelected = territory === m.cod_ibge_7;
                    return (
                      <tr key={m.cod_ibge_7} style={isSelected ? { background: "var(--epistemic-documentado-bg)" } : undefined}>
                        <td>
                          <button type="button" className="btn" onClick={() => setTerritory(m.cod_ibge_7)}>
                            {m.municipio}
                          </button>
                        </td>
                        <td>
                          {m.prestador_agua} /{" "}
                          {m.status_completude_sinisa_2024 === "ESGOTO_AUSENTE" ? (
                            <StateBadge state="MISSING_DECLARATION_NEG" customLabel="GM24: Sem prestador" />
                          ) : (
                            m.prestador_esgoto
                          )}
                        </td>
                        <td className="num">{m.censo2022_agua_rede_pct.value}%</td>
                        <td className="num">
                          {m.sinisa_iag0001_pct.value}% / {m.sinisa_iag0002_pct.value}%
                        </td>
                        <td className="num">{m.sinisa_iag2013_perdas_pct.value}%</td>
                        <td className="num">{m.censo2022_esgoto_ligado_pct.value}%</td>
                        <td className="num">
                          {m.sinisa_ies0001_pct.state === "MISSING_DECLARATION_NEG" ? (
                            <StateBadge state="MISSING_DECLARATION_NEG" />
                          ) : (
                            `${m.sinisa_ies0001_pct.value}%`
                          )}
                        </td>
                        <td className="num">
                          {m.sinisa_ies2003_pct.state === "MISSING_DECLARATION_NEG" ? (
                            <StateBadge state="MISSING_DECLARATION_NEG" />
                          ) : (
                            `${m.sinisa_ies2003_pct.value}% / ${m.sinisa_ies2004_pct.value}%`
                          )}
                        </td>
                        {readingMode === "analitico" && <td className="num">{m.censo2022_fossa_rudimentar_pct.value}%</td>}
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </article>
        </div>
      )}

      {tab === "series" && (
        <div className="stack-grid">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Seleção Municipal nas Séries Fisicamente Separadas: {seriesMun.municipio}</h2>
            <p className="editorial-prose" style={{ marginTop: 0 }}>
              Os painéis abaixo mantêm separação física rígida entre <strong>SNIS (2017-2022)</strong> e <strong>SINISA (2023-2024)</strong>. Nunca trace continuidade direta entre <code>IN056</code> e <code>IES0001</code>.
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
              {data.municipal_series.map((m) => (
                <button
                  key={m.cod_ibge_7}
                  type="button"
                  className={`btn ${seriesMun.cod_ibge_7 === m.cod_ibge_7 ? "btn-primary" : ""}`}
                  onClick={() => setTerritory(m.cod_ibge_7)}
                >
                  {m.municipio}
                </button>
              ))}
            </div>
          </article>

          <div className="grid-2">
            <AccessibleChart
              title={`Regime 1 — SNIS (2017-2022): ${seriesMun.municipio}`}
              unitSubtitle="Percentual (%) no regime SNIS (fórmula pré-SINISA)"
              summaryText={`Série histórica exclusiva do regime SNIS para ${seriesMun.municipio} (2017-2022). Não respostas históricas permanecem como MISSING_DECLARATION_NEG.`}
              option={snisChartOption}
              columns={[
                { key: "ano", label: "Ano" },
                { key: "v1", label: axis === "esgoto" ? "IN056" : axis === "agua" ? "IN055" : "IN049", numeric: true },
                { key: "v2", label: axis === "esgoto" ? "IN016" : axis === "agua" ? "IN023" : "IN046", numeric: true },
              ]}
              rows={seriesMun.snis_series.map((r, i) => ({
                ano: r.ano,
                v1:
                  snisValuesA[i] !== null
                    ? `${snisValuesA[i]}%`
                    : formatTypedMetric(null, "MISSING_DECLARATION_NEG"),
                v2:
                  snisValuesB[i] !== null
                    ? `${snisValuesB[i]}%`
                    : formatTypedMetric(null, "MISSING_DECLARATION_NEG"),
              }))}
            />

            <AccessibleChart
              title={`Regime 2 — SINISA (2023-2024): ${seriesMun.municipio}`}
              unitSubtitle="Percentual (%) no regime SINISA (quebra estrutural pós-2022)"
              summaryText={`Regime SINISA isolado (2023-2024) para ${seriesMun.municipio}. Anos 2025-2026* permanecem não publicados (MISSING_STRUCTURAL).`}
              option={sinisaChartOption}
              columns={[
                { key: "ano", label: "Ano" },
                { key: "v1", label: axis === "esgoto" ? "IES0001" : axis === "agua" ? "IAG0001" : "IAG2013", numeric: true },
                { key: "v2", label: axis === "esgoto" ? "IES2004" : axis === "agua" ? "IAG0002" : "IES2003", numeric: true },
              ]}
              rows={[
                ...seriesMun.sinisa_series.map((r, i) => ({
                  ano: r.ano,
                  v1:
                    sinisaValuesA[i] !== null
                      ? `${sinisaValuesA[i]}%`
                      : formatTypedMetric(null, "MISSING_DECLARATION_NEG"),
                  v2:
                    sinisaValuesB[i] !== null
                      ? `${sinisaValuesB[i]}%`
                      : formatTypedMetric(null, "MISSING_DECLARATION_NEG"),
                })),
                ...seriesMun.post_2024_status.map((p) => ({
                  ano: p.ano === 2026 ? "2026*" : String(p.ano),
                  v1: "MISSING_STRUCTURAL (Não publicado)",
                  v2: "MISSING_STRUCTURAL (Não publicado)",
                })),
              ]}
            />
          </div>
        </div>
      )}

      {tab === "depara" && (
        <div className="stack-grid">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Matriz Oficial De-Para ACERTAR / SNSA (SNIS vs SINISA)</h2>
            <div className="table-scroll">
              <table className="sci-table">
                <thead>
                  <tr>
                    <th scope="col">SINISA</th>
                    <th scope="col">SNIS</th>
                    <th scope="col">Nome Oficial</th>
                    <th scope="col">Fórmula SINISA</th>
                    <th scope="col">Comparabilidade</th>
                    {readingMode === "analitico" && <th scope="col">Condição Bloqueio &amp; Evidência</th>}
                    <th scope="col">Regra IARA</th>
                  </tr>
                </thead>
                <tbody>
                  {data.depara_comparability_matrix.map((row) => (
                    <tr key={`${row.indicador_sinisa}-${row.indicador_snis_historico}`}>
                      <td className="mono">{row.indicador_sinisa}</td>
                      <td className="mono">{row.indicador_snis_historico}</td>
                      <td>{row.nome_oficial}</td>
                      <td className="mono">{row.formula_sinisa_oficial}</td>
                      <td>
                        <span className={row.status_comparabilidade === "nao equivalente" ? "badge badge-sdc" : "badge badge-documentado"}>
                          {row.status_comparabilidade}
                        </span>
                      </td>
                      {readingMode === "analitico" && (
                        <td>
                          <small>{row.evidencia_empirica_rmb}</small>
                        </td>
                      )}
                      <td>{row.regra_de_uso_iara}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Auditoria GM 2024: Municípios Sem Prestador Formal de Esgoto (n=3)</h2>
            <div className="grid-3">
              {data.gm_2024_negative_declarations.map((mun) => (
                <article key={mun.cod_ibge_7} className="card">
                  <h3 style={{ marginTop: 0 }}>{mun.municipio}</h3>
                  <p>
                    <StateBadge state="MISSING_DECLARATION_NEG" customLabel="GM 2024 Esgoto = Não" />
                  </p>
                  <p className="tabular-nums">
                    <strong>Censo 2022 Esgoto Ligado:</strong> {mun.censo2022_esgoto_ligado_pct}%<br />
                    <strong>Fossa Rudimentar:</strong> {mun.censo2022_fossa_rudimentar_pct}%
                  </p>
                  <ul style={{ paddingLeft: "18px", fontSize: "0.875rem" }}>
                    {mun.gm_2024_services.map((srv) => (
                      <li key={srv.servico}>
                        <strong>{srv.servico}:</strong> {srv.existe_prestacao}
                        {srv.prestador ? ` (${srv.prestador})` : ""}
                      </li>
                    ))}
                  </ul>
                </article>
              ))}
            </div>
          </article>
        </div>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Guardrails e navegação contextual de M4">
        <h2 style={{ marginTop: 0 }}>Guardrails Metodológicos e Navegação Contextual</h2>
        <ul>
          {data.guardrails.map((g) => (
            <li key={g}>{g}</li>
          ))}
        </ul>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginTop: "12px" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/saude", "M4")}>
            Explorar M3 Saúde (A00-A09)
          </Link>
          <Link className="btn" to={buildModuleUrl("/clima", "M4")}>
            Explorar M5 Clima (INMET/ANA)
          </Link>
          <Link className="btn" to={buildModuleUrl("/territorio", "M4")}>
            Ver Cenários A-D em M2
          </Link>
          <Link className="btn" to={buildModuleUrl("/dados-qualidade", "M4")}>
            Auditar Taxonomia em M7
          </Link>
          <Link className="btn" to={buildModuleUrl("/laboratorio?aba=loo", "M4")}>
            Explorar LOO Saneamento em M6
          </Link>
          <Link className="btn" to={buildModuleUrl("/evidencias-metodos?aba=glossario", "M4")}>
            Glossário &amp; Fontes em M8
          </Link>
        </div>
      </section>

      <StoryTrail chapter={4} />
    </section>
  );
}
