import { useState } from "react";
import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";

export interface AlertItem {
  id: string;
  title: string;
  detail: string;
  auditPath?: string;
}

export function ConsolidatedAlerts({
  alerts,
  sourceModule,
}: {
  alerts: AlertItem[];
  sourceModule: string;
}) {
  const [expanded, setExpanded] = useState(false);
  const { territory, readingMode } = useAppContext();

  if (alerts.length === 0) return null;

  const buildAuditHref = (basePath: string) => {
    const sp = new URLSearchParams();
    sp.set("territorio", territory);
    sp.set("modo", readingMode);
    sp.set("from", sourceModule);
    return `${basePath}?${sp.toString()}`;
  };

  return (
    <section className="alerts-strip" aria-label="Faixa consolidada de alertas epistemicos">
      <div className="alerts-header">
        <div className="alerts-summary">
          <span className="alert-dot" aria-hidden="true" />
          <span>
            <strong>Alertas Epistemicos Ativos ({alerts.length}):</strong>{" "}
            <span>{alerts.map((a) => a.title).join(" | ")}</span>
          </span>
        </div>
        <button
          type="button"
          className="btn"
          aria-expanded={expanded}
          onClick={() => setExpanded((prev) => !prev)}
        >
          {expanded ? "Recolher detalhes" : "Expandir detalhes"}
        </button>
      </div>

      {expanded && (
        <ul className="alerts-list">
          {alerts.map((a) => (
            <li key={a.id}>
              <strong>{a.title}:</strong> {a.detail}{" "}
              {a.auditPath && (
                <Link to={buildAuditHref(a.auditPath)}>Auditar em M7 (Dados &amp; Qualidade)</Link>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
