# Índice Forense de Capturas Atuais (`RC-H01` — Pré-Redesign `PD-09`)

- **Origem capturada:** versão congelada `RC-H01` (`release_id = 2026-12-kw08-6`, commit base `f03302ff5c9bdbbe25f4c662dc432acda6034c58`)
- **Data da captura:** `2026-12-04`
- **Total de capturas reais em navegador Chromium:** `28` arquivos PNG (nenhum mockup ou recriação artificial).

| # | Arquivo | Módulo | Viewport Reportado | Dimensão Real PNG (`px`) | Rota | Estado Observado | SHA-256 (`12 chars`) |
| :---: | :--- | :---: | :--- | :---: | :--- | :--- | :---: |
| `01` | [01-m1-desktop-1440x900-editorial.png](01-m1-desktop-1440x900-editorial.png) | `M1` | `1440x900` | `1024×640` | `/` | Editorial Guiada (RMB Completa, acima da dobra) | `2d2b300ddcee` |
| `02` | [02-m1-desktop-full-analitica.png](02-m1-desktop-full-analitica.png) | `M1` | `1440x2283 (Full)` | `646×1024` | `/?territorio=RMB&modo=analitico&periodo=2017-2026` | Analítica Completa com gráfico + tabela acessível + cobertura 2017-2026* | `04813e378909` |
| `03` | [03-m1-desktop-1440x900-drawer.png](03-m1-desktop-1440x900-drawer.png) | `M1` | `1440x900` | `1024×640` | `/?territorio=RMB&modo=analitico&periodo=2017-2026` | Modal Ficha Universal de Transparência (11 campos) | `151ed0647d89` |
| `04` | [04-m2-desktop-1440x900.png](04-m2-desktop-1440x900.png) | `M2` | `1440x900` | `1024×640` | `/territorio?territorio=1501402&modo=editorial` | Inteligência Territorial (Belém, Cenário A) | `c875263c481b` |
| `05` | [05-m2-desktop-full-sinisa-table.png](05-m2-desktop-full-sinisa-table.png) | `M2` | `1440x2521 (Full)` | `585×1024` | `/territorio?territorio=1501402&modo=analitico&periodo=2017-2026` | Subamostra SINISA IES0001 (n=5, 3 mun. hachurados) + tabela acessível | `a8e56d066eba` |
| `06` | [06-m3-desktop-full-bridge.png](06-m3-desktop-full-bridge.png) | `M3` | `1440x2628 (Full)` | `561×1024` | `/saude?territorio=RMB&modo=analitico` | Ponte pública 2.425 = 2.248 + 177 e fluxo MUNIC_RES vs MUNIC_MOV | `08268aa20403` |
| `07` | [07-m3-desktop-full-cid10.png](07-m3-desktop-full-cid10.png) | `M3` | `1440x4400 (Full)` | `335×1024` | `/saude?territorio=RMB&modo=analitico` | Aba Subgrupos CID-10 A00-A09, SDC k>=5 e perfil clínico | `e4b73ece0c0d` |
| `08` | [08-m4-desktop-full-benevides.png](08-m4-desktop-full-benevides.png) | `M4` | `1440x3140 (Full)` | `470×1024` | `/saneamento?territorio=1501501&modo=analitico` | Benevides: Censo 2022 vs SINISA 2024 (GM = Não != 0%) | `634538f5805a` |
| `09` | [09-m4-desktop-full-snis-sinisa.png](09-m4-desktop-full-snis-sinisa.png) | `M4` | `1440x2534 (Full)` | `582×1024` | `/saneamento?territorio=1501501&modo=analitico` | Aba Séries Temporais com separação física Regime 1 SNIS vs Regime 2 SINISA | `a7dd4269b2ba` |
| `10` | [10-m5-desktop-full-belem.png](10-m5-desktop-full-belem.png) | `M5` | `1440x2991 (Full)` | `493×1024` | `/clima?territorio=1501402&modo=analitico` | Belém (INMET A201, cobertura 2/8 RMB, sonda ANA omitida) | `f4d6d51358fc` |
| `11` | [11-m5-desktop-1440x900-ananindeua.png](11-m5-desktop-1440x900-ananindeua.png) | `M5` | `1440x900` | `1024×640` | `/clima?territorio=1500800&modo=analitico&periodo=2017-2026` | Ananindeua: bloqueio espacial MISSING_NO_STATION | `3289d54ccbcd` |
| `12` | [12-m6-desktop-1440x900-editorial.png](12-m6-desktop-1440x900-editorial.png) | `M6` | `1440x900` | `1024×640` | `/laboratorio?territorio=RMB&modo=editorial` | Laboratório Científico (Editorial Guiada, enquadramento 9 blocos) | `a3f81adc8559` |
| `13` | [13-m6-desktop-full-lags-table.png](13-m6-desktop-full-lags-table.png) | `M6` | `1440x4115 (Full)` | `358×1024` | `/laboratorio?territorio=1501402&modo=analitico&periodo=2017-2026` | Aba 1: 4 lags simultâneos + Holm-Bonferroni e tabela acessível aberta | `1c2bad7baf04` |
| `14` | [14-m6-desktop-full-nb2-72.png](14-m6-desktop-full-nb2-72.png) | `M6` | `1440x4400 (Full)` | `335×1024` | `/laboratorio?territorio=1501402&modo=analitico&periodo=2017-2026` | Aba 2: Modelos NB2 + Grade Completa de 72 submodelos (Analítica) | `9b885887a2b5` |
| `15` | [15-m6-desktop-full-diagnosticos.png](15-m6-desktop-full-diagnosticos.png) | `M6` | `1440x3846 (Full)` | `383×1024` | `/laboratorio?territorio=1501402&modo=analitico&periodo=2017-2026` | Aba 3: Diagnósticos Ljung-Box Lag 6/12 e Cook D (2023-01) | `08dcc78ca965` |
| `16` | [16-m6-desktop-full-loo.png](16-m6-desktop-full-loo.png) | `M6` | `1440x3153 (Full)` | `468×1024` | `/laboratorio?territorio=1501402&modo=analitico&periodo=2017-2026` | Aba 4: Potência prospectiva (22,1% / 17,9%) + gráfico LOO | `fee96da8d411` |
| `17` | [17-m7-desktop-full.png](17-m7-desktop-full.png) | `M7` | `1440x4400 (Full)` | `335×1024` | `/dados-qualidade?territorio=RMB&modo=analitico` | Dados & Qualidade: Portão SDC APPROVED, matriz 8x10 e hashes | `2b558604676e` |
| `18` | [18-m8-desktop-full-matrix.png](18-m8-desktop-full-matrix.png) | `M8` | `1440x3823 (Full)` | `386×1024` | `/evidencias-metodos?territorio=1501402&modo=analitico` | Matriz de Evidências separada (Integridade != Epidemiológica) | `a157a75d5c10` |
| `19` | [19-m8-desktop-1440x900-breadcrumb-citations.png](19-m8-desktop-1440x900-breadcrumb-citations.png) | `M8` | `1440x900` | `1024×640` | `/evidencias-metodos?aba=protocolos&territorio=1501402&modo=analitico&periodo=2017-2026&from=M6` | Retorno contextual (from=M6) + Gerador de Citações (ans-tabnet) | `6eaaa6660445` |
| `20` | [20-m1-mobile-390x844.png](20-m1-mobile-390x844.png) | `M1` | `390x844` | `390×844` | `/?territorio=RMB&modo=editorial` | Mobile Editorial (acima da dobra) | `9b231bfd5729` |
| `21` | [21-m1-mobile-full.png](21-m1-mobile-full.png) | `M1` | `390x3174 (Full)` | `126×1024` | `/?territorio=RMB&modo=analitico&periodo=2017-2026` | Mobile Analítica Completa (rolagem completa) | `da5dd80d2789` |
| `22` | [22-m2-mobile-390x844.png](22-m2-mobile-390x844.png) | `M2` | `390x844` | `390×844` | `/territorio?territorio=1501402&modo=editorial` | Mobile M2 Inteligência Territorial | `a423463d08af` |
| `23` | [23-m3-mobile-390x844.png](23-m3-mobile-390x844.png) | `M3` | `390x844` | `390×844` | `/saude?territorio=RMB&modo=editorial` | Mobile M3 Saúde | `daeb93bda8ee` |
| `24` | [24-m4-mobile-390x844.png](24-m4-mobile-390x844.png) | `M4` | `390x844` | `390×844` | `/saneamento?territorio=1501501&modo=editorial` | Mobile M4 Saneamento (Benevides) | `71911eb894b6` |
| `25` | [25-m5-mobile-390x844.png](25-m5-mobile-390x844.png) | `M5` | `390x844` | `390×844` | `/clima?territorio=1500800&modo=editorial` | Mobile M5 Clima (Ananindeua sem estação) | `560327d96d1b` |
| `26` | [26-m6-mobile-390x844-table.png](26-m6-mobile-390x844-table.png) | `M6` | `390x844` | `390×844` | `/laboratorio?territorio=1501402&modo=analitico` | Mobile M6 com tabela acessível expandida (0 overflow pós-PD08) | `9ae84934aa04` |
| `27` | [27-m7-mobile-390x844.png](27-m7-mobile-390x844.png) | `M7` | `390x844` | `390×844` | `/dados-qualidade?territorio=RMB&modo=editorial` | Mobile M7 Dados & Qualidade | `41f15e061acd` |
| `28` | [28-m8-mobile-390x844.png](28-m8-mobile-390x844.png) | `M8` | `390x844` | `390×844` | `/evidencias-metodos?territorio=1501402&modo=editorial` | Mobile M8 Evidências & Métodos | `b04e8bd6cbd5` |
