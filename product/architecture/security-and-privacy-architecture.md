# Arquitetura de Segurança e Privacidade — IARA Data Hub (PD-04)

> **Princípio Central:** A proteção contra exposição indevida de microdados hospitalares (`SIH-RD`) e contra reidentificação estatística não depende apenas de uma camada isolada, mas de **defesa em profundidade** combinando isolamento físico Local/Web (`Option C`), controle `SDC k >= 5` + auditoria cruzada e *hardening* da camada de entrega Web. Classificação: controles `KW-08.5`/`08.6` (**`Validado`** localmente); controles de infraestrutura Web (**`Documentado`**).

---

## 1. Modelo de Ameaças e Superfície de Ataque

Como a camada Web do MVP **não possui login de usuário final, formulários de upload, banco de dados transacional nem backend dinâmico exposto** (`ADR-002`, `ADR-008`), as principais ameaças concentram-se em **privacidade estatística**, **cadeia de publicação** e **integridade do conteúdo entregue**:

| ID | Ameaça Identificada | Vetor / Origem | Impacto Potencial | Contramedida Arquitetural Obrigatória |
| :--- | :--- | :--- | :--- | :--- |
| **`THREAT-01`** | **Publicação acidental de arquivo local `Option C`** | Erro humano em `git add` ou script de build copiando `.dbc` / CSVs individuais `SIH-RD` | **Crítico** (exposição de registros hospitalares individuais) | `.gitignore` nominal + checagem `git check-ignore` + **allowlist positiva** no `Release Builder` + bloqueio CI se `LOCAL_ONLY_EXCLUSIONS` ou colunas `N_AIH`/`dt_inter+dt_saida` aparecerem no build. |
| **`THREAT-02`** | **Reconstrução matemática de células `< 5` suprimidas** | Cruzamento de percentuais/complementares contra denominadores públicos (`KW-08.6` vetores `V1..V4`) | **Alto** (quebra de `SDC k >= 5` via aritmética inversa) | Barreira 3 do Portão SDC (auditoria automática de todos os `CSV`, `JSON`, `SVG` e `Markdown` candidatos quanto a `round(N * pct / 100)` e complementares). |
| **`THREAT-03`** | **Vazamento de PII, caminhos locais (`<user-home>`), hostnames ou tokens** | Logs de execução, metadados de geração ou texto editorial copiado | **Médio/Alto** (violação de [AGENTS.md](../../AGENTS.md) §3) | Uso contínuo do sanitizador `sanitize_text`/`sanitize_obj` (`projects/kw-07`) + varredura regex bloqueante em `test_kw04_integrity.py` e no CI. |
| **`THREAT-04`** | **Adulteração ou corrupção silenciosa de dados públicos em trânsito/repositório** | Erro de escrita parcial, `SIGKILL` local ou comprometimento de cache | **Alto** (publicação de métricas incorretas) | Assinatura `SHA-256` em todos os JSON/CSV/TopoJSON do manifesto + verificação determinística em clone limpo + `Subresource Integrity (SRI)` nos bundles Web quando aplicável. |
| **`THREAT-05`** | **XSS, injeção de scripts externos ou exfiltração no navegador** | Dependências JS terceiras ou recursos externos (fontes/tiles/analytics) | **Alto** | `Content-Security-Policy (CSP)` estrita (`default-src 'self'`, zero scripts inline, zero tiles/APIs terceiras no MVP), renderização segura React + SVG sem `dangerouslySetInnerHTML`. |
| **`THREAT-06`** | **Interpretação enganosa induzida por UI ("desinformação acidental")** | Recorte de link ou exportação sem limitações (`RUI-01..08`) | **Médio/Alto** (uso indevido em gestão pública/imprensa) | Exportação `COMP-16` sempre carimbada com período/unidade/versão/limitações + URLs canônicas restaurando estado completo e banners `COMP-17`. |

---

## 2. Privacidade e Proteção `LGPD` em Duas Frentes

1. **Sobre os Dados Hospitalares (`DATASUS SIH-RD`):**
   - Os registros brutos possuem nível individual anonimizado pelo DATASUS (sem nome/CPF), porém contêm combinações de quase-identificadores (`data de internação`, `data de saída`, `município`, `idade`, `sexo`, `CID`, `estabelecimento`).
   - Política adotada: esses registros permanecem **estritamente fora do Git e fora da Web (`Option C`)**; na camada Web entram exclusivamente agregados sanitizados sob `SDC k >= 5`, supressão complementar e auditoria de reconstrução cruzada.
2. **Sobre os Usuários da Plataforma Web (`Zero Rastreamento Invasivo`):**
   - Sem autenticação ou perfis pessoais no MVP (`ADR-008`).
   - Preferências leves de interface (ex.: última escolha `Editorial Guiada / Analítica Completa`) usam apenas estado de URL ou armazenamento efêmero local no navegador sem identificador pessoal e **zero cookies de rastreamento ou analytics de terceiros**.

---

## 3. Hardening da Entrega Web e Gestão de Segredos

- **Cabeçalhos de Segurança HTTP recomendados na CDN/servidor estático:**
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains`
  - `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
- **Gestão de Segredos:**
  - O portal público estático e os scripts offline-first de `KW-04..08` **não utilizam chaves privadas ou credenciais em runtime**.
  - Eventuais tokens futuros (ex.: credencial institucional `ANA/SNIRH` na Fase 3 ou token de deploy da esteira CI) ficam **exclusivamente** em cofres de segredos do ambiente local/CI (variáveis protegidas de ambiente), nunca versionados no Git nem acessíveis pelo frontend Web.
