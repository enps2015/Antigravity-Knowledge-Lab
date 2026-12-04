# Especificação de Segurança de Publicação (`Bloco 6`) — IARA Data Hub (`H-01`)

> **Governança (`AGENTS.md`):** Este documento define os controles obrigatórios de infraestrutura HTTP para futura publicação externa da versão congelada **`RC-H01`** (`apps/web/dist`). **Nenhum deploy ou alteração em servidor externo foi executado na `H-01`** (**`Documentado` / `Dependência externa P0-2`**).

---

## 1. Requisitos Estruturais Observados no Build Congelado (`apps/web/dist`)

Inspeção direta de `apps/web/index.html`, `apps/web/vite.config.ts` e `apps/web/dist/assets/` confirmou:
- Nenhum script inline ou `eval()` no `index.html` (`<script type="module" src="/assets/index-*.js">`); todos os scripts são módulos ES servidos da mesma origem (`'self'`).
- Todas as chamadas de dados em `bundleClient.ts` são `fetch('/data/...')` exclusivamente para a própria origem (`'self'`), sem chamadas externas nem APIs de terceiros em runtime.
- `ECharts` renderiza em modo SVG e aplica atributos/regras de estilo dinâmicas no DOM e React usa prop `style={{ ... }}` em diversos componentes, exigindo `'unsafe-inline'` apenas em **`style-src`** na versão atual `v1` (jamais em `script-src`).
- `sourcemap: false` está ativo (`0` arquivos `.map` no `dist/`) e os arquivos do bundle estão em `0o644` sob diretório `0o755`.

---

## 2. Cabeçalhos HTTP Obrigatórios para Hospedagem Estática

| Cabeçalho HTTP | Valor Normativo Exigido | Justificativa Técnica |
| :--- | :--- | :--- |
| **`Content-Security-Policy`** | `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests` | Impede execução de scripts injetados/externos (`script-src 'self'`, sem `'unsafe-inline'` ou `'unsafe-eval'`), bloqueia plugins (`object-src 'none'`), impede submissão de formulários (`form-action 'none'`) e previne *clickjacking* (`frame-ancestors 'none'`). |
| **`X-Content-Type-Options`** | `nosniff` | Impede *MIME-sniffing* em JSONs/SVG/ativos estáticos publicados em `/data/`. |
| **`X-Frame-Options`** | `DENY` | Camada complementar de proteção contra *clickjacking* para navegadores/proxies legados junto com CSP `frame-ancestors 'none'`. |
| **`Referrer-Policy`** | `strict-origin-when-cross-origin` | Evita vazar parâmetros de rota/filtros (`?territorio=...&from=...`) caso o usuário clique em links externos catalogados em `M8` (`citation_sources`). |
| **`Permissions-Policy`** *(Recomendado)* | `camera=(), microphone=(), geolocation=(), payment=(), usb=()` | Bloqueia acesso desnecessário a sensores/APIs do navegador no contexto de leitura científica estática. |

### Política de Cache e Roteamento SPA Recomendada
- `/assets/*`: `Cache-Control: public, max-age=31536000, immutable` (hashes determinísticos gerados pelo Vite).
- `/index.html` e `/data/latest-release.json`: `Cache-Control: no-cache, must-revalidate` (evita servir manifesto ou entrypoint desatualizados em futuras atualizações aprovadas pelo SDC Gate).
- **Fallback SPA (`try_files`):** rotas do `BrowserRouter` (`/territorio`, `/saude`, `/saneamento`, `/clima`, `/laboratorio`, `/dados-qualidade`, `/evidencias-metodos`) devem responder com `/index.html` (`200 OK`), **nunca** retornando `/index.html` para `/data/*` ou `/assets/*` inexistentes (que devem retornar `404` real).
- **Bloqueio de listagem e arquivos ocultos:** `autoindex off;` e bloqueio explícito (`404`/`403`) para `.*` e qualquer tentativa de rota com `.dbc` ou nomes da blocklist `Option C`.

---

## 3. Exemplo de Referência para Servidor Estático (Nginx — Não Aplicado)

```nginx
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()" always;
```

---

## 4. Checklist Obrigatório de Verificação Pós-Deploy (`Executar Somente Quando Autorizado Deploy`)

- [ ] **Conferência de cabeçalhos via `curl -sI <URL_PUBLICA>/`:** confirmar presença exata de `content-security-policy`, `x-content-type-options: nosniff`, `x-frame-options: DENY` e `referrer-policy: strict-origin-when-cross-origin`.
- [ ] **Conferência de CSP restritiva em `script-src`:** confirmar ausência de `'unsafe-inline'` e `'unsafe-eval'` em `script-src` e ausência de erros de violação CSP no Console do navegador ao percorrer `M1`–`M8`.
- [ ] **Conferência de roteamento SPA e cache:** recarregar diretamente `/laboratorio` e `/evidencias-metodos` com `HTTP 200`, e verificar que `/data/latest-release.json` possui `Cache-Control: no-cache` enquanto `/assets/*.js` tem cache imutável.
- [ ] **Conferência negativa de `Option C` e `.map`:** testar `curl -sI <URL_PUBLICA>/data/v1/2026-12-kw08-6/sih_rd_pa_rmb_a00_a09_2025_2026.csv` e `/assets/*.js.map` esperando `404` real (e não fallback HTML `200`), além de confirmar `latest-release.json` apontando para o hash exato congelado em `RC-H01`.
- [ ] **Auditoria TLS/HTTPS:** confirmar redirecionamento automático HTTP -> HTTPS e certificado válido sem *mixed content*.
