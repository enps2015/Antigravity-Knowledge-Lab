import type { DataState, TransparencyCard } from "../types/contracts";
import { useAppContext } from "../context/AppContext";
import { formatTypedMetric, StateBadge } from "./StateBadge";

interface KpiCardProps {
  label: string;
  value: number | string | null;
  state: DataState;
  unit: string;
  period: string;
  note: string;
  transparencyCard: TransparencyCard;
}

export function KpiCard({ label, value, state, unit, period, note, transparencyCard }: KpiCardProps) {
  const { openTransparencyCard } = useAppContext();

  return (
    <article className="card kpi-card" aria-label={label}>
      <div className="kpi-head">
        <h3 className="kpi-title">{label}</h3>
        <StateBadge state={state} />
      </div>
      <div className="kpi-value tabular-nums">{formatTypedMetric(value, state)}</div>
      <div className="kpi-unit">{unit}</div>
      <p className="kpi-period">
        <strong>Periodo:</strong> {period}
      </p>
      <p className="kpi-note">{note}</p>
      <button
        type="button"
        className="btn kpi-action"
        onClick={() => openTransparencyCard(transparencyCard)}
      >
        Ver metodo (11)
      </button>
    </article>
  );
}
