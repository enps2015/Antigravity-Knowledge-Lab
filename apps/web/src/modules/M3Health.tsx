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
import { fetchHealth } from "../services/bundleClient";
import type { HealthData, ReleaseEnvelope } from "../types/contracts";

type HealthTab = "serie_ponte" | "perfil_cid10" | "mensal_lag";
type Perspective = "MUNIC_RES" | "MUNIC_MOV";

export function M3Health() {
  const { territory, periodScope, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<HealthData> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<HealthTab>("serie_ponte");
  const [perspective, setPerspective] = useState<Perspective>("MUNIC_RES");

  useEffect(() => {
    let active = true;
    fetchHealth()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M3 Saude");
      });
    return () => {
      active = false;
    };
  }, []);

  const selectedMun = useMemo(
    () => envelope?.data.municipal_annual_series.find((m) => m.cod_ibge_7 === territory) ?? null,
    [envelope, territory]
  );

  if (error) {
    return (
      <div className="container">
        <p className="card" role="alert">
          Erro ao carregar M3 Saude: {error}
        </p>
      </div>
    );
  }
  if (!envelope) {
    return (
      <div className="container">
        <p className="card">Carregando modulo M3 Saude (SIH-RD / TABNET A00-A09)...</p>
      </div>
    );
  }

  const { data, transparency_card } = envelope;
  const bridge = data.reconciliation_bridge;

  const alerts: AlertItem[] = [
    {
      id: "m3-unit",
      title: "Unidade de registro SUS: AIH aprovada != pessoa unica != incidencia epidemiologica",
      detail:
        "Um mesmo paciente pode gerar mais de uma AIH. CID-10 A00-A09 (com 80,65% em A09 em 2025) e clinicamente inespecifico e nao prova isoladamente veiculacao hidrica.",
      auditPath: "/dados-qualidade",
    },
    {
      id: "m3-partial-sdc",
      title: "Periodo parcial 2026* (9 meses), fluxo RES vs MOV e SDC k >= 5",
      detail:
        "Proibido comparar volumes brutos de 2026* (9m, RDPA2601..2609) diretamente contra 2025 (12m). Obitos em AIH (MORTE==1) nao sao letalidade e VAL_TOT nao e custo economico total.",
      auditPath: "/dados-qualidade",
    },
  ];

  // Serie anual ajustada ao recorte territorial e perspectiva
  const rawAnnual = selectedMun ? selectedMun.series : data.rmb_annual_series;
  const annualYears = rawAnnual.map((r) => (r.ano_incompleto ? `${r.ano}*` : String(r.ano)));
  const annualMetrics = rawAnnual.map((r) => {
    if (perspective === "MUNIC_RES") {
      return r.ano === 2026 ? r.sih_rd_res_cmpt : r.sih_tabnet_res_atend;
    }
    return r.ano === 2026 ? r.sih_rd_mov_cmpt : r.sih_tabnet_loc_atend;
  });

  const annualChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    xAxis: { type: "category", data: annualYears, name: "Ano" },
    yAxis: { type: "value", name: "AIHs (!= pessoas)" },
    series: [
      {
        name: perspective === "MUNIC_RES" ? "AIHs por Residencia (MUNIC_RES)" : "AIHs por Atendimento (MUNIC_MOV)",
        type: "bar",
        data: annualMetrics.map((m, idx) =>
          annualYears[idx].endsWith("*")
            ? {
                value: m.value,
                itemStyle: {
                  color: "#E69F00",
                  decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
                },
              }
            : { value: m.value, itemStyle: { color: "#0F4C5C" } }
        ),
      },
    ],
  };

  const annualTableRows = rawAnnual.map((_r, idx) => {
    const metric = annualMetrics[idx];
    const extraRmb = !selectedMun ? data.rmb_annual_series[idx] : null;
    return {
      ano: annualYears[idx],
      contagem: formatTypedMetric(metric.value, metric.state),
      estado: metric.state,
      taxa_100k: extraRmb?.taxa_bruta_100k
        ? formatTypedMetric(extraRmb.taxa_bruta_100k.value, extraRmb.taxa_bruta_100k.state)
        : "Ver escopo RMB",
    };
  });

  // Faixa etaria (%) comparativo 2025 vs 2026*
  const ageOrder = ["<1 ano", "1-4 anos", "5-14 anos", "15-59 anos", "60+ anos"];
  const age2025 = ageOrder.map(
    (cat) =>
      data.epidemiological_profile.faixa_etaria.find(
        (x) => x.periodo_competencia === "2025_CMPT_12M" && x.categoria === cat
      ) ?? null
  );
  const age2026 = ageOrder.map(
    (cat) =>
      data.epidemiological_profile.faixa_etaria.find(
        (x) => x.periodo_competencia === "2026_CMPT_9M_PARCIAL" && x.categoria === cat
      ) ?? null
  );

  const ageChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: ageOrder },
    yAxis: { type: "value", name: "% no periodo" },
    series: [
      {
        name: "2025 (12m, n=1.318)",
        type: "bar",
        itemStyle: { color: "#0F4C5C" },
        data: age2025.map((a) => a?.pct_no_periodo.value ?? null),
      },
      {
        name: "2026* parcial (9m, n=930)",
        type: "bar",
        itemStyle: {
          color: "#E69F00",
          decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
        },
        data: age2026.map((a) => a?.pct_no_periodo.value ?? null),
      },
    ],
  };

  // Sexo (%) comparativo 2025 vs 2026*
  const sexCats = ["Feminino", "Masculino"];
  const sexChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: sexCats },
    yAxis: { type: "value", name: "% no periodo" },
    series: [
      {
        name: "2025 (12m)",
        type: "bar",
        itemStyle: { color: "#0F4C5C" },
        data: sexCats.map(
          (c) =>
            data.epidemiological_profile.sexo.find(
              (x) => x.periodo_competencia === "2025_CMPT_12M" && x.categoria === c
            )?.pct_no_periodo.value ?? null
        ),
      },
      {
        name: "2026* parcial (9m)",
        type: "bar",
        itemStyle: {
          color: "#0072B2",
          decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
        },
        data: sexCats.map(
          (c) =>
            data.epidemiological_profile.sexo.find(
              (x) => x.periodo_competencia === "2026_CMPT_9M_PARCIAL" && x.categoria === c
            )?.pct_no_periodo.value ?? null
        ),
      },
    ],
  };

  // Serie mensal 2025-01..2026-09
  const filteredMonthly = data.monthly_cmpt_series.filter((m) => {
    if (periodScope === "2025") return m.periodo_competencia === "2025_CMPT_12M";
    if (periodScope === "2026_PARCIAL") return m.periodo_competencia === "2026_CMPT_9M_PARCIAL";
    return true;
  });

  const monthlyChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    xAxis: {
      type: "category",
      data: filteredMonthly.map((m) => (m.ano_incompleto ? `${m.competencia_mes}*` : m.competencia_mes)),
    },
    yAxis: { type: "value", name: "AIHs/mes (MUNIC_RES)" },
    series: [
      {
        name: "AIHs por competencia",
        type: "line",
        smooth: false,
        itemStyle: { color: "#0F4C5C" },
        data: filteredMonthly.map((m) => m.n_aihs.value),
      },
    ],
  };

  const cidFiltered = data.cid10_subgroups.filter((row) => {
    if (periodScope === "2025") return row.periodo_competencia === "2025_CMPT_12M";
    if (periodScope === "2026_PARCIAL") return row.periodo_competencia === "2026_CMPT_9M_PARCIAL";
    return true;
  });

  const activePeriodKey = periodScope === "2026_PARCIAL" ? "2026_CMPT_9M_PARCIAL" : "2025_CMPT_12M";
  const territorialRows = data.territorial_sih_rd_periods[activePeriodKey]?.[perspective] ?? [];

  return (
    <section className="container" aria-label="Modulo 3 Saude">
      <ReturnBreadcrumb />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <h1 style={{ marginBottom: "4px" }}>M3 — Saude (SIH-RD / TABNET CID-10 A00-A09)</h1>
          <p className="editorial-prose" style={{ marginTop: 0 }}>
            Recorte: <strong>{selectedMun ? selectedMun.municipio : "RMB (8 municipios)"}</strong> | Perspectiva:{" "}
            <strong>{perspective === "MUNIC_RES" ? "Residencia do Paciente (MUNIC_RES)" : "Local de Atendimento (MUNIC_MOV)"}</strong> | Periodo global:{" "}
            <span className="mono">{periodScope}</span>.
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ficha Universal de Transparencia (11 campos)
          </button>
        </div>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M3" />

      <EditorialContrastBox shows={data.editorial_contrast.shows} doesNotProve={data.editorial_contrast.does_not_prove} />

      <section style={{ marginTop: "16px" }} aria-label="Ponte publica e KPIs SIH-RD">
        <div className="grid-4">
          <KpiCard
            label="Universo SIH-RD Publico (2025-2026*)"
            value={bridge.interim_total}
            state="VALID"
            unit="AIHs (RDPA2501..2609)"
            period="2025 + 2026* 9m"
            note={`${bridge.res_rmb_total} residentes RMB + ${bridge.excluded_nonresidents_mov_rmb} nao residentes`}
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Residentes RMB (2025 completo)"
            value={bridge.res_rmb_2025}
            state="VALID"
            unit="AIHs A00-A09 (!= pessoas)"
            period="2025 (12 meses)"
            note="52,73% em menores de 5 anos; 99,47% urgencia"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Residentes RMB (2026* parcial)"
            value={bridge.res_rmb_2026_parcial}
            state="PARTIAL_PERIOD"
            unit="AIHs A00-A09 (9 meses)"
            period="Jan-Set 2026* (parcial)"
            note="Proibido comparar volume bruto diretamente com 2025"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Nao Residentes Atendidos na RMB"
            value={bridge.excluded_nonresidents_mov_rmb}
            state="VALID"
            unit="AIHs excluidas da carga RMB"
            period="2025 (84) + 2026* (93)"
            note="Belem 118 | Castanhal 44 | Barcarena 6 | Marituba+Ananindeua 9 (SDC)"
            transparencyCard={transparency_card}
          />
        </div>
      </section>

      <div className="card" style={{ marginTop: "16px", display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "12px", alignItems: "center" }}>
        <div role="group" aria-label="Alternar perspectiva residencia versus atendimento" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button
            type="button"
            className={`btn ${perspective === "MUNIC_RES" ? "btn-primary" : ""}`}
            aria-pressed={perspective === "MUNIC_RES"}
            onClick={() => setPerspective("MUNIC_RES")}
          >
            Residencia (MUNIC_RES)
          </button>
          <button
            type="button"
            className={`btn ${perspective === "MUNIC_MOV" ? "btn-primary" : ""}`}
            aria-pressed={perspective === "MUNIC_MOV"}
            onClick={() => setPerspective("MUNIC_MOV")}
          >
            Atendimento (MUNIC_MOV)
          </button>
        </div>

        <div role="tablist" aria-label="Secoes do modulo Saude" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" role="tab" aria-selected={tab === "serie_ponte"} className={`btn ${tab === "serie_ponte" ? "btn-primary" : ""}`} onClick={() => setTab("serie_ponte")}>
            Serie &amp; Ponte RES/MOV
          </button>
          <button type="button" role="tab" aria-selected={tab === "perfil_cid10"} className={`btn ${tab === "perfil_cid10" ? "btn-primary" : ""}`} onClick={() => setTab("perfil_cid10")}>
            Perfil Clinico &amp; CID-10 (SDC)
          </button>
          <button type="button" role="tab" aria-selected={tab === "mensal_lag"} className={`btn ${tab === "mensal_lag" ? "btn-primary" : ""}`} onClick={() => setTab("mensal_lag")}>
            Mensal &amp; Lag DT_INTER
          </button>
        </div>
      </div>

      {tab === "serie_ponte" && (
        <div className="stack-grid">
          <AccessibleChart
            title={`Serie Anual de Internacoes A00-A09 (${perspective}) — ${selectedMun ? selectedMun.municipio : "RMB Completa"}`}
            unitSubtitle="AIHs aprovadas SUS (!= pessoas unicas; celulas <5 suprimidas por SDC)"
            summaryText="Serie anual comparando TabNet (2017-2025) e SIH-RD (2025-2026* parcial 9m). Zeros locais sao reais (ZERO_REAL) e pares pequenos Benevides/Sta Barbara seguem suprimidos quando <5."
            option={annualChartOption}
            columns={[
              { key: "ano", label: "Ano" },
              { key: "contagem", label: `AIHs (${perspective})`, numeric: true },
              { key: "estado", label: "Estado do Dado" },
              { key: "taxa_100k", label: "Taxa bruta 100k (RMB)", numeric: true },
            ]}
            rows={annualTableRows}
          />

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Distribuicao Municipal SIH-RD ({activePeriodKey} — {perspective})</h2>
            <p className="editorial-prose" style={{ marginTop: 0 }}>
              Benevides e Santa Barbara do Para permanecem reagrupadas em <code>MUNIC_RES</code> sob controle de divulgacao estatistica (<code>SDC k &gt;= 5</code>). Dos{" "}
              <strong>{bridge.res_rmb_total}</strong> residentes RMB, <strong>{bridge.res_rmb_mov_rmb}</strong> internaram na propria RMB e <strong>{bridge.res_rmb_mov_fora_rmb}</strong> em outros municipios do Para.
            </p>
            <div className="table-scroll">
              <table className="sci-table">
                <thead>
                  <tr>
                    <th scope="col">Categoria Territorial</th>
                    <th scope="col" className="num">AIHs (!= pessoas)</th>
                    <th scope="col" className="num">% no Periodo</th>
                    <th scope="col">Status SDC</th>
                  </tr>
                </thead>
                <tbody>
                  {territorialRows.map((row) => (
                    <tr key={`${row.periodo_competencia}-${row.categoria}`}>
                      <td>{row.categoria}</td>
                      <td className="num">{formatTypedMetric(row.n_aihs.value, row.n_aihs.state)}</td>
                      <td className="num">{formatTypedMetric(row.pct_no_periodo.value, row.pct_no_periodo.state, "%")}</td>
                      <td>{row.status_divulgacao}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>
        </div>
      )}

      {tab === "perfil_cid10" && (
        <div className="stack-grid">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Subgrupos CID-10 (A00-A09) sob Portao SDC k &gt;= 5</h2>
            <p className="editorial-prose" style={{ marginTop: 0 }}>
              <code>A09</code> representa 80,65% (2025) e 76,77% (2026*) das internacoes, mas e clinicamente inespecifica e nao comprova veiculacao hidrica. Percentuais de urgencia, obitos &lt; 5 e fracoes complementares estao suprimidos por SDC.
            </p>
            <div className="table-scroll">
              <table className="sci-table">
                <thead>
                  <tr>
                    <th scope="col">Periodo</th>
                    <th scope="col">Subgrupo CID-10</th>
                    <th scope="col" className="num">AIHs</th>
                    <th scope="col" className="num">% AIHs</th>
                    <th scope="col" className="num">% &lt;5 anos</th>
                    <th scope="col" className="num">% Urgencia</th>
                    <th scope="col" className="num">Mediana Perm. (d)</th>
                    <th scope="col" className="num">Obitos AIH (!= letalidade)</th>
                    {readingMode === "analitico" && <th scope="col" className="num">Repasse SIH VAL_TOT (R$ != custo)</th>}
                  </tr>
                </thead>
                <tbody>
                  {cidFiltered.map((sg) => (
                    <tr key={`${sg.periodo_competencia}-${sg.categoria_cid10}`}>
                      <td className="mono">{sg.ano_incompleto ? "2026* (9m)" : "2025 (12m)"}</td>
                      <td>
                        <strong>{sg.categoria_cid10}</strong> — {sg.descricao_cid10}
                        <br />
                        <small style={{ color: "var(--text-secondary)" }}>{sg.nota_epistemica_transmissao}</small>
                      </td>
                      <td className="num">{formatTypedMetric(sg.n_aihs.value, sg.n_aihs.state)}</td>
                      <td className="num">{formatTypedMetric(sg.pct_aihs.value, sg.pct_aihs.state, "%")}</td>
                      <td className="num">
                        {sg.pct_lt5_anos.state === "SUPPRESSED_SDC" ? (
                          <StateBadge state="SUPPRESSED_SDC" />
                        ) : (
                          `${sg.pct_lt5_anos.value}%`
                        )}
                      </td>
                      <td className="num">
                        <StateBadge state="SUPPRESSED_SDC" customLabel="Suprimido SDC (<5 eletivos)" />
                      </td>
                      <td className="num">{sg.dias_perm_mediana.toFixed(1)}</td>
                      <td className="num">
                        {sg.obitos_n.state === "SUPPRESSED_SDC" ? (
                          <StateBadge state="SUPPRESSED_SDC" />
                        ) : (
                          `${sg.obitos_n.value} (MORTE==1)`
                        )}
                      </td>
                      {readingMode === "analitico" && (
                        <td className="num">{sg.val_tot_soma_brl.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}</td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>

          <div className="grid-2">
            <AccessibleChart
              title="Distribuicao Percentual por Faixa Etaria (% no periodo)"
              unitSubtitle="% de AIHs por faixa etaria (concentracao em menores de 5 anos)"
              summaryText="Menores de 5 anos (<1 ano e 1-4 anos) somam 52,73% das AIHs em 2025 (12m) e 48,28% em 2026* parcial (9m)."
              option={ageChartOption}
              columns={[
                { key: "faixa", label: "Faixa Etaria" },
                { key: "n25", label: "AIHs 2025", numeric: true },
                { key: "p25", label: "% 2025", numeric: true },
                { key: "n26", label: "AIHs 2026*", numeric: true },
                { key: "p26", label: "% 2026*", numeric: true },
              ]}
              rows={ageOrder.map((cat, idx) => ({
                faixa: cat,
                n25: age2025[idx]?.n_aihs.value ?? "N/A",
                p25: age2025[idx]?.pct_no_periodo.value != null ? `${age2025[idx]!.pct_no_periodo.value}%` : "N/A",
                n26: age2026[idx]?.n_aihs.value ?? "N/A",
                p26: age2026[idx]?.pct_no_periodo.value != null ? `${age2026[idx]!.pct_no_periodo.value}%` : "N/A",
              }))}
            />

            <AccessibleChart
              title="Distribuicao Percentual por Sexo (% no periodo)"
              unitSubtitle="% de AIHs por sexo registrado na AIH"
              summaryText="Equilibrio relativo entre sexos em 2025 (50,3% Masculino / 49,7% Feminino) e 2026* parcial (52,04% Feminino / 47,96% Masculino)."
              option={sexChartOption}
              columns={[
                { key: "sexo", label: "Sexo" },
                { key: "n25", label: "AIHs 2025", numeric: true },
                { key: "p25", label: "% 2025", numeric: true },
                { key: "n26", label: "AIHs 2026*", numeric: true },
                { key: "p26", label: "% 2026*", numeric: true },
              ]}
              rows={sexCats.map((cat) => {
                const r25 = data.epidemiological_profile.sexo.find((x) => x.periodo_competencia === "2025_CMPT_12M" && x.categoria === cat);
                const r26 = data.epidemiological_profile.sexo.find((x) => x.periodo_competencia === "2026_CMPT_9M_PARCIAL" && x.categoria === cat);
                return {
                  sexo: cat,
                  n25: r25?.n_aihs.value ?? "N/A",
                  p25: r25?.pct_no_periodo.value != null ? `${r25.pct_no_periodo.value}%` : "N/A",
                  n26: r26?.n_aihs.value ?? "N/A",
                  p26: r26?.pct_no_periodo.value != null ? `${r26.pct_no_periodo.value}%` : "N/A",
                };
              })}
            />
          </div>

          <div className="grid-3">
            <article className="card">
              <h3 style={{ marginTop: 0 }}>Carater de Atendimento (Urgencia)</h3>
              <p>
                <strong>2025 (12m):</strong> 99,47% Urgencia (1.311 AIHs) vs 0,53% Eletivo (7 AIHs).
              </p>
              <p>
                <strong>2026* (9m):</strong> &gt;99% <StateBadge state="SUPPRESSED_SDC" customLabel="Suprimido SDC (<5 eletivos)" />
              </p>
            </article>
            <article className="card">
              <h3 style={{ marginTop: 0 }}>Permanencia Zero Real (DIAS_PERM == 0)</h3>
              <p>
                Alta/movimentacao no mesmo dia nao e valor ausente: <StateBadge state="ZERO_REAL" />
              </p>
              <p className="tabular-nums">
                <strong>2025:</strong> {data.dias_perm_zeros_reais["2025"]} registros = 0 dias | <strong>2026*:</strong>{" "}
                {data.dias_perm_zeros_reais["2026_parcial"]} registros = 0 dias.
              </p>
            </article>
            <article className="card">
              <h3 style={{ marginTop: 0 }}>Obitos Hospitalares (MORTE == 1)</h3>
              <p>
                <strong>2025:</strong> 23 obitos intra-hospitalares (1,75% das AIHs) | <strong>2026* (9m):</strong> 15 (1,61%).
              </p>
              <p className="editorial-prose" style={{ fontSize: "0.875rem", marginBottom: 0 }}>
                Reflete apenas encerramento de AIH com obito; <strong>nao equivale a letalidade epidemiologica</strong>.
              </p>
            </article>
          </div>
        </div>
      )}

      {tab === "mensal_lag" && (
        <div className="stack-grid">
          <AccessibleChart
            title="Competencias Mensais SIH-RD (2025-01 a 2026-09*)"
            unitSubtitle="AIHs de residentes RMB por mes de processamento (ANO_CMPT)"
            summaryText="Serie mensal de faturamento SIH-RD (2025 completo e 2026* parcial Jan-Set). O pico de processamento em 2026-08 (235 AIHs) reflete dinamicas administrativas e atraso de faturamento."
            option={monthlyChartOption}
            columns={[
              { key: "mes", label: "Competencia (CMPT)" },
              { key: "aihs", label: "AIHs RMB", numeric: true },
              { key: "pct", label: "% no Periodo", numeric: true },
              { key: "tipo", label: "Status Periodo" },
            ]}
            rows={filteredMonthly.map((m) => ({
              mes: m.ano_incompleto ? `${m.competencia_mes}*` : m.competencia_mes,
              aihs: formatTypedMetric(m.n_aihs.value, m.n_aihs.state),
              pct: formatTypedMetric(m.pct_no_periodo.value, m.pct_no_periodo.state, "%"),
              tipo: m.ano_incompleto ? "PARTIAL_PERIOD" : "VALID",
            }))}
          />

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Defasagem de Processamento: DT_INTER 2024 Faturada em 2025</h2>
            <p className="editorial-prose">
              Em Belem, <strong>{data.processing_lag_summary.belem_lag_2024_in_2025_count} AIHs</strong> ocorridas em out–dez/2024 foram processadas apenas nas competencias de jan–mar/2025:{" "}
              <strong>{data.processing_lag_summary.belem_lag_months_distribution["3"]}</strong> (92,55%) com lag de 3 meses e{" "}
              <strong>{data.processing_lag_summary.belem_lag_months_distribution["1_a_2"]}</strong> (7,45%, reagrupado SDC) com lag de 1–2 meses.
            </p>
            <div className="table-scroll">
              <table className="sci-table">
                <thead>
                  <tr>
                    <th scope="col">Eixo</th>
                    <th scope="col">Categoria</th>
                    <th scope="col" className="num">AIHs Total</th>
                    <th scope="col" className="num">% do Total (188)</th>
                    <th scope="col">Regra SDC</th>
                  </tr>
                </thead>
                <tbody>
                  {data.processing_lag_summary.public_rows.map((r, i) => (
                    <tr key={`${r.eixo_agregacao}-${r.categoria}-${i}`}>
                      <td>{r.eixo_agregacao}</td>
                      <td>{r.categoria}</td>
                      <td className="num">{r.n_aihs_total}</td>
                      <td className="num">{r.pct_no_total_188}%</td>
                      <td>{r.regra_sdc}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>
        </div>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Guardrails e navegacao contextual de M3">
        <h2 style={{ marginTop: 0 }}>Navegacao Contextual e Guardrails Preservados</h2>
        <ul>
          {data.guardrails.map((g) => (
            <li key={g}>{g}</li>
          ))}
        </ul>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginTop: "12px" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/saneamento", "M3")}>
            Contrastar com M4 Saneamento
          </Link>
          <Link className="btn" to={buildModuleUrl("/clima", "M3")}>
            Contrastar com M5 Clima
          </Link>
          <Link className="btn" to={buildModuleUrl("/territorio", "M3")}>
            Ver cenarios em M2
          </Link>
          <Link className="btn" to={buildModuleUrl("/dados-qualidade", "M3")}>
            Auditar Portao SDC em M7
          </Link>
          <Link className="btn" to={buildModuleUrl("/laboratorio", "M3")}>
            Explorar Serie Belem em M6
          </Link>
          <Link className="btn" to={buildModuleUrl("/evidencias-metodos?aba=protocolos", "M3")}>
            Ver Protocolo em M8
          </Link>
        </div>
      </section>

      <StoryTrail chapter={3} />
    </section>
  );
}
