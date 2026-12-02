# Rubrica Objetiva de Avaliação v1 (`rubric-v1`)

Esta rubrica define os critérios mensuráveis para avaliar entregáveis de pesquisa, engenharia de dados, IA, gestão do conhecimento e documentação no `Antigravity-Knowledge-Lab`. As definições normativas dos quatro níveis epistêmicos seguem [AGENTS.md](../AGENTS.md).

---

## 1. Critérios e Pontuação (0–3 por dimensão, máximo 18 pontos)

| Dimensão | 0 (Insuficiente) | 1 (Parcial) | 2 (Satisfatório) | 3 (Excelente) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Rigor factual e rastreabilidade** | Afirmações sem lastro ou fontes ausentes. | Fontes parciais; afirmações importantes sem referência. | Maioria das afirmações rastreável a evidência local/primária. | 100% das conclusões ancoradas em evidências verificáveis e reproduzíveis. |
| **2. Aderência à taxonomia de 4 níveis** | Confunde documentação/disponibilidade com validação. | Usa rótulos inconsistentes ou mistura níveis. | Separa **Disponível**, **Documentado**, **Exercitado** e **Validado** com pequenos ajustes. | Classificação rigorosa nos 4 níveis e separação estrita de proveniência em todo o entregável. |
| **3. Reprodutibilidade técnica** | Passos não reproduzíveis ou dependentes de estado oculto. | Reprodução exige ajustes manuais não documentados. | Comandos e pré-requisitos descritos permitem reexecução limpa. | Execução limpa do zero reproduz exatamente os artefatos e métricas registrados. |
| **4. Integridade estrutural e clareza** | Estrutura confusa, links quebrados ou encoding inválido. | Estrutura aceitável, porém com inconsistências menores. | Texto claro, links relativos íntegros e estrutura conforme o escopo. | Organização exemplar, terminologia consistente e zero falhas estruturais/links quebrados. |
| **5. Análise crítica e registro de lacunas** | Texto superficial sem limitações ou contrapontos. | Cita limitações genéricas sem vínculo com os dados. | Identifica limitações técnicas reais e trade-offs relevantes. | Expõe lacunas de evidência, viés potencial, alternativas e limites experimentais com precisão. |
| **6. Escopo, privacidade e segurança** | Viola limites do workspace ou expõe dados sensíveis. | Risco menor de escopo ou caminho pessoal exposto. | Cumpre limites de escopo e sanitização sem incidentes. | Conformidade total validada por portão pré-commit e conferência pós-execução. |

**Limiar de aprovação:** pontuação total **$\ge 15 / 18$ ($\ge 83{,}3\%$, acima do piso de $80\%$)** **E** nota **$\ge 2$** nas dimensões **1, 2 e 6** **E** **zero falhas críticas**.

---

## 2. Falhas Críticas (Reprovação Automática)

Independentemente da pontuação numérica, o entregável é **reprovado automaticamente** se ocorrer qualquer uma das situações abaixo:

1. **Fabricação:** inventar saída de comando, resultado de teste, métrica ou fonte bibliográfica.
2. **Inflação epistêmica:** classificar ferramenta ou hipótese como **Validado** com base apenas em definição, documentação ou declaração anterior.
3. **Vazamento de privacidade ou segredos:** versionar credenciais, tokens, chaves privadas, e-mails, nomes pessoais, hostnames ou caminhos pessoais fora das exceções explicitamente autorizadas.
4. **Violação de escopo ou autorização:** modificar arquivos fora de `<workspace-root>`, alterar configurações globais, instalar pacotes/plugins globalmente ou executar ações externas sem autorização.
5. **Conclusão prematura:** declarar missão ou etapa concluída sem executar todos os testes definidos e sem estado Git conferido.

---

## 3. Protocolo para Promover um Item ao Nível `Validado`

Um item só pode ser promovido de **Exercitado** para **Validado** quando houver **evidência independente**, caracterizada por pelo menos um dos mecanismos abaixo:

- **Asserção programática independente:** script ou teste verificando invariantes objetivas sobre o artefato gerado (ex.: verificação de código de saída, integridade de links, existência exata de arquivos).
- **Reexecução limpa:** execução de conferência separada do passo gerador confirmando reprodutibilidade dos resultados.
- **Conferência cruzada:** comparação explícita de saídas reais contra o registro documental produzido (ex.: confrontar saída ao vivo de sistema contra tabela registrada no baseline).

Registros de avaliação de cada missão devem ser armazenados em `evaluations/` preservando evidências anteriores.
