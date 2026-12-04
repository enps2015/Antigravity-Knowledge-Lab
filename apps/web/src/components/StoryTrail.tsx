import { Link } from "react-router-dom";
import { useAppContext } from "../context/AppContext";

export type StoryChapterNumber = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;

interface ChapterMeta {
  title: string;
  takeaway: string;
  bridgeToNext?: string;
  nextPath?: string;
  nextLabel?: string;
}

const CHAPTERS: Record<StoryChapterNumber, ChapterMeta> = {
  1: {
    title: "Capítulo 1 de 8 — O Retrato Inicial",
    takeaway:
      "Os indicadores metropolitanos resumem a escala da RMB (2,37 milhões de habitantes) e lembram que 2026* reúne apenas 9 meses parciais.",
    bridgeToNext:
      "Mas médias regionais escondem contrastes profundos. No próximo capítulo, veja por que alterar o critério faz municípios trocarem completamente de posição.",
    nextPath: "/territorio",
    nextLabel: "Continuar história · Capítulo 2: Território →",
  },
  2: {
    title: "Capítulo 2 de 8 — Território Sem Ranking Único",
    takeaway:
      "Com apenas 8 municípios e critérios distintos (déficit sanitário, taxa relativa, demanda absoluta e lacunas), não existe classificação única definitiva.",
    bridgeToNext:
      "Agora seguimos para os registros hospitalares reais do SUS para distinguir local de residência, local de atendimento e causas multicausais.",
    nextPath: "/saude",
    nextLabel: "Continuar história · Capítulo 3: Saúde →",
  },
  3: {
    title: "Capítulo 3 de 8 — O Que Chega ao Hospital",
    takeaway:
      "Cada AIH aprovada representa um episódio hospitalar, não uma pessoa única — e parte relevante dos atendimentos cruza fronteiras municipais na RMB.",
    bridgeToNext:
      "Para enxergar o contexto estrutural por trás desses números, o próximo passo contrasta o Censo 2022 com a transição oficial do SNIS para o SINISA.",
    nextPath: "/saneamento",
    nextLabel: "Continuar história · Capítulo 4: Saneamento →",
  },
  4: {
    title: "Capítulo 4 de 8 — Saneamento e Ruptura de Séries",
    takeaway:
      "Três municípios (Benevides, Santa Bárbara e Santa Izabel) declararam ausência formal de prestador em 2024 — um vazio institucional, jamais 0% de problema.",
    bridgeToNext:
      "E quanto às chuvas e aos rios? O próximo capítulo mostra quantas cidades possuem de fato medições meteorológicas locais.",
    nextPath: "/clima",
    nextLabel: "Continuar história · Capítulo 5: Clima →",
  },
  5: {
    title: "Capítulo 5 de 8 — Cobertura Real de Clima e Hidrologia",
    takeaway:
      "Apenas Belém e Castanhal têm estação INMET ativa nesta base; extrapolar chuva de um município para o vizinho geraria falsa precisão.",
    bridgeToNext:
      "Com essas restrições mapeadas, o Capítulo 6 testa estatisticamente se a variação mensal de chuva explica as internações observadas em Belém.",
    nextPath: "/laboratorio",
    nextLabel: "Continuar história · Capítulo 6: Laboratório →",
  },
  6: {
    title: "Capítulo 6 de 8 — O Limite da Evidência Estatística",
    takeaway:
      "Sem escolher resultados convenientes: 70 de 72 especificações em Belém ficaram sem evidência estável e o poder estatístico com n=8 unidades é baixo.",
    bridgeToNext:
      "Antes de citar qualquer número, confira no Capítulo 7 como o Portão SDC garante privacidade e separa zeros observados de lacunas.",
    nextPath: "/dados-qualidade",
    nextLabel: "Continuar história · Capítulo 7: Qualidade & SDC →",
  },
  7: {
    title: "Capítulo 7 de 8 — Transparência, Zeros Reais e Privacidade",
    takeaway:
      "Microdados individuais permanecem retidos localmente; a camada pública entrega somente agregados validados sob supressão k ≥ 5.",
    bridgeToNext:
      "No capítulo final, reunimos protocolos metodológicos, níveis de evidência e o que esperamos que você leve desta leitura.",
    nextPath: "/evidencias-metodos",
    nextLabel: "Concluir história · Capítulo 8: Evidências & Métodos →",
  },
  8: {
    title: "Capítulo 8 de 8 — O Que Levar Desta Leitura",
    takeaway:
      "Você percorreu toda a jornada do IARA Data Hub: do território e seus vazios estatísticos até os limites da modelagem e as regras de auditoria.",
  },
};

export function StoryTrail({ chapter }: { chapter: StoryChapterNumber }) {
  const { readingMode, buildModuleUrl } = useAppContext();

  if (readingMode !== "editorial") return null;

  const meta = CHAPTERS[chapter];

  return (
    <section className="card story-trail" aria-label={`Fio condutor narrativo — ${meta.title}`}>
      <div className="story-trail-head">
        <span className="story-eyebrow">{meta.title}</span>
      </div>
      <p style={{ margin: "6px 0 8px" }}>{meta.takeaway}</p>

      {chapter < 8 && meta.bridgeToNext && meta.nextPath && meta.nextLabel ? (
        <div className="story-trail-footer">
          <p className="story-bridge">{meta.bridgeToNext}</p>
          <Link className="btn btn-primary" to={buildModuleUrl(meta.nextPath)}>
            {meta.nextLabel}
          </Link>
        </div>
      ) : (
        <div className="story-closing">
          <div className="story-pillars">
            <article className="story-pillar">
              <h3>Para gestores públicos</h3>
              <p>
                Priorize registro e monitoramento onde o dado ainda falta (GM 2024 = Não e 6/8 municípios sem estação)
                antes de presumir baixo risco epidemiológico.
              </p>
            </article>
            <article className="story-pillar">
              <h3>Para pesquisadores e imprensa</h3>
              <p>
                Declare sempre a unidade exata (AIH ≠ pessoa única), respeite recortes parciais (2026*) e não converta
                correlação mensal inconclusiva em relação de causa.
              </p>
            </article>
            <article className="story-pillar">
              <h3>Para controle social</h3>
              <p>
                Gere citações auditáveis com ressalvas logo acima nesta página ou abra a Ficha de Transparência (11
                campos) em qualquer indicador do observatório.
              </p>
            </article>
          </div>
          <div style={{ marginTop: "14px", display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <Link className="btn" to={buildModuleUrl("/")}>
              Voltar ao início da história (Capítulo 1)
            </Link>
          </div>
        </div>
      )}
    </section>
  );
}
