import { Suspense, lazy, useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import authorAvatarUrl from "./assets/avatar-author.png";
import { GlobalHeader } from "./components/GlobalHeader";
import { TransparencyDrawer } from "./components/TransparencyDrawer";
import { AppProvider } from "./context/AppContext";
import { getLatestRelease } from "./services/bundleClient";

const M1Overview = lazy(() => import("./modules/M1Overview").then((m) => ({ default: m.M1Overview })));
const M2Territorial = lazy(() => import("./modules/M2Territorial").then((m) => ({ default: m.M2Territorial })));
const M3Health = lazy(() => import("./modules/M3Health").then((m) => ({ default: m.M3Health })));
const M4Sanitation = lazy(() => import("./modules/M4Sanitation").then((m) => ({ default: m.M4Sanitation })));
const M5Climate = lazy(() => import("./modules/M5Climate").then((m) => ({ default: m.M5Climate })));
const M6ScientificLab = lazy(() => import("./modules/M6ScientificLab").then((m) => ({ default: m.M6ScientificLab })));
const M7DataQuality = lazy(() => import("./modules/M7DataQuality").then((m) => ({ default: m.M7DataQuality })));
const M8EvidenceMethods = lazy(() => import("./modules/M8EvidenceMethods").then((m) => ({ default: m.M8EvidenceMethods })));

function AppShell() {
  const [releaseId, setReleaseId] = useState("2026-12-kw08-6");

  useEffect(() => {
    getLatestRelease()
      .then((ptr) => setReleaseId(ptr.release_id))
      .catch(() => {
        // mantem fallback visual de versao caso carregamento inicial falhe
      });
  }, []);

  return (
    <>
      <a href="#main-region" className="skip-link">
        Pular para o conteúdo principal
      </a>
      <GlobalHeader />
      <main id="main-region" tabIndex={-1}>
        <Suspense
          fallback={
            <div className="container">
              <p className="card">Carregando módulo do IARA Data Hub...</p>
            </div>
          }
        >
          <Routes>
            <Route path="/" element={<M1Overview />} />
            <Route path="/visao-geral" element={<Navigate to="/" replace />} />
            <Route path="/territorio" element={<M2Territorial />} />
            <Route path="/saude" element={<M3Health />} />
            <Route path="/saneamento" element={<M4Sanitation />} />
            <Route path="/clima" element={<M5Climate />} />
            <Route path="/laboratorio" element={<M6ScientificLab />} />
            <Route path="/dados-qualidade" element={<M7DataQuality />} />
            <Route path="/evidencias-metodos" element={<M8EvidenceMethods />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
      <TransparencyDrawer currentModule="IARA" />
      <footer className="footer-note" data-release={releaseId}>
        <div className="container footer-layout">
          <div className="footer-summary">
            <strong>IARA Data Hub</strong> — Monitoramento integrado de água, saneamento, clima e internações
            hospitalares (CID-10 A00–A09) nos 8 municípios da Região Metropolitana de Belém. Fontes públicas:
            SUS/SIH-RD, SINISA, SNIS, Censo IBGE 2022 e INMET; análise observacional não causal sob proteção de
            privacidade (<span className="mono">k &ge; 5</span>).
          </div>
          <div className="author-signature" aria-label="Autoria do projeto">
            <img
              src={authorAvatarUrl}
              alt="Eric Pimentel"
              className="author-avatar"
              width={28}
              height={28}
              loading="lazy"
            />
            <div className="author-meta">
              <span className="author-name">Eric Pimentel</span>
              <span className="author-role">Embaixador Estudantil Google Brasil 2026 · Belém–PA</span>
            </div>
          </div>
        </div>
      </footer>
    </>
  );
}

export function App() {
  return (
    <AppProvider>
      <AppShell />
    </AppProvider>
  );
}

export default App;
