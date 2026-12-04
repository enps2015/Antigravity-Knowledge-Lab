# Diretrizes de Acessibilidade, Responsividade e Coerência Híbrida — IARA Data Hub

> **Finalidade:** Estabelecer os requisitos mínimos de acessibilidade (`WCAG 2.1 AA`), adaptação responsiva entre dispositivos e paridade conceitual entre o **Laboratório Local (`iara-hub`)** e a **Camada Web Pública** para orientar a etapa futura de engenharia de interface e prototipagem.

---

## 1. Diretrizes de Acessibilidade (`WCAG 2.1 Nível AA`)

### 1.1 Perceptível (Visualizações, Tabelas e Estados)
1. **Contraste mínimo rigoroso:** manter razão `>= 4,5:1` para todo texto editorial, rótulos de controles, células de tabela e metadados da Ficha de `11` campos; manter `>= 3,0:1` para barras/linhas de gráficos, bordas de polígonos no mapa e indicadores de foco.
2. **Proibição de codificação exclusiva por cor:** toda diferença entre `zero real`, `ausência estrutural`, `declaração negativa`, `ano parcial 2026*`, `suprimido SDC` e `níveis epistêmicos` deve combinar **cor + símbolo/hachura/tracejado + rótulo textual explícito**.
3. **Alternativa estruturada para cada visualização:** todo gráfico (`fig01..fig11` / equivalentes interativos) e todo mapa temático (`M1`, `M2`, `M5`) devem oferecer na própria interface:
   - Resumo descritivo em texto acessível explicando a conclusão principal e as lacunas (`alt`/descrição estrutural);
   - Tabela de dados equivalente (`COMP-11`) navegável por leitores de tela.

### 1.2 Operável (Teclado, Foco e Tempo)
1. **Navegação integral por teclado:** barra de módulos, seletor territorial, toggle `Editorial Guiada / Analítica Completa`, abas (`M6`, `M7`), gaveta da Ficha de `11` campos e popovers do glossário devem operar com `Tab`, `Shift+Tab`, `Enter`/`Espaço`, `Setas` (em grupos de abas/radios) e `Esc` (fechar gaveta/popover).
2. **Gestão explícita de foco:** ao abrir a gaveta *"Como este resultado foi produzido"* (`COMP-04`) ou o glossário (`COMP-07`), o foco move-se para o título da gaveta e retorna ao gatilho de origem quando fechada.
3. **Respeito a movimento reduzido:** nenhuma animação de transição de gráfico ou carregamento pode depender de movimento contínuo para comunicar estado; respeitar preferência de sistema para redução de movimento.

### 1.3 Compreensível e Robusto (Público Misto)
1. **Leitura acessível em linguagem clara:** no modo **`Editorial Guiada`**, termos técnicos e siglas (`AIH`, `CID-10 A00–A09`, `SINISA`, `INMET`, `SDC k >= 5`, `NB2`, `Holm-Bonferroni`, `Nickell-Hurwicz`) vêm acompanhados de explicação imediata ou gatilho `COMP-07`.
2. **Semântica estrutural consistente:** tabelas científicas utilizam cabeçalhos explícitos de coluna e linha (`scope`), mantendo unidades explícitas (`AIH`, `%`, `mm`, `/100k`) legíveis por tecnologias assistivas em cada série.

---

## 2. Diretrizes de Layout Responsivo por Breakpoint Conceitual

Os breakpoints abaixo definem regras comportamentais (sem impor bibliotecas CSS específicas) para assegurar que o público misto acesse o IARA em **desktop de pesquisa**, **tablet de reunião de gestão** ou **celular em campo/imprensa**.

| Faixa Conceitual | Perfil de Uso Esperado (`Hipótese`) | Adaptação da Estrutura (6 Zonas e Telas-Mestras) |
| :--- | :--- | :--- |
| **Desktop Analítico (`>= 1280px`)** | `ARQ-01` Pesquisa, `ARQ-03` Lab/Aula, `ARQ-05` Auditoria | Barra global horizontal; comparações lado a lado (`4` cenários `M2`; gráfico + tabela `4` lags sincronizados em `M6`; matriz `8 × 10` em `M7`); Ficha `11` campos em gaveta lateral persistível sem cobrir o gráfico principal. |
| **Laptop / Desktop Compacto (`1024–1279px`)** | `ARQ-02` Trabalho técnico, `ARQ-03` Notebook individual | Grade `2 × 2` para os `4` cenários de `M2`; Ficha `11` campos sobreposta como gaveta lateral fechável; tabelas com primeira coluna (Município / Indicador) fixa. |
| **Tablet / Sala de Reunião (`768–1023px`)** | `ARQ-02` Gestor em reunião, `ARQ-03` Estudante em sala | Barra utilitária empilhada em 2 linhas legíveis; gráficos ocupam largura total acima das respectivas tabelas; Ficha `11` campos em painel inferior expansível. |
| **Mobile (`< 768px`)** | `ARQ-04` Cidadão/Jornalista, consulta rápida `ARQ-02` | Navegação global recolhida em menu claro preservando Seletor Territorial e Toggle Dual visíveis; modo padrão sugerido em `Editorial Guiada`; tabelas amplas convertidas em **cartões comparativos por município** (ou rolagem horizontal marcada com indicador visível); alertas críticos (`EST-04..10`) mantidos intactos no topo; Ficha `11` campos em acordeão vertical. |

### 2.1 Regras de Adaptação Mobile que Nunca Podem Ser Sacrificadas
- **Nunca ocultar avisos de unidade ou lacuna no mobile:** badges `AIH != pessoa`, `2026* parcial`, `Sem prestador GM 2024` e `Inconclusivo` permanecem visíveis junto aos números, jamais escondidos apenas em hover de mouse (inexistente em telas de toque).
- **Substituir *hover* por *toque/foco*:** tooltips de gráficos e glossário devem abrir por clique/toque e teclado, nunca depender apenas de passar o cursor.

---

## 3. Coerência da Implantação Híbrida (Laboratório Local ↔ Camada Web)

| Aspecto | Camada Laboratório Local (`iara-hub` + `Option C`) | Camada Web Pública (`SDC k >= 5`) | Garantia de Coerência |
| :--- | :--- | :--- | :--- |
| **Escopo de Dados** | Acesso completo local (`73` versionados + `34` arquivos locais/pesados sob `.gitignore`) | Exclusivamente agregados públicos validados e sanitizados (`*_public.*` e painéis agregados) | Portão automático `RF-T-02` garante 100% de aderência antes de publicar snapshots |
| **Semântica de Indicadores** | Códigos `cod_ibge_7`/`6`, `AIH`, `SNIS/SINISA` separados, `IBGE 2023` nulo | Idênticos — mesmos códigos, fórmulas e rótulos de unidade | Mesma fonte-verdade de dicionário e metadados (`M7` / `M8`) |
| **Saídas Visuais** | CLI (`query`, `verify`, `run`) + `operational_dashboard.html` offline | `8` módulos Web interativos com experiência dual e Ficha `11` campos | Versão do manifesto e `SHA-256` ligam exatamente cada gráfico Web ao pipeline local que o gerou |
| **Educação e Auditoria** | Pesquisador/estudante avançado pode clonar repositório e rodar testes offline | Pesquisador/educador/gestor/cidadão consulta e baixa pacotes públicos seguros direto no navegador | Seção `Downloads Públicos & Lab Local` em `TELA-M7` traduz cada resultado Web em comando exato no `iara-hub` |
