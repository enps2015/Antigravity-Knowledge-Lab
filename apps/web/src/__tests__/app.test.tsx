import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "../App";
import { clearBundleCache } from "../services/bundleClient";
import latestRelease from "../../public/data/latest-release.json";
import overviewBundle from "../../public/data/v1/2026-12-kw08-6/overview.json";
import territorialBundle from "../../public/data/v1/2026-12-kw08-6/territorial.json";
import qualityBundle from "../../public/data/v1/2026-12-kw08-6/quality.json";
import topoRaw from "../../public/data/v1/2026-12-kw08-6/rmb-8mun.topojson?raw";

const topoBundle = JSON.parse(topoRaw);

const BUNDLE_MAP: Record<string, unknown> = {
  "/data/latest-release.json": latestRelease,
  "/data/v1/2026-12-kw08-6/overview.json": overviewBundle,
  "/data/v1/2026-12-kw08-6/territorial.json": territorialBundle,
  "/data/v1/2026-12-kw08-6/quality.json": qualityBundle,
  "/data/v1/2026-12-kw08-6/rmb-8mun.topojson": topoBundle,
};

function installRealBundleFetchMock() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
    const urlStr = typeof input === "string" ? input : input.toString();
    const payload = BUNDLE_MAP[urlStr];
    if (!payload) {
      return new Response("Not Found", { status: 404 });
    }
    return new Response(JSON.stringify(payload), { status: 200, headers: { "Content-Type": "application/json" } });
  });
}

describe("IARA Data Hub Onda 5A — Integracao Real Bundle -> M1 -> M2 -> M7", () => {
  beforeEach(() => {
    clearBundleCache();
    installRealBundleFetchMock();
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("renderiza M1 com dados reais KW-08, abre Ficha 11 campos e tabela acessivel", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M1 — Visão Geral/i })).toBeInTheDocument();
        expect(screen.getByText(/2\.370\.545/)).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect(screen.getByText(/1\.318/)).toBeInTheDocument();
    expect(screen.getByText(/930\*/)).toBeInTheDocument();
    expect(screen.getByText(/ANA\/SNIRH: Omitida/i)).toBeInTheDocument();

    // Abre tabela acessivel do grafico (COMP-12 -> COMP-11)
    const tableBtn = screen.getByRole("button", { name: /Ver tabela acessível/i });
    await user.click(tableBtn);
    expect(screen.getByText(/MISSING_STRUCTURAL/)).toBeInTheDocument();

    // Abre Ficha Universal de Transparencia (11 campos) e fecha com Esc
    const drawerBtn = screen.getByRole("button", { name: /Ficha Universal de Transparência/i });
    await user.click(drawerBtn);
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText(/1\. Fonte/)).toBeInTheDocument();
    expect(screen.getByText(/11\. Limitações/)).toBeInTheDocument();

    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("navega M1 -> M2 -> M7 preservando territorio, modo dual, SINISA n=5 sem 0% e zero Option C", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /M1 — Visão Geral/i })).toBeInTheDocument();
    });

    // Seleciona Benevides globalmente
    await user.selectOptions(screen.getByLabelText(/Território:/i), "1501501");
    expect(screen.getByText(/Recorte ativo: Benevides/i)).toBeInTheDocument();

    // Navega para M2 Inteligencia Territorial
    await user.click(screen.getByRole("link", { name: /2\. Inteligência Territorial/i }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /M2 — Inteligência Territorial/i })).toBeInTheDocument();
    });

    // Verifica 4 cenarios acoplados e ausencia de ranking unico
    expect(screen.getByRole("heading", { name: /Cenario A — Deficit Sanitario/i })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /Cenario D — Lacunas Informacionais/i })).toBeInTheDocument();
    expect(screen.getAllByText(/Proibido ranking único/i).length).toBeGreaterThan(0);

    // Alterna para Analitica Completa e SINISA 2024 (n=5)
    await user.click(screen.getByRole("button", { name: /Analítica Completa/i }));
    await user.click(screen.getByRole("button", { name: /SINISA 2024 \(subamostra n=5\)/i }));
    expect(screen.getAllByText(/EXCLUIDO_IES0001_AUSENTE/).length).toBeGreaterThan(0);

    // Abre tabela acessivel do mapa
    await user.click(screen.getByRole("button", { name: /Ver tabela acessível/i }));
    expect(screen.getAllByText(/Sem prestador formal \(GM 2024\)/i).length).toBeGreaterThan(0);

    // Navega via link contextual de M2 para M7 Dados & Qualidade
    await user.click(screen.getByRole("link", { name: /Auditar lacunas e regras SINISA em M7/i }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /M7 — Dados & Qualidade/i })).toBeInTheDocument();
    });

    // Breadcrumb COMP-18 visivel para voltar a M2
    expect(screen.getByRole("link", { name: /Voltar para M2 Inteligência Territorial/i })).toBeInTheDocument();

    // Aba Portao SDC & Option C
    await user.click(screen.getByRole("tab", { name: /Portão SDC & Option C/i }));
    expect(screen.getByText(/Download público autorizado para arquivos restritos:/i)).toBeInTheDocument();
    expect(screen.getByText(/^34$/)).toBeInTheDocument();

    // Aba Ausencias vs Zeros Reais
    await user.click(screen.getByRole("tab", { name: /Ausências vs Zeros Reais/i }));
    expect(screen.getByText(/221 eventos/i)).toBeInTheDocument();
    expect(screen.getByText(/21 células = 0/i)).toBeInTheDocument();

    // Garante nenhum link apontando para arquivos Option C
    const anchors = screen.queryAllByRole("link");
    for (const a of anchors) {
      const href = a.getAttribute("href") ?? "";
      expect(href).not.toContain("sih_rd_pa_rmb");
      expect(href).not.toContain(".dbc");
    }
  });

  it("completa os oito modulos ativos na navegacao global e redireciona rota desconhecida para Visao Geral", async () => {
    render(
      <MemoryRouter initialEntries={["/rota-inexistente"]}>
        <App />
      </MemoryRouter>
    );
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /M1 — Visão Geral/i })).toBeInTheDocument();
        expect(screen.getByText(/2\.370\.545/)).toBeInTheDocument();
      },
      { timeout: 5000 }
    );
    expect(screen.getByRole("link", { name: /6\. Lab Científico/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /8\. Evidências & Métodos/i })).toBeInTheDocument();
  });
});
