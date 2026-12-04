import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import App from "../App";
import { clearBundleCache } from "../services/bundleClient";
import latestRelease from "../../public/data/latest-release.json";
import healthBundle from "../../public/data/v1/2026-12-kw08-6/health.json";
import sanitationBundle from "../../public/data/v1/2026-12-kw08-6/sanitation.json";
import climateBundle from "../../public/data/v1/2026-12-kw08-6/climate.json";
import qualityBundle from "../../public/data/v1/2026-12-kw08-6/quality.json";
import topoRaw from "../../public/data/v1/2026-12-kw08-6/rmb-8mun.topojson?raw";

const topoBundle = JSON.parse(topoRaw);

const BUNDLE_MAP: Record<string, unknown> = {
  "/data/latest-release.json": latestRelease,
  "/data/v1/2026-12-kw08-6/health.json": healthBundle,
  "/data/v1/2026-12-kw08-6/sanitation.json": sanitationBundle,
  "/data/v1/2026-12-kw08-6/climate.json": climateBundle,
  "/data/v1/2026-12-kw08-6/quality.json": qualityBundle,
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

describe("IARA Data Hub Onda 5B — M3 Saude, M4 Saneamento, M5 Clima & Integracao", () => {
  beforeEach(() => {
    clearBundleCache();
    installRealBundleFetchMock();
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("M3 Saude: exibe ponte 2.425=2.248+177, RES vs MOV, CID-10 SDC, zeros reais e lag DT_INTER", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/saude"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M3 — Saude \(SIH-RD \/ TABNET CID-10 A00-A09\)/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Guardrails e Ponte publica
    expect(screen.getByText(/AIH aprovada != pessoa unica != incidencia epidemiologica/i)).toBeInTheDocument();
    expect(screen.getAllByText(/2\.425/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/177/).length).toBeGreaterThan(0);

    // Alterna MUNIC_RES -> MUNIC_MOV
    await user.click(screen.getByRole("button", { name: /Atendimento \(MUNIC_MOV\)/i }));
    expect(screen.getByText(/Local de Atendimento \(MUNIC_MOV\)/i)).toBeInTheDocument();

    // Abre tabela acessivel da serie anual
    await user.click(screen.getAllByRole("button", { name: /Ver tabela acessivel/i })[0]);
    expect(screen.getAllByText(/PARTIAL_PERIOD/).length).toBeGreaterThan(0);

    // Aba Perfil Clinico & CID-10 (SDC)
    await user.click(screen.getByRole("tab", { name: /Perfil Clinico & CID-10 \(SDC\)/i }));
    expect(screen.getAllByText(/Diarreia e gastroenterite de origem infecciosa presumivel/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Suprimido SDC/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/46 registros = 0 dias/i)).toBeInTheDocument();
    expect(screen.getByText(/nao equivale a letalidade epidemiologica/i)).toBeInTheDocument();

    // Aba Mensal & Lag DT_INTER
    await user.click(screen.getByRole("tab", { name: /Mensal & Lag DT_INTER/i }));
    expect(screen.getAllByText(/188 AIHs/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/92,55%/).length).toBeGreaterThan(0);

    // Ficha de Transparencia 11 campos
    await user.click(screen.getByRole("button", { name: /Ficha Universal de Transparencia/i }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText(/5\. Denominador/i)).toBeInTheDocument();
  });

  it("M4 Saneamento: separa SNIS|SINISA, preserva GM 2024 != 0%, investimentos MISSING_STRUCTURAL e De-Para", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/saneamento"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M4 — Saneamento \(Censo 2022, SNIS & SINISA 2024\)/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Ausencia estrutural de investimentos sem fabricacao e GM 2024 != 0%
    expect(screen.getByText(/Investimentos Financeiros \(FN\/DFN\)/i)).toBeInTheDocument();
    expect(screen.getAllByText(/MISSING_STRUCTURAL/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/MISSING_DECLARATION_NEG/).length).toBeGreaterThan(0);

    // Aba Series Temporais (SNIS | SINISA) — regimes fisicamente separados
    await user.click(screen.getByRole("tab", { name: /Series Temporais \(SNIS \| SINISA\)/i }));
    expect(screen.getByRole("heading", { name: /Regime 1 — SNIS \(2017-2022\)/i })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /Regime 2 — SINISA \(2023-2024\)/i })).toBeInTheDocument();

    // Aba De-Para ACERTAR & GM 2024
    await user.click(screen.getByRole("tab", { name: /De-Para ACERTAR & GM 2024/i }));
    expect(screen.getByText(/nao equivalente/i)).toBeInTheDocument();
    expect(screen.getAllByText(/GM 2024 Esgoto = Nao/i)).toHaveLength(3);
  });

  it("M5 Clima: restringe cobertura 2/8, bloqueia extrapolacao em mun. sem estacao e exibe ANA indisponivel", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/clima"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M5 — Clima \(Estacoes INMET A201\/A202 & Sonda ANA\)/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Cobertura restrita 2/8 + 6/8 sem estacao
    expect(screen.getByText(/63\.12% da pop\. RMB coberta/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Fonte externa indisponivel/i).length).toBeGreaterThan(0);

    // Seleciona municipio sem estacao (Ananindeua 1500800) via seletor global -> bloqueia serie falsa
    await user.selectOptions(screen.getByLabelText(/Territorio:/i), "1500800");
    expect(screen.getByRole("region", { name: /Aviso de municipio sem estacao meteorologica local/i })).toBeInTheDocument();
    expect(screen.getByText(/Nenhuma serie pluviometrica ou termica atribuida a Ananindeua e exibida/i)).toBeInTheDocument();

    // Aba Referencias Externas PA -> falha de coleta 0,0% marcada MISSING_COLLECTION_FAIL (nunca 0 mm)
    await user.click(screen.getByRole("tab", { name: /Referencias Externas PA \(Nao RMB\)/i }));
    expect(screen.getAllByText(/Falha coleta \(<80%\)/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Nao aplicavel a RMB/i).length).toBeGreaterThan(0);

    // Aba Hidrologia ANA/SNIRH
    await user.click(screen.getByRole("tab", { name: /Hidrologia ANA\/SNIRH \(Omitida\)/i }));
    expect(screen.getByText(/usable_data_obtained:/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Exercitado/i).length).toBeGreaterThan(0);
  });

  it("Integracao contextual entre M3 -> M4 -> M5 -> M7 preservando territorio, periodo, modo dual e zero Option C", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/saude?territorio=1501402&periodo=2025&modo=editorial"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M3 — Saude/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );

    // Alterna modo dual para Analitica Completa e muda periodo global
    await user.click(screen.getByRole("button", { name: /Analitica Completa/i }));
    await user.selectOptions(screen.getByLabelText(/Periodo:/i), "2026_PARCIAL");

    // Navega M3 -> M4 preservando Belem, periodo e modo analitico + ReturnBreadcrumb
    await user.click(screen.getByRole("link", { name: /Contrastar com M4 Saneamento/i }));
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M4 — Saneamento/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect(screen.getByRole("link", { name: /Voltar para M3 Saude/i })).toBeInTheDocument();
    expect((screen.getByLabelText(/Territorio:/i) as HTMLSelectElement).value).toBe("1501402");
    expect((screen.getByLabelText(/Periodo:/i) as HTMLSelectElement).value).toBe("2026_PARCIAL");

    // Navega M4 -> M5 preservando contexto
    await user.click(screen.getByRole("link", { name: /Explorar M5 Clima/i }));
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M5 — Clima/i })).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect(screen.getByRole("link", { name: /Voltar para M4 Saneamento/i })).toBeInTheDocument();
    expect(screen.getByText(/Metadados e Anomalias das Estacoes Locais \(Modo Analitico\)/i)).toBeInTheDocument();

    // Garante ausencia de links para Option C
    for (const a of screen.queryAllByRole("link")) {
      const href = a.getAttribute("href") ?? "";
      expect(href).not.toContain("sih_rd_pa_rmb");
      expect(href).not.toContain(".dbc");
    }
  });
});
