import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { ReturnBreadcrumb } from "../components/ReturnBreadcrumb";
import { EpistemicBadge, StateBadge } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import { useAppContext } from "../context/AppContext";
import { fetchQuality } from "../services/bundleClient";
import type { QualityData, ReleaseEnvelope } from "../types/contracts";

type TabId = "cobertura" | "ausencias" | "sdc" | "datasets";

export function M7DataQuality() {
  const { territory, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<QualityData> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<TabId>("cobertura");

  useEffect(() => {
    let active = true;
    fetchQuality()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M7");
      });
    return () => {
      active = false;
    };
  }, []);

  if (error) {
    return (
      <section className="container main-content" role="alert">
        <div className="card" style={{ background: "var(--system-error-bg)", borderColor: "var(--system-error-border)" }}>
          <span className="badge badge-error">EST-02 Erro Tecnico</span>
          <h1>Erro ao carregar M7 — Dados &amp; Qualidade</h1>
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
          <h1>M7 — Dados &amp; Qualidade</h1>
          <p>Carregando auditoria de cobertura e Portao SDC...</p>
        </div>
      </section>
    );
  }

  const { data, transparency_card } = envelope;
  const filteredCoverage =
    territory === "RMB"
      ? data.coverage_matrix_8x10
      : data.coverage_matrix_8x10.filter((r) => r.cod_ibge_7 === territory);

  const alerts: AlertItem[] = [
    {
      id: "m7-k5-note",
      title: "Portao SDC k >= 5 como piso minimo",
      detail: data.sdc_gate_summary.guarantee_disclaimer,
    },
    {
      id: "m7-640-warn",
      title: "Granularidade longitudinal (nao independente)",
      detail: data.granularity_warning,
    },
  ];

  return (
    <section className="container main-content" aria-label="M7 Dados e Qualidade">
      <ReturnBreadcrumb />

      <div className="module-header" style={{ marginTop: "12px" }}>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center", marginBottom: "8px" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <span className="badge badge-validado">Portao SDC: {data.sdc_gate_summary.status}</span>
          <span className="badge badge-sdc">Option C Protegida ({data.local_only_summary.option_c_excluded_count} locais)</span>
        </div>
        <h1>M7 — Dados &amp; Qualidade | Nucleo Cobertura e SDC</h1>
        <p className="editorial-prose">
          Auditoria transparente de disponibilidade das fontes oficiais, separacao rigorosa entre ausencias e zeros
          observados reais, inventario publico com SHA-256 e governanca de privacidade.
        </p>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M7" />

      <div className="tab-bar" role="tablist" aria-label="Secoes de Dados e Qualidade">
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "cobertura"} onClick={() => setActiveTab("cobertura")}>
          Cobertura 8x10
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "ausencias"} onClick={() => setActiveTab("ausencias")}>
          Ausencias vs Zeros Reais
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "sdc"} onClick={() => setActiveTab("sdc")}>
          Portao SDC &amp; Option C
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "datasets"} onClick={() => setActiveTab("datasets")}>
          Inventario Publico &amp; Hashes
        </button>
        <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
          Ver metodo (11 campos)
        </button>
      </div>

      {activeTab === "cobertura" && (
        <section className="card" aria-label="Matriz de cobertura 8 por 10">
          <h2 style={{ marginTop: 0 }}>
            Matriz de Cobertura ({filteredCoverage.length} registros mun.-ano)
          </h2>
          <p className="editorial-prose">{data.granularity_warning}</p>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Municipio</th>
                  <th scope="col">Ano</th>
                  <th scope="col">Populacao</th>
                  <th scope="col">Saneamento</th>
                  <th scope="col">Saude SIH</th>
                  <th scope="col">Clima INMET</th>
                  <th scope="col">Hidrologia ANA</th>
                </tr>
              </thead>
              <tbody>
                {(readingMode === "editorial" ? filteredCoverage.slice(0, 24) : filteredCoverage).map((row) => (
                  <tr key={`${row.cod_ibge_7}-${row.ano}`}>
                    <td>{row.municipio}</td>
                    <td>{row.ano_incompleto ? `${row.ano}*` : row.ano}</td>
                    <td>
                      <StateBadge state={row.pop_state} />
                    </td>
                    <td>
                      <StateBadge state={row.sanitation_state} />
                    </td>
                    <td>
                      <StateBadge state={row.sih_state} />
                    </td>
                    <td>
                      <StateBadge state={row.inmet_state} />
                    </td>
                    <td>
                      <StateBadge state={row.ana_state} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {readingMode === "editorial" && filteredCoverage.length > 24 && (
            <p style={{ marginTop: "8px", fontSize: "0.875rem", color: "var(--text-secondary)" }}>
              Modo Editorial exibe 24 linhas iniciais; alterne para <strong>Analitica Completa</strong> para ver todas as{" "}
              {filteredCoverage.length} linhas.
            </p>
          )}
        </section>
      )}

      {activeTab === "ausencias" && (
        <section className="grid-2" aria-label="Taxonomia de ausencias e zeros reais">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Taxonomia de Dados Ausentes ({data.missing_taxonomy_summary.total_events} eventos)</h2>
            <ul>
              {Object.entries(data.missing_taxonomy_summary.by_category).map(([cat, cnt]) => (
                <li key={cat}>
                  <strong>{cat}:</strong> <span className="tabular-nums">{cnt}</span> registros
                </li>
              ))}
            </ul>
            <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
              Nenhuma lacuna oficial e preenchida por interpolacao silenciosa ou convertida em zero.
            </p>
          </article>

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Zeros Observados Reais Preservados</h2>
            <p>
              <strong>Zeros explicitos na matriz cientifica:</strong>{" "}
              <span className="badge badge-zero">{data.real_zeros_summary.matrix_explicit_zeros_total} celulas = 0</span>
            </p>
            <p>
              <strong>Permanencia hospitalar DIAS_PERM == 0 (SIH-RD):</strong>{" "}
              {data.real_zeros_summary.sih_rd_dias_perm_zero_2025} registros em 2025 e{" "}
              {data.real_zeros_summary.sih_rd_dias_perm_zero_2026_parcial} em 2026* parcial.
            </p>
            <p>
              <strong>Consistencia nulo vs zero real:</strong>{" "}
              {String(data.real_zeros_summary.strict_null_vs_zero_consistency)}
            </p>
          </article>
        </section>
      )}

      {activeTab === "sdc" && (
        <section className="grid-2" aria-label="Status do Portao SDC e Politica Option C">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Status do Portao SDC (4 Barreiras)</h2>
            <p>
              <strong>Decisao:</strong> <span className="badge badge-validado">{data.sdc_gate_summary.status}</span>{" "}
              (limiar k &gt;= {data.sdc_gate_summary.k_min_threshold})
            </p>
            <p>{data.sdc_gate_summary.guarantee_disclaimer}</p>
            <ul>
              {Object.entries(data.sdc_gate_summary.barriers).map(([barrier, ok]) => (
                <li key={barrier}>
                  <strong>{barrier}:</strong> {ok ? "APROVADA" : "BLOQUEADA"}
                </li>
              ))}
            </ul>
            <p>
              <strong>Vazamentos cruzados detectados:</strong> {data.sdc_gate_summary.cross_artifact_leaks} |{" "}
              <strong>Celulas &lt;5 reconstruiveis:</strong> {data.sdc_gate_summary.reconstructible_small_cells_count}
            </p>
          </article>

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Fronteira Option C (Restrito ao Lab Local)</h2>
            <p>{data.local_only_summary.policy_note}</p>
            <p>
              <strong>Arquivos restritos locais fora do Git/Web:</strong>{" "}
              <span className="tabular-nums">{data.local_only_summary.option_c_excluded_count}</span> arquivos (
              {data.local_only_summary.option_c_excluded_bytes.toLocaleString("pt-BR")} bytes)
            </p>
            <p>
              <strong>Download publico autorizado para arquivos restritos:</strong>{" "}
              <span className="badge badge-sdc">{String(data.local_only_summary.public_download_allowed)}</span>
            </p>
          </article>
        </section>
      )}

      {activeTab === "datasets" && (
        <section className="card" aria-label="Inventario de datasets publicos versionados">
          <h2 style={{ marginTop: 0 }}>
            Inventario de Datasets Publicos Processados ({data.public_datasets.length} artefatos rastreaveis)
          </h2>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Caminho</th>
                  <th scope="col">Agencia / Origem</th>
                  <th scope="col">Periodo</th>
                  <th scope="col" className="num">Bytes</th>
                  <th scope="col">SHA-256</th>
                </tr>
              </thead>
              <tbody>
                {data.public_datasets.map((ds) => (
                  <tr key={ds.path}>
                    <td className="mono">{ds.path}</td>
                    <td>{ds.agency}</td>
                    <td>{ds.period}</td>
                    <td className="num">{ds.bytes.toLocaleString("pt-BR")}</td>
                    <td className="mono">{ds.sha256.slice(0, 16)}...</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Integracao M7 com Laboratorio M6 e Evidencias M8">
        <h2 style={{ marginTop: 0 }}>Navegacao Metodologica e Rastreabilidade</h2>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/evidencias-metodos?aba=matriz", "M7")}>
            Ver Matriz de Evidencias &amp; 4 Niveis em M8
          </Link>
          <Link className="btn" to={buildModuleUrl("/laboratorio", "M7")}>
            Explorar M6 Laboratorio Cientifico
          </Link>
        </div>
      </section>

      <StoryTrail chapter={7} />
    </section>
  );
}
