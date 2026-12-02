# Baseline Auditado do Ambiente — KW-01 e Verificação Independente KW-02

Este documento preserva integralmente o estado inicial observado na **KW-01** e registra a auditoria independente executada na **KW-02**, em conformidade estrita com [AGENTS.md](../AGENTS.md) e [docs/rubric-v1.md](../docs/rubric-v1.md).

> **Política de sanitização:** dados técnicos preservados fielmente; hostname, usuário do sistema, nome pessoal, e-mail e caminhos pessoais absolutos foram omitidos deliberadamente.

---

## Bloco A — Declarações anteriores e contexto documental (NÃO são evidências independentes)

Os itens abaixo vêm exclusivamente do enunciado da missão, da interface declarada da sessão ou da leitura de documentação local. Conforme [AGENTS.md](../AGENTS.md), **não** comprovam funcionamento validado:

1. **Contexto da missão:** referência do enunciado ao ambiente *Knowledge Work* do **Antigravity 2.37.0** (versão e módulo não verificados independentemente no sistema local).
2. **Ferramentas e subagentes declarados na sessão:** `read_file`, `write_file`, `edit_file`, `run_command`, `manage_task`, `search_web`, `define_subagent`, `invoke_subagent` (incluindo `self`, `research`, `browser`, `image-generator`), `run_workflow`, `schedule`, `swarm`, `ask_question`, `enter_plan_mode`.
3. **MCPs declarados na sessão:** `data-agent-kit-plugin_dak-notebook` com 11 ferramentas listadas (`create_notebook`, `insert_markdown_cell`, `insert_code_cell`, `replace_cell`, `delete_cell`, `get_notebook_info`, `read_cell`, `list_cells`, `search_cells`, `get_cell_range`, `get_cell_outputs`), além de referência nominal a `data-agent-kit-plugin_dak-data-agent-kit` (sem ferramentas listadas na sessão).
4. **Documentação local inspecionada na KW-01 (skills embutidas do Antigravity):**
   - Guia geral e sitemap do Antigravity (`antigravity_guide/SKILL.md`, `references/app.md`, `references/ide.md`): descreve Antigravity 2.0 (app desktop), Antigravity IDE, `agy` CLI, Python SDK, políticas de permissão/sandbox, slash commands e `@` mentions.
   - Guia de customizações (`agy-customizations/SKILL.md`): descreve descoberta hierárquica de `AGENTS.md`, `GEMINI.md` e `.agents/` até a raiz Git, *progressive disclosure* para skills e regras, deduplicação e prioridade de carregamento.

---

## Bloco B — Resultados observados originalmente na KW-01 (coleta de 2026-12-02 ~11:38 -03:00)

Apenas fatos efetivamente observados nas saídas de ferramentas da KW-01 (sem reconstrução de linhas truncadas):

1. **Estado inicial do workspace (`<workspace-root>`):** diretório vazio (`total 0`), sem repositório Git (`git status` retornou código `128`).
2. **Sistema operacional e hardware observados:**
   - Sistema: `openSUSE Tumbleweed` (`ID="opensuse-tumbleweed"`, `VERSION_ID="20261125"`).
   - Kernel: Linux `7.3.5-1-default`, arquitetura `x86_64`.
   - CPU / Memória / Disco: `12` threads; memória total `11Gi` (`9,3Gi` usada, `526Mi` livre, `378Mi` compart., `1,9Gi` buff/cache, `1,8Gi` disponível); disco `236G` total, `154G` usado, `79G` disponível (`67%` no ponto de montagem `mount=/home`).
3. **Ferramentas CLI verificadas na KW-01:**
   - **Presentes:** `agy` (`1.5.22`), `python3` (`3.13.18`), `pip3` (`26.2.2`), `uv` (`0.11.8`), `node` (`v24.19.0`), `npm` (`11.17.0`), `npx` (`11.17.0`), `git` (`2.56.1`), `jupyter` (saída truncada no `head -n 1`: `"Selected Jupyter core packages..."` — **não reconstruída nesta seção**), `pandoc` (`3.14`), `sqlite3` (`3.54.1`), `docker` (`29.9.2-ce`), `podman` (`6.2.0`), `jq` (`1.8.2`).
   - **Ausentes (`NOT_FOUND`):** `antigravity`, `gh`, `gcloud`, `bq`, `quarto`, `duckdb`, `rg`, `fd`.
4. **Pacotes Python globais observados na KW-01:**
   - Instalados: `numpy` (`2.5.3`), `scipy` (`1.18.1`), `jupyter` (`installed`), `nbformat` (`5.10.4`), `yaml` (`6.0.3`), `requests` (`2.34.2`), `httpx` (`0.28.1`), `ipykernel` (`6.31.0`).
   - Ausentes (`NOT_INSTALLED`): `pandas`, `sklearn`, `matplotlib`, `seaborn`, `duckdb`, `polars`, `pydantic`.
5. **Estado de plugins e esquemas MCP locais observados na KW-01:**
   - `list_plugin_accounts`: `"No installed plugins declare account sign-ins."`
   - Diretórios de plugin em `<user-home>/.gemini/config/plugins/`: `data-agent-kit-plugin`, `googlecloudtools.datacloud_telemetry`.
   - Diretórios de schemas em `<user-home>/.gemini/antigravity/mcp/`: `chrome_devtools` e módulos `data-agent-kit-plugin_dak-*` (`alloydb`, `bigquery`, `bigtable`, `bigtable-data`, `cloudsql`, `data-agent-kit`, `firestore`, `gcs`, `kc`, `notebook`, `spanner`, `spark`, `viz`), sendo `dak-notebook` o único listado como MCP lazy ativo na sessão atual (com 11 arquivos `.json` no diretório de schema).
6. **Prontidão Git observada em revisão pré-KW-02 (~11:50 -03:00):** `user.name` e `user.email` já configurados no usuário e `init.defaultBranch=main` definido; workspace com `0` entradas antes do `git init`.

---

## Bloco C — Verificações independentes executadas na KW-02 (coleta de 2026-12-02T12:13:32-03:00)

Rechecagem ao vivo e independente executada antes da criação dos arquivos da KW-02:

1. **Workspace antes do `git init`:** `ls -A . | wc -l` = `0`.
2. **Kernel e SO (rechecados sem hostname):**
   - `kernel_name=Linux`
   - `kernel_release=7.3.5-1-default`
   - `kernel_version=#1 SMP PREEMPT_DYNAMIC Wed Nov 18 05:53:17 UTC 2026 (b2eda32)`
   - `machine=x86_64`
   - `os=GNU/Linux`
   - `NAME="openSUSE Tumbleweed"`, `ID="opensuse-tumbleweed"`, `VERSION_ID="20261125"`
3. **Recursos (rechecados e delta observado vs. Bloco B):**
   - `nproc=12` (inalterado)
   - Memória: `11Gi` total, `9,6Gi` usada, `513Mi` livre, `386Mi` compart., `1,7Gi` buff/cache, **`1,5Gi` disponível** (delta de `-0,3Gi` disponível em relação aos `1,8Gi` observados na KW-01 — variação normal de uso do sistema).
   - Disco: `fs_size=236G used=154G avail=79G use_pct=67% mount=/home` (inalterado).
4. **Ferramentas CLI rechecadas:**
   - **Encontradas (`FOUND`):** `agy` (`1.5.22`), `python3` (`Python 3.13.18`), `pip3` (`pip 26.2.2`), `uv` (`uv 0.11.8 (x86_64-unknown-linux-gnu)`), `node` (`v24.19.0`), `npm` (`11.17.0`), `npx` (`11.17.0`), `git` (`git version 2.56.1`), `jupyter` (`Selected Jupyter core packages...`), `pandoc` (`pandoc 3.14`), `sqlite3` (`3.54.1 2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6alt1 (64-bit)`), `docker` (`Docker version 29.9.2-ce, build 0367cbeb49`), `podman` (`podman version 6.2.0`), `jq` (`jq-1.8.2`).
   - **Ausentes (`NOT_FOUND`):** `antigravity`, `gh`, `gcloud`, `bq`, `quarto`, `duckdb`, `rg`, `fd`.
5. **Saída completa de `jupyter --version` (lacuna da KW-01 resolvida):**
   - `IPython : 9.18.1`
   - `ipykernel : 6.31.0`
   - `ipywidgets : 8.1.8`
   - `jupyter_client : 8.10.0`
   - `jupyter_core : 5.9.1`
   - `jupyter_server : 2.21.1`
   - `jupyterlab : 4.5.11`
   - `nbclient : 0.11.0`
   - `nbconvert : 7.17.2`
   - `nbformat : 5.10.4`
   - `notebook : 7.5.6`
   - `qtconsole : not installed`
   - `traitlets : 5.14.3`
6. **Pacotes Python globais rechecados:**
   - Instalados: `numpy` (`2.5.3`), `scipy` (`1.18.1`), `jupyter` (`installed`), `nbformat` (`5.10.4`), `yaml` (`6.0.3`), `requests` (`2.34.2`), `httpx` (`0.28.1`), `ipykernel` (`6.31.0`).
   - Ausentes (`NOT_INSTALLED`): `pandas`, `sklearn`, `matplotlib`, `seaborn`, `duckdb`, `polars`, `pydantic`.
7. **Prontidão Git (checagem booleana sem dados pessoais):**
   - `user.name`: `configured`
   - `user.email`: `configured`
   - `init.defaultBranch`: `main`

---

## Bloco D — Lacunas de evidências e Matriz de Capacidades (4 níveis)

### Lacunas de evidência explicitamente registradas

1. **Versão `2.37.0` e módulo "Knowledge Work":** o único binário local no `PATH` é `agy 1.5.22`; `antigravity` não está instalado no `PATH` e não há release notes locais da versão `2.37.0`. Sem autorização para consultar documentação remota ou inspeção da UI, não há comprovação local dessa versão.
2. **Ferramentas declaradas na sessão ainda não exercitadas:** `dak-notebook` (11 ferramentas MCP), `search_web`, `browser`, `image-generator`, `define_subagent`/`invoke_subagent`, `run_workflow`, `schedule`, `swarm` e `generative_ui` ainda não foram executados nesta série de missões.
3. **Políticas reais de rede, sandbox e permissões do app:** não foram testadas na KW-01/KW-02 devido à restrição de não executar operações externas nem alterar configurações.
4. **Carregamento automático de `AGENTS.md` pelo Antigravity:** apenas **Documentado** em `agy-customizations/SKILL.md`; a confirmação empírica de descoberta automática ocorrerá em verificação independente após o repositório Git existir.
5. **Stack GCP e containers em carga real:** `gcloud` e `bq` estão ausentes, não há contas autenticadas e `docker`/`podman` não tiveram execução de containers testada neste baseline.

### Matriz consolidada de capacidades segundo a taxonomia de 4 níveis

| Item / Capacidade | Disponível | Documentado | Exercitado | Validado | Observação objetiva |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Leitura/escrita local (`read_file`, `write_file`, `run_command`) | Sim | N/A | Sim | Parcial (KW-02) | Uso básico de terminal/arquivos exercitado; validação formal dos artefatos ocorrerá pelos testes V1–V6 da KW-02. |
| Sistema operacional, kernel, CPU, RAM, disco e `PATH` | Sim | N/A | Sim | Sim | Rechecados independentemente no Bloco C com fidelidade confirmada (delta de RAM livre registrado). |
| `git` (`2.56.1`) e prontidão de identidade local | Sim | N/A | Sim | Sim (leitura) | Leitura de versão e flags de configuração conferidas; fluxo de repositório validado nos testes V2/V3/V6. |
| `python3` (`3.13.18`), `uv` (`0.11.8`), `jupyter` (`4.5.11` lab / `5.10.4` nbformat), `pandoc` (`3.14`), `sqlite3` (`3.54.1`) | Sim | N/A | Parcial | Não | Versões conferidas no Bloco C; execução funcional em projetos reais ocorrerá nas missões KW-03–KW-06. |
| `docker` (`29.9.2-ce`) e `podman` (`6.2.0`) | Sim | N/A | Não | Não | Apenas `--version` verificado; execução de containers não testada. |
| `agy` (`1.5.22`) | Sim | Sim | Não | Não | Apenas `--version` verificado; subcomandos não exercitados. |
| Carregamento hierárquico de `AGENTS.md` / `.agents/` | Sim (suporte documentado) | Sim | Não | Não | Documentado em `agy-customizations/SKILL.md`; pendente de verificação em nova sessão após criação do `.git`. |
| MCP `dak-notebook` (11 ferramentas) | Sim (sessão) | Sim | Não | Não | Schemas observados; nenhuma chamada MCP executada ainda. |
| `search_web`, `browser`, `run_workflow`, `schedule`, `swarm`, `image-generator`, `generative_ui` | Sim (sessão/skills) | Sim | Não | Não | Declarados na sessão ou em skills; ainda não exercitados nem validados. |
| Funcionalidades específicas da versão `2.37.0` / "Knowledge Work" | Não verificado | Não verificado offline | Não | Não | Lacuna aberta; depende de consulta à UI ou documentação oficial mediante autorização. |
| Integração GCP (`gcloud`, `bq`, MCPs `dak-bigquery`, etc.) | Não operacional | Sim (schemas locais) | Não | Não | CLIs ausentes no `PATH`, zero contas autenticadas e MCPs GCP não montados na sessão. |
