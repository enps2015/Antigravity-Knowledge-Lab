import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import type { EChartsCoreOption } from "../components/echartsCore";
import { AccessibleChart } from "../components/AccessibleChart";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EditorialContrastBox } from "../components/EditorialContrastBox";
import { KpiCard } from "../components/KpiCard";
import { ProjectStoryHero } from "../components/ProjectStoryHero";
import { EpistemicBadge, StateBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import { TerritoryPanorama } from "../components/TerritoryPanorama";
import { useAppContext } from "../context/AppContext";
import { fetchOverview } from "../services/bundleClient";
import type { OverviewData, ReleaseEnvelope } from "../types/contracts";

export function M1Overview() {
  const { territory, readingMode, openTransparencyCard } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<OverviewData> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetchOverview()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar Visao Geral");
      });
    return () => {
      active = false;
    };
  }, []);

  const selectedMun = useMemo(() => {
    if (!envelope || territory === "RMB") return null;
    return envelope.data.municipalities.find((m) => m.cod_ibge_7 === territory) ?? null;
  }, [envelope, territory]);

  if (error) {
    return (
      <section className="container main-content" role="alert">
        <div className="card" style={{ borderColor: "var(--system-error-border)", background: "var(--system-error-bg)" }}>
          <span className="badge badge-error">EST-02 Erro Tecnico</span>
          <h1>Nao foi possivel carregar M1 — Visao Geral</h1>
          <p>{error}</p>
        </div>
      </section>
    );
  }

  if (!envelope) {
    return (
      <section className="container main-content" aria-busy="true">
        <div className="card">
          <span className="badge badge-documentado">EST-01 Carregando</span>
          <h1>M1 — Visao Geral</h1>
          <p>Carregando pacote publico validado...</p>
        </div>
      </section>
    );
  }

  const { data, transparency_card } = envelope;

  const alerts: AlertItem[] = [
    {
      id: "al-ibge-2023",
      title: "IBGE 2023 ausente oficial",
      detail: "IBGE nao publicou Estimativas_2023 devido ao Censo 2022; mantido nulo sem interpolacao.",
      auditPath: "/dados-qualidade",
    },
    {
      id: "al-2026-partial",
      title: "2026* parcial (Jan-Set / 9 meses)",
      detail: "Competencias RDPA2601..2609 estao incompletas; nao comparar volume diretamente contra 2025 (12m).",
      auditPath: "/dados-qualidade",
    },
    {
      id: "al-ana-inmet",
      title: "INMET 2/8 mun. e ANA indisponivel",
      detail: data.ana_status.message,
      auditPath: "/dados-qualidade",
    },
  ];

  const kpiCards = selectedMun
    ? [
        {
          id: "mun-pop-22",
          label: `Populacao ${selectedMun.municipio} (Censo 2022)`,
          value: selectedMun.pop_censo_2022,
          unit: "habitantes (2023: Nao publicado)",
          period: "Censo 2022",
          note: `Estimativa 2025: ${formatTypedMetric(selectedMun.pop_2025.value, selectedMun.pop_2025.state)} hab.`,
        },
        {
          id: "mun-aih-25",
          label: `AIHs A00-A09 ${selectedMun.municipio} (2025)`,
          value: selectedMun.aih_res_2025,
          unit: "AIHs aprovadas SUS (!= pessoas)",
          period: "2025 (12 meses, MUNIC_RES)",
          note: `Por local atendimento (MOV): ${formatTypedMetric(selectedMun.aih_loc_2025.value, selectedMun.aih_loc_2025.state)}.`,
        },
        {
          id: "mun-aih-26",
          label: `AIHs A00-A09 ${selectedMun.municipio} (2026* parcial)`,
          value: selectedMun.aih_res_2026_parcial_9m,
          unit: "AIHs aprovadas SUS* (!= pessoas)",
          period: "Jan-Set 2026* (9 meses)",
          note: selectedMun.observacao_2026,
        },
        {
          id: "mun-inmet-sinisa",
          label: `Esgoto SINISA 2024 & INMET (${selectedMun.municipio})`,
          value: selectedMun.sinisa2024_ies0001_pct,
          unit: "% esgoto IES0001 | Censo 2022: " + `${selectedMun.censo2022_esgoto_ligado_pct.value}%`,
          period: "SINISA 2024 / INMET",
          note: selectedMun.has_inmet_local
            ? `Estacao INMET local ativa: ${selectedMun.estacao_inmet}.`
            : "Sem estacao INMET local (nao extrapolar de Belem).",
        },
      ]
    : data.kpis;

  const seriesRows = selectedMun ? selectedMun.series : data.annual_series;
  const chartYears = seriesRows.map((r) => (r.ano_incompleto ? `${r.ano}*` : String(r.ano)));
  const chartValues = seriesRows.map((r) => {
    if ("aih_res_a00_a09" in r) {
      return r.aih_res_a00_a09.value;
    }
    return r.ano === 2026 ? r.sih_rd_res_a00_a09.value : r.sih_tabnet_res_a00_a09.value;
  });

  const chartOption: EChartsCoreOption = {
    tooltip: { trigger: "axis" },
    xAxis: { type: "category", data: chartYears, name: "Ano" },
    yAxis: { type: "value", name: "AIHs (!= pessoas)" },
    series: [
      {
        name: "AIHs A00-A09 (MUNIC_RES)",
        type: "bar",
        data: chartValues.map((v, idx) =>
          chartYears[idx].endsWith("*")
            ? {
                value: v,
                itemStyle: {
                  color: "#E69F00",
                  decal: { symbol: "rect", dashArrayX: [1, 0], dashArrayY: [4, 4], rotation: Math.PI / 4 },
                },
              }
            : { value: v, itemStyle: { color: "#0072B2" } }
        ),
      },
    ],
  };

  const chartTableRows = seriesRows.map((r) => {
    const aihMetric = "aih_res_a00_a09" in r ? r.aih_res_a00_a09 : r.ano === 2026 ? r.sih_rd_res_a00_a09 : r.sih_tabnet_res_a00_a09;
    return {
      ano: r.ano_incompleto ? `${r.ano}* (parcial 9m)` : String(r.ano),
      pop: formatTypedMetric(r.pop_ibge.value, r.pop_ibge.state),
      aih: formatTypedMetric(aihMetric.value, aihMetric.state),
      estado_pop: r.pop_ibge.state,
    };
  });

  const navWithCtx = (path: string) => `${path}?territorio=${territory}&modo=${readingMode}`;

  return (
    <section className="container main-content" aria-label="M1 Visao Geral">
      <ProjectStoryHero />
      <TerritoryPanorama municipalities={data.municipalities} />

      <div className="module-header">
        <div style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap", marginBottom: "8px" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <span className="badge badge-exercitado">Modelagem Belem: Inconclusivo</span>
          <StateBadge state={data.ana_status.state} customLabel="ANA/SNIRH: Omitida (401/404/500)" />
        </div>
        <h1>M1 — Visao Geral | Agua, Saneamento &amp; Saude na RMB</h1>
        <p className="editorial-prose">
          {selectedMun
            ? `Recorte ativo: ${selectedMun.municipio} (IBGE ${selectedMun.cod_ibge_7}) dentro da ${data.territory_scope.name}.`
            : `Panorama integrado dos ${data.territory_scope.municipalities_count} municipios da ${data.territory_scope.name} (${data.territory_scope.pre_2023_count} ate 2022; Barcarena vigente desde ${data.territory_scope.barcarena_vigencia_inicio}).`}
        </p>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M1" />

      <EditorialContrastBox
        shows={data.editorial_contrast.shows}
        doesNotProve={data.editorial_contrast.does_not_prove}
      />

      <article
        className="card"
        style={{ marginTop: "12px", borderLeft: "4px solid var(--accent-sdc)" }}
        aria-label="Limites epidemiologicos essenciais das internacoes A00-A09"
      >
        <strong>Nota metodologica em tela:</strong> Cada <strong>AIH aprovada</strong> representa episodio hospitalar SUS (<strong>nao equivale a pessoa unica nem a incidencia populacional</strong>), e os codigos <strong>CID-10 A00-A09</strong> agrupam diarreias e gastroenterites de etiologia multicausal (nao exclusivamente veiculacao hidrica).
      </article>

      <section style={{ marginTop: "24px" }} aria-label="Indicadores chave">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", marginBottom: "12px" }}>
          <h2 style={{ margin: 0 }}>Indicadores Publicos Disponiveis</h2>
          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ficha Universal de Transparencia (11 campos)
          </button>
        </div>
        <div className="grid-4">
          {kpiCards.map((k) => (
            <KpiCard
              key={k.id}
              label={k.label}
              value={k.value.value}
              state={k.value.state}
              unit={k.unit}
              period={k.period}
              note={k.note}
              transparencyCard={transparency_card}
            />
          ))}
        </div>
      </section>

      <div style={{ marginTop: "24px" }}>
        <AccessibleChart
          title={`Evolucao Anual de Internacoes A00-A09 — ${selectedMun ? selectedMun.municipio : "RMB (8 municipios)"}`}
          unitSubtitle="AIHs aprovadas SUS (!= pessoas unicas; 2026* em hachura = 9 meses parciais)"
          summaryText="Serie anual de internacoes aprovadas por residencia (TabNet 2017-2025 e SIH-RD 2026* parcial 9m). Populacao 2023 permanece ausente oficial sem interpolacao."
          option={chartOption}
          columns={[
            { key: "ano", label: "Ano" },
            { key: "pop", label: "Populacao IBGE (estado)", numeric: true },
            { key: "aih", label: "AIHs A00-A09 (!= pessoas)", numeric: true },
            { key: "estado_pop", label: "Estado Demografico" },
          ]}
          rows={chartTableRows}
        />
      </div>

      {readingMode === "analitico" && (
        <section className="card" style={{ marginTop: "24px" }} aria-label="Cobertura analitica por dominio">
          <h2 style={{ marginTop: 0 }}>Cobertura por Dominio (2017-2026*) — Modo Analitico</h2>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Variavel / Dominio</th>
                  <th scope="col">2017-2022</th>
                  <th scope="col">2023</th>
                  <th scope="col">2024</th>
                  <th scope="col">2025</th>
                  <th scope="col">2026* parcial</th>
                </tr>
              </thead>
              <tbody>
                {data.domain_coverage.map((row) => (
                  <tr key={row.variavel}>
                    <td>
                      <strong>{row.descricao}</strong>
                    </td>
                    <td>{row.y_2017} .. {row.y_2022}</td>
                    <td>{row.y_2023}</td>
                    <td>{row.y_2024}</td>
                    <td>{row.y_2025}</td>
                    <td>{row.y_2026}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section className="card" style={{ marginTop: "24px" }} aria-label="Navegacao contextual para demais modulos">
        <h2 style={{ marginTop: 0 }}>Proximos Passos e Fontes</h2>
        <p className="editorial-prose">
          <strong>Fontes:</strong> {transparency_card.fonte}.{" "}
          <strong>Limitacao principal:</strong> {transparency_card.limitacoes[0]}.
        </p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          <Link className="btn btn-primary" to={navWithCtx("/territorio")}>
            Explorar M2 Inteligencia Territorial (Cenarios A-D)
          </Link>
          <Link className="btn" to={navWithCtx("/dados-qualidade")}>
            Auditar Cobertura e SDC em M7
          </Link>
          <Link className="btn" to={navWithCtx("/saude") + "&from=M1"}>
            M3 Saude (SIH-RD &amp; CID-10)
          </Link>
          <Link className="btn" to={navWithCtx("/saneamento") + "&from=M1"}>
            M4 Saneamento (SNIS | SINISA)
          </Link>
          <Link className="btn" to={navWithCtx("/clima") + "&from=M1"}>
            M5 Clima (INMET &amp; ANA)
          </Link>
          <Link className="btn" to={navWithCtx("/laboratorio") + "&from=M1"}>
            M6 Laboratorio Cientifico
          </Link>
          <Link className="btn" to={navWithCtx("/evidencias-metodos") + "&from=M1"}>
            M8 Evidencias &amp; Metodos
          </Link>
        </div>
      </section>

      <StoryTrail chapter={1} />
    </section>
  );
}
