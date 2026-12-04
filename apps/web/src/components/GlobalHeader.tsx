import { useState } from "react";
import { NavLink } from "react-router-dom";
import iaraSymbolUrl from "../assets/iara-symbol.svg";
import { PERIOD_SCOPES, RMB_MUNICIPALITIES, useAppContext, type PeriodScope } from "../context/AppContext";

const MODULE_LINKS = [
  { to: "/", label: "1. Visão Geral", activeInSlice: true },
  { to: "/territorio", label: "2. Inteligência Territorial", activeInSlice: true },
  { to: "/saude", label: "3. Saúde", activeInSlice: true },
  { to: "/saneamento", label: "4. Saneamento", activeInSlice: true },
  { to: "/clima", label: "5. Clima", activeInSlice: true },
  { to: "/laboratorio", label: "6. Lab Científico", activeInSlice: true },
  { to: "/dados-qualidade", label: "7. Dados & Qualidade", activeInSlice: true },
  { to: "/evidencias-metodos", label: "8. Evidências & Métodos", activeInSlice: true },
] as const;

function ThemeToggle() {
  const [theme, setTheme] = useState<"light" | "dark">(
    () => (document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light")
  );
  const next = theme === "dark" ? "light" : "dark";
  const toggle = () => {
    document.documentElement.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem("iara-theme", next);
    } catch {
      // armazenamento indisponivel: preferencia vale apenas na sessao
    }
    setTheme(next);
  };
  const label = theme === "dark" ? "Ativar tema claro" : "Ativar tema escuro";
  return (
    <button type="button" className="theme-toggle" onClick={toggle} aria-label={label} title={label}>
      {theme === "dark" ? (
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="4" />
          <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
        </svg>
      ) : (
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" />
        </svg>
      )}
    </button>
  );
}

export function GlobalHeader() {
  const { territory, setTerritory, periodScope, setPeriodScope, readingMode, setReadingMode, buildModuleUrl } =
    useAppContext();

  return (
    <header className="global-header">
      <div className="container">
        <div className="header-top">
          <div className="brand">
            <NavLink to={buildModuleUrl("/")} className="brand-lockup">
              <span className="brand-mark-wrap" aria-hidden="true">
                <img src={iaraSymbolUrl} alt="" className="brand-mark" width={30} height={30} />
              </span>
              <span className="brand-text">
                <span className="brand-title">IARA Data Hub</span>
                <span className="brand-subtitle">
                  Água, Saneamento &amp; Saúde na Região Metropolitana de Belém
                </span>
              </span>
            </NavLink>
          </div>

          <nav className="nav-clusters" aria-label="Navegação principal dos oito módulos">
            {MODULE_LINKS.map((item) => (
              <NavLink
                key={item.to}
                to={buildModuleUrl(item.to)}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `nav-link${isActive ? " active" : ""}${!item.activeInSlice ? " planned" : ""}`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </div>

      <div className="context-bar">
        <div className="container context-bar-inner">
          <div className="context-controls">
            <label htmlFor="global-territory-select">
              <strong>Território:</strong>{" "}
              <select
                id="global-territory-select"
                className="select-control"
                value={territory}
                onChange={(e) => setTerritory(e.target.value)}
              >
                {RMB_MUNICIPALITIES.map((m) => (
                  <option key={m.cod} value={m.cod}>
                    {m.name}
                  </option>
                ))}
              </select>
            </label>

            <label htmlFor="global-period-select">
              <strong>Período:</strong>{" "}
              <select
                id="global-period-select"
                className="select-control"
                value={periodScope}
                onChange={(e) => setPeriodScope(e.target.value as PeriodScope)}
              >
                {PERIOD_SCOPES.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.label}
                  </option>
                ))}
              </select>
            </label>

            <div className="dual-toggle" role="group" aria-label="Modo de experiência dual">
              <button
                type="button"
                aria-pressed={readingMode === "editorial"}
                onClick={() => setReadingMode("editorial")}
              >
                Editorial Guiada
              </button>
              <button
                type="button"
                aria-pressed={readingMode === "analitico"}
                onClick={() => setReadingMode("analitico")}
              >
                Analítica Completa
              </button>
            </div>
          </div>

          <div className="context-controls">
            <ThemeToggle />
          </div>
        </div>
      </div>
    </header>
  );
}
