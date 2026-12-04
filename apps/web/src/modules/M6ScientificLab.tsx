import { useEffect, useMemo, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { AccessibleChart } from "../components/AccessibleChart";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EditorialContrastBox } from "../components/EditorialContrastBox";
import { KpiCard } from "../components/KpiCard";
import { ReturnBreadcrumb } from "../components/ReturnBreadcrumb";
import { EpistemicBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import type { EChartsCoreOption } from "../components/echartsCore";
import { RMB_MUNICIPALITIES, useAppContext } from "../context/AppContext";
import { fetchLaboratory } from "../services/bundleClient";
import type { LaboratoryData, ReleaseEnvelope } from "../types/contracts";

type LabTab = "lags" | "nb2" | "diagnosticos" | "loo";
type LagWindow = "58m" | "64m";
type Nb2View = "explanatory24" | "stability72";

function resolveInitialTab(search: string): LabTab {
  const aba = new URLSearchParams(search).get("aba");
  if (aba === "nb2" || aba === "diagnosticos" || aba === "loo") return aba;
  return "lags";
}

export function M6ScientificLab() {
  const location = useLocation();
  const { territory, periodScope, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<LaboratoryData> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<LabTab>(() => resolveInitialTab(location.search));
  const [lagWindow, setLagWindow] = useState<LagWindow>("64m");
  const [nb2View, setNb2View] = useState<Nb2View>("explanatory24");
  const [nb2ScenarioFilter, setNb2ScenarioFilter] = useState<string>("TODOS");
  const [selectedPairKey, setSelectedPairKey] = useState<string>("Censo2022_Esgoto_Ligado|Taxa Bruta 100k");

  useEffect(() => {
    setTab(resolveInitialTab(location.search));
  }, [location.search]);

  useEffect(() => {
    let active = true;
    fetchLaboratory()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M6 Laboratório Científico");
      });
    return () => {
      active = false;
    };
  }, []);

  const selectedMunName = useMemo(
    () => RMB_MUNICIPALITIES.find((m) => m.cod === territory)?.name ?? "RMB Completa",
    [territory]
  );

  if (error) {
    return (
      <div className="container">
        <p className="card" role="alert">
          Erro ao carregar M6 Laboratório Científico: {error}
        </p>
      </div>
    );
  }
  if (!envelope) {
    return (
      <div className="container">
        <p className="card">Carregando M6 — Laboratório Científico (NB2, 4 Lags, Diagnósticos &amp; LOO)...</p>
      </div>
    );
  }

  const { data, transparency_card } = envelope;
  const tsDiag = data.belem_time_series_diagnostics;
  const gridSummary = data.nb2_stability_grid.summary;
  const sf = data.scientific_framing;

  const alerts: AlertItem[] = [
    {
      id: "m6-inconclusivo",
      title: "Status epistêmico: EXPLORATÓRIO / INCONCLUSIVO (70/72 modelos NB2 p >= 0,05)",
      detail:
        "A associação original chuva-AIH (rho = 0,3480 em 58m) não resistiu aos ajustes empregados (tendência, sazonalidade, HAC, GLSAR e Holm-Bonferroni). Ljung-Box >= 0,05 isolado não valida adequação causal.",
      auditPath: "/evidencias-metodos",
    },
    {
      id: "m6-scope-belem",
      title: "Restrição territorial: série mensal modela exclusivamente Belém (INMET A201)",
      detail:
        "Demais 6 municípios não têm estação INMET local (proibida extrapolação). Análise LOO transversal (n=8) tem potência de apenas 22,1% para rho = 0,50.",
      auditPath: "/clima",
    },
  ];

  // Aba 1: 4 lags simultâneos (proibido filtrar lag isolado)
  const lagRowsForWindow = data.lag_analysis
    .filter((r) => (lagWindow === "58m" ? r.serie_clima.includes("58m") : r.serie_clima.includes("64m")))
    .sort((a, b) => a.lag_meses - b.lag_meses);

  const lagChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    legend: { top: 0 },
    xAxis: { type: "category", data: lagRowsForWindow.map((r) => `Lag ${r.lag_meses}m`) },
    yAxis: { type: "value", name: "Spearman rho" },
    series: [
      {
        name: "Spearman Original (não ajustado)",
        type: "bar",
        itemStyle: { color: "#94A3B8" },
        data: lagRowsForWindow.map((r) => r.spearman_orig_rho),
        markLine: { data: [{ yAxis: 0, name: "Linha nula (rho = 0)" }], lineStyle: { color: "#B91C1C", type: "dashed" } },
      },
      {
        name: "Spearman Ajustado (tendência + sazonalidade)",
        type: "bar",
        itemStyle: {
          color: "#0F4C5C",
          decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [3, 3], rotation: Math.PI / 4 },
        },
        data: lagRowsForWindow.map((r) => r.spearman_ajustado_rho),
      },
    ],
  };

  // Aba 2: Modelos NB2 explicativos & grade 72
  const expRowsFiltered = data.nb2_explanatory_models.filter((r) =>
    lagWindow === "58m" ? r.serie_clima.includes("58m") : r.serie_clima.includes("64m")
  );
  const stabilityScenarios = ["TODOS", ...Array.from(new Set(data.nb2_stability_grid.models.map((m) => m.cenario_estabilidade)))];
  const stabilityFiltered = data.nb2_stability_grid.models.filter(
    (m) => nb2ScenarioFilter === "TODOS" || m.cenario_estabilidade === nb2ScenarioFilter
  );
  const visibleStabilityRows = readingMode === "editorial" ? stabilityFiltered.slice(0, 20) : stabilityFiltered;
  const dynamic64mLag0 = data.nb2_stability_grid.models.find(
    (m) => m.cenario_estabilidade === "JANELA_64M_KW08" && m.modelo === "NB2_Dinamico_HAC" && m.lag_meses === 0
  );
  const ljungBox12Dynamic64m = dynamic64mLag0?.ljungbox_lag12_p ?? 0.0168;
  const ljungBox6Dynamic64m = dynamic64mLag0?.ljungbox_lag6_p ?? 0.0671;
  const powerN8Pct = Number((data.loo_sensitivity.power_diagnostics.n8_alpha05.power_at_rho_0_50 * 100).toFixed(1));
  const powerN5Pct = Number((data.loo_sensitivity.power_diagnostics.n5_alpha05.power_at_rho_0_50 * 100).toFixed(1));

  // Aba 3: Cook's D Top 5
  const cooksTop5 = gridSummary.top5_influential_months;
  const cooksChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    xAxis: { type: "category", data: cooksTop5.map((c) => c.ano_mes) },
    yAxis: { type: "value", name: "Distância de Cook" },
    series: [
      {
        name: "Distância de Cook",
        type: "bar",
        data: cooksTop5.map((c) =>
          c.cooks_d >= 0.5
            ? { value: c.cooks_d, itemStyle: { color: "#B91C1C" } }
            : { value: c.cooks_d, itemStyle: { color: "#0072B2" } }
        ),
      },
    ],
  };

  // Aba 4: LOO
  const pairs = data.loo_sensitivity.pair_summaries;
  const activePair =
    pairs.find((p) => `${p.indicador}|${p.tipo_taxa}` === selectedPairKey) ?? pairs[0];
  const looRowsForPair = data.loo_sensitivity.exclusions.filter(
    (e) => e.indicador_saneamento === activePair.indicador && e.tipo_taxa === activePair.tipo_taxa
  );

  const looChartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    xAxis: {
      type: "category",
      data: looRowsForPair.map((e) => `Sem ${e.municipio_removido}`),
      axisLabel: { rotate: 25 },
    },
    yAxis: { type: "value", name: "Spearman rho (LOO)", min: -1, max: 1 },
    series: [
      {
        name: `rho sem municipio (ref=${activePair.spearman_rho})`,
        type: "bar",
        data: looRowsForPair.map((e) => ({
          value: e.rho_sem_municipio,
          itemStyle: {
            color: e.inversao_sinal ? "#D97706" : e.cod_ibge_7_removido === territory ? "#B91C1C" : "#0F4C5C",
          },
        })),
        markLine: {
          data: [
            { yAxis: 0, name: "Linha nula (0)" },
            { yAxis: activePair.spearman_rho, name: "Amostra completa" },
          ],
          lineStyle: { type: "dashed" },
        },
      },
    ],
  };

  return (
    <section className="container" aria-label="Módulo 6 Laboratório Científico">
      <ReturnBreadcrumb />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <h1 style={{ marginBottom: "4px" }}>M6 — Laboratório Científico (Belém NB2 &amp; LOO RMB)</h1>
          <p className="editorial-prose" style={{ marginTop: 0 }}>
            Auditoria reprodutível sem recálculo no cliente | Território global: <strong>{selectedMunName}</strong> | Período:{" "}
            <span className="mono">{periodScope}</span> | Modo: <strong>{readingMode === "analitico" ? "Analítico" : "Editorial"}</strong>.
          </p>
        </div>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <span className="badge badge-sdc">Inconclusivo / Não Causal</span>
          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ficha Universal de Transparência (11 campos)
          </button>
        </div>
      </div>

      {territory !== "RMB" && territory !== "1501402" && (
        <article
          className="card"
          role="region"
          aria-label="Aviso de restrição territorial da série mensal"
          style={{ marginTop: "12px", borderLeft: "4px solid var(--accent-partial)" }}
        >
          <strong>Nota territorial (HEUR-04):</strong> Você selecionou <strong>{selectedMunName}</strong>, mas os modelos mensais chuva-AIH (<code>58m</code>/<code>64m</code>, <code>NB2</code>) analisam{" "}
          <strong>exclusivamente Belém (INMET A201)</strong>. Seu município permanece destacado na aba <strong>Sensibilidade LOO (n=8)</strong>.
        </article>
      )}

      <ConsolidatedAlerts alerts={alerts} sourceModule="M6" />

      <EditorialContrastBox shows={data.editorial_contrast.shows} doesNotProve={data.editorial_contrast.does_not_prove} />

      <section style={{ marginTop: "16px" }} aria-label="Indicadores sintéticos do laboratório">
        <div className="grid-4">
          <KpiCard
            label="Grade de Estabilidade NB2"
            value={gridSummary.models_p_ge_005}
            state="VALID"
            unit={`de ${gridSummary.total_models_evaluated} modelos com p >= 0,05`}
            period="IRR [0,9138..1,1349]"
            note="Apenas 2/72 submodelos pontuais sem correção ficaram < 0,05"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Ljung-Box Lag 12 (64m Din.)"
            value={ljungBox12Dynamic64m}
            state="VALID"
            unit={`p-valor (< 0,05) vs Lag 6 p=${ljungBox6Dynamic64m}`}
            period="Belém 64m (2021-2026-06)"
            note="Indica autocorrelação sazonal residual não eliminada"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Ponto Mais Influente (Cook D)"
            value={gridSummary.top5_influential_months[0].cooks_d}
            state="VALID"
            unit={`em ${gridSummary.top5_influential_months[0].ano_mes} (hat=0,4523)`}
            period="Diagnóstico de influência"
            note="Exclusão de top-2 influentes não estabilizou efeito positivo"
            transparencyCard={transparency_card}
          />
          <KpiCard
            label="Potência Prospectiva LOO (n=8)"
            value={powerN8Pct}
            state="VALID"
            unit={`% para detectar rho=0,50 (${powerN5Pct}% em n=5)`}
            period="Saneamento x AIH 2025"
            note={`Desenho prospectivo (alpha=0,05); mínimo |rho|>=${data.loo_sensitivity.power_diagnostics.n8_alpha05.min_abs_spearman_p05}`}
            transparencyCard={transparency_card}
          />
        </div>
      </section>

      <section className="card" style={{ marginTop: "16px" }} aria-label="Organização científica separada (Bloco A1)">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "8px" }}>
          <h2 style={{ margin: 0 }}>Enquadramento Científico Separado (9 Blocos Auditáveis)</h2>
          <Link className="btn btn-link" to={buildModuleUrl("/evidencias-metodos?aba=protocolos", "M6")}>
            Conferir Protocolo Oficial em M8 &rarr;
          </Link>
        </div>
        <div className="grid-3" style={{ marginTop: "12px" }}>
          <div><strong>1. Pergunta científica:</strong> {sf.pergunta_cientifica}</div>
          <div><strong>2. Hipótese:</strong> {sf.hipotese}</div>
          <div><strong>3. Dados utilizados:</strong> {sf.dados_utilizados}</div>
          <div><strong>4. Desenho analítico:</strong> {sf.desenho_analitico}</div>
          <div><strong>5. Método estatístico:</strong> {sf.metodo_estatistico}</div>
          <div><strong>6. Resultado observado:</strong> {sf.resultado_observado}</div>
          <div><strong>7. Diagnósticos-chave:</strong> {sf.diagnosticos_chave}</div>
          <div><strong>8. Limitações:</strong> {sf.limitacoes}</div>
          <div><strong>9. Interpretação permitida:</strong> {sf.interpretacao_permitida}</div>
        </div>
      </section>

      <div className="card" style={{ marginTop: "16px", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "12px", alignItems: "center" }}>
        <div role="tablist" aria-label="Bancadas do Laboratório Científico" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" role="tab" aria-selected={tab === "lags"} className={`btn ${tab === "lags" ? "btn-primary" : ""}`} onClick={() => setTab("lags")}>
            Lags (0..3) &amp; Holm-Bonferroni
          </button>
          <button type="button" role="tab" aria-selected={tab === "nb2"} className={`btn ${tab === "nb2" ? "btn-primary" : ""}`} onClick={() => setTab("nb2")}>
            Modelos NB2 (58m / 64m &amp; Grade 72)
          </button>
          <button type="button" role="tab" aria-selected={tab === "diagnosticos"} className={`btn ${tab === "diagnosticos" ? "btn-primary" : ""}`} onClick={() => setTab("diagnosticos")}>
            Diagnósticos (Ljung-Box &amp; Cook D)
          </button>
          <button type="button" role="tab" aria-selected={tab === "loo"} className={`btn ${tab === "loo" ? "btn-primary" : ""}`} onClick={() => setTab("loo")}>
            Sensibilidade LOO (n=8 / n=5)
          </button>
        </div>

        {(tab === "lags" || tab === "nb2") && (
          <div role="group" aria-label="Selecionar janela da série de Belém" style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
            <button type="button" className={`btn ${lagWindow === "58m" ? "btn-primary" : ""}`} onClick={() => setLagWindow("58m")}>
              Janela 58m (KW-05: 2021-2025)
            </button>
            <button type="button" className={`btn ${lagWindow === "64m" ? "btn-primary" : ""}`} onClick={() => setLagWindow("64m")}>
              Janela 64m (KW-08: 2021-2026-06)
            </button>
          </div>
        )}
      </div>

      {tab === "lags" && (
        <div className="stack-grid">
          <AccessibleChart
            title={`Análise Conjunta dos 4 Lags (0..3 meses) em Belém — Janela ${lagWindow}`}
            unitSubtitle="Spearman rho bruto vs ajustado (resíduos após tendência + sazonalidade); todos os 4 lags juntos"
            summaryText="Exibição simultânea obrigatória dos lags 0, 1, 2 e 3. Mesmo onde o rho bruto parecia positivo (0,3480 em 58m lag 0), após ajuste e correção Holm-Bonferroni nenhum lag manteve associação estatística."
            option={lagChartOption}
            columns={[
              { key: "lag", label: "Lag" },
              { key: "n", label: "n meses", numeric: true },
              { key: "orig", label: "Spearman Orig (p / p_Holm)", numeric: true },
              { key: "adj", label: "Ajustado MBB (p_block / p_Holm)", numeric: true },
              { key: "hac", label: "HAC %/100mm (IC95% | p_Holm)", numeric: true },
              { key: "glsar", label: "GLSAR(2) %/100mm (p / LB6)", numeric: true },
            ]}
            rows={lagRowsForWindow.map((r) => ({
              lag: `Lag ${r.lag_meses}m`,
              n: r.n_observacoes,
              orig: `${r.spearman_orig_rho} (p=${r.spearman_orig_p_ingenuo} | Holm=${r.spearman_orig_p_holm_4lags ?? "N/A"})`,
              adj: `${r.spearman_ajustado_rho} ${r.mbb_ajustado_ci95} (p=${r.mbb_ajustado_block_p} | Holm=${r.mbb_ajustado_p_holm_4lags ?? "N/A"})`,
              hac: `${r.hac_pct_por_100mm}% ${r.hac_ci95_pct} (p=${r.hac_p_valor} | Holm=${r.hac_p_holm_4lags ?? "N/A"})`,
              glsar: `${r.glsar2_pct_por_100mm}% (p=${r.glsar2_p_valor} | LB6=${r.glsar2_ljungbox_lag6_p})`,
            }))}
          />

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Interpretação Temporal e Estrutura de Base em Belém</h2>
            <p className="editorial-prose">
              Decomposição de base (<code>n = {tsDiag.n_total_aih_months}</code> meses AIH, <code>{tsDiag.n_climate_kw05}m</code> KW-05 /{" "}
              <code>{tsDiag.n_climate_kw08_ext}m</code> KW-08): tendência linear + degrau pós-2022 + sazonalidade explicam{" "}
              <strong>R² = {tsDiag.ols_trend_seasonality_log_r2}</strong> da variância em log(AIH), com Ljung-Box original{" "}
              <code>p = {tsDiag.ljungbox_log_orig_lag6_p}</code> e residual OLS lag 6{" "}
              <code>p = {tsDiag.ljungbox_log_resid_lag6_p}</code>. Meses sem completude climaticamente válida em KW-05:{" "}
              <span className="mono">{tsDiag.missing_climate_months_kw05.join(", ")}</span>.
            </p>
          </article>
        </div>
      )}

      {tab === "nb2" && (
        <div className="stack-grid">
          <article className="card">
            <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
              <div>
                <h2 style={{ margin: 0 }}>Modelos Binomial Negativa (NB2) — Sem Seleção Pós-Hoc</h2>
                <p style={{ margin: "4px 0 0", fontSize: "0.875rem", color: "var(--text-secondary)" }}>
                  {gridSummary.models_p_ge_005}/{gridSummary.total_models_evaluated} especificações sem evidência estatística (p &gt;= 0,05 — não prova efeito nulo; especificações dependentes da mesma série de Belém, p HAC sem correção múltipla).{" "}
                  {gridSummary.nickell_hurwicz_note}
                </p>
              </div>
              <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                <button
                  type="button"
                  className={`btn ${nb2View === "explanatory24" ? "btn-primary" : ""}`}
                  onClick={() => setNb2View("explanatory24")}
                >
                  24 Especificações (KW-08.3 — {lagWindow})
                </button>
                <button
                  type="button"
                  className={`btn ${nb2View === "stability72" ? "btn-primary" : ""}`}
                  onClick={() => setNb2View("stability72")}
                >
                  Grade Completa 72 Modelos (KW-08.4)
                </button>
              </div>
            </div>

            {nb2View === "explanatory24" ? (
              <div className="table-scroll" style={{ marginTop: "12px" }}>
                <table className="sci-table">
                  <thead>
                    <tr>
                      <th scope="col">Especificação ({lagWindow})</th>
                      <th scope="col" className="num">Lag</th>
                      <th scope="col" className="num">n</th>
                      <th scope="col" className="num">Disp. Poisson</th>
                      <th scope="col" className="num">NB2 alpha / AIC</th>
                      <th scope="col" className="num">NB2 HAC IRR (+100mm)</th>
                      <th scope="col">IC95%</th>
                      <th scope="col" className="num">p HAC / p_Holm</th>
                      <th scope="col" className="num">LB lag 6 p</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expRowsFiltered.map((r) => (
                      <tr key={`${r.serie_clima}-${r.especificacao}-${r.lag_meses}`}>
                        <td><strong>{r.especificacao}</strong></td>
                        <td className="num">{r.lag_meses}m</td>
                        <td className="num">{r.n_obs}</td>
                        <td className="num">{r.poisson_dispersao_pearson}</td>
                        <td className="num">{r.nb2_alpha} / {r.nb2_aic}</td>
                        <td className="num">{r.nb2_hac_irr_100mm}</td>
                        <td className="mono">{r.nb2_hac_ci95}</td>
                        <td className="num">{r.nb2_hac_p} / <strong>{r.nb2_hac_p_holm_4lags}</strong></td>
                        <td className="num">{r.nb2_resid_lb6_p}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div style={{ marginTop: "12px" }}>
                <label htmlFor="nb2-scenario-filter">
                  <strong>Filtrar cenário de estabilidade (72 avaliados):</strong>{" "}
                  <select
                    id="nb2-scenario-filter"
                    className="select-control"
                    value={nb2ScenarioFilter}
                    onChange={(e) => setNb2ScenarioFilter(e.target.value)}
                  >
                    {stabilityScenarios.map((sc) => (
                      <option key={sc} value={sc}>{sc}</option>
                    ))}
                  </select>
                </label>
                <div className="table-scroll" style={{ marginTop: "10px" }}>
                  <table className="sci-table">
                    <thead>
                      <tr>
                        <th scope="col">Cenário</th>
                        <th scope="col">Modelo / Sazonalidade</th>
                        <th scope="col" className="num">Lag / n</th>
                        <th scope="col" className="num">IRR (IC95%)</th>
                        <th scope="col" className="num">p HAC</th>
                        <th scope="col" className="num">phi log(Y_t-1)</th>
                        <th scope="col" className="num">LB6 p / LB12 p</th>
                      </tr>
                    </thead>
                    <tbody>
                      {visibleStabilityRows.map((m, idx) => (
                        <tr key={`${m.cenario_estabilidade}-${m.modelo}-${m.lag_meses}-${idx}`}>
                          <td>
                            <strong>{m.cenario_estabilidade}</strong>
                            <br />
                            <small style={{ color: "var(--text-secondary)" }}>{m.descricao}</small>
                          </td>
                          <td>{m.modelo} ({m.sazonalidade})</td>
                          <td className="num">{m.lag_meses}m / n={m.n_obs}</td>
                          <td className="num">{m.irr_por_100mm} <span className="mono">{m.irr_ci95}</span></td>
                          <td className="num">{m.p_valor_hac}</td>
                          <td className="num">{formatTypedMetric(m.phi_logY_lag1.value, m.phi_logY_lag1.state)}</td>
                          <td className="num">{m.ljungbox_lag6_p} / <strong>{m.ljungbox_lag12_p}</strong></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {readingMode === "editorial" && stabilityFiltered.length > 20 && (
                  <p style={{ marginTop: "8px", marginBottom: 0, color: "var(--text-secondary)" }}>
                    Modo Editorial exibe os primeiros {visibleStabilityRows.length} de {stabilityFiltered.length} submodelos filtrados. Alterne para{" "}
                    <strong>Analítica Completa</strong> no cabeçalho para inspecionar todos os submodelos da grade.
                  </p>
                )}
              </div>
            )}
          </article>
        </div>
      )}

      {tab === "diagnosticos" && (
        <div className="stack-grid">
          <div className="grid-2">
            {data.diagnostics_guide.map((dg) => (
              <article key={dg.id} className="card">
                <h2 style={{ marginTop: 0, fontSize: "1.0625rem" }}>{dg.title}</h2>
                <p><strong>O que avalia:</strong> {dg.what_it_evaluates}</p>
                <p><strong>Por que é importante:</strong> {dg.why_it_matters}</p>
                <p><strong>Resultado observado:</strong> {dg.observed_result}</p>
                <p><strong>Critério de interpretação:</strong> {dg.interpretation_criterion}</p>
                <p><strong>Limitação:</strong> {dg.limitation}</p>
                <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "6px", fontSize: "0.8125rem" }}>
                  <span className="mono">{dg.source_artifact}</span>
                  <Link className="btn btn-link" to={buildModuleUrl(dg.m8_anchor, "M6")}>
                    Ver definição em M8
                  </Link>
                </div>
              </article>
            ))}
          </div>

          <AccessibleChart
            title="Top 5 Meses Mais Influentes (Distância de Cook — Modelos Mensais Belém)"
            unitSubtitle="Distância de Cook; pico crítico em 2023-01 (0,9326, hat = 0,4523)"
            summaryText="Meses individuais com maior influência combinada de alavancagem e resíduo. Não se deve excluir pontos apenas para obter significância estatística."
            option={cooksChartOption}
            columns={[
              { key: "ano_mes", label: "Mês" },
              { key: "aih", label: "AIHs Belém", numeric: true },
              { key: "cooks_d", label: "Cook D", numeric: true },
              { key: "hat", label: "Alavancagem (hat)", numeric: true },
              { key: "resid", label: "Resíduo Deviance", numeric: true },
            ]}
            rows={cooksTop5.map((c) => ({
              ano_mes: c.ano_mes,
              aih: c.aih,
              cooks_d: c.cooks_d,
              hat: c.hat,
              resid: c.resid_deviance,
            }))}
          />
        </div>
      )}

      {tab === "loo" && (
        <div className="stack-grid">
          <article className="card" style={{ borderLeft: "4px solid var(--accent-sdc)" }}>
            <h2 style={{ marginTop: 0 }}>Diagnóstico de Potência Prospectiva (Antes de Interpretar LOO)</h2>
            <p className="editorial-prose" style={{ marginBottom: 0 }}>
              Cálculo de <strong>potência prospectiva de desenho</strong> (Monte Carlo 3.000 simulações bivariadas normais, bicaudal <code>alpha = 0,05</code> — não é potência pós-hoc nem evidência independente de ausência de efeito): com <strong>n = 8</strong> municípios, o estudo tem{" "}
              <strong>{powerN8Pct}%</strong> de chance de detectar <code>rho = 0,50</code> (exigindo <code>|rho| &gt;= {data.loo_sensitivity.power_diagnostics.n8_alpha05.min_abs_spearman_p05}</code>). Na subamostra <strong>SINISA IES0001 (n = 5)</strong>, a potência assintótica cai para{" "}
              <strong>{powerN5Pct}%</strong> — e sob teste exato de permutação em <code>n = 5</code>, mesmo <code>|rho| = 0,90</code> resulta em <code>p = 0,0833 (&gt; 0,05)</code>.
            </p>
          </article>

          <article className="card">
            <label htmlFor="loo-pair-select">
              <strong>Selecionar par saneamento x desfecho (15 combinações documentadas):</strong>{" "}
              <select
                id="loo-pair-select"
                className="select-control"
                value={`${activePair.indicador}|${activePair.tipo_taxa}`}
                onChange={(e) => setSelectedPairKey(e.target.value)}
              >
                {pairs.map((p) => (
                  <option key={`${p.indicador}|${p.tipo_taxa}`} value={`${p.indicador}|${p.tipo_taxa}`}>
                    {p.indicador} x {p.tipo_taxa} (n={p.n}, ano={p.ano_taxa})
                  </option>
                ))}
              </select>
            </label>
            <div className="grid-3" style={{ marginTop: "12px" }}>
              <div><strong>Referência completa:</strong> rho = {activePair.spearman_rho} (p = {activePair.spearman_p})</div>
              <div><strong>Amplitude LOO:</strong> [{activePair.loo_rho_min}, {activePair.loo_rho_max}] (Delta max = {activePair.max_abs_delta_rho})</div>
              <div>
                <strong>Mais influente / Inversão de sinal:</strong> {activePair.most_influential_municipality} |{" "}
                <span className={activePair.loo_sign_flip ? "badge badge-partial" : "badge badge-documentado"}>
                  {activePair.loo_sign_flip ? "Inverte sinal em LOO" : "Sem inversão de sinal"}
                </span>
              </div>
            </div>
          </article>

          <AccessibleChart
            title={`Sensibilidade Leave-One-Out (LOO): ${activePair.indicador} x ${activePair.tipo_taxa}`}
            unitSubtitle="Spearman rho após remoção individual de cada município (proibido usar LOO como ranking municipal)"
            summaryText={`Estimativa de referência rho = ${activePair.spearman_rho}. Ao excluir cada município individualmente, rho varia entre ${activePair.loo_rho_min} e ${activePair.loo_rho_max} (município mais influente: ${activePair.most_influential_municipality}).`}
            option={looChartOption}
            columns={[
              { key: "mun", label: "Município Excluído" },
              { key: "ref", label: "rho Completo", numeric: true },
              { key: "sem", label: "rho Sem Município", numeric: true },
              { key: "delta", label: "Delta rho", numeric: true },
              { key: "p", label: "p sem mun.", numeric: true },
              { key: "flip", label: "Inversão Sinal?" },
            ]}
            rows={looRowsForPair.map((e) => ({
              mun: e.municipio_removido,
              ref: e.rho_amostra_completa,
              sem: e.rho_sem_municipio,
              delta: e.delta_rho_loo,
              p: e.p_sem_municipio,
              flip: e.inversao_sinal ? "Sim" : "Não",
            }))}
          />
        </div>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Desenhos não executados e navegação bidirecional M6-M8">
        <h2 style={{ marginTop: 0 }}>Desenhos Bloqueados e Integração Metodológica</h2>
        <ul>
          {data.non_executed_designs.map((d) => (
            <li key={d}>{d}</li>
          ))}
        </ul>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginTop: "12px" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/evidencias-metodos?aba=matriz", "M6")}>
            Ver Matriz de Evidências em M8
          </Link>
          <Link className="btn" to={buildModuleUrl("/evidencias-metodos?aba=protocolos", "M6")}>
            Protocolo dos 4 Desenhos em M8
          </Link>
          <Link className="btn" to={buildModuleUrl("/evidencias-metodos?aba=glossario", "M6")}>
            Glossário Estatístico em M8
          </Link>
          <Link className="btn" to={buildModuleUrl("/saude", "M6")}>
            Voltar aos dados de Saúde (M3)
          </Link>
          <Link className="btn" to={buildModuleUrl("/clima", "M6")}>
            Conferir cobertura A201 em M5
          </Link>
          <Link className="btn" to={buildModuleUrl("/dados-qualidade", "M6")}>
            Auditar matriz 8x10 em M7
          </Link>
        </div>
      </section>

      <StoryTrail chapter={6} />
    </section>
  );
}
