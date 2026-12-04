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
          <p>Carregando auditoria de cobertura e Portão SDC...</p>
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
      title: "Portão SDC k >= 5 como piso mínimo",
      detail: data.sdc_gate_summary.guarantee_disclaimer,
    },
    {
      id: "m7-640-warn",
      title: "Granularidade longitudinal (não independente)",
      detail: data.granularity_warning,
    },
  ];

  return (
    <section className="container main-content" aria-label="M7 Dados e Qualidade">
      <ReturnBreadcrumb />

      <div className="module-header" style={{ marginTop: "12px" }}>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", alignItems: "center", marginBottom: "8px" }}>
          <EpistemicBadge level={envelope.epistemic_level} />
          <span className="badge badge-validado">Portão SDC: {data.sdc_gate_summary.status}</span>
          <span className="badge badge-sdc">Option C Protegida ({data.local_only_summary.option_c_excluded_count} locais)</span>
        </div>
        <h1>M7 — Dados &amp; Qualidade | Núcleo Cobertura e SDC</h1>
        <p className="editorial-prose">
          Auditoria transparente de disponibilidade das fontes oficiais, separação rigorosa entre ausências e zeros
          observados reais, inventário público com SHA-256 e governança de privacidade.
        </p>
      </div>

      <ConsolidatedAlerts alerts={alerts} sourceModule="M7" />

      <div className="tab-bar" role="tablist" aria-label="Seções de Dados e Qualidade">
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "cobertura"} onClick={() => setActiveTab("cobertura")}>
          Cobertura 8x10
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "ausencias"} onClick={() => setActiveTab("ausencias")}>
          Ausências vs Zeros Reais
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "sdc"} onClick={() => setActiveTab("sdc")}>
          Portão SDC &amp; Option C
        </button>
        <button type="button" role="tab" className="tab-btn" aria-selected={activeTab === "datasets"} onClick={() => setActiveTab("datasets")}>
          Inventário Público &amp; Hashes
        </button>
        <button type="button" className="btn btn-primary" onClick={() => openTransparencyCard(transparency_card)}>
          Ver método (11 campos)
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
                  <th scope="col">Município</th>
                  <th scope="col">Ano</th>
                  <th scope="col">População</th>
                  <th scope="col">Saneamento</th>
                  <th scope="col">Saúde SIH</th>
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
              Modo Editorial exibe 24 linhas iniciais; alterne para <strong>Analítica Completa</strong> para ver todas as{" "}
              {filteredCoverage.length} linhas.
            </p>
          )}
        </section>
      )}

      {activeTab === "ausencias" && (
        <section className="grid-2" aria-label="Taxonomia de ausências e zeros reais">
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
              Nenhuma lacuna oficial é preenchida por interpolação silenciosa ou convertida em zero.
            </p>
          </article>

          <article className="card">
            <h2 style={{ marginTop: 0 }}>Zeros Observados Reais Preservados</h2>
            <p>
              <strong>Zeros explícitos na matriz científica:</strong>{" "}
              <span className="badge badge-zero">{data.real_zeros_summary.matrix_explicit_zeros_total} células = 0</span>
            </p>
            <p>
              <strong>Permanência hospitalar DIAS_PERM == 0 (SIH-RD):</strong>{" "}
              {data.real_zeros_summary.sih_rd_dias_perm_zero_2025} registros em 2025 e{" "}
              {data.real_zeros_summary.sih_rd_dias_perm_zero_2026_parcial} em 2026* parcial.
            </p>
            <p>
              <strong>Consistência nulo vs zero real:</strong>{" "}
              {String(data.real_zeros_summary.strict_null_vs_zero_consistency)}
            </p>
          </article>
        </section>
      )}

      {activeTab === "sdc" && (
        <section className="grid-2" aria-label="Status do Portão SDC e Política Option C">
          <article className="card">
            <h2 style={{ marginTop: 0 }}>Status do Portão SDC (4 Barreiras)</h2>
            <p>
              <strong>Decisão:</strong> <span className="badge badge-validado">{data.sdc_gate_summary.status}</span>{" "}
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
              <strong>Células &lt;5 reconstruíveis:</strong> {data.sdc_gate_summary.reconstructible_small_cells_count}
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
              <strong>Download público autorizado para arquivos restritos:</strong>{" "}
              <span className="badge badge-sdc">{String(data.local_only_summary.public_download_allowed)}</span>
            </p>
          </article>
        </section>
      )}

      {activeTab === "datasets" && (
        <section className="card" aria-label="Inventário de datasets públicos versionados">
          <h2 style={{ marginTop: 0 }}>
            Inventário de Datasets Públicos Processados ({data.public_datasets.length} artefatos rastreáveis)
          </h2>
          <div className="table-scroll">
            <table className="sci-table">
              <thead>
                <tr>
                  <th scope="col">Caminho</th>
                  <th scope="col">Agência / Origem</th>
                  <th scope="col">Período</th>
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

      <section className="card" style={{ marginTop: "20px" }} aria-label="Integração M7 com Laboratório M6 e Evidências M8">
        <h2 style={{ marginTop: 0 }}>Navegação Metodológica e Rastreabilidade</h2>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/evidencias-metodos?aba=matriz", "M7")}>
            Ver Matriz de Evidências &amp; 4 Níveis em M8
          </Link>
          <Link className="btn" to={buildModuleUrl("/laboratorio", "M7")}>
            Explorar M6 Laboratório Científico
          </Link>
        </div>
      </section>

      <StoryTrail chapter={7} />
    </section>
  );
}
