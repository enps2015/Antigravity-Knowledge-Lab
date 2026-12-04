# Arquitetura Híbrida Local/Web e Controle de Divulgação Estatística (SDC)

> **Governança (`ADR-001` e `KW-08.5`/`08.6`):** Formaliza a separação estrutural, criptográfica e operacional entre o **Ambiente Local** e o **Ambiente Web Público**, estabelecendo controles em profundidade onde **`SDC k >= 5` é tratado estritamente como requisito mínimo — nunca como garantia absoluta de anonimização**. Classificação epistêmica: controles atuais `KW-08.6` (**`Validado`**); arquitetura de publicação automática Web (**`Documentado`**).

---

## 1. Zoneamento Formal: Ambiente Local vs. Ambiente Web Público

| Critério | **Zona A — Ambiente Local (`iara-hub` / Estação)** | **Zona B — Ambiente Web Público (`CDN` / Bundle)** |
| :--- | :--- | :--- |
| **Classificação de Confiança** | **Zona Restrita / Confiável de Processamento** | **Zona Pública Não Confiável (Somente Leitura)** |
| **Dados Autorizados** | `34` arquivos locais `Option C` (`72.257.161` B no manifesto `KW-08.6`): `21` `.dbc` DATASUS, `18+2` CSVs horários `INMET`, `3` CSVs individuais `SIH-RD` (`sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `kw08_1_sih_2024_in_2025_lag.csv`, `kw08_4_sih_rd_excluded_177_nonresidents.csv`), `4` agregados com células `< 5` e `4` originais de risco cruzado; além dos `73` artefatos versionados. | **Exclusivamente** os artefatos públicos sanitizados (`kw08_5_*_public.*`, `iara_panel_v2_rmb_2017_2026.csv`, matrizes `kw08_2`/`08_3`/`08_4` de modelagem e sensibilidade, `TopoJSON` `8` mun., figuras públicas e metadados `11` campos). |
| **Operações Permitidas** | Coleta controlada (`--allow-network`), decodificação `.dbc`, consultas `DuckDB/Parquet`, modelagem `NB2`, auditoria `RES x MOV` detalhada, geração de candidatos públicos e execução do **Portão SDC**. | Renderização client-side `M1..M8`, filtros sobre agregados públicos, gráficos/mapas acessíveis e exportação de `CSV`/`JSON`/citações já carimbadas. |
| **Proibições Absolutas** | Proibido fazer `push`/expor arquivos `git_tracked: false` em builds de deploy ou servir diretório local diretamente na Internet. | Proibido consultar o ambiente local em runtime; proibido hospedar arquivos com `N_AIH`, `dt_inter + dt_saida` ou células clínicas `< 5` reconstruíveis. |

---

## 2. Fronteira de Confiança e Fluxo Unidirecional de Promoção

A fronteira entre Zona A e Zona B é **unidirecional (*air-gapped data plane*)**:
1. **Sem caminho de retorno:** a camada Web não possui conexão de rede, API de escrita nem credencial que alcance o armazenamento local.
2. **Promoção por *Allowlist* Estrita (nunca *Blacklist* apenas):** o `Release Bundle Builder` copia para o pacote Web **apenas** os caminhos nominalmente declarados em uma lista positiva (`public_safe_outputs` + painéis públicos versionados) — qualquer novo arquivo gerado localmente é bloqueado por padrão até ser aprovado no manifesto.
3. **Verificação em Clone Limpo:** o pipeline de CI/CD clona exclusivamente o histórico rastreado no Git (sem os `34` arquivos locais `Option C`) e valida que o pacote Web pode ser verificado e construído do zero com `0` dependência de arquivos locais restritos.

---

## 3. Portão SDC em Profundidade (`k >= 5` Como Piso Mínimo, Não Suficiente)

Conforme lição empírica da **KW-08.6** ([kw08-6-final-disclosure-audit.md](../../knowledge/kw-08/kw08-6-final-disclosure-audit.md)), aplicar `k >= 5` isoladamente em uma tabela falha quando outro arquivo JSON/SVG/Markdown publica um percentual ou complementar que permite reconstrução exata (caso `pct_urgencia 2026*` sobre denominador `930` e vetores `V1..V4`). Por isso, o Portão SDC arquitetural opera em **quatro barreiras cumulativas**:

1. **Barreira 1 — Supressão Primária (`k >= 5`):** toda contagem clínica estratificada (`1 <= n < 5`) em tabelas, gráficos ou JSONs públicos recebe supressão imediata ou reagrupamento nominal (`Outros_A00_A03_A05_A07`, `Marituba + Ananindeua`).
2. **Barreira 2 — Supressão Complementar (Linha e Coluna):** se apenas uma célula de uma margem conhecida for `< 5`, uma célula complementar `>= 5` no mesmo subtotal também deve ser suprimida (`pct_lt5_anos` em `A04` junto a `Outros_A00_A03_A05_A07`).
3. **Barreira 3 — Análise Automatizada de Reconstrução Cruzada (`Cross-Artifact Audit`):**
   - Para todo campo percentual `pct` publicado junto a um denominador `N` conhecido em qualquer artefato do release (CSV, JSON, SVG ou texto Markdown), verifica-se se $\text{round}(N \times \text{pct}/100)$ ou seu complemento $N - \text{round}(N \times \text{pct}/100)$ produz valor em `{1, 2, 3, 4}`.
   - Caso ocorra (`leak > 0`), o percentual exato é anulado (`null`/`""`) e substituído por faixa categórica (`">99% (suprimido por SDC k>=5: complementar <5)"`).
4. **Barreira 4 — Revisão de Risco Residual e Quase-Identificadores:**
   - **Proibição de quase-identificadores na Web:** nenhum artefato público pode combinar datas diárias (`dt_inter`, `dt_saida`), sexo, idade exata, estabelecimento (`CNES`) ou código de internação (`N_AIH`).
   - **Justificativa documental para séries municipais `TABNET`:** contagens agregadas `município × mês/ano` apenas para o total amplo `CID-10 A00–A09` (`iara_panel_v2_rmb_2017_2026.csv`) replicam o tabulado público oficial do `DATASUS TabNet` sem expor idade detalhada, sexo, subgrupo clínico ou desfecho, sendo registradas explicitamente no log de risco residual aceito ([kw08_5_disclosure_control_log.json](../../data/kw-08/processed/kw08_5_disclosure_control_log.json)).

---

## 4. Controle de Acesso, Auditoria, Versionamento e Prevenção de Vazamentos

- **Controle de acesso (`ADR-008`):** Web pública aberta sem login sobre dados sanitizados; alterações no pipeline, listas `Option C` e promoções de release exigem revisão em PR protegido e aprovação de `ARQ-05` no repositório.
- **Registro imutável de auditoria:** cada release Web gera e inclui no bundle o arquivo assinado `disclosure_control_log.json` contendo `k_min_threshold`, contagens de supressões primárias/complementares/reagrupamentos, `cross_artifact_proportion_reconstruction_leaks = 0` e hash `SHA-256` de cada arquivo público.
- **Política de versionamento de releases:** **SemVer + Tag Científica** (`v{MAJOR}.{MINOR}.{PATCH}+kw08.6` ou identificador de snapshot `2026-12-v2`). Mudanças que alteram fórmula, período ou regra SDC incrementam `MINOR`/`MAJOR`; cada release é publicado em diretório imutável `/data/v1/{release_id}/`.
- **Prevenção de publicação acidental de arquivos locais (4 travas):**
  1. Regras nominais no `.gitignore` para todos os `34` arquivos `Option C`;
  2. Campo booleano obrigatório `"git_tracked": false` no `metadata-manifest.json`;
  3. Teste `git check-ignore -q` obrigatório na suíte `pytest` (`test_kw08_manifest_sha256_and_hybrid_policy`);
  4. **Varredura Pré-Build Web no CI:** falha imediatamente se qualquer arquivo da lista `LOCAL_ONLY_EXCLUSIONS`, coluna `N_AIH`, caminho absoluto pessoal (`<user-home>`) ou padrão de célula `< 5` não suprimida estiver presente na pasta `dist/data/`.
