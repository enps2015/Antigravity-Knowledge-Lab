import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";
import { EpistemicBadge } from "./StateBadge";

export function TransparencyDrawer({ currentModule }: { currentModule: string }) {
  const { activeCard, closeTransparencyCard, territory, readingMode } = useAppContext();
  const titleRef = useRef<HTMLHeadingElement | null>(null);
  const lastFocusedRef = useRef<HTMLElement | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (activeCard) {
      lastFocusedRef.current = document.activeElement as HTMLElement | null;
      setCopied(false);
      titleRef.current?.focus();
    } else if (lastFocusedRef.current) {
      lastFocusedRef.current.focus();
      lastFocusedRef.current = null;
    }
  }, [activeCard]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && activeCard) {
        closeTransparencyCard();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [activeCard, closeTransparencyCard]);

  if (!activeCard) return null;

  const fields: Array<[string, string]> = [
    ["1. Fonte", activeCard.fonte],
    ["2. Periodo", activeCard.periodo],
    ["3. Territorio", activeCard.territorio],
    ["4. Unidade", activeCard.unidade],
    ["5. Denominador", activeCard.denominador ?? "Nao aplicado"],
    ["6. Formula", activeCard.formula],
    ["7. Cobertura", activeCard.cobertura],
    ["8. Dados ausentes", activeCard.dados_ausentes],
    ["9. Transformacoes", activeCard.transformacoes],
    ["10. Versao", activeCard.versao],
    ["11. Limitacoes", activeCard.limitacoes.join(" | ")],
  ];

  const handleCopyCitation = async () => {
    const text = `IARA Data Hub (${activeCard.versao}) — Fonte: ${activeCard.fonte}. Periodo: ${activeCard.periodo}. Territorio: ${activeCard.territorio}. Unidade: ${activeCard.unidade}. Limitacoes: ${activeCard.limitacoes.join("; ")}.`;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      }
      setCopied(true);
    } catch {
      setCopied(true);
    }
  };

  const sp = new URLSearchParams();
  sp.set("territorio", territory);
  sp.set("modo", readingMode);
  sp.set("from", currentModule);

  return (
    <div
      className="drawer-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) closeTransparencyCard();
      }}
    >
      <aside
        className="drawer-panel"
        role="dialog"
        aria-modal="true"
        aria-labelledby="transparency-drawer-title"
      >
        <div className="alerts-header">
          <h2 id="transparency-drawer-title" ref={titleRef} tabIndex={-1} style={{ margin: 0 }}>
            Como este resultado foi produzido (11 campos)
          </h2>
          <button type="button" className="btn" onClick={closeTransparencyCard} aria-label="Fechar ficha de transparencia">
            <span>Fechar</span>
            <kbd className="kbd-hint">Esc</kbd>
          </button>
        </div>

        <div style={{ marginTop: "8px", display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <EpistemicBadge level={activeCard.epistemic_level} />
          <span className="badge badge-documentado">{activeCard.evidence_nature}</span>
        </div>

        <dl className="field-list">
          {fields.map(([label, val]) => (
            <div className="field-item" key={label}>
              <dt>{label}</dt>
              <dd>{val}</dd>
            </div>
          ))}
        </dl>

        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <button type="button" className="btn btn-primary" onClick={handleCopyCitation}>
            {copied ? "Citacao copiada com ressalvas" : "Copiar citacao com limitacoes"}
          </button>
          <Link
            className="btn btn-link"
            to={`/dados-qualidade?${sp.toString()}`}
            onClick={closeTransparencyCard}
          >
            Auditar em M7 (Dados &amp; Qualidade)
          </Link>
          <Link
            className="btn btn-link"
            to={`${activeCard.m8_protocol_anchor.split("#")[0].split("?")[0]}?aba=protocolos&${sp.toString()}`}
            onClick={closeTransparencyCard}
          >
            Ver Protocolo em M8
          </Link>
        </div>
      </aside>
    </div>
  );
}
