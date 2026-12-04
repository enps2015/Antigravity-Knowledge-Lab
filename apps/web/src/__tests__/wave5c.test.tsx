import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import App from "../App";
import { clearBundleCache } from "../services/bundleClient";
import latestRelease from "../../public/data/latest-release.json";
import overviewBundle from "../../public/data/v1/2026-12-kw08-6/overview.json";
import territorialBundle from "../../public/data/v1/2026-12-kw08-6/territorial.json";
import healthBundle from "../../public/data/v1/2026-12-kw08-6/health.json";
import sanitationBundle from "../../public/data/v1/2026-12-kw08-6/sanitation.json";
import climateBundle from "../../public/data/v1/2026-12-kw08-6/climate.json";
import laboratoryBundle from "../../public/data/v1/2026-12-kw08-6/laboratory.json";
import qualityBundle from "../../public/data/v1/2026-12-kw08-6/quality.json";
import evidenceBundle from "../../public/data/v1/2026-12-kw08-6/evidence.json";
import topoRaw from "../../public/data/v1/2026-12-kw08-6/rmb-8mun.topojson?raw";

const topoBundle = JSON.parse(topoRaw);

const BUNDLE_MAP: Record<string, unknown> = {
  "/data/latest-release.json": latestRelease,
  "/data/v1/2026-12-kw08-6/overview.json": overviewBundle,
  "/data/v1/2026-12-kw08-6/territorial.json": territorialBundle,
  "/data/v1/2026-12-kw08-6/health.json": healthBundle,
  "/data/v1/2026-12-kw08-6/sanitation.json": sanitationBundle,
  "/data/v1/2026-12-kw08-6/climate.json": climateBundle,
  "/data/v1/2026-12-kw08-6/laboratory.json": laboratoryBundle,
  "/data/v1/2026-12-kw08-6/quality.json": qualityBundle,
  "/data/v1/2026-12-kw08-6/evidence.json": evidenceBundle,
  "/data/v1/2026-12-kw08-6/rmb-8mun.topojson": topoBundle,
};

function installRealBundleFetchMock() {
  vi.spyOn(globalThis, "fetch").mockImplementation(async (input: RequestInfo | URL) => {
    const reqPath = typeof input === "string" ? input : input.toString();
    const cleanPath = reqPath.split("?")[0];
    const payload = BUNDLE_MAP[cleanPath];
    if (!payload) {
      return new Response("Not Found", { status: 404 });
    }
    return new Response(JSON.stringify(payload), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  });
}

describe("IARA Data Hub Onda 5C — M6 Laboratorio Cientifico, M8 Evidencias & Fechamento dos 8 Modulos", () => {
  beforeEach(() => {
    clearBundleCache();
    installRealBundleFetchMock();
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("M6 Laboratorio: separa 9 blocos, exibe 4 lags com Holm, 72 NB2, Ljung-Box lag 12, Cook D e LOO 22,1%", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/laboratorio?territorio=1500800&modo=editorial"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M6 — Laboratorio Cientifico/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Aviso HEUR-04 quando territorio != Belem
    expect(screen.getByRole("region", { name: /Aviso de restricao territorial da serie mensal/i })).toBeInTheDocument();

    // Organizacao cientifica separada (Bloco A1)
    expect(screen.getByText(/1\. Pergunta cientifica:/i)).toBeInTheDocument();
    expect(screen.getByText(/9\. Interpretacao permitida:/i)).toBeInTheDocument();

    // Aba 1: todos os 4 lags juntos na tabela acessivel (SVG + tabela)
    await user.click(screen.getAllByRole("button", { name: /Ver tabela acessivel/i })[0]);
    expect(screen.getAllByText("Lag 0m").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Lag 1m").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Lag 2m").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Lag 3m").length).toBeGreaterThan(0);

    // Aba 2: Modelos NB2 58m/64m & Grade 72
    await user.click(screen.getByRole("tab", { name: /Modelos NB2 \(58m \/ 64m & Grade 72\)/i }));
    expect(screen.getByText(/70\/72 especificacoes sem evidencia estatistica/i)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Grade Completa 72 Modelos/i }));
    expect(screen.getAllByText(/JANELA_58M_KW05/).length).toBeGreaterThan(0);

    // Aba 3: Diagnosticos (Ljung-Box lag 12 + Cook D 0,9326)
    await user.click(screen.getByRole("tab", { name: /Diagnosticos \(Ljung-Box & Cook D\)/i }));
    expect(screen.getAllByText(/lag 12 revelou p = 0,0168/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Cook D = 0,9326/i).length).toBeGreaterThan(0);

    // Aba 4: LOO n=8 + potencia 22.1%
    await user.click(screen.getByRole("tab", { name: /Sensibilidade LOO/i }));
    expect(screen.getAllByText(/22\.1%/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/17\.9%/).length).toBeGreaterThan(0);
  });

  it("M8 Evidencias & Metodos: separa integridade de epidemiologia, exibe 4 protocolos, glossario e gerador de citacoes", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/evidencias-metodos"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M8 — Evidencias & Metodos/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // B1 Matriz com filtro por natureza
    expect(screen.getAllByText(/Integridade dos Dados/i).length).toBeGreaterThan(0);
    await user.click(screen.getByRole("button", { name: /^Integridade dos Dados$/i }));
    expect(screen.getByText(/SIH-RD vs TabNet 2025/i)).toBeInTheDocument();

    // B2 4 Protocolos Cientificos
    await user.click(screen.getByRole("tab", { name: /4 Protocolos Cientificos/i }));
    expect(screen.getByText(/Desenho A — Estudo Ecologico Municipal/i)).toBeInTheDocument();
    expect(screen.getByText(/Desenho D — Analise de Vulnerabilidade Territorial/i)).toBeInTheDocument();

    // B3 Glossario pesquisavel
    await user.click(screen.getByRole("tab", { name: /Glossario Interativo/i }));
    const search = screen.getByLabelText(/Buscar no glossario metodologico/i);
    await user.type(search, "Holm-Bonferroni");
    expect(screen.getByRole("heading", { name: "Holm-Bonferroni" })).toBeInTheDocument();

    // B4 Gerador de Citacoes (fonte com URL real vs fonte ANS com campo ausente honesto)
    await user.click(screen.getByRole("tab", { name: /Gerador de Citacoes/i }));
    await user.selectOptions(screen.getByLabelText(/Fonte oficial catalogada:/i), "ans-tabnet");
    expect(screen.getAllByText(/Nao disponivel \(nao documentado\)/i).length).toBeGreaterThan(0);
    await user.click(screen.getByRole("button", { name: /Copiar referencia/i }));
    expect(screen.getByRole("button", { name: /Referencia copiada/i })).toBeInTheDocument();

    // Ficha 11 campos
    await user.click(screen.getByRole("button", { name: /Ficha Universal de Transparencia/i }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
  });

  it("Walkthrough integrado dos 8 modulos (M1->M2->M3->M4->M5->M6->M7->M8) e retorno M6<->M8 sem Option C", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/?territorio=1501402&periodo=2025&modo=editorial"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M1 — Visao Geral/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Alterna modo dual global para Analitica Completa
    await user.click(screen.getByRole("button", { name: /Analitica Completa/i }));

    // Percorre M2 -> M3 -> M4 -> M5 -> M6 -> M7 -> M8 pela navegacao global preservando contexto
    const steps: Array<{ link: RegExp; heading: RegExp }> = [
      { link: /2\. Inteligencia Territorial/i, heading: /M2 — Inteligencia Territorial/i },
      { link: /3\. Saude/i, heading: /M3 — Saude/i },
      { link: /4\. Saneamento/i, heading: /M4 — Saneamento/i },
      { link: /5\. Clima/i, heading: /M5 — Clima/i },
      { link: /6\. Lab Cientifico/i, heading: /M6 — Laboratorio Cientifico/i },
      { link: /7\. Dados & Qualidade/i, heading: /M7 — Dados & Qualidade/i },
      { link: /8\. Evidencias & Metodos/i, heading: /M8 — Evidencias & Metodos/i },
    ];

    for (const st of steps) {
      await user.click(screen.getByRole("link", { name: st.link }));
      await waitFor(
        () => {
          expect(screen.getByRole("heading", { name: st.heading })).toBeInTheDocument();
        },
        { timeout: 5000 }
      );
      expect((screen.getByLabelText(/Territorio:/i) as HTMLSelectElement).value).toBe("1501402");
      expect((screen.getByLabelText(/Periodo:/i) as HTMLSelectElement).value).toBe("2025");
    }

    // Navegacao bidirecional contextual M8 -> M6 com ReturnBreadcrumb
    await user.click(screen.getByRole("link", { name: /Explorar M6 Laboratorio Cientifico/i }));
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M6 — Laboratorio Cientifico/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect(screen.getByRole("link", { name: /Voltar para M8 Evidencias & Metodos/i })).toBeInTheDocument();

    // Garante nenhum link para Option C nem query string malformada (duplo '?')
    for (const a of screen.queryAllByRole("link")) {
      const href = a.getAttribute("href") ?? "";
      expect(href).not.toContain("sih_rd_pa_rmb");
      expect(href).not.toContain(".dbc");
      expect((href.match(/\?/g) ?? []).length).toBeLessThanOrEqual(1);
    }

    // Navegacao contextual M6 -> M8 preservando ?aba=protocolos&territorio=1501402
    await user.click(screen.getByRole("link", { name: /Conferir Protocolo Oficial em M8/i }));
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M8 — Evidencias & Metodos/i })).toBeInTheDocument();
        expect(screen.getByText(/Desenho A — Estudo Ecologico Municipal/i)).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect((screen.getByLabelText(/Territorio:/i) as HTMLSelectElement).value).toBe("1501402");
  });
});
