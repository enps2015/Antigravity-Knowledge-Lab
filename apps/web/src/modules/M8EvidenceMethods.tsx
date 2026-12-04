import { useEffect, useMemo, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { ConsolidatedAlerts, type AlertItem } from "../components/ConsolidatedAlerts";
import { EditorialContrastBox } from "../components/EditorialContrastBox";
import { ReturnBreadcrumb } from "../components/ReturnBreadcrumb";
import { EpistemicBadge, StateBadge, formatTypedMetric } from "../components/StateBadge";
import { StoryTrail } from "../components/StoryTrail";
import { RMB_MUNICIPALITIES, useAppContext } from "../context/AppContext";
import { fetchEvidence } from "../services/bundleClient";
import type { EvidenceData, EvidenceNatureB1, ReleaseEnvelope } from "../types/contracts";

type EvidenceTab = "matriz" | "protocolos" | "glossario" | "citacoes";
type NatureFilter = "TODAS" | EvidenceNatureB1;
type CitationTone = "tecnica" | "cientifica" | "didatica";

const NATURE_LABELS: Record<EvidenceNatureB1, string> = {
  integridade_de_dados: "Integridade dos Dados",
  evidencia_estatistica: "Evidencia Estatistica",
  evidencia_epidemiologica: "Evidencia Epidemiologica",
  evidencia_territorial: "Evidencia Territorial",
  limitacao_metodologica: "Limitacao Metodologica",
  hipotese_nao_validada: "Hipotese Nao Validada",
};

function resolveTab(search: string): EvidenceTab {
  const aba = new URLSearchParams(search).get("aba");
  if (aba === "protocolos" || aba === "glossario" || aba === "citacoes") return aba;
  return "matriz";
}

export function M8EvidenceMethods() {
  const location = useLocation();
  const { territory, periodScope, readingMode, openTransparencyCard, buildModuleUrl } = useAppContext();
  const [envelope, setEnvelope] = useState<ReleaseEnvelope<EvidenceData> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<EvidenceTab>(() => resolveTab(location.search));
  const [natureFilter, setNatureFilter] = useState<NatureFilter>("TODAS");
  const [searchTerm, setSearchTerm] = useState<string>(() => new URLSearchParams(location.search).get("termo") ?? "");
  const [selectedSourceId, setSelectedSourceId] = useState<string>("datasus-sih");
  const [citationTone, setCitationTone] = useState<CitationTone>("tecnica");
  const [copiedCitation, setCopiedCitation] = useState<boolean>(false);

  useEffect(() => {
    setTab(resolveTab(location.search));
    const qTerm = new URLSearchParams(location.search).get("termo");
    if (qTerm !== null) setSearchTerm(qTerm);
  }, [location.search]);

  useEffect(() => {
    let active = true;
    fetchEvidence()
      .then((res) => {
        if (active) setEnvelope(res);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Erro ao carregar M8 Evidencias & Metodos");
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
          Erro ao carregar M8 Evidencias &amp; Metodos: {error}
        </p>
      </div>
    );
  }
  if (!envelope) {
    return (
      <div className="container">
        <p className="card">Carregando M8 — Evidencias &amp; Metodos (Protocolos, Glossario &amp; Citacoes)...</p>
      </div>
    );
  }

  const { data, transparency_card } = envelope;

  const alerts: AlertItem[] = [
    {
      id: "m8-sep",
      title: "Regra epistêmica inviolavel: Integridade dos Dados != Evidencia Epidemiologica",
      detail: data.separation_rule,
      auditPath: "/dados-qualidade",
    },
    {
      id: "m8-cit",
      title: "Geracao de citacao nao comprova interpretacoes causais",
      detail: data.citation_guardrail,
      auditPath: "/laboratorio",
    },
  ];

  const filteredMatrix = data.evidence_matrix.filter(
    (item) => natureFilter === "TODAS" || item.natureza_b1 === natureFilter
  );

  const normalizedQuery = searchTerm.trim().toLowerCase();
  const filteredGlossary = data.glossary.filter((g) => {
    if (!normalizedQuery) return true;
    return (
      g.termo.toLowerCase().includes(normalizedQuery) ||
      g.definicao.toLowerCase().includes(normalizedQuery) ||
      g.exemplo_rmb.toLowerCase().includes(normalizedQuery)
    );
  });

  const activeCitationSource =
    data.citation_sources.find((s) => s.id === selectedSourceId) ?? data.citation_sources[0];

  const accessStr =
    activeCitationSource.data_acesso.value ?? "Nao disponivel (nao documentado no manifesto)";
  const urlStr =
    activeCitationSource.url_oficial.value ?? "Nao disponivel (nao documentado no manifesto)";

  const formattedCitation =
    citationTone === "cientifica"
      ? `${activeCitationSource.instituicao}. "${activeCitationSource.nome_fonte}" (${activeCitationSource.identificador_conjunto}). Periodo: ${activeCitationSource.periodo}. Versao: ${activeCitationSource.versao_artefato}. Acesso: ${accessStr}. URL: ${urlStr}. Referencia metodologica: ${activeCitationSource.referencia_metodologica}. Limitacao obrigatoria: ${activeCitationSource.limitacao_principal}`
      : citationTone === "didatica"
      ? `[Guia Didatico IARA Data Hub] Fonte: ${activeCitationSource.instituicao} — ${activeCitationSource.nome_fonte} (${activeCitationSource.periodo}). Conjunto: ${activeCitationSource.identificador_conjunto}. Cuidado de leitura: ${activeCitationSource.limitacao_principal}`
      : `Nota Tecnica (${activeCitationSource.versao_artefato}): Dados oriundos de ${activeCitationSource.instituicao} (${activeCitationSource.nome_fonte}, conjunto ${activeCitationSource.identificador_conjunto}, periodo ${activeCitationSource.periodo}, acesso ${accessStr}, URL ${urlStr}). Metodo: ${activeCitationSource.referencia_metodologica}. Ressalva: ${activeCitationSource.limitacao_principal}`;

  const handleCopyCitation = async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(formattedCitation);
      }
      setCopiedCitation(true);
    } catch {
      setCopiedCitation(true);
    }
  };

  return (
    <section className="container" aria-label="Modulo 8 Evidencias e Metodos">
      <ReturnBreadcrumb />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <h1 style={{ marginBottom: "4px" }}>M8 — Evidencias &amp; Metodos (Governanca Epistemica)</h1>
          <p className="editorial-prose" style={{ marginTop: 0 }}>
            Rastreabilidade completa de fontes, protocolos, definicoes e citacoes | Territorio: <strong>{selectedMunName}</strong> | Periodo:{" "}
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

      <ConsolidatedAlerts alerts={alerts} sourceModule="M8" />

      <EditorialContrastBox shows={data.editorial_contrast.shows} doesNotProve={data.editorial_contrast.does_not_prove} />

      <div className="card" style={{ marginTop: "16px", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "12px", alignItems: "center" }}>
        <div role="tablist" aria-label="Secoes de Evidencias e Metodos" style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" role="tab" aria-selected={tab === "matriz"} className={`btn ${tab === "matriz" ? "btn-primary" : ""}`} onClick={() => setTab("matriz")}>
            Matriz de Evidencias ({data.evidence_matrix.length})
          </button>
          <button type="button" role="tab" aria-selected={tab === "protocolos"} className={`btn ${tab === "protocolos" ? "btn-primary" : ""}`} onClick={() => setTab("protocolos")}>
            4 Protocolos Cientificos (A..D)
          </button>
          <button type="button" role="tab" aria-selected={tab === "glossario"} className={`btn ${tab === "glossario" ? "btn-primary" : ""}`} onClick={() => setTab("glossario")}>
            Glossario Interativo ({data.glossary.length})
          </button>
          <button type="button" role="tab" aria-selected={tab === "citacoes"} className={`btn ${tab === "citacoes" ? "btn-primary" : ""}`} onClick={() => setTab("citacoes")}>
            Gerador de Citacoes ({data.citation_sources.length})
          </button>
        </div>
      </div>

      {tab === "matriz" && (
        <div className="stack-grid">
          <article className="card">
            <p className="editorial-prose" style={{ marginTop: 0 }}>
              <strong>Regra de separacao:</strong> {data.separation_rule}
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }} role="group" aria-label="Filtrar matriz por natureza da evidencia">
              <button type="button" className={`btn ${natureFilter === "TODAS" ? "btn-primary" : ""}`} onClick={() => setNatureFilter("TODAS")}>
                Todas ({data.evidence_matrix.length})
              </button>
              {(Object.keys(NATURE_LABELS) as EvidenceNatureB1[]).map((nat) => (
                <button
                  key={nat}
                  type="button"
                  className={`btn ${natureFilter === nat ? "btn-primary" : ""}`}
                  onClick={() => setNatureFilter(nat)}
                >
                  {NATURE_LABELS[nat]}
                </button>
              ))}
            </div>
          </article>

          <div style={{ display: "grid", gap: "12px" }}>
            {filteredMatrix.map((ev) => (
              <article key={ev.id} className="card">
                <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
                  <h2 style={{ margin: 0, fontSize: "1.0625rem" }}>{ev.eixo_analitico}</h2>
                  <div style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
                    <span className="badge badge-documentado">{NATURE_LABELS[ev.natureza_b1]}</span>
                    <span className={ev.classificacao === "robusta" ? "badge badge-validado" : ev.classificacao === "inconclusiva" ? "badge badge-partial" : "badge badge-missing"}>
                      {ev.classificacao}
                    </span>
                    <EpistemicBadge level={ev.epistemic_level} />
                  </div>
                </div>
                <div className="grid-2" style={{ marginTop: "10px", fontSize: "0.9375rem" }}>
                  <div>
                    <p style={{ margin: "4px 0" }}><strong>Fonte:</strong> {ev.fonte}</p>
                    <p style={{ margin: "4px 0" }}><strong>Dataset:</strong> <span className="mono">{ev.dataset_origem}</span></p>
                    <p style={{ margin: "4px 0" }}><strong>Variaveis:</strong> {ev.variaveis}</p>
                  </div>
                  <div>
                    <p style={{ margin: "4px 0" }}><strong>Metodo:</strong> {ev.metodo}</p>
                    <p style={{ margin: "4px 0" }}><strong>Resultado:</strong> {ev.resultado_observado}</p>
                    <p style={{ margin: "4px 0" }}><strong>Limitacao:</strong> {ev.limitacao}</p>
                  </div>
                </div>
                {readingMode === "analitico" && (
                  <p style={{ margin: "6px 0 0", fontSize: "0.875rem", color: "var(--text-secondary)" }}>
                    <strong>Revisao KW-08.3 ({ev.escopo}):</strong> {ev.justificativa_kw08_3}
                  </p>
                )}
                <div style={{ marginTop: "10px" }}>
                  <Link className="btn btn-link" to={buildModuleUrl(ev.module_link, "M8")}>
                    Inspecionar resultado e origem no modulo &rarr;
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </div>
      )}

      {tab === "protocolos" && (
        <div className="stack-grid">
          {data.scientific_protocols.map((prot) => (
            <article key={prot.id} className="card">
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
                <h2 style={{ margin: 0 }}>{prot.titulo}</h2>
                <EpistemicBadge level={prot.epistemic_level} />
              </div>
              <div className="grid-2" style={{ marginTop: "12px" }}>
                <div>
                  <p><strong>Pergunta:</strong> {prot.pergunta}</p>
                  <p><strong>Hipotese:</strong> {prot.hipotese}</p>
                  <p><strong>Populacao / Unidade de analise:</strong> {prot.unidade_analise}</p>
                  <p><strong>Variaveis:</strong> {prot.variaveis}</p>
                  <p><strong>Metodo:</strong> {prot.metodo}</p>
                </div>
                <div>
                  <p><strong>Pressupostos:</strong> {prot.pressupostos}</p>
                  <p><strong>Resultado disponivel:</strong> {prot.resultado_disponivel}</p>
                  <p><strong>Inferencia permitida:</strong> {prot.inferencia_permitida}</p>
                  <p><strong>Proibicao metodologica:</strong> {prot.proibicao_metodologica}</p>
                  <p><strong>Limitacoes:</strong> {prot.limitacoes}</p>
                </div>
              </div>
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "8px", alignItems: "center", marginTop: "8px" }}>
                <span className="mono" style={{ fontSize: "0.8125rem" }}>Origem: {prot.source_artifact}</span>
                <Link className="btn btn-primary" to={buildModuleUrl(prot.related_module_path, "M8")}>
                  Abrir modulo deste protocolo &rarr;
                </Link>
              </div>
            </article>
          ))}
        </div>
      )}

      {tab === "glossario" && (
        <div className="stack-grid">
          <article className="card">
            <label htmlFor="m8-glossary-search">
              <strong>Buscar no glossario metodologico e estatistico:</strong>{" "}
              <input
                id="m8-glossary-search"
                type="search"
                className="select-control"
                style={{ minWidth: "280px" }}
                placeholder="Ex.: Holm-Bonferroni, SDC, SINISA, NB2, Cook..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </label>
          </article>

          {filteredGlossary.length === 0 ? (
            <article className="card">
              <p>Nenhum termo encontrado para &ldquo;{searchTerm}&rdquo;. Limpe a busca para visualizar os {data.glossary.length} conceitos documentados.</p>
              <button type="button" className="btn" onClick={() => setSearchTerm("")}>
                Limpar busca
              </button>
            </article>
          ) : (
            <div className="grid-2">
              {filteredGlossary.map((g) => (
                <article key={g.termo} className="card">
                  <h2 style={{ marginTop: 0, fontSize: "1.0625rem" }}>{g.termo}</h2>
                  <p>{g.definicao}</p>
                  <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
                    <strong>Exemplo real RMB:</strong> {g.exemplo_rmb}
                  </p>
                  <p style={{ fontSize: "0.8125rem" }}>
                    <strong>Fonte:</strong> <span className="mono">{g.fonte}</span>
                  </p>
                  <Link className="btn btn-link" to={buildModuleUrl(g.module_path, "M8")}>
                    Ver aplicacao pratica no modulo &rarr;
                  </Link>
                </article>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === "citacoes" && (
        <div className="stack-grid">
          <article className="card" style={{ borderLeft: "4px solid var(--accent-sdc)" }}>
            <p className="editorial-prose" style={{ margin: 0 }}>
              {data.citation_guardrail} Campos nao documentados nos manifestos oficiais aparecem explicitamente como nao disponiveis.
            </p>
          </article>

          <article className="card">
            <div style={{ display: "flex", flexWrap: "wrap", gap: "16px", alignItems: "center" }}>
              <label htmlFor="m8-citation-source-select">
                <strong>Fonte oficial catalogada:</strong>{" "}
                <select
                  id="m8-citation-source-select"
                  className="select-control"
                  value={activeCitationSource.id}
                  onChange={(e) => {
                    setSelectedSourceId(e.target.value);
                    setCopiedCitation(false);
                  }}
                >
                  {data.citation_sources.map((src) => (
                    <option key={src.id} value={src.id}>
                      {src.instituicao} — {src.nome_fonte}
                    </option>
                  ))}
                </select>
              </label>

              <div role="group" aria-label="Formato da citacao" style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
                <button type="button" className={`btn ${citationTone === "tecnica" ? "btn-primary" : ""}`} onClick={() => setCitationTone("tecnica")}>
                  Nota Tecnica
                </button>
                <button type="button" className={`btn ${citationTone === "cientifica" ? "btn-primary" : ""}`} onClick={() => setCitationTone("cientifica")}>
                  Referencia Cientifica
                </button>
                <button type="button" className={`btn ${citationTone === "didatica" ? "btn-primary" : ""}`} onClick={() => setCitationTone("didatica")}>
                  Resumo Didatico
                </button>
              </div>
            </div>

            <div className="grid-2" style={{ marginTop: "16px" }}>
              <div>
                <p><strong>Instituicao:</strong> {activeCitationSource.instituicao}</p>
                <p><strong>Nome da fonte:</strong> {activeCitationSource.nome_fonte}</p>
                <p><strong>Conjunto / Identificador:</strong> {activeCitationSource.identificador_conjunto}</p>
                <p><strong>Periodo:</strong> {activeCitationSource.periodo}</p>
              </div>
              <div>
                <p>
                  <strong>Data de acesso:</strong>{" "}
                  {activeCitationSource.data_acesso.state === "MISSING_STRUCTURAL" ? (
                    <StateBadge state="MISSING_STRUCTURAL" customLabel="Nao disponivel (nao documentado)" />
                  ) : (
                    formatTypedMetric(activeCitationSource.data_acesso.value, activeCitationSource.data_acesso.state)
                  )}
                </p>
                <p>
                  <strong>URL oficial:</strong>{" "}
                  {activeCitationSource.url_oficial.state === "MISSING_STRUCTURAL" ? (
                    <StateBadge state="MISSING_STRUCTURAL" customLabel="Nao disponivel (nao documentado)" />
                  ) : (
                    <span className="mono">{activeCitationSource.url_oficial.value}</span>
                  )}
                </p>
                <p><strong>Versao do artefato:</strong> {activeCitationSource.versao_artefato}</p>
                <p><strong>Referencia metodologica:</strong> {activeCitationSource.referencia_metodologica}</p>
              </div>
            </div>

            <div style={{ marginTop: "12px" }}>
              <label htmlFor="m8-citation-preview">
                <strong>Texto gerado para copia (com limitacoes obrigatorias):</strong>
              </label>
              <textarea
                id="m8-citation-preview"
                readOnly
                rows={4}
                className="select-control"
                style={{ width: "100%", marginTop: "6px", fontFamily: "inherit" }}
                value={formattedCitation}
              />
              <div style={{ marginTop: "8px", display: "flex", gap: "8px", alignItems: "center" }}>
                <button type="button" className="btn btn-primary" onClick={handleCopyCitation}>
                  {copiedCitation ? "Referencia copiada" : "Copiar referencia"}
                </button>
              </div>
            </div>
          </article>
        </div>
      )}

      <section className="card" style={{ marginTop: "20px" }} aria-label="Navegacao integrada pelos 8 modulos">
        <h2 style={{ marginTop: 0 }}>Navegacao Integrada (M1 a M8)</h2>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <Link className="btn btn-primary" to={buildModuleUrl("/laboratorio", "M8")}>
            Explorar M6 Laboratorio Cientifico
          </Link>
          <Link className="btn" to={buildModuleUrl("/dados-qualidade", "M8")}>
            Auditar Cobertura e SDC em M7
          </Link>
          <Link className="btn" to={buildModuleUrl("/saude", "M8")}>M3 Saude</Link>
          <Link className="btn" to={buildModuleUrl("/saneamento", "M8")}>M4 Saneamento</Link>
          <Link className="btn" to={buildModuleUrl("/clima", "M8")}>M5 Clima</Link>
          <Link className="btn" to={buildModuleUrl("/territorio", "M8")}>M2 Territorial</Link>
          <Link className="btn" to={buildModuleUrl("/", "M8")}>M1 Visao Geral</Link>
        </div>
      </section>

      <StoryTrail chapter={8} />
    </section>
  );
}
