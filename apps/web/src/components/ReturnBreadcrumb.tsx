import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";

const ORIGIN_MAP: Record<string, { label: string; path: string }> = {
  M1: { label: "M1 Visão Geral", path: "/" },
  M2: { label: "M2 Inteligência Territorial", path: "/territorio" },
  M3: { label: "M3 Saúde", path: "/saude" },
  M4: { label: "M4 Saneamento", path: "/saneamento" },
  M5: { label: "M5 Clima", path: "/clima" },
  M6: { label: "M6 Lab Científico", path: "/laboratorio" },
  M7: { label: "M7 Dados & Qualidade", path: "/dados-qualidade" },
  M8: { label: "M8 Evidências & Métodos", path: "/evidencias-metodos" },
};

export function ReturnBreadcrumb() {
  const { returnFrom, buildModuleUrl } = useAppContext();
  const normalized = returnFrom ? returnFrom.toUpperCase() : "";
  if (!normalized || !ORIGIN_MAP[normalized]) return null;

  const target = ORIGIN_MAP[normalized];

  return (
    <nav className="breadcrumb-return" aria-label="Retorno contextual">
      <span>Você chegou aqui via navegação contextual a partir de {target.label}.</span>
      <Link className="btn btn-link" to={buildModuleUrl(target.path)}>
        &larr; Voltar para {target.label}
      </Link>
    </nav>
  );
}
