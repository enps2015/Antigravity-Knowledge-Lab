# Decisões e Veredito de Prontidão (`pd08-decisions.md`) — IARA Data Hub (PD-08)

> **Governança (`AGENTS.md`):** Registra as decisões técnicas, científicas e de produto tomadas durante a auditoria **PD-08**, aplicando taxonomia de `4` níveis epistêmicos e `4` níveis de risco.

---

## 1. Síntese das Decisões da Auditoria (`DEC-PD08-01` a `DEC-PD08-05`)

| ID | Decisão Adotada | Justificativa & Evidência | Classificação |
| :--- | :--- | :--- | :--- |
| **`DEC-PD08-01`** | **Corrigir imediatamente na `PD-08` os defeitos reproduzíveis `D-01`–`D-08`, `D-10` e `D-11` sem alterar resultados científicos `KW-01`–`KW-08`.** | Todos os `10` defeitos ativos tinham impacto direto em fidelidade documental (`D-01`, `D-02`), fronteira `Option C` / permissões (`D-03`, `D-04`), comunicação científica rigorosa (`D-06`, `D-08`) ou usabilidade/navegação (`D-05`, `D-07`, `D-10`, `D-11`) e puderam ser sanados de forma localizada e verificável. | **`Validado`** |
| **`DEC-PD08-02`** | **Preservar intocados os arquivos históricos em `data/kw-08/processed/` e o script `run_kw08_4_reconciliation_and_validation.py`.** | O `alpha=0.0919` hardcoded nesse script coincide com a estimativa MLE até a 4ª casa (`0,0919`) sobre os dados `KW-08.4`; reescrever scripts históricos sem justificativa grave violaria o §1–§2 da `PD-08`. Fica registrado como melhoria `P1-2` para futuro ciclo (`KW-09`). | **`Validado`** |
| **`DEC-PD08-03`** | **Manter `ModulePlaceholder.tsx` (`D-09`) sem exclusão imediata na `PD-08`.** | O arquivo não está vinculado a nenhuma rota (`App.tsx` usa exclusivamente `M1`–`M8`), não entra no bundle compilado (`tree-shaken`) e permanece citado no histórico documental da `PD-05`; registrado como `P1-3` (`Risco: Baixo`). | **`Documentado`** / `Baixo` |
| **`DEC-PD08-04`** | **Proibir a promoção da validação empírica com usuários reais acima de `Documentado` (pendente).** | Suítes `Vitest`, `pytest` e walkthrough no navegador verificam software, contratos e responsividade, nunca a compreensão cognitiva real de pesquisadores, gestores ou cidadãos (`ARQ-01`–`ARQ-04`). | **`Validado`** (regra) / **`Documentado`** (pesquisa) |
| **`DEC-PD08-05`** | **Recomendar APROVAÇÃO SOMENTE PARA HOMOLOGAÇÃO CONTROLADA, e NÃO PARA PUBLICAÇÃO ABERTA GERAL.** | Ver veredito formal na Seção 2 abaixo. | **Decisão de Governança** |

---

## 2. Veredito Objetivo de Prontidão para Publicação

| Dimensão Auditada | Nível Epistêmico Alcançado | Risco Residual | Situação para Uso |
| :--- | :---: | :---: | :--- |
| **1. Integridade Técnica e Funcional (`M1..M8`)** | **`Validado`** | `Baixo` | Apto para uso controlado e homologação (`8/8` módulos ativos, `0` erros console, `390x844` sem overflow) |
| **2. Validade Científica e Estatística (`KW-08` & `M6`)** | **`Validado`** *(com ressalvas metodológicas explícitas)* | `Baixo` / `Médio` | Apto após errata documental (`D-01`, `D-02`) e correção de linguagem estatística (`D-06`) |
| **3. Segurança, Privacidade & Portão SDC** | **`Validado`** *(fronteira local)* / **`Dependência externa`** *(host HTTP)* | `Baixo` *(dados)* / `Médio` *(headers)* | Fronteira `Option C` e SDC seladas (`D-03`, `D-04`); falta configuração CSP/HTTP no servidor externo (`P0-2`) |
| **4. UX, Acessibilidade & Validação com Usuários** | **`Validado`** *(contraste/DOM/walkthrough)* / **`Documentado`** *(usuários reais)* | `Médio` | Pronto para iniciar sessões moderadas do protocolo `PD-09`; **pendente validação empírica real (`P0-1`, `P0-3`)** |

### Recomendação Objetiva
- **Homologação Controlada com Usuários Reais (`ARQ-01..ARQ-04` em ambiente restrito / local):** **APROVADO**.
- **Publicação Aberta Geral (Web Pública / Divulgação Institucional Irrestrita):** **NÃO APROVADO (BLOQUEADO ATÉ `P0-1`, `P0-2` e `P0-3`)** — exige concluir a rodada real de homologação prevista em [homologation-readiness.md](homologation-readiness.md), validar leitores de tela reais e configurar cabeçalhos HTTP de segurança na hospedagem definitiva.
