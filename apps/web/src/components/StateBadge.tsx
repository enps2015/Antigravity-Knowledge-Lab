import type { DataState, EpistemicLevel } from "../types/contracts";

const STATE_META: Record<DataState, { label: string; className: string }> = {
  VALID: { label: "Dado valido", className: "badge-validado" },
  ZERO_REAL: { label: "Zero observado real", className: "badge-zero" },
  MISSING_STRUCTURAL: { label: "Nao publicado (estrutural)", className: "badge-missing" },
  MISSING_DECLARATION_NEG: { label: "Sem prestador (GM 2024)", className: "badge-missing" },
  MISSING_NO_STATION: { label: "Sem estacao INMET local", className: "badge-missing" },
  MISSING_COLLECTION_FAIL: { label: "Falha coleta (<80%)", className: "badge-missing" },
  PARTIAL_PERIOD: { label: "Periodo parcial*", className: "badge-partial" },
  EXTERNAL_UNAVAILABLE: { label: "Fonte externa indisponivel", className: "badge-missing" },
  SUPPRESSED_SDC: { label: "Suprimido SDC k>=5", className: "badge-sdc" },
};

const EPISTEMIC_META: Record<EpistemicLevel, { label: string; className: string }> = {
  Validado: { label: "Validado", className: "badge-validado" },
  Exercitado: { label: "Exercitado", className: "badge-exercitado" },
  Documentado: { label: "Documentado", className: "badge-documentado" },
  Disponível: { label: "Disponivel", className: "badge-missing" },
};

export function StateBadge({ state, customLabel }: { state: DataState; customLabel?: string }) {
  const meta = STATE_META[state];
  return (
    <span className={`badge ${meta.className}`} title={meta.label}>
      <span className="status-dot" aria-hidden="true" />
      <span>{customLabel ?? meta.label}</span>
    </span>
  );
}

export function EpistemicBadge({ level }: { level: EpistemicLevel }) {
  const meta = EPISTEMIC_META[level];
  return (
    <span className={`badge ${meta.className}`}>
      <span className="status-dot" aria-hidden="true" />
      <span>{meta.label}</span>
    </span>
  );
}

export function formatTypedMetric(value: number | string | null, state: DataState, suffix = ""): string {
  if (state === "ZERO_REAL") return `0${suffix} (zero real)`;
  if (value === null || value === undefined) {
    return STATE_META[state].label;
  }
  const formatted = typeof value === "number" ? value.toLocaleString("pt-BR") : value;
  const star = state === "PARTIAL_PERIOD" ? "*" : "";
  return `${formatted}${suffix}${star}`;
}
