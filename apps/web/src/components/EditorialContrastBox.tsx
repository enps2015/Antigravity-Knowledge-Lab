export function EditorialContrastBox({
  shows,
  doesNotProve,
}: {
  shows: string[];
  doesNotProve: string[];
}) {
  return (
    <section className="grid-2" aria-label="O que os dados mostram e o que nao afirmam" style={{ marginTop: "16px" }}>
      <article className="card" style={{ borderTop: "4px solid var(--epistemic-validado-fg)" }}>
        <h2 style={{ marginTop: 0, fontSize: "1.125rem", color: "var(--epistemic-validado-fg)" }}>
          O que os dados mostram hoje
        </h2>
        <ul style={{ margin: 0, paddingLeft: "20px" }}>
          {shows.map((item) => (
            <li key={item} style={{ marginBottom: "6px" }}>
              {item}
            </li>
          ))}
        </ul>
      </article>

      <article className="card" style={{ borderTop: "4px solid var(--epistemic-exercitado-fg)" }}>
        <h2 style={{ marginTop: 0, fontSize: "1.125rem", color: "var(--epistemic-exercitado-fg)" }}>
          O que NAO e possivel afirmar ainda
        </h2>
        <ul style={{ margin: 0, paddingLeft: "20px" }}>
          {doesNotProve.map((item) => (
            <li key={item} style={{ marginBottom: "6px" }}>
              {item}
            </li>
          ))}
        </ul>
      </article>
    </section>
  );
}
