import { useState } from "react";
import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";

const STORAGE_KEY = "iara-story-collapsed";

function readInitialCollapsed(): boolean {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

export function ProjectStoryHero() {
  const { readingMode, buildModuleUrl } = useAppContext();
  const [collapsed, setCollapsed] = useState<boolean>(readInitialCollapsed);
  const [openInAnalytical, setOpenInAnalytical] = useState(false);

  const isExpanded = readingMode === "analitico" ? openInAnalytical : !collapsed;

  const handleOpen = () => {
    if (readingMode === "analitico") {
      setOpenInAnalytical(true);
      return;
    }
    setCollapsed(false);
    try {
      window.localStorage.setItem(STORAGE_KEY, "0");
    } catch {
      // armazenamento indisponivel: estado vale apenas na sessao
    }
  };

  const handleClose = () => {
    if (readingMode === "analitico") {
      setOpenInAnalytical(false);
      return;
    }
    setCollapsed(true);
    try {
      window.localStorage.setItem(STORAGE_KEY, "1");
    } catch {
      // armazenamento indisponivel: estado vale apenas na sessao
    }
  };

  if (!isExpanded) {
    return (
      <aside className="story-collapsed-bar" aria-label="Apresentação do projeto recolhida">
        <span className="story-collapsed-text">
          <strong>Sobre o IARA Data Hub:</strong> por que o projeto existe, seus diferenciais e o roteiro dos 8 capítulos.
        </span>
        <button type="button" className="btn kpi-action" onClick={handleOpen} aria-expanded="false">
          {readingMode === "analitico" ? "Ver apresentação" : "Expandir apresentação"}
        </button>
      </aside>
    );
  }

  return (
    <section className="story-hero" aria-label="Apresentação e história do IARA Data Hub">
      <div className="story-hero-top">
        <div>
          <span className="story-eyebrow">Apresentação do Projeto · Região Metropolitana de Belém</span>
          <h2 className="story-title">Por que o IARA Data Hub foi criado</h2>
        </div>
        <button type="button" className="btn kpi-action" onClick={handleClose} aria-expanded="true">
          {readingMode === "analitico" ? "Fechar apresentação" : "Já conheço, recolher"}
        </button>
      </div>

      <p className="story-lead">
        Na Região Metropolitana de Belém (<strong>2,37 milhões de habitantes em 8 municípios</strong>), decisões sobre
        água, saneamento, chuvas e internações costumam misturar sistemas que mudaram de metodologia, tratar falta de
        registro como se fosse risco zero e sugerir causalidade onde as séries ainda são curtas. Este observatório
        nasceu para organizar evidências públicas com clareza visual e rigor científico — deixando explícito tanto o que
        os dados confirmam quanto o que eles ainda <strong>não</strong> podem provar.
      </p>

      <div className="story-pillars">
        <article className="story-pillar">
          <h3>O que ele tem de especial</h3>
          <p>
            Ausências oficiais (IBGE 2023, GM 2024 = Não e 6/8 cidades sem estação INMET) são declaradas e hachuradas,
            nunca convertidas em falso zero; resultados inconclusivos (70/72 modelos) são exibidos abertamente e a
            privacidade segue supressão k ≥ 5.
          </p>
        </article>

        <article className="story-pillar">
          <h3>O que a aplicação mostra</h3>
          <p>
            Dos indicadores metropolitanos e mapas oficiais do IBGE até os registros hospitalares do SUS, a ruptura
            SNIS/SINISA, a cobertura climática real e os testes estatísticos completos em Belém.
          </p>
        </article>

        <article className="story-pillar">
          <h3>O que esperamos de você, leitor</h3>
          <p>
            Que evite rankings únicos simplistas, enxergue onde falta monitoramento antes de assumir segurança, cite
            sempre a unidade correta (AIH ≠ pessoa única) e audite qualquer número pelas fichas de transparência.
          </p>
        </article>
      </div>

      <div className="story-route" aria-label="Percurso guiado pelos oito capítulos">
        <span className="story-route-label">Percurso recomendado:</span>
        <Link className="story-step-link" to={buildModuleUrl("/territorio")}>
          Passo 1 · Território e Desigualdade
        </Link>
        <Link className="story-step-link" to={buildModuleUrl("/saude")}>
          Passo 2 · Saúde, Água e Clima
        </Link>
        <Link className="story-step-link" to={buildModuleUrl("/laboratorio")}>
          Passo 3 · Provas e Limites Estatísticos
        </Link>
        <Link className="story-step-link" to={buildModuleUrl("/evidencias-metodos")}>
          Passo 4 · Auditoria e Fechamento
        </Link>
      </div>
    </section>
  );
}
