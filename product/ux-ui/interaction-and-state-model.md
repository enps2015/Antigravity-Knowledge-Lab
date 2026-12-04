# Modelo de Interações e Estados — IARA Data Hub

> **Objetivo:** Definir os padrões comportamentais de interação e o catálogo completo de **estados do sistema e dos dados (`EST-01` a `EST-10`)** que governam todos os componentes de UI, garantindo que nenhuma lacuna científica, restrição `SDC` ou erro técnico seja mascarado.

---

## 1. Padrões Canônicos de Interação

1. **Prevenção de Erro Epistêmico Antes da Ação:** em vez de exibir erro tardio após o clique, controles que induziriam erro metodológico (`RUI-01..08`) têm restrição preventiva explicada em linha:
   - Em `M3`: ao visualizar `2026*` (`9` meses), comparações de variação `%` contra `2025` (`12` meses) ficam restritas a médias/proporções padronizadas.
   - Em `M4`: indicadores `IN056` (`SNIS`) e `IES0001` (`SINISA`) não podem ser mesclados numa única série contínua.
   - Em `M5`: municípios sem estação local não permitem simular série horária extrapolada.
   - Em `M6`: seletor de lags exibe sempre os `4` lags (`0..3`) e `p_Holm` juntos.
2. **Divulgação Progressiva Sem Perda de Rigor:** o toggle `Editorial Guiada / Analítica Completa` (`COMP-03`) ajusta a camada de explicação e densidade tabular na própria tela, sem recarregar nem perder filtros territoriais.
3. **Inspeção Universal em Um Passo (`COMP-04`):** clicar em `"Como este resultado foi produzido"` abre a Ficha de `11` campos em gaveta contextual (desktop) ou folha inferior/acordeão (tablet/mobile), mantendo visível o gráfico/indicador auditado.
4. **Feedback Síncrono de Contexto Cruzado:** alterar o território na barra global atualiza visualizações e banners contextuais em bloco; se o módulo atual tiver limitação territorial específica (ex.: `M6` série mensal restrita a Belém), o estado de aviso aparece antes dos gráficos.
5. **Carimbo Obrigatório na Saída (`Exportação Segura`):** toda ação de copiar citação ou baixar pacote público exige vínculo ao manifesto de versão e lista de limitações, bloqueando na origem qualquer referência a arquivos locais `Option C`.

---

## 2. Catálogo Completo de Estados (`EST-01` a `EST-10`)

| ID | Estado | Classificação | Comportamento Exigido na Interface | Proibição Absoluta |
| :--- | :--- | :--- | :--- | :--- |
| **`EST-01`** | **Carregamento / Transição** | Estado de Sistema | Exibe *skeleton* preservando layout, títulos e rótulos de unidade já conhecidos; mantém botões de filtro seguros até conclusão. | Mostrar `0` provisório enquanto dados carregam ou piscar números do filtro anterior como se fossem do novo. |
| **`EST-02`** | **Erro Técnico ou Ativo Corrompido** | Estado de Sistema | Exibe aviso claro informando falha de carregamento do artefato público, oferece botão "Tentar novamente" e link para verificar integridade em `M7` / `iara-hub`. | Confundir erro técnico de leitura com `ausência estrutural` dos dados oficiais (`IBGE`, `ANA`, `SINISA`). |
| **`EST-03`** | **Zero Observado Real** | Estado de Dado Válido | Renderiza **`0`** com estilo tabular próprio (`data.zero_real`), ícone/etiqueta discreta e tooltip *"Valor zero efetivamente registrado na fonte (ex.: 0 AIHs locais ou DIAS_PERM == 0)"*. | Substituir `0` por `-`, célula vazia ou mensagem de "sem dados". |
| **`EST-04`** | **Ausência Estrutural Oficial** | Lacuna de Fonte | Renderiza **`Não publicado`** (selo `ausencia_estrutural`), interrompe linha no gráfico em `2023` (`IBGE`) ou mantém `2025–2026` sem projeção no `SINISA`, com link direto para `M7`. | Interpolar valores silenciosamente entre `2022` e `2024` no painel principal. |
| **`EST-05`** | **Declaração Negativa Institucional** | Lacuna Institucional | Em `SINISA 2024` (`Benevides`, `Santa Bárbara`, `Santa Izabel`), exibe **`Sem prestador declarado (GM 2024)`**, aplica hachura no mapa `M2` (`EXCLUIDO_IES0001_AUSENTE`) e oferece botão `"Ver cobertura domiciliar no Censo 2022"`. | Plotar `0%` ou excluir silenciosamente os `3` municípios sem explicar o motivo. |
| **`EST-06`** | **Período Incompleto / Parcial (`2026*`)** | Dado Parcial em Curso | Anexa sufixo `*`, cor atenuada + hachura/tracejado em gráficos e banner explícito (`RDPA2601..2609`: `9` meses + defasagem até `3m`; ou `INMET Jan–Out`). | Exibir total de `9` meses lado a lado sem distinção visual contra anos de `12` meses. |
| **`EST-07`** | **Indisponibilidade de Estação Local (`INMET`)** | Cobertura Espacial | Nos `6/8` municípios sem estação (`36,88%` pop.), bloqueia curva de chuva municipal e exibe quadro informativo com distância às estações válidas (`A201`, `A202`, `A213`). | Copiar ou interpolar chuva de Belém (`A201`) para Ananindeua, Marituba, Benevides, etc. |
| **`EST-08`** | **Falha de Coleta Horária (`< 80%`)** | Qualidade de Série | Em `A201` (`2022-06`, `2025-12`) ou anos parciais de `A202`, exibe marcador **`Excluído (< 80% completude)`** e preserva anotação da anomalia `A201/2020`. | Incluir mês com falha horária no cálculo como baixa precipitação real. |
| **`EST-09`** | **Fonte Externa Indisponível (`ANA/SNIRH`)** | Bloqueio Externo | No módulo `M5` e resumos `M1`/`M6`, exibe painel dedicado **`Hidrologia Indisponível (Nível Exercitado)`** explicando bloqueio `HTTP 401/404/500` e impacto como variável omitida. | Exibir mensagem genérica "Sem internet" ou ocultar totalmente que rios/marés estão ausentes do modelo. |
| **`EST-10`** | **Restrição de Divulgação (`SDC k >= 5` / `Option C`)** | Governança e Privacidade | Em células clínicas reconstruíveis (`pct_urgencia 2026*`, `A00–A07` reagrupados, `Marituba + Ananindeua`), exibe **`Suprimido / Reagrupado (SDC k >= 5)`**; artefatos individuais aparecem em `M7` apenas como inventário **`Restrito ao Lab Local (Option C)`**. | Expor contagens `1..4`, complementares reconstruíveis ou links de download para arquivos locais não versionáveis. |

---

## 3. Diagrama de Estados do Ciclo de Consulta na Camada Web

```mermaid
stateDiagram-v2
    [*] --> Carregando_EST01: Abre modulo ou altera filtro
    Carregando_EST01 --> ErroTecnico_EST02: Falha de leitura / SHA divergente
    ErroTecnico_EST02 --> Carregando_EST01: Acao tentar novamente

    Carregando_EST01 --> AvaliacaoContexto: Artefato publico carregado
    AvaliacaoContexto --> DadoValidoCompleto: Cobertura integra + SDC ok
    AvaliacaoContexto --> ZeroReal_EST03: Valor == 0 confirmado
    AvaliacaoContexto --> PeriodoParcial_EST06: Flag ano_incompleto == True
    AvaliacaoContexto --> LacunaOficial: Ausencia / Sem estacao / ANA
    AvaliacaoContexto --> RestritoSDC_EST10: Celula k<5 ou Option C local

    LacunaOficial --> AusenciaEstrutural_EST04: IBGE 2023 / SINISA futuro
    LacunaOficial --> DeclNegativa_EST05: GM 2024 = Nao (3 mun.)
    LacunaOficial --> SemEstacao_EST07: 6/8 mun. sem INMET
    LacunaOficial --> FalhaColeta_EST08: Completude < 80%
    LacunaOficial --> FonteExterna_EST09: ANA 401/404/500

    DadoValidoCompleto --> FichaTransparencia: Clique "Ver metodo (11)"
    ZeroReal_EST03 --> FichaTransparencia
    PeriodoParcial_EST06 --> FichaTransparencia
    RestritoSDC_EST10 --> FichaTransparencia
    FichaTransparencia --> [*]
```

---

## 4. Matriz de Comportamento por Tipo de Componente

| Componente | Estado `EST-03` (`Zero real`) | Estado `EST-04/05/07/08` (Lacunas) | Estado `EST-06` (`2026*` parcial) | Estado `EST-10` (`SDC k >= 5`) |
| :--- | :--- | :--- | :--- | :--- |
| **`COMP-08` Cartão KPI** | Mostra `0` + rótulo `"Zero observado real"` | Mostra selo específico (`Não publicado` / `Sem prestador` / `Sem estação`) sem número falso | Sufixo `* parcial (9m)` + nota de comparação restrita | Mostra faixa agregada (`>99%`) com badge `SDC k >= 5` |
| **`COMP-11` Tabela Científica** | Célula `0` alinhada à direita + badge sutil | Célula textual padronizada (`Não publ.`, `GM24=Não`, `S/Est.`) excluída de médias inválidas | Coluna `2026*` destacada visualmente e sem coluna `% diff` enganosa | Linha reagrupada (`Outros CID-10`, `Marituba + Ananindeua`) ou `Suprimido (SDC)` |
| **`COMP-12` Gráfico** | Ponto plotado explicitamente em `y = 0` | Descontinuidade / quebra visível (sem conectar pontos sobre a lacuna) | Barra hachurada / linha tracejada a partir de `2026*` | Apenas séries/estratos agregados aprovados em `kw08_5_*_public.*` |
| **`COMP-13` Mapa RMB** | Classe `0` explícita na legenda | Padrão de hachura diagonal + tooltip com justificativa | Selo global `Recorte parcial 2026*` no cabeçalho do mapa | Aplicável apenas ao nível municipal agregado público (zero ponto geocodificado individual) |
| **`COMP-16` Exportação** | Mantém `0` literal + coluna metadado | Mantém vazio nulo + coluna/dicionário explicando categoria na taxonomia | Inclui flag `ano_incompleto=True` e aviso no cabeçalho do arquivo | Bloqueia na origem qualquer conjunto fora da lista pública manifestada |
