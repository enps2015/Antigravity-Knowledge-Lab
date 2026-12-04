# Checklist de Release — `RELEASE-01` (Fechamento, Versionamento e Push do IARA Data Hub)

> **Governança ([AGENTS.md](../../AGENTS.md)):** Verificação passo a passo dos Blocos `1`–`8` da missão `RELEASE-01` em repositório com histórico linear preservado (`KW-01`–`KW-08` → `f03302ff5c9bdbbe25f4c662dc432acda6034c58` → `457a9fae960f36a8474834181f674c7108c17882` → fechamento incremental `RELEASE-01`).

---

## Bloco 1 — Evidências Visuais Complementares & Acentuação UI

- [x] Correção integral de acentuação ortográfica na UI (`Visão Geral`, `Inteligência Territorial`, `Saúde`, `Saneamento`, `Clima`, `Lab Científico`, `Dados & Qualidade`, `Evidências & Métodos`, rótulos, badges, tabelas e gráficos em `M1`–`M8`). *(Nível: `Validado`)*
- [x] Ajuste fiel das asserções em `app.test.tsx`, `wave5b.test.tsx` e `wave5c.test.tsx` sem remover nem enfraquecer cobertura dos 8 módulos. *(Nível: `Validado`)*
- [x] Preservação integral dos dados científicos históricos e do bundle público (`apps/web/public/data/`, `2026-12-kw08-6`). *(Nível: `Validado`)*
- [x] Preservação das `13` capturas existentes (`f01`–`f13`) em [evaluations/pd-09/screenshots/final-mvp/INDEX.md](../pd-09/screenshots/final-mvp/INDEX.md). *(Nível: `Validado`)*
- [x] `14` novas capturas reais em Chromium `1440×900` e `fullPage` para `M3 — Saúde`, `M4 — Saneamento` e `M7 — Dados & Qualidade` nos modos Claro e Escuro com estados interativos (`f14`–`f27`) adicionadas com dimensões e SHA-256 ao índice final. *(Nível: `Validado`)*

## Bloco 2 — Auditoria Final de Segurança, Conteúdo e Histórico Git

- [x] Inspeção de histórico completo alcançável por `main` (`9` commits até `457a9fa` / `379` blobs textuais e tamanhos via `git rev-list --objects`): `0` arquivos `Option C`, `0` `.env`/credenciais/chaves/URLs privadas, `0` caminhos absolutos pessoais (`<user-home>`), `0` identificadores de usuário do SO (`<os-user>`) e `0` e-mails. *(Nível: `Validado`)*
- [x] Conferência do estado atual (`git status --short`, `.gitignore`, exclusão de `node_modules/`, `.venv/`, `dist/`, `*.tsbuildinfo`, logs e caches `.pytest_cache`). *(Nível: `Validado`)*
- [x] Autoria visual (`avatar-author.png`, sem logos de terceiros) autorizada pelo proprietário e proveniência cartográfica (`rmb-satellite-ref.jpg` + Malhas IBGE v3) documentada em [rc-mvp-manifest.md](../../product/homologation/rc-mvp-manifest.md). *(Nível: `Validado`)*
- [x] Portão SDC (`4` barreiras `B1`–`B4`, `k >= 5`) aprovado sem reconstrução cruzada nem exposição `Option C`. *(Nível: `Validado`)*

## Bloco 3 — Suítes Científicas, Testes Frontend e Build Final

- [x] Execução integral com `-p no:cacheprovider` de `KW-04` + `KW-08`, `KW-05 Evals`, `KW-07 Orquestrador`, `PD-05..PD-08`, `sdc-gate`, `npx tsc --noEmit`, `npx vitest run` (`4` arquivos / `14` testes), `npm run build` e verificação de manifestos `RC-MVP`. *(Nível: `Validado`)*
- [x] Confirmação de paridade `apps/web/public/data/` == `apps/web/dist/data/` (`12/12` arquivos idênticos). *(Nível: `Validado`)*

## Blocos 4–8 — Staging Explícito, Commit, Push e Verificação Remota

- [x] Staging explícito por caminho (`git add -- <arquivos>`, sem `git add .` nem `git add -A`) e inspeção completa de `git diff --cached` e `git diff --check`. *(Nível: `Exercitado`)*
- [x] Preservação linear dos commits `KW-01`–`KW-08`, `f03302ff5c9bdbbe25f4c662dc432acda6034c58` e `457a9fae960f36a8474834181f674c7108c17882` sem `--force` e sem reescrita de histórico. *(Nível: `Validado`)*
- [x] Push incremental (`git push origin main`) verificado no repositório oficial `https://github.com/enps2015/Antigravity-Knowledge-Lab` + relatório final em [release-01-report.md](release-01-report.md). *(Nível: `Exercitado`)*
- [ ] Deploy em infraestrutura pública e homologação presencial `H-02` com usuários externos *(explicitamente fora de escopo desta etapa e pendente de execução futura autorizada)*. *(Nível: `Documentado`)*
