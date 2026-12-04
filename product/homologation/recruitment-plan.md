# Plano Operacional de Recrutamento (`H-02` Bloco 2) — IARA Data Hub

> **Governança e Rigor Epistêmico ([AGENTS.md](../../AGENTS.md)):** Status atual: **`DOCUMENTADO` / `PENDENTE`** (`0` participantes contatados, agendados ou testados até este registro). **Nenhum participante fictício, contato real, nome pessoal ou consentimento inventado integra este plano.**

---

## 1. Distribuição Alvo Entre Arquétipos (`n = 12` a `16` + Trilha `AT`)

Em conformidade integral com [participant-profile.md](participant-profile.md) e sem alterar critérios definidos na `H-01`:

| Grupo | Arquétipo | Meta Alvo | Recrutados Atuais | Sessões Realizadas | Canais Institucionais de Convite (Sem PII no Repo) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`ARQ-01`** | Pesquisador / Cientista | `3–4` | `0` *(Pendente)* | `0` | Grupos de pesquisa, programas de pós-graduação e núcleos em Saúde Coletiva, Engenharia Sanitária, Estatística e Climatologia (Amazônia/PA). |
| **`ARQ-02`** | Gestor Público / Decisor | `3–4` | `0` *(Pendente)* | `0` | Equipes técnicas de vigilância epidemiológica, secretarias municipais/estaduais de saúde e saneamento ou regulação na RMB. |
| **`ARQ-03`** | Estudante / Educador | `3–4` | `0` *(Pendente)* | `0` | Docentes e estudantes de graduação/pós em disciplinas de dados públicos, saneamento ou saúde ambiental (sem vínculo avaliativo com o moderador). |
| **`ARQ-04`** | Sociedade Civil / Jornalismo | `3–4` | `0` *(Pendente)* | `0` | Redações de jornalismo local/de dados, observatórios urbanos, conselhos de saúde/saneamento e ONGs da RMB. |
| **`AT`** *(Transversal)* | Usuários de Tecnologia Assistiva | `>= 2` | `0` *(Pendente)* | `0` | Núcleos de acessibilidade universitários, associações locais e profissionais usuários habituais de `NVDA`, `ORCA` ou `VoiceOver`. |

---

## 2. Fluxo Operacional de Recrutamento com Minimização de Dados (LGPD)

1. **Convite neutro:** enviar texto padronizado descrevendo duração (`50–60 min`), caráter experimental do protótipo e ausência de recompensa ou vínculo avaliativo — sem mencionar módulos específicos (`NB2`, `SINISA`, `SDC`, `2026*`) para evitar pré-preparo enviesado.
2. **Triagem objetiva:** aplicar as `4` perguntas de triagem de [participant-profile.md](participant-profile.md) e classificar faixa de experiência digital (`Básica`, `Intermediária`, `Avançada`).
3. **Chave pseudonimizada isolada fora do Git:** atribuir identificador sequencial (`H01-P01-ARQ01` .. `H01-P16-ARQ04`) mantendo a tabela nominal de e-mail/telefone exclusivamente em cofre local criptografado fora de `<workspace-root>`.
4. **Coleta prévia do TCLE:** confirmar assinatura/anuência registrada ([consent-and-privacy.md](consent-and-privacy.md)) antes de liberar acesso ao ambiente de teste da `RC-H01`.
5. **Balanceamento de tela e hardware:** assegurar pelo menos `1` participante por arquétipo em viewport estreita (`~390px`) ou notebook padrão (`1366x768`) além de desktop (`>= 1280px`).

---

## 3. Regra de Bloqueio de Dados Pessoais no Repositório

- **Proibido gravar neste repositório:** nomes próprios, e-mails, telefones, cargos nominais de identificação única, links de videoconferência, gravações de áudio/vídeo ou identificadores de máquina pessoal.
- **Permitido gravar na consolidação:** somente os códigos `H01-PXX-ARQYY`, disponibilidade genérica por janela, perfil técnico agregado e transcrições literais higienizadas em [participant-tracking-template.md](participant-tracking-template.md) e [session-schedule-template.md](session-schedule-template.md).
