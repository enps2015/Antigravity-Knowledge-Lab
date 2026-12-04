# Auditoria de Privacidade e Segurança (`Bloco D`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Auditoria integral do fluxo `Local -> Processamento -> Portão SDC -> Public Release Bundle -> Frontend Web -> Build Dist`. Classificação após remediação de `D-03` e `D-04`: fronteira de dados locais **`Validado`** (`Risco: Baixo`); cabeçalhos HTTP de hospedagem externa permanecem como **`Dependência externa`** (`Risco: Médio`).

---

## 1. Controles Auditados no Fluxo Local -> Web

| Controle / Camada | Implementação Inspecionada | Evidência de Verificação (`PD-08`) | Classificação (`Nível` / `Risco`) |
| :--- | :--- | :--- | :--- |
| **Fronteira `Option C` (dados individualizados)** | `sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `kw08_4_sih_rd_excluded_177_nonresidents.csv`, `kw08_1_sih_2024_in_2025_lag.csv` e `.dbc` permanecem locais fora do `git` e bloqueados por `OPTION_C_BLOCKLIST_NAMES` + `.gitignore` | Nenhum arquivo `Option C` presente em `apps/web/public/`, `apps/web/dist/` ou links `<a href>`; após correção **`D-03`**, também zero menção nominal a esses filenames dentro dos JSONs publicados | **`Validado`** / `Baixo` |
| **Allowlist & Blocklist (`sdc_gate.py`)** | `DEFAULT_ALLOWLIST_FILES` restrito a `11` artefatos exatos (`overview`, `territorial`, `health`, `sanitation`, `climate`, `laboratory`, `quality`, `evidence`, `rmb-8mun.topojson`, `public-manifest.json`, `sdc-gate-report.json`); `.dbc` e arquivos fora da allowlist bloqueados em Barreira `B4` | `test_05`, `test_06`, `test_10`, `test_15` confirmam `status = "BLOCKED"` em qualquer arquivo não listado ou texto proibido | **`Validado`** / `Baixo` |
| **Portão SDC em `4` Barreiras (`B1`..`B4`)** | `B1` supressão primária (`k < 5`); `B2` supressão complementar (`Benevides` / `Santa Bárbara`, reagrupamento `Marituba + Ananindeua = 9`); `B3` reconstrução cruzada `pct x denominador` e padrões residuais (`99,57`, `mov_fora_rmb =`, `Ananindeua (4)`); `B4` allowlist, schemas, encoding UTF-8, PII/caminhos e filenames `Option C` (`D-03`) | Bundle atual (`563.399` bytes) obteve **`status = "APPROVED"`** em todas as `4` barreiras (`cross_artifact_leaks = 0`, `reconstructible_small_cells_count = 0`); `8` testes negativos em `test_pd05_sdc_gate_and_bundle.py` bloqueiam falhas propositais | **`Validado`** / `Baixo` |
| **Garantia não absoluta de `k >= 5`** | `sdc_gate.py:317-320` e `quality.json` exibem expressamente que `k >= 5` é requisito operacional mínimo e **não garantia absoluta de anonimização** | Exibido em `M7` e conferido no relatório SDC | **`Validado`** / `Baixo` |
| **Permissões de arquivo/diretório no Bundle (`D-04`)** | `bundle_builder.py:_atomic_copy_dir` agora força explicitamente `chmod 0o755` no diretório publicado e `0o644` nos artefatos (substituindo `0o700` herdado de `TemporaryDirectory`) | Verificado em disco (`drwxr-xr-x` em `apps/web/public/data/v1/2026-12-kw08-6`) e via `test_15_pd08_security_hardening_option_c_text_and_permissions` | **`Validado`** / `Baixo` |
| **Build de produção, Source Maps e PII** | `vite.config.ts` configura `sourcemap: false`; varredura automática sobre `apps/web/public/` (`12` arquivos) e `apps/web/dist/` (`33` arquivos após build) | **`0` arquivos `.map`** encontrados; **`0` matches** para prefixos `<user-home>/`, nome de usuário do SO, e-mails, chaves privadas ou filenames `Option C` em todo `public/` e `dist/` | **`Validado`** / `Baixo` |

---

## 2. Defeitos Encontrados e Corrigidos na Auditoria (`D-03` e `D-04`)

1. **`D-03` (`Alto` — `Defeito confirmado`, corrigido):**
   - *Evidência inicial:* `apps/web/public/data/v1/2026-12-kw08-6/health.json` continha `"Tabela sih_rd_pa_rmb_a00_a09_2025_2026.csv (inclui residentes e nao residentes atendidos na RMB)."` herdado de `kw08_5_sih_rd_reconciliation_bridge_public.csv`, expondo em JSON público o nome interno do arquivo `Option C` retido localmente, sem detecção pela Barreira `B4` do `sdc_gate.py`.
   - *Correção aplicada:* sanitização em `bundle_builder.py` (`_build_health_payload`) substituindo nomes `Option C` por referência genérica não nominativa, combinada com `OPTION_C_TEXT_PATTERNS` na Barreira `B4` de `sdc_gate.py` e novo teste negativo `test_15`.
2. **`D-04` (`Alto` — `Defeito confirmado`, corrigido):**
   - *Evidência inicial:* `apps/web/public/data/v1/2026-12-kw08-6/` foi criado com permissão `0o700` (`drwx------`) porque `tempfile.TemporaryDirectory()` nasce restrito ao usuário e era copiado para o staging sem `chmod`, podendo causar erro HTTP `403 Forbidden` em servidores web (`nginx`/`caddy`) executados sob outro UID.
   - *Correção aplicada:* `_atomic_copy_dir` em `bundle_builder.py` agora aplica `0o755` a diretórios e `0o644` aos arquivos publicados, verificado em disco e por `test_15`.

---

## 3. Dependência Externa / Risco Residual de Infraestrutura Web

- **Cabeçalhos HTTP de segurança (`CSP`, `X-Content-Type-Options`, `X-Frame-Options` / `frame-ancestors`, `Referrer-Policy`):** como a aplicação Vite é 100% estática, a imposição desses cabeçalhos depende do servidor HTTP ou plataforma de hospedagem escolhida no deploy futuro (`Dependência externa`, risco **`Médio`**). Nenhuma rota dinâmica, backend de escrita ou execução de segredos existe no cliente (`XSS`/`SQLi` por ausência de `dangerouslySetInnerHTML` e backend SQL).
- **Re-identificação residual por cruzamentos externos:** mesmo com `k >= 5` e supressão complementar, cruzamentos futuros com bases externas específicas de municípios menores exigirão reexecução das `4` barreiras de `sdc_gate.py` antes de qualquer nova versão do bundle (`Risco potencial`, **`Baixo`**).
