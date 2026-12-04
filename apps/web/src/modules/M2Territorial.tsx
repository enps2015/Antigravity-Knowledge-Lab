import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EpistemicBadge, StateBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import { TerritorialMap } from "../components/TerritorialMap";
import { useAppContext } from "../context/AppContext";
import { fetchTerritorial, fetchTopoJson } from "../services/bundleClient";
import type { ReleaseEnvelope, TerritorialData } from "../types/contracts";

export function M2Territorial() {
  const { territory, setTerritory, readingMode, openTransparencyCard } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<TerritorialData> | null>(null);
  const [topoJson, setTopoJson] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [mapScenario, setMapScenario] = useState<"A" | "B" | "C" | "D">("A");
  const [sinisaMode, setSinisaMode] = useState(false);

  useEffect(() => {
    let active = true;
    Promise.all([fetchTerritorial(), fetchTopoJson()])
      .then(([terEnv, topo]) => {
        if (active) {
          setEnvelope(terEnv);
          setTopoJson(topo);
        }
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M2 Territorial");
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
        <div className="card" style={{ background: "var(--system-error-bg)", borderColor: "var(--system-error-border)" }}>
          <span className="badge badge-error">EST-02 Erro Técnico</span>
          <h1>Erro ao carregar M2 — Inteligência Territorial</h1>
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
          <h1>M2 — Inteligência Territorial</h1>
          <p>Carregando cenários A-D e mapa TopoJSON...</p>
        </div>
      </section>
    );
  }

  const { data, transparency_card } = envelope;
  const excludedSet = new Set(data.sinisa_excluded_cods);

  const alerts: AlertItem[] = [
    {
      id: "al-no-ranking",
      title: "Proibido ranking único universal",
      detail: data.no_universal_ranking_warning,
      auditPath: "/dados-qualidade",
    },
    ...(sinisaMode
      ? [
          {
            id: "al-sinisa-n5",
            title: "Subamostra SINISA 2024 (n=5)",
            detail:
              "Benevides, Santa Bárbara do Pará e Santa Izabel do Pará declararam ausência de prestador de esgoto (GM 2024 = Não) e ficam marcados como EXCLUIDO_IES0001_AUSENTE (nunca 0%).",
            auditPath: "/dados-qualidade",
          },
        ]
      : []),
  ];

  const top3ForScenario = (sid: "A" | "B" | "C" | "D") => {
    const eligible = data.municipalities.filter((m) => !(sinisaMode && excludedSet.has(m.cod_ibge_7)));
    return [...eligible].sort((x, y) => x.positions[sid] - y.positions[sid]).slice(0, 3);
  };

  return (
    <section className="container main-content" aria-label="M2 Inteligência Territorial">
      <div className="module-header">
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center", marginBottom: "8px" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <span className="badge badge-validado">4 Cenários Explícitos (A-D)</span>
        </div>
        <h1>M2 — Inteligência Territorial (RMB: 8 Municípios)</h1>
        <p className="editorial-prose">{data.no_universal_ranking_warning}</p>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M2" />

      <section className="card" style={{ marginTop: "16px" }} aria-label="Controles de cenário e fonte de saneamento">
        <div style={{ display: "flex", flexWrap: "wrap", gap: "16px", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "12px", alignItems: "center" }}>
            <div>
              <strong>Fonte de Saneamento: </strong>
              <div className="dual-toggle" role="group" aria-label="Selecionar fonte de saneamento">
                <button type="button" aria-pressed={!sinisaMode} onClick={() => setSinisaMode(false)}>
                  Censo 2022 (8/8 completo)
                </button>
                <button type="button" aria-pressed={sinisaMode} onClick={() => setSinisaMode(true)}>
                  SINISA 2024 (subamostra n=5)
                </button>
              </div>
            </div>

            <label htmlFor="m2-map-scenario">
              <strong>Cenário no Mapa: </strong>
              <select
                id="m2-map-scenario"
                className="select-control"
                value={mapScenario}
                onChange={(e) => setMapScenario(e.target.value as "A" | "B" | "C" | "D")}
              >
                <option value="A">Cenário A — Déficit Sanitário (Censo 2022)</option>
                <option value="B">Cenário B — Carga Relativa AIH (2025)</option>
                <option value="C">Cenário C — Volume Absoluto (2025)</option>
                <option value="D">Cenário D — Lacunas Informacionais</option>
              </select>
            </label>
          </div>

          <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
            Ver método (11 campos)
          </button>
        </div>
      </section>

      <section style={{ marginTop: "20px" }} aria-label="Comparação simultânea dos quatro cenários A-D">
        <h2 style={{ marginBottom: "12px" }}>
          {readingMode === "editorial"
            ? "Resumo Editorial Guiado: Top 3 por Cenário (Sem Ranking Único)"
            : "Os Quatro Cenários Explícitos (A-D) e Critérios"}
        </h2>
        <div className="grid-4">
          {data.scenarios.map((sc) => {
            const top3 = top3ForScenario(sc.id);
            return (
              <article
                key={sc.id}
                className="card"
                style={{
                  borderTop: `4px solid ${mapScenario === sc.id ? "var(--action-primary)" : "var(--border-subtle)"}`,
                }}
              >
                <h3 style={{ marginTop: 0, fontSize: "1rem" }}>{sc.title}</h3>
                <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>{sc.description}</p>
                <ol style={{ paddingLeft: "20px", margin: "8px 0" }}>
                  {top3.map((m) => (
                    <li key={m.cod_ibge_7}>
                      <strong>{m.municipio}</strong>{" "}
                      <span className="tabular-nums">({m.scores[sc.id].toFixed(4)})</span>
                    </li>
                  ))}
                </ol>
                {readingMode === "analitico" && (
                  <p style={{ fontSize: "0.8125rem", margin: "8px 0 0" }}>
                    <strong>Fonte:</strong> {sc.source}. <strong>Limite:</strong> {sc.limitation}
                  </p>
                )}
              </article>
            );
          })}
        </div>
      </section>

      <div style={{ marginTop: "20px" }}>
        <TerritorialMap
          topoJson={topoJson}
          municipalities={data.municipalities}
          scenario={mapScenario}
          sinisaOnlyMode={sinisaMode}
          excludedCods={data.sinisa_excluded_cods}
          geometryNote={data.geometry_provenance_note}
          selectedCod={territory}
          onSelectMunicipality={setTerritory}
        />
      </div>

      {selectedMun && (
        <article className="card" style={{ marginTop: "20px", borderLeft: "4px solid var(--action-primary)" }}>
          <h2 style={{ marginTop: 0 }}>
            Ficha Territorial: {selectedMun.municipio} (<span className="mono">{selectedMun.cod_ibge_7}</span>)
          </h2>
          <p>
            <strong>Vigência legal RMB:</strong> desde {selectedMun.vigencia_legal_inicio} (
            {selectedMun.in_historico_7_pre2023 ? "no histórico de 7 mun. pré-2023" : "incorporada em 2023 via LC 164/2023"}).
          </p>
          <div className="grid-4">
            <div>
              <strong>Água Censo 2022:</strong> {selectedMun.censo2022_agua_rede_pct.value}%
            </div>
            <div>
              <strong>Esgoto Censo 2022:</strong> {selectedMun.censo2022_esgoto_ligado_pct.value}%
            </div>
            <div>
              <strong>SINISA IES0001 (2024):</strong>{" "}
              {formatTypedMetric(selectedMun.sinisa_ies0001.value, selectedMun.sinisa_ies0001.state, "%")}
            </div>
            <div>
              <strong>AIHs RES / MOV (2025):</strong> {selectedMun.sih_res_2025.value} / {selectedMun.sih_loc_2025.value} (razão{" "}
              {selectedMun.razao_loc_sobre_res_2025})
            </div>
          </div>
        </article>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Matriz de sensibilidade e comparação municipal">
        <h2 style={{ marginTop: 0 }}>
          Matriz Comparativa e Sensibilidade ({readingMode === "analitico" ? "Completa" : "Síntese A-D"})
        </h2>
        <p className="editorial-prose" style={{ marginTop: 0 }}>
          <strong>Alerta de falácia ecológica:</strong> indicadores municipais agregados descrevem perfis territoriais e não podem ser atribuídos a indivíduos nem interpretados como causalidade direta entre saneamento e internações.
        </p>

        <div className="table-scroll desktop-table-only">
          <table className="sci-table">
            <thead>
              <tr>
                <th scope="col">Município</th>
                <th scope="col" className="num">Cen. A</th>
                <th scope="col" className="num">Cen. B</th>
                <th scope="col" className="num">Cen. C</th>
                <th scope="col" className="num">Cen. D</th>
                <th scope="col" className="num">Amp. A-D</th>
                {readingMode === "analitico" && (
                  <>
                    <th scope="col" className="num">Amp. Intra-A</th>
                    <th scope="col" className="num">SINISA n=5</th>
                    <th scope="col">Esgoto SINISA IES0001 (2024)</th>
                  </>
                )}
              </tr>
            </thead>
            <tbody>
              {data.municipalities.map((m) => {
                const isExcluded = excludedSet.has(m.cod_ibge_7);
                return (
                  <tr key={m.cod_ibge_7} style={territory === m.cod_ibge_7 ? { background: "var(--epistemic-documentado-bg)" } : undefined}>
                    <td>
                      <button type="button" className="btn" onClick={() => setTerritory(m.cod_ibge_7)}>
                        {m.municipio}
                      </button>
                    </td>
                    <td className="num">{m.positions.A}o</td>
                    <td className="num">{m.positions.B}o</td>
                    <td className="num">{m.positions.C}o</td>
                    <td className="num">{m.positions.D}o</td>
                    <td className="num">{m.sensitivity.amplitude_A_D} pos.</td>
                    {readingMode === "analitico" && (
                      <>
                        <td className="num">{m.sensitivity.amplitude_intra_A} pos.</td>
                        <td className="num">
                          {isExcluded ? (
                            <StateBadge state="MISSING_DECLARATION_NEG" customLabel="EXCLUIDO_IES0001_AUSENTE" />
                          ) : (
                            `${m.positions.sinisa_2024_n5.value}o de 5`
                          )}
                        </td>
                        <td className="num">
                          {isExcluded ? (
                            <StateBadge state="MISSING_DECLARATION_NEG" customLabel="Sem prestador (GM 2024)" />
                          ) : (
                            `${m.sinisa_ies0001.value}%`
                          )}
                        </td>
                      </>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="mobile-cards">
          {data.municipalities.map((m) => (
            <article key={m.cod_ibge_7} className="card">
              <h3 style={{ marginTop: 0 }}>{m.municipio}</h3>
              <p className="tabular-nums">
                Posições: A={m.positions.A}o | B={m.positions.B}o | C={m.positions.C}o | D={m.positions.D}o (Amp. {m.sensitivity.amplitude_A_D})
              </p>
              <p>
                SINISA 2024 IES0001:{" "}
                {formatTypedMetric(m.sinisa_ies0001.value, m.sinisa_ies0001.state, "%")}
              </p>
            </article>
          ))}
        </div>

        <div style={{ marginTop: "16px", display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <Link className="btn btn-primary" to={`/dados-qualidade?territorio=${territory}&modo=${readingMode}&from=M2`}>
            Auditar lacunas e regras SINISA em M7
          </Link>
          <Link className="btn" to={`/saude?territorio=${territory}&modo=${readingMode}&from=M2`}>
            Explorar M3 Saúde (RES vs MOV)
          </Link>
          <Link className="btn" to={`/saneamento?territorio=${territory}&modo=${readingMode}&from=M2`}>
            Explorar M4 Saneamento (Censo vs SINISA)
          </Link>
          <Link className="btn" to={`/clima?territorio=${territory}&modo=${readingMode}&from=M2`}>
            Explorar M5 Clima (Cobertura INMET)
          </Link>
          <Link className="btn" to={`/laboratorio?aba=loo&territorio=${territory}&modo=${readingMode}&from=M2`}>
            Sensibilidade LOO em M6
          </Link>
          <Link className="btn" to={`/evidencias-metodos?aba=protocolos&territorio=${territory}&modo=${readingMode}&from=M2`}>
            Protocolo Desenho D em M8
          </Link>
        </div>
      </section>

      <StoryTrail chapter={2} />
    </section>
  );
}
