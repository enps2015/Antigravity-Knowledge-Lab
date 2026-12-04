import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";
import { EpistemicBadge } from "./StateBadge";

export function ModulePlaceholder({
  code,
  title,
  wave,
  description,
  plannedScope,
}: {
  code: string;
  title: string;
  wave: "Onda 5B" | "Onda 5C";
  description: string;
  plannedScope: string[];
}) {
  const { territory, readingMode } = useAppContext();
  const buildLink = (path: string) => `${path}?territorio=${territory}&modo=${readingMode}`;

  return (
    <section className="container main-content" aria-label={`Modulo ${code} em fase planejada`}>
      <div className="module-header">
        <div style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap", marginBottom: "8px" }}>
          <EpistemicBadge level="Documentado" />
          <span className="badge badge-exercitado">Rota preparada — {wave}</span>
        </div>
        <h1>
          {code} — {title}
        </h1>
        <p className="editorial-prose">{description}</p>
      </div>

      <article className="card">
        <h2 style={{ marginTop: 0 }}>Escopo ja especificado (aguardando proxima onda)</h2>
        <p>
          Este modulo faz parte dos oito modulos oficiais do IARA Data Hub e possui especificacao funcional e
          wireflows concluidos na PD-02/PD-03. Na <strong>Onda 5A (Primeiro Incremento Vertical)</strong>, a entrega
          funcional concentra-se em M1, M2 e M7 com Portao SDC e Release Bundle reais.
        </p>
        <ul>
          {plannedScope.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginTop: "16px" }}>
          <Link className="btn btn-primary" to={buildLink("/")}>
            Voltar para M1 Visao Geral
          </Link>
          <Link className="btn" to={buildLink("/territorio")}>
            Explorar M2 Inteligencia Territorial
          </Link>
          <Link className="btn" to={buildLink("/dados-qualidade")}>
            Auditar dados em M7
          </Link>
        </div>
      </article>
    </section>
  );
}
