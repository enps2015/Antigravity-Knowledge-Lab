# Relatório de Execução H-01 — Preparação e Congelamento para Homologação Controlada do IARA Data Hub

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Este relatório distingue estritamente o que foi **efetivamente executado e verificado localmente (`Validado`)** daquilo que constitui **protocolo preparado aguardando participação humana, tecnologia assistiva real ou infraestrutura externa (`Documentado` / `Pendente de Validação`)**. Nenhuma entrevista, participante ou execução de leitor de tela foi simulada ou fabricada. Nenhum resultado científico histórico `KW-01`–`KW-08` foi modificado.

---

## 1. Artefatos Preparados

| Bloco | Artefato Criado | Conteúdo & Finalidade | Nível Epistêmico |
| :---: | :--- | :--- | :---: |
| **Bloco 2 / 4 / 7** | `product/homologation/homologation-protocol.md` | Protocolo completo da candidata `RC-H01`, rito de sessão (`50–60 min`), `8` métricas objetivas e estrutura dos entregáveis finais de saída | **`Documentado`** |
| **Bloco 2** | `product/homologation/participant-profile.md` | Critérios reais para `12–16` participantes (`ARQ-01` a `ARQ-04` + usuários `AT`), triagem não indutiva e zero personas fictícias | **`Documentado`** |
| **Bloco 2** | `product/homologation/moderator-guide.md` | Roteiro neutro *think-aloud*, protocolo estrito de intervenção (`L0`/`L1`/`L2`) e proibição de dicas reveladoras | **`Documentado`** |
| **Bloco 2** | `product/homologation/consent-and-privacy.md` | TCLE, anonimização (`H01-P01-ARQ01`..`H01-P16-ARQ04`), separação institucional (`ARQ-02`) e proteção LGPD/`AGENTS.md` | **`Documentado`** |
| **Bloco 2 / 3** | `product/homologation/task-scenarios.md` | Matriz de `10` tarefas (`T-01`..`T-10`) cobrindo `M1`–`M8`, filtros globais, alternância dual e `8` campos obrigatórios por cenário sem indução | **`Documentado`** |
| **Bloco 2 / 4** | `product/homologation/observation-sheet.md` | Ficha de coleta separando `Fato observado` (citação literal/ação) de `Inferência`, catálogo `RUI-01..08` / `NAV-*` / `A11Y-*` e `8` métricas | **`Documentado`** |
| **Bloco 2** | `product/homologation/severity-and-priority-rubric.md` | Rubrica `S1..S4` e priorização `P0..P2`, elevando erros epistêmicos/científicos à severidade alta/crítica | **`Documentado`** |
| **Bloco 2 / 4** | `product/homologation/acceptance-criteria.md` | Critérios objetivos de aprovação (`>= 75%` conclusão autônoma, `RUI <= 25%`, `0` `S1`/`P0` abertos), proibindo substituição por opinião subjetiva | **`Documentado`** |
| **Bloco 5** | `product/homologation/assistive-accessibility-matrix.md` | Matriz de `12` checkpoints (`A11Y-01..12`) para **NVDA**, **ORCA** e **VoiceOver** via teclado, com campos de SO/navegador/versão/saída literal | **`Documentado`** |
| **Bloco 6** | `product/homologation/publication-security-spec.md` | Especificação HTTP de produção (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, cache SPA) e checklist pós-deploy | **`Documentado`** |
| **Controle H-01** | `evaluations/homologation/checklist-h01.md` & `h-01-execution-report.md` | Checklist de rastreabilidade atualizado após a última edição e relatório de fechamento da fase preparatória `H-01` | **`Validado`** *(controle)* / **`Documentado`** *(execução)* |

---

## 2. Verificações Executadas (`Bloco 1` + Validação Pós-Edição)

1. **Integridade `KW-04` (`test_kw04_integrity.py`):** executada integralmente sem modificações históricas.
2. **Orquestrador `KW-07`, Contratos e Portão SDC (`test_kw07_orchestrator.py` + `test_pd05_sdc_gate_and_bundle.py`):** reexecutados incluindo `test_15` (`D-03`, `D-04`).
3. **Integridade e Divulgação Segura `KW-08` (`test_kw08_integrity.py`):** executada integralmente preservando `KW-01`–`KW-08`.
4. **Frontend (`apps/web`):** `npm run typecheck` (`tsc --noEmit`), `npm test` (`vitest run`: `app.test.tsx`, `wave5b.test.tsx`, `wave5c.test.tsx`) e `npm run build` (`vite build`).
5. **Inventário criptográfico (`SHA-256`) e conferência `Option C` / Git:** inspeção programática de `apps/web/src/`, `apps/web/public/data/`, `apps/web/dist/`, permissões de arquivos e estado do repositório Git sem staging, commit ou push.

---

## 3. Evidências Coletadas (Congelamento `RC-H01`)

### 3.1 Identificação de Repositório e Código Congelado
- **Branch Git:** `main` | **`HEAD` base:** `f03302ff5c9bdbbe25f4c662dc432acda6034c58` | **Staging Git:** vazio (`STAGING_EMPTY=True`) | **Deploy externo:** não executado.
- **Código-fonte Web (`apps/web/src/`):** `33` arquivos, SHA-256 composto = `80f12ace8733b26ccd58e0118c8690855f3b23275cdf088d3799c9da2128bd94`.
- **Contratos & Pipeline SDC críticos (`SHA-256`):**
  - `apps/web/package.json` (`829` B): `b4710b9dc6f7c8c20c7c3b6022d2799cbf8cbd971b3ee2fef33ca0eae5bbf48f`
  - `apps/web/package-lock.json` (`113.992` B): `3d620ffd44583e10fd5ad70f43711c8ba1857029f03e51a12b7ab38ce579eed3`
  - `apps/web/vite.config.ts` (`1.060` B): `21b2aa866482689b8f7de4347bab8112c91ef255f37d783aa9d20a0dee4cb048`
  - `packages/iara-contracts/schemas/laboratory.schema.json` (`1.988` B): `08d8348abe6fc43b339e04fea5928ced299def1f6c1d5f80133b6198641ee1f9`
  - `packages/iara-contracts/schemas/evidence.schema.json` (`1.263` B): `cc9bcf40b5f4551127f942315548a9eb07b2b81de2d769722a51b9e3287d825a`
  - `projects/kw-07/iara_hub/release/sdc_gate.py` (`13.365` B): `4b67773b858d435c74a3ed3bd1522e924e12d87efa0dcab6fc7de24b4960aea9`
  - `projects/kw-07/iara_hub/release/bundle_builder.py` (`136.886` B): `ceb5e8692c70f2231217126011d0e8c7e6320bf2b6207fbcb93fad681b96b4c0`

### 3.2 Bundle Público Aprovado no SDC Gate (`release_id: 2026-12-kw08-6`)
- **`latest-release.json`** (`267` B): `sha256 = 4a7992eb8f163f4fe1f70697055a2edfba8be1c0d22aeca1479cd5935d698fdd`
- **Status do Portão SDC (`sdc-gate-report.json`):** **`APPROVED`** (`B1_primary_suppression: True`, `B2_complementary_suppression: True`, `B3_cross_reconstruction: True`, `B4_residual_allowlist_schema_privacy: True`).
- **Permissões e `Option C`:** diretório publicado em `0o755`, todos os `11` artefatos em `0o644`, tamanho total **`563.399` bytes** (`< 1 MiB`) e **`0` ocorrências** de nomes ou arquivos `Option C`:

| Artefato (`apps/web/public/data/v1/2026-12-kw08-6/`) | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `climate.json` | `29.326` | `9bd906dadbe19dac900eaacadbe9f48237c404811d53f81c9fe35999cd19f3d8` |
| `evidence.json` | `34.787` | `4d291a2d9bb17dfeba548eff631d873ef912653dbedacaa1a0c46424badf326f` |
| `health.json` | `110.082` | `a788e61e162562b0e4e21fed2c683312293b2ee52322a04f6c20fd4a9146d0cc` |
| `laboratory.json` | `146.680` | `b8bc4775c7e29d611c50dec8faf19f1f3d117e0725e5e5db0b8959af402e1f55` |
| `overview.json` | `46.476` | `743b078ad64253489e91fa5a3463b9b944051f1b36d63bf1512329c5bfd39d09` |
| `public-manifest.json` | `1.551` | `dac0472ae419ed80fcbcb635f0f9c0e20997072c179be39624918b6e33486fb1` |
| `quality.json` | `57.522` | `dcc60ef7536c2b75f99dba797a3e89baa70690824b46b41b53160747d4749428` |
| `rmb-8mun.topojson` | `29.839` | `882ce981f20fcc62d0e3ae488f53e2765e0518241cfa3b807f92394a1f1d82e0` |
| `sanitation.json` | `85.565` | `e0d8e69ba1737f33b97c1980432f33f73fceff88027dd2196ba5f2f3a71c6bf8` |
| `sdc-gate-report.json` | `2.273` | `72284aaa2cf52143b1b261215862b0175cb75d8a65cf6fae657cfb6341bdf1ca` |
| `territorial.json` | `19.298` | `94b70302cb7dc8435b644bbb1a71c186c98b95b7831c7d5030fb7c81410b9c27` |

### 3.3 Build Congelado de Produção (`apps/web/dist/`)
- **Total (`index.html` + `20` arquivos em `assets/`):** **`954.068` bytes** | **Arquivos `.map`:** **`0`** | **HMR dev server local ativo:** `http://127.0.0.1:5173/`.
- Hashes principais do build:
  - `index.html` (`529` B): `a81d0434a29edd89d0bb5c37936d24cac9429f287a23290a7d3fc3fcf1965679`
  - `assets/index-iD1G2lnv.js` (`14.819` B): `c5116379f18b70101b255fedac2ee37e11f1a7a4e9f25f59db86ffd2d0d4dc65`
  - `assets/index-AFu2TyD6.css` (`9.414` B): `408130a215737df13ceb1573f5ae2ae6e65cc7006f2e07e3ca48b558663608e`
  - `assets/vendor-react-BG3gtVCA.js` (`164.522` B): `3a22d91554200ad3eb24eeb3bbb7357093f3dbff6474f822f45eb250ff504156`
  - `assets/M6ScientificLab-DyoOcr-x.js` (`23.643` B): `c5eb0e6dae74143d2145b6e51fe5f2e474fa39514765737c2fe7ab308f7ca071`
  - `assets/M8EvidenceMethods-CGmdwMmG.js` (`15.278` B): `dffa51893479ab412a1734922c33db5c9a247a41c5856a9b6a2db4a4aaf65378`
  - `assets/echarts-core-OmWRh-cM.js` (`594.702` B): `60c9e555dcc6262f510af3511a85be52dc3435c7d6af16d3b495ab7c27029e79`
  - `assets/echarts-map-loh-yJkL.js` (`35.253` B): `21cdb93b8a450182ddbfb726a26915aacc006dbf6b26c65db46ba4cc24f74720`

---

## 4. Pendências que Dependem de Participantes Reais (`Documentado` / `Pendente de Validação`)

- Recrutamento e assinatura do TCLE para **`12` a `16` participantes** reais dos arquétipos **`ARQ-01`** a **`ARQ-04`**.
- Condução presencial ou remota moderada das **`10` tarefas (`T-01`..`T-10`)** segundo [moderator-guide.md](../../product/homologation/moderator-guide.md) e registro em [observation-sheet.md](../../product/homologation/observation-sheet.md).
- Consolidação empírica das `8` métricas do `Bloco 4` (verificação real de taxas `RUI-01..08 <= 25%` e conclusão autônoma `>= 75%`) e produção dos `7` artefatos de saída listados no `Bloco 7` de [homologation-protocol.md](../../product/homologation/homologation-protocol.md).

---

## 5. Pendências que Dependem de Tecnologia Assistiva (`Documentado` / `Pendente de Validação`)

- Verificação local de ambiente confirmou que `orca` e `nvda` não estão instalados no `PATH` deste host Linux e que `VoiceOver` requer ambiente macOS/iOS.
- Execução real dos `12` checkpoints (`A11Y-01`..`A11Y-12`) em **`NVDA`** (Windows), **`ORCA`** (Linux desktop) e **`VoiceOver`** (macOS/iOS), preenchendo OS, navegador, versão exata e anúncio literal ouvido conforme [assistive-accessibility-matrix.md](../../product/homologation/assistive-accessibility-matrix.md).

---

## 6. Pendências de Infraestrutura (`Documentado` / `Dependência Externa`)

- Definição e provisionamento de hospedagem estática futura (sem deploy realizado nesta missão).
- Aplicação dos cabeçalhos normativos `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` e `Referrer-Policy`, política de cache e fallback SPA especificados em [publication-security-spec.md](../../product/homologation/publication-security-spec.md), seguida de execução integral do checklist pós-deploy antes da abertura pública.

---

## 7. Parecer de Prontidão para Iniciar as Sessões

**PARECER: PRONTO PARA INICIAR AS SESSÕES CONTROLADAS DE HOMOLOGAÇÃO (`H-01`).**

- **Fundamento:** a candidata `RC-H01` está congelada com hashes `SHA-256` registrados, aprovada pelo Portão SDC (`4` barreiras, `0` artefatos `Option C`), verificada integralmente pelas suítes `KW-04` (`12/12`), `KW-07`/`PD-05..08` (`25/25`), `KW-08` (`7/7`), `TypeScript`, `Vitest` (`10/10`) e `vite build`, e conta com todo o protocolo não indutivo, matriz assistiva e especificação de segurança documentados.
- **Limites preservados:** não foi declarada validação empírica com usuários reais nem validação por leitores de tela, e nenhuma publicação pública aberta está liberada antes do cumprimento dos critérios de saída de [acceptance-criteria.md](../../product/homologation/acceptance-criteria.md).

---

## Checklist Objetivo de Fechamento & Próxima Ação Necessária

- [x] **Bloco 1 (Congelamento `RC-H01` + reexecução integral):** `Validado`
- [x] **Blocos 2, 3 e 4 (Pacote de protocolo `8` arquivos em `product/homologation/`):** `Documentado`
- [x] **Bloco 5 (Matriz `NVDA`/`ORCA`/`VoiceOver`):** `Documentado` (`Pendente de execução real`)
- [x] **Bloco 6 (Especificação CSP/headers + checklist pós-deploy):** `Documentado` (`Sem deploy executado`)
- [x] **Bloco 7 & Entregável (`checklist-h01.md` + `h-01-execution-report.md`):** `Validado` (estrutura preparada) / `Pendente de execução empírica`
- [ ] **Execução real das sessões com `12–16` participantes (`ARQ-01..04`) e testes com `NVDA`/`ORCA`/`VoiceOver`:** `Pendente de Validação`

**Próxima ação necessária:** realizar a triagem e o agendamento de participantes reais (`ARQ-01` a `ARQ-04` e usuários de tecnologia assistiva) com assinatura do TCLE para executar presencialmente/remotamente as sessões de homologação sobre a versão congelada `RC-H01`.
