import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import overviewBundle from "../../public/data/v1/2026-12-kw08-6/overview.json";
import topoRaw from "../../public/data/v1/2026-12-kw08-6/rmb-8mun.topojson?raw";
import { AppProvider } from "../context/AppContext";
import { ProjectStoryHero } from "../components/ProjectStoryHero";
import { StoryTrail } from "../components/StoryTrail";
import { TerritoryPanorama } from "../components/TerritoryPanorama";

const topoBundle = JSON.parse(topoRaw);

describe("Camada de Storytelling e Percurso Guiado", () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("exibe apresentacao inicial no modo editorial, permite recolher com persistencia e reabrir", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/?modo=editorial"]}>
        <AppProvider>
          <ProjectStoryHero />
        </AppProvider>
      </MemoryRouter>
    );

    expect(screen.getByRole("heading", { name: /Por que o IARA Data Hub foi criado/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Passo 1 · Território e Desigualdade/i })).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /Ja conheco, recolher|Já conheço, recolher/i }));
    expect(window.localStorage.getItem("iara-story-collapsed")).toBe("1");
    expect(screen.queryByRole("heading", { name: /Por que o IARA Data Hub foi criado/i })).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /Expandir apresentação/i }));
    expect(screen.getByRole("heading", { name: /Por que o IARA Data Hub foi criado/i })).toBeInTheDocument();
  });

  it("recolhe apresentacao por padrao no modo analitico e permite abertura sob demanda", async () => {
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/?modo=analitico"]}>
        <AppProvider>
          <ProjectStoryHero />
        </AppProvider>
      </MemoryRouter>
    );

    expect(screen.queryByRole("heading", { name: /Por que o IARA Data Hub foi criado/i })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Ver apresentação/i }));
    expect(screen.getByRole("heading", { name: /Por que o IARA Data Hub foi criado/i })).toBeInTheDocument();
  });

  it("exibe fio condutor entre capitulos no modo editorial e orientacoes finais no Capitulo 8", () => {
    const { rerender } = render(
      <MemoryRouter initialEntries={["/?modo=editorial"]}>
        <AppProvider>
          <StoryTrail chapter={1} />
        </AppProvider>
      </MemoryRouter>
    );

    expect(screen.getByRole("link", { name: /Continuar história · Capítulo 2: Território/i })).toBeInTheDocument();

    rerender(
      <MemoryRouter initialEntries={["/?modo=editorial"]}>
        <AppProvider>
          <StoryTrail chapter={8} />
        </AppProvider>
      </MemoryRouter>
    );

    expect(screen.getByText(/Para gestores públicos/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Voltar ao início da história/i })).toBeInTheDocument();
  });

  it("exibe panorama territorial com satelite, alterna para malha IBGE e filtra municipio", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify(topoBundle), { status: 200, headers: { "Content-Type": "application/json" } })
    );
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/?modo=editorial"]}>
        <AppProvider>
          <TerritoryPanorama municipalities={overviewBundle.data.municipalities as never} />
        </AppProvider>
      </MemoryRouter>
    );

    expect(
      screen.getByAltText(/Mapa ilustrativo de satélite dos 8 municípios da Região Metropolitana de Belém/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/1\.303\.403/)).toBeInTheDocument();

    const barcarenaBtn = screen.getByRole("button", { name: /Barcarena/i });
    await user.click(barcarenaBtn);
    expect(barcarenaBtn).toHaveAttribute("aria-pressed", "true");

    await user.click(screen.getByRole("button", { name: /Malha Oficial IBGE/i }));
    expect(
      await screen.findByRole("img", { name: /Mapa vetorial oficial IBGE dos 8 municípios da RMB/i })
    ).toBeInTheDocument();
  });
});
