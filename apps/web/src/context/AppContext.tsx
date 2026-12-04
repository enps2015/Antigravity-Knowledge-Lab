import React, { createContext, useContext, useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { TransparencyCard } from "../types/contracts";

export type ReadingMode = "editorial" | "analitico";
export type PeriodScope = "2017-2026" | "2025" | "2026_PARCIAL";

export const PERIOD_SCOPES: ReadonlyArray<{ id: PeriodScope; label: string }> = [
  { id: "2017-2026", label: "2017-2026* (Serie historica)" },
  { id: "2025", label: "2025 (12m completo)" },
  { id: "2026_PARCIAL", label: "2026* (Parcial Jan-Set/Out)" },
];

export const RMB_MUNICIPALITIES = [
  { cod: "RMB", name: "RMB Completa (8 municipios)" },
  { cod: "1501402", name: "Belém" },
  { cod: "1500800", name: "Ananindeua" },
  { cod: "1504422", name: "Marituba" },
  { cod: "1501501", name: "Benevides" },
  { cod: "1506351", name: "Santa Bárbara do Pará" },
  { cod: "1506500", name: "Santa Izabel do Pará" },
  { cod: "1502400", name: "Castanhal" },
  { cod: "1501303", name: "Barcarena" },
] as const;

interface AppContextValue {
  territory: string;
  setTerritory: (cod: string) => void;
  periodScope: PeriodScope;
  setPeriodScope: (period: PeriodScope) => void;
  readingMode: ReadingMode;
  setReadingMode: (mode: ReadingMode) => void;
  returnFrom: string | null;
  activeCard: TransparencyCard | null;
  openTransparencyCard: (card: TransparencyCard) => void;
  closeTransparencyCard: () => void;
  buildModuleUrl: (path: string, fromModule?: string) => string;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

function normalizePeriod(raw: string | null): PeriodScope {
  if (raw === "2025" || raw === "2026_PARCIAL") return raw;
  return "2017-2026";
}

export function AppProvider({ children }: { children: React.ReactNode }) {
  const location = useLocation();
  const navigate = useNavigate();

  const params = new URLSearchParams(location.search);
  const initialTerr = params.get("territorio") || "RMB";
  const initialPeriod = normalizePeriod(params.get("periodo"));
  const initialMode: ReadingMode = params.get("modo") === "analitico" ? "analitico" : "editorial";
  const returnFrom = params.get("from");

  const [territory, setTerritoryState] = useState<string>(initialTerr);
  const [periodScope, setPeriodScopeState] = useState<PeriodScope>(initialPeriod);
  const [readingMode, setReadingModeState] = useState<ReadingMode>(initialMode);
  const [activeCard, setActiveCard] = useState<TransparencyCard | null>(null);

  useEffect(() => {
    const sp = new URLSearchParams(location.search);
    const t = sp.get("territorio");
    const m = sp.get("modo");
    const p = sp.get("periodo");
    if (t && t !== territory) setTerritoryState(t);
    if ((m === "editorial" || m === "analitico") && m !== readingMode) {
      setReadingModeState(m);
    }
    if (p) {
      const np = normalizePeriod(p);
      if (np !== periodScope) setPeriodScopeState(np);
    }
  }, [location.search]);

  const syncQuery = (nextTerr: string, nextMode: ReadingMode, nextPeriod: PeriodScope) => {
    const sp = new URLSearchParams(location.search);
    sp.set("territorio", nextTerr);
    sp.set("modo", nextMode);
    sp.set("periodo", nextPeriod);
    navigate({ pathname: location.pathname, search: sp.toString() }, { replace: true });
  };

  const setTerritory = (cod: string) => {
    setTerritoryState(cod);
    syncQuery(cod, readingMode, periodScope);
  };

  const setPeriodScope = (period: PeriodScope) => {
    setPeriodScopeState(period);
    syncQuery(territory, readingMode, period);
  };

  const setReadingMode = (mode: ReadingMode) => {
    setReadingModeState(mode);
    syncQuery(territory, mode, periodScope);
  };

  const buildModuleUrl = (path: string, fromModule?: string) => {
    const [pathname, existingQuery] = path.split("?");
    const sp = new URLSearchParams(existingQuery ?? "");
    sp.set("territorio", territory);
    sp.set("modo", readingMode);
    sp.set("periodo", periodScope);
    if (fromModule) sp.set("from", fromModule);
    return `${pathname}?${sp.toString()}`;
  };

  return (
    <AppContext.Provider
      value={{
        territory,
        setTerritory,
        periodScope,
        setPeriodScope,
        readingMode,
        setReadingMode,
        returnFrom,
        activeCard,
        openTransparencyCard: (card) => setActiveCard(card),
        closeTransparencyCard: () => setActiveCard(null),
        buildModuleUrl,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useAppContext(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error("useAppContext deve ser usado dentro de AppProvider.");
  }
  return ctx;
}
