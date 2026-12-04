# Termo de Consentimento, Privacidade e Anonimização (`H-01`) — IARA Data Hub

> **Governança (`AGENTS.md` §3 & LGPD):** Nenhum dado pessoal identificável de participantes reais, áudio, vídeo, nome de sistema operacional pessoal ou caminho absoluto pode ser gravado em arquivos versionados do repositório Git. Registros versionáveis contêm exclusivamente códigos anonimizados (`H01-PXX-ARQYY`).

---

## 1. Princípios de Privacidade e Ética em Pesquisa

1. **Participação voluntária e revogável:** todo participante pode interromper a sessão a qualquer momento e solicitar exclusão dos seus registros sem justificativa ou prejuízo (acadêmico, profissional ou institucional).
2. **Separação institucional (`ARQ-02`):** declarações colhidas durante a homologação representam percepção técnica individual durante a tarefa de usabilidade, **não configurando posição oficial** de órgãos municipais, estaduais ou conselhos.
3. **Finalidade estrita:** dados coletados servem unicamente para avaliar clareza informacional, acurácia interpretativa, usabilidade e acessibilidade do IARA Data Hub.
4. **Proibição de exposição de dados individuais de saúde:** durante as sessões de homologação controlada utiliza-se exclusivamente a versão congelada `RC-H01` com `Public Release Bundle` aprovado pelo Portão SDC (`k >= 5`); os conjuntos `Option C` permanecem fora de qualquer exposição em navegador.

---

## 2. Protocolo de Anonimização de Registros (`H01-PXX-ARQYY`)

| Dado Coletado | Onde Fica Retido (Fora do Git) | O que Entra no Repositório (`evaluations/homologation/`) |
| :--- | :--- | :--- |
| Nome completo, e-mail, vínculo específico e TCLE assinado | Pasta privada criptografada fora de `<workspace-root>`, vinculada apenas por chave local `H01-PXX` | **Proibido entrar no repositório** |
| Gravação opcional de tela/voz (somente se autorizada no TCLE) | Armazenamento local restrito para transcrição; descartada após consolidação anonimizada | Apenas **citações literais higienizadas** sem nomes, locais internos ou voz identificável |
| Métricas objetivas, tempo, erros, código `ARQ-*`, SO/leitor de tela | Vinculadas ao código `H01-P01-ARQ01` .. `H01-P16-ARQ04` | Matriz anonimizada e fichas consolidadas sem identificadores pessoais ou machine IDs |

---

## 3. Resumo do Termo de Consentimento Livre e Esclarecido (TCLE — Modelo para Aplicação)

Antes do início de cada sessão, o moderador confirma e coleta assinatura/anuência registrada para os seguintes itens:
- **Objeto:** sessão de `50–60 minutos` de teste prático de uso do protótipo experimental *IARA Data Hub* sobre dados públicos de água, saneamento, clima e internações na RMB.
- **Gravação:** *( ) Autorizo gravação apenas de tela e áudio para transcrição técnica anonimizada* | *( ) Autorizo apenas anotações escritas pelo moderador sem gravação*.
- **Sigilo:** meu nome, e-mail, voz ou vínculo nominal não serão divulgados em relatórios públicos ou no código-fonte.
- **Contato e exclusão:** garantido direito de retirada do consentimento antes da consolidação final da rodada.
