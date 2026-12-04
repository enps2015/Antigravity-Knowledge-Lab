# Manifesto Integral de Congelamento — `RC-H01` (`H-02` Bloco 1)

> **Governança (`AGENTS.md`):** Manifesto criptográfico **`Validado`** gerado de forma não destrutiva sobre a versão congelada resultante da `PD-08` sem alterar código, bundle, dados históricos `KW-01`–`KW-08` ou o build `apps/web/dist/`. Nenhuma operação de `git add`, `commit`, `push` ou deploy foi executada.

---

## 1. Estado do Repositório Git na Abertura da `H-02` (`Validado`)

- **Branch ativa:** `main`
- **Commit `HEAD` de referência:** `f03302ff5c9bdbbe25f4c662dc432acda6034c58`
- **Staging area:** vazia (`STAGING_EMPTY=True`)
- **Arquivos rastreados modificados localmente (não commitados):**
  - `evaluations/kw-08/checklist-kw08.md` (`+6/-2` linhas — fechamento `KW-08.7`)
  - `projects/kw-04/tests/test_kw04_integrity.py` (`+4/-4` linhas — regressão histórica)
  - `projects/kw-07/iara_hub/cli.py` (`+33/-0` linhas — comando `build-release`)
- **Diretórios/arquivos novos não rastreados (Ondas `PD-01`–`PD-08`, `H-01`–`H-02` e relatório `KW-08.7`):**
  - `apps/`, `packages/`, `product/`, `sources/pd-06/`, `projects/kw-07/iara_hub/release/`, `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py`, `evaluations/pd-01/`..`pd-08/`, `evaluations/homologation/`, `knowledge/kw-08/kw08-7-commit-and-closure-report.md`.

---

## 2. Sumário Criptográfico por Categoria (`136` arquivos únicos + espelho `dist/data`)

| Categoria | Arquivos | Bytes Totais | SHA-256 Composto (`path:bytes:sha256`) |
| :--- | :---: | :---: | :--- |
| 1. Código-Fonte Frontend (`apps/web/src/` e `index.html`) | `34` | `274781` | `143173ff99ea1e90c6095c0b118604a363baa49697d7952dbc1a62b3ff5803c5` |
| 2. Scripts de Processamento, Orquestração e Suítes de Verificação (`projects/kw-04, kw-07, kw-08`) | `30` | `673899` | `c6ce6d67883a3006394a20acacbc9fdcc78e50dec8784b6a8dd5e6c0a8f136b7` |
| 3. Schemas de Contratos e Proveniência Geoespacial (`packages/iara-contracts/`, `sources/pd-06/`) | `13` | `63499` | `aebfbd30ac30450f38b629e813ba341b539dce3093a1e4a50ec5b1cb124fe4f7` |
| 4. Configurações de Build, TypeScript, Python e Git (`.gitignore`, `tsconfig`, `vite`, `pyproject.toml`) | `7` | `4576` | `a7f316dd4c98e17e95a404586980f218ce00117675a9de55812de6bc748d2742` |
| 5. Arquivos de Dependências e Lockfiles (`package*.json`, `uv.lock`) | `4` | `281168` | `bd634bacf7d96930b3b618d8b8776b7af83e00c37dc1a2e06b1c738b7654f0fc` |
| 6. Public Release Bundle Aprovado pelo SDC Gate (`apps/web/public/data/`) | `12` | `563666` | `0f06dbb3c03f99cf84b1bc7d92a38599edd080d1f2be0356a3e0c64e5886f5b8` |
| 7. Build de Produção (`apps/web/dist/index.html` + `assets/*`; `dist/data/*` espelha 1:1 a categoria 6) | `21` | `954068` | `a6b938c0a55d570aee16aaf4abc0b3437f00c65a8ea04b87d673d317b1f8c21a` |
| 8. Governança, Auditoria e Protocolos H-01 da Homologação | `15` | `85510` | `db28bad4c3ebea6f714b950be9801dda0d7234cd3e482f7a602793cc511be5ac` |
| **Total (categorias 1–8)** | **`136`** | **`2901167`** | — |

- **Conferência Bundle x Build:** `apps/web/public/data/` (`12` arquivos) e `apps/web/dist/data/` (`12` arquivos) possuem hashes SHA-256 idênticos 1-para-1.
- **Conferência Portão SDC (`apps/web/public/data/v1/2026-12-kw08-6/sdc-gate-report.json`):** `status = "APPROVED"`, `4/4` barreiras aprovadas (`B1`..`B4`), diretório em `0o755`, arquivos em `0o644`, `0` referências `Option C` e `0` arquivos `.map`.

---

## 3. Inventário Integral Arquivo-a-Arquivo (`SHA-256`)

### 1. Código-Fonte Frontend (`apps/web/src/` e `index.html`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/index.html` | `348` | `718712c709bc923951a89f8a4cbefd2c0e872112c8163adfc1e11c8e2aa76b81` |
| `apps/web/src/App.tsx` | `3233` | `3a888acaa03660182421fb6a28651dda78dccfb3651d8928e90a2ca4799d9e26` |
| `apps/web/src/__tests__/app.test.tsx` | `6973` | `f3efa236a9c5ff9e237b23afccc8d472fb4eb87fdb8cee7ad7e5dc47bddadfd3` |
| `apps/web/src/__tests__/wave5b.test.tsx` | `9585` | `dc3bea5513b72d3dd54c961b8b58f4ed8a603f61b268bc1f7d98c03ce14b6334` |
| `apps/web/src/__tests__/wave5c.test.tsx` | `10210` | `ea068e496be09ac6489a19a8ec9fba72d2dcdaef99308c5e5422d4cd6d2a500e` |
| `apps/web/src/components/AccessibleChart.tsx` | `3557` | `099b265dc35ff57414d71b9da48e5839e567d2c868c778a282453e5348cbff16` |
| `apps/web/src/components/ClimateCoverageMap.tsx` | `6292` | `6a582e3e6d8b84fa03ecd9bf274c69fd2c16ad766b2d9418b79994db71d679fb` |
| `apps/web/src/components/ConsolidatedAlerts.tsx` | `1722` | `d44dc962b2f6d7f086a795a347680462632b96461766f6344ddb5e9490981726` |
| `apps/web/src/components/EditorialContrastBox.tsx` | `1252` | `4dc99bbc230d54dff73675b49cbb290af382920cebdac930468396af2501ef7c` |
| `apps/web/src/components/GlobalHeader.tsx` | `4178` | `ba8b6bda3c6fb05a8529f76edde081a540d8f4cbc84aa9346b8a2142e9825342` |
| `apps/web/src/components/KpiCard.tsx` | `1370` | `0e7883da439289dd958090848e2eed437aaadb8b1f9c77012f3adb10d4ca4ab1` |
| `apps/web/src/components/ModulePlaceholder.tsx` | `2141` | `e3a185b1982e695bb9cff881e9e06384f24efcc6914531c69096f8e5d9e146aa` |
| `apps/web/src/components/ReturnBreadcrumb.tsx` | `1210` | `9bc8dc08b48e1d3408aff37305bce04f97f7a0966a9dda26d17480b40b9390e0` |
| `apps/web/src/components/StateBadge.tsx` | `2419` | `b971df033432ca12ce5f57bfde2fff1fd8c7ddc7ee7b8d19a22fc22d51f413a9` |
| `apps/web/src/components/TerritorialMap.tsx` | `6656` | `f5c34d48c0567329fadc0ee6e8322cbea081487541aac19bac17f3b9e76b124f` |
| `apps/web/src/components/TransparencyDrawer.tsx` | `4457` | `6d5eec4d1ea4d3498215cc792f58d73a273a128e89681e0022510a46b14c0eb4` |
| `apps/web/src/components/echartsCore.ts` | `612` | `7e0b8c90e932d3333b3996ef36f77dfaf5189d7d53971d28ae2a256745f45634` |
| `apps/web/src/components/echartsMapCore.ts` | `208` | `c9cbb7cca632e9353e541135ebbc9f46cc3689e989d4d9ccfab7ef2976e513af` |
| `apps/web/src/context/AppContext.tsx` | `4718` | `bb5d510e02643770e5f1927714bdce1652fafdcd25147e2d34633af57cb8bae8` |
| `apps/web/src/main.tsx` | `361` | `4f487f28c50c00e7ac09153d660b284e6fc4cb9a530e77eb2dbcc94dfd66bc13` |
| `apps/web/src/modules/M1Overview.tsx` | `12671` | `3951a465cb72e076d0ca4b4a4be945a40054365bb2549fb97612ac1098786be7` |
| `apps/web/src/modules/M2Territorial.tsx` | `14512` | `ca50301337f47d4aef00e2ab13e4de93e79fcf10b8b31ae591a4a02cea157813` |
| `apps/web/src/modules/M3Health.tsx` | `27818` | `ffd4c59493b1e4c3185e263f93b5d075c7ca568941f7279cc4511219d671ec8b` |
| `apps/web/src/modules/M4Sanitation.tsx` | `25840` | `1f4fd6f81d0f818285610f523121bdeba1a5b8b62fc166ac2e2afb5e95f21e5a` |
| `apps/web/src/modules/M5Climate.tsx` | `21726` | `734dbfe393baf447f998b5bbf852c28d76a9e61e785144f7dc4b964ee6d8e349` |
| `apps/web/src/modules/M6ScientificLab.tsx` | `31918` | `1e4bac6a06b721d266e0214f87fdee9602644dba63c490501ea3320c792a438c` |
| `apps/web/src/modules/M7DataQuality.tsx` | `12325` | `3b9d6dbb1946df18b173ac5bb7aef005e649e13d1ae2ab5b971adbe581613d00` |
| `apps/web/src/modules/M8EvidenceMethods.tsx` | `21748` | `b066e312658d83c8113485890d383cf29aec437d8bacb080681e28cb22e4426d` |
| `apps/web/src/services/bundleClient.ts` | `2983` | `1672cde950b073891417c6217fc3ce4ff76bffa9c54d96555527a558b4ccf5be` |
| `apps/web/src/styles/global.css` | `9523` | `aa26208ebdcd92f92a0880fbfc2aee9c057b16563563bf35fea26b830357eec1` |
| `apps/web/src/styles/tokens.css` | `1925` | `99ac38ce15ea91937fa0656e31b7af05feedf0bed0bf63c229d5a6b548e59d2f` |
| `apps/web/src/test/setup.ts` | `43` | `9b328c4843431fa76d8de00008fc159e95f99a840211085ff3b8f25e53d14409` |
| `apps/web/src/types/contracts.ts` | `20125` | `3f08ce9b3beeaef70cf5b0bcd304e4d86ef540fe7d3719b26614a2352efbd9e3` |
| `apps/web/src/vite-env.d.ts` | `122` | `99890266270c0f11c4c33743867c9e587f552e01cb42f414a0d7a8d679369c20` |

### 2. Scripts de Processamento, Orquestração e Suítes de Verificação (`projects/kw-04, kw-07, kw-08`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `projects/kw-04/tests/test_kw04_integrity.py` | `24370` | `298a13c9c74d7481a1682108dcce2e6334ad1264fdb4ff26f053088ea9883311` |
| `projects/kw-07/iara_hub/__init__.py` | `110` | `93eb93ce3e6704cd96244f473390260ca9e165b87c1996bcd55b7dbfdd7b3deb` |
| `projects/kw-07/iara_hub/__main__.py` | `171` | `8844c1f560f2cf55fc95b5579074c34998ed1e2a87b83813b3eb5a1ede397c8f` |
| `projects/kw-07/iara_hub/cli.py` | `11828` | `33d90270fc4c85159f405c28ad95507c28ce00f6062a1454e4d14e0042a4abaa` |
| `projects/kw-07/iara_hub/config.py` | `4168` | `cccb33e6a4264f18cf925abba66f41706811308715b907912545512c98574c82` |
| `projects/kw-07/iara_hub/query.py` | `6368` | `c3f99d67456c279be09a045f32fad1a7d5991cd00d955ac4700e351fbf480703` |
| `projects/kw-07/iara_hub/release/__init__.py` | `467` | `809a174a5ebc856709f1e07fadb30cc71a5ab338f39f3aca4b0872a2ac1ed5e5` |
| `projects/kw-07/iara_hub/release/bundle_builder.py` | `136886` | `ceb5e8692c70f2231217126011d0e8c7e6320bf2b6207fbcb93fad681b96b4c0` |
| `projects/kw-07/iara_hub/release/contracts.py` | `26115` | `d8c6da0994b637d6bea7413df0b97f7c737035f015a45e5972e3427b521d9759` |
| `projects/kw-07/iara_hub/release/fetch_ibge_geometry.py` | `7454` | `1fc9407a98c105bf3b9771cf0c2a956c4ed87ddea1c71ed5ab3d8f03da1e54de` |
| `projects/kw-07/iara_hub/release/sdc_gate.py` | `13365` | `4b67773b858d435c74a3ed3bd1522e924e12d87efa0dcab6fc7de24b4960aea9` |
| `projects/kw-07/iara_hub/report.py` | `9503` | `a6bfe6a63236255b0a6ab832fdbd4b545306619c9f7ad003fb223e0139b6a2e2` |
| `projects/kw-07/iara_hub/runner.py` | `16246` | `8d4f9a28f40eb92d44b0a6e50dc03d0496117dfbee175450070fdcb5e3313c47` |
| `projects/kw-07/iara_hub/verify.py` | `7845` | `543c7e1031fda68bbfbd7480aadb9d61cabb48d67ba5f22276d5cfde599d82ff` |
| `projects/kw-07/tests/test_kw07_orchestrator.py` | `15582` | `7c84eb9e5fa4ad3362aba82d1ab59f61997776e5363c5946738cd95152e41862` |
| `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` | `15391` | `a838079e350127ce62a25180ec050657b71a65e123fd0a203ff51fdb83345084` |
| `projects/kw-08/scripts/build_initial_inventory.py` | `8146` | `519a2f70ec5e981ad092f07f67da08f37afd86ed5d6dbb0d2c2477214d78f7d4` |
| `projects/kw-08/scripts/build_kw08_integration.py` | `18762` | `64660b74db10deb0c9129f35e8251f8831a38c308462ddb98f242fbbfef83caa` |
| `projects/kw-08/scripts/build_kw08_manifest.py` | `11804` | `80dba90a2e1034d7e34a916201a9f4fc5b6179a45d8f3a36b29588816792a571` |
| `projects/kw-08/scripts/collect_datasus_sih_rd.py` | `14758` | `57f5904ed55d985735da2a308d086151465ca80865218e7a408baf9fbf51b0fa` |
| `projects/kw-08/scripts/collect_ibge_sinisa.py` | `34060` | `6ced13203ab47679ddc0506d0a3afba0f3477ba449bdf3dbb43fd5387d5b1243` |
| `projects/kw-08/scripts/collect_inmet_ana.py` | `22071` | `f0b03601c06ed568fc396957b4a51cbe21ca2fe5318b5e27ad0181d984ae121a` |
| `projects/kw-08/scripts/dbc_decoder.py` | `3112` | `c1e8d40b6434d9b3a58d91147b6c23210aafd2cda63d6f10f28fca1d5f3ee962` |
| `projects/kw-08/scripts/dbc_explode.c` | `5346` | `128c6c7e2a38018ff18524cfe492aed0f86a18581856f3ffcb25f89dd86e6bfa` |
| `projects/kw-08/scripts/run_kw08_1_scientific_consolidation.py` | `70250` | `b785821fcf440def413786122ae1ac085a0abefec46941311f2f9382cc680b45` |
| `projects/kw-08/scripts/run_kw08_2_robustness_validation.py` | `55360` | `cf7fd9d5db3e54afc21230d517c1f0f99f94efe66406ed86d8df4c64976f3dec` |
| `projects/kw-08/scripts/run_kw08_3_strategy_and_modeling.py` | `44524` | `987a2a92e4148496119cc49a0cc50c57693f0ec229d4a8de4c762b2392eb43a4` |
| `projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py` | `32531` | `cc1f665c61701ce0ffa9eb70f1464bd163157e796dbcf36b4b858181972f513c` |
| `projects/kw-08/scripts/run_kw08_5_privacy_hardening.py` | `34389` | `57d1b0189dc34878adbc3a8ab03e658ca799210fe28aab49aefc6cb2bede77f5` |
| `projects/kw-08/tests/test_kw08_integrity.py` | `22917` | `0375148c8caaa9131af15c62330e1fbfc1cea8b4b001207988cff12c083811ac` |

### 3. Schemas de Contratos e Proveniência Geoespacial (`packages/iara-contracts/`, `sources/pd-06/`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `packages/iara-contracts/README.md` | `3832` | `86c6847c62fa0ec9ab625cb963efbbc63eb700e8330b1843f23ccd88da5d5b80` |
| `packages/iara-contracts/schemas/climate.schema.json` | `1344` | `a79b3e35d984889a522b6fb422676f5ca5c5cabfeb27edf6b43f7faa71d34945` |
| `packages/iara-contracts/schemas/envelope.schema.json` | `1347` | `5ab29865937b6d314e13e55b783b503160ed604b20171277cf9a0d4027ea1dc0` |
| `packages/iara-contracts/schemas/evidence.schema.json` | `1263` | `cc9bcf40b5f4551127f942315548a9eb07b2b81de2d769722a51b9e3287d825a` |
| `packages/iara-contracts/schemas/health.schema.json` | `1547` | `1e37a30755704b2d7e3226b2451537b6c9e3f38c32ae8b2c8f48b053a3ce2603` |
| `packages/iara-contracts/schemas/laboratory.schema.json` | `1988` | `08d8348abe6fc43b339e04fea5928ced299def1f6c1d5f80133b6198641ee1f9` |
| `packages/iara-contracts/schemas/overview.schema.json` | `1271` | `c59a0a547a9c04f3b50611b1f3863e1c7027ef5cc2d7868a84f9da19046821ef` |
| `packages/iara-contracts/schemas/quality.schema.json` | `1354` | `0a72e480d4117ad95fd2a3fc641c2f45f9f7b2d8ad5a9467ef1c3836ebfaee79` |
| `packages/iara-contracts/schemas/sanitation.schema.json` | `1374` | `975bf01baef1ac22ad9525ab4ed5a81c2b61c76d99002e02125a700b85e99415` |
| `packages/iara-contracts/schemas/territorial.schema.json` | `1089` | `28ff2dbdc555bd2ed7a2f1142c8e79af6d39357788c21c0d428a8674cce5c9bb` |
| `packages/iara-contracts/schemas/transparency-card.schema.json` | `1719` | `54d310bd31a0be81fe53bfd6ed9316a88f17442bfd016ac775b2afd8ecf7cfe7` |
| `sources/pd-06/ibge_malhas_v3_provenance.json` | `5702` | `507f0adad2ab08c6839db85f460009049152b64c4f1b47dd720b48635b5ffb3c` |
| `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson` | `39669` | `f4cd213e4a077c1ffc077d1a7c5a099bb2abb7f7044dd4f2b2604d67e800139f` |

### 4. Configurações de Build, TypeScript, Python e Git (`.gitignore`, `tsconfig`, `vite`, `pyproject.toml`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `.gitignore` | `1862` | `95424b6ad301f2a3e20d1cd1a42acdc3eaf6597629c72d93728276de3983dd75` |
| `apps/web/tsconfig.json` | `540` | `7670815e7739f54c225be09834e6c3962b611c1a83f09c0a4f36c7995f92aa14` |
| `apps/web/vite.config.ts` | `1060` | `21b2aa866482689b8f7de4347bab8112c91ef255f37d783aa9d20a0dee4cb048` |
| `apps/web/vitest.config.ts` | `247` | `28a75e8aaa949b903322386d79aa217cc2506da1bf0781d0a15e639714bbbe33` |
| `projects/kw-04/pyproject.toml` | `130` | `7cca017b7363d2ffdba385bdbde51aed4c037b39070cf53254d6f1eef8af32f6` |
| `projects/kw-05/pyproject.toml` | `399` | `8029a86fe9d08dbe9604f0ad0aedf4a35d8fe731c9367151498a37591ff9e38e` |
| `projects/kw-07/pyproject.toml` | `338` | `248d8b31e8c18a01e5271491146ed806dbf2225104e861e553882b020363b215` |

### 5. Arquivos de Dependências e Lockfiles (`package*.json`, `uv.lock`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/package-lock.json` | `113992` | `3d620ffd44583e10fd5ad70f43711c8ba1857029f03e51a12b7ab38ce579eed3` |
| `apps/web/package.json` | `829` | `b4710b9dc6f7c8c20c7c3b6022d2799cbf8cbd971b3ee2fef33ca0eae5bbf48f` |
| `projects/kw-04/uv.lock` | `5370` | `92b89f942e030567d4a8f8cc204681e2eccef88b6128f52a58b5370985059eaa` |
| `projects/kw-05/uv.lock` | `160977` | `fa96cc0fa558cd6e321c2a086fc8e5b19af9c3e2153c6efd43cfe02f4e862dc3` |

### 6. Public Release Bundle Aprovado pelo SDC Gate (`apps/web/public/data/`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/public/data/latest-release.json` | `267` | `4a7992eb8f163f4fe1f70697055a2edfba8be1c0d22aeca1479cd5935d698fdd` |
| `apps/web/public/data/v1/2026-12-kw08-6/climate.json` | `29326` | `9bd906dadbe19dac900eaacadbe9f48237c404811d53f81c9fe35999cd19f3d8` |
| `apps/web/public/data/v1/2026-12-kw08-6/evidence.json` | `34787` | `4d291a2d9bb17dfeba548eff631d873ef912653dbedacaa1a0c46424badf326f` |
| `apps/web/public/data/v1/2026-12-kw08-6/health.json` | `110082` | `a788e61e162562b0e4e21fed2c683312293b2ee52322a04f6c20fd4a9146d0cc` |
| `apps/web/public/data/v1/2026-12-kw08-6/laboratory.json` | `146680` | `b8bc4775c7e29d611c50dec8faf19f1f3d117e0725e5e5db0b8959af402e1f55` |
| `apps/web/public/data/v1/2026-12-kw08-6/overview.json` | `46476` | `743b078ad64253489e91fa5a3463b9b944051f1b36d63bf1512329c5bfd39d09` |
| `apps/web/public/data/v1/2026-12-kw08-6/public-manifest.json` | `1551` | `dac0472ae419ed80fcbcb635f0f9c0e20997072c179be39624918b6e33486fb1` |
| `apps/web/public/data/v1/2026-12-kw08-6/quality.json` | `57522` | `dcc60ef7536c2b75f99dba797a3e89baa70690824b46b41b53160747d4749428` |
| `apps/web/public/data/v1/2026-12-kw08-6/rmb-8mun.topojson` | `29839` | `882ce981f20fcc62d0e3ae488f53e2765e0518241cfa3b807f92394a1f1d82e0` |
| `apps/web/public/data/v1/2026-12-kw08-6/sanitation.json` | `85565` | `e0d8e69ba1737f33b97c1980432f33f73fceff88027dd2196ba5f2f3a71c6bf8` |
| `apps/web/public/data/v1/2026-12-kw08-6/sdc-gate-report.json` | `2273` | `72284aaa2cf52143b1b261215862b0175cb75d8a65cf6fae657cfb6341bdf1ca` |
| `apps/web/public/data/v1/2026-12-kw08-6/territorial.json` | `19298` | `94b70302cb7dc8435b644bbb1a71c186c98b95b7831c7d5030fb7c81410b9c27` |

### 7. Build de Produção (`apps/web/dist/index.html` + `assets/*`; `dist/data/*` espelha 1:1 a categoria 6)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/dist/assets/ConsolidatedAlerts-CX64WIHQ.js` | `1078` | `838578155377f798268f6d1388ff38a40964b0338fa233eee4effe6672649ce6` |
| `apps/web/dist/assets/EditorialContrastBox-Bm4zmI8k.js` | `971` | `da4878b5d971293f08c0226b0ebc44aba0853486e383ba45635212c062e714be` |
| `apps/web/dist/assets/KpiCard-BS4-Lcfx.js` | `2749` | `5de508d704cc3d4b3d9b8bb2ea8315240550216f438155fcea843a5199e56e28` |
| `apps/web/dist/assets/M1Overview-D7PJqnPU.js` | `8936` | `565bc45c2f6a8d245d094384accf5a035b2fa9027672c010bbb70886f98b5716` |
| `apps/web/dist/assets/M2Territorial-C-_GqLx2.js` | `14021` | `820587a55d741641a887eae9a54df94fa128340915f91d6be0cb591848977612` |
| `apps/web/dist/assets/M3Health-W7niLliM.js` | `19537` | `093f05dca5fb11753acaaa1a3d5c96b09e3b88090b2a0c254f7fcb76f7f70964` |
| `apps/web/dist/assets/M4Sanitation-9UYw0dZx.js` | `17477` | `8884b085d4041bb20ad100876cf5130cd9b235234c7705afeb89d4ed9fa92df5` |
| `apps/web/dist/assets/M5Climate-YbEpr_KE.js` | `18838` | `021da3f74b45fc5e1f8aba997ad4765ad6951e738c5829c4dc5c0186859d192b` |
| `apps/web/dist/assets/M6ScientificLab-DyoOcr-x.js` | `23643` | `c5eb0e6dae74143d2145b6e51fe5f2e474fa39514765737c2fe7ab308f7ca071` |
| `apps/web/dist/assets/M7DataQuality-BJIz2RFH.js` | `9538` | `216afdff3a42ba34fc3d10927290593ad26c02498d2b451545bcfd2751828971` |
| `apps/web/dist/assets/M8EvidenceMethods-CGmdwMmG.js` | `15278` | `dffa51893479ab412a1734922c33db5c9a247a41c5856a9b6a2db4a4aaf65378` |
| `apps/web/dist/assets/ReturnBreadcrumb-C4GmDW6w.js` | `906` | `4b5aaa3dd628aedb29655f698738da664c38caace3365de2e8dea1f337164703` |
| `apps/web/dist/assets/echarts-core-OmWRh-cM.js` | `594702` | `60c9e555dcc6262f510af3511a85be52dc3435c7d6af16d3b495ab7c27029e79` |
| `apps/web/dist/assets/echarts-map-loh-yJkL.js` | `35253` | `21cdb93b8a450182ddbfb726a26915aacc006dbf6b26c65db46ba4cc24f74720` |
| `apps/web/dist/assets/echartsCore-BnoecVXq.js` | `153` | `96002508d5d2cb7087ada492a71f716f40d345185c3170907dd42845d8c2691a` |
| `apps/web/dist/assets/echartsMapCore-CCB8sWsB.js` | `144` | `1c14b26029848f0fb73b2cab4925e3fa71e7853b38fe19609653a5f0363b7560` |
| `apps/web/dist/assets/index-AFu2TyD6.css` | `9414` | `408130a215737df13ceb1573f5ae2ae6e65cc7006f2e07e3ca48b558663608e1` |
| `apps/web/dist/assets/index-iD1G2lnv.js` | `14819` | `c5116379f18b70101b255fedac2ee37e11f1a7a4e9f25f59db86ffd2d0d4dc65` |
| `apps/web/dist/assets/topojson-DzWSY_RA.js` | `1560` | `32187e3dfdc2ded9444b46e142ff47dbc44cd67c16a9df4ba04255570aa0f334` |
| `apps/web/dist/assets/vendor-react-BG3gtVCA.js` | `164522` | `3a22d91554200ad3eb24eeb3bbb7357093f3dbff6474f822f45eb250ff504156` |
| `apps/web/dist/index.html` | `529` | `a81d0434a29edd89d0bb5c37936d24cac9429f287a23290a7d3fc3fcf1965679` |

### 8. Governança, Auditoria e Protocolos H-01 da Homologação

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `AGENTS.md` | `5212` | `d2165d5c2fba655597749514367afc1b64ca02257338c159a9962605db091ff3` |
| `docs/rubric-v1.md` | `4520` | `ceb6630afef1e29bc92ec19458878d8ae1075d48a6732d65d217b90fe987a425` |
| `evaluations/homologation/checklist-h01.md` | `3431` | `c4e95c6c0edb451577337b0a237e308ef1fe6555c4f334ad4ccb200e0b62bb28` |
| `evaluations/homologation/h-01-execution-report.md` | `12462` | `65f08b843e184abb6144c0700827f6a9d4c28d45e651514528895cb98a906818` |
| `product/audit/pd08-decisions.md` | `4094` | `15a21378b0bc9bd36f667f9c0e2511494dae1fe0ba9a002d6224cb3d72df5e51` |
| `product/homologation/acceptance-criteria.md` | `3319` | `3f5d73a84892a538d545962d702a583dc06fc4a2347f2d7d8ad438ce52f55a84` |
| `product/homologation/assistive-accessibility-matrix.md` | `6818` | `b4e11ac65d3c2b5f039ac027e83980bbd26a002a2c0965248dc7ffbc310287ff` |
| `product/homologation/consent-and-privacy.md` | `3156` | `d146a2afdf48806c139ceaf65ca436813cf290de64e5fc462aea60b49b8d16fd` |
| `product/homologation/homologation-protocol.md` | `5548` | `8a9e05a6ba7da87d3c21a1343152f7d4e4117fc9a4d0a1a165b16eda003e7055` |
| `product/homologation/moderator-guide.md` | `3924` | `012f2afcd19285c612604388a6325422a71936312f88cffc21dff95f03687796` |
| `product/homologation/observation-sheet.md` | `3555` | `d7603a9c7ae3966de9c2a5cdf1959904527e33bb8c61bcf601c5cefd6a86a58d` |
| `product/homologation/participant-profile.md` | `3476` | `1f4054cdf7936381eb5a6bd18385000aa4765bf7581eb73d9ca3b8d782472c33` |
| `product/homologation/publication-security-spec.md` | `5542` | `655f0756fa3a44606fc9aac3e1662ec4522294f6de9c8a8dd155f722857cb960` |
| `product/homologation/severity-and-priority-rubric.md` | `2969` | `23e4ebbfa534b54f3a26e38f014fb91d95bc381ae40bcfef14119c3fb6384ab0` |
| `product/homologation/task-scenarios.md` | `17484` | `2b37f0144490f21a622195a9fd5f82aceefa22d4f0400299c28e6e7724a4fcb3` |

---

## 4. Exclusões Justificadas (Sem Omissão Silenciosa)

| Padrão / Conjunto Excluído | Justificativa Técnica e de Governança |
| :--- | :--- |
| `.git/`, `apps/web/node_modules/`, `projects/*/.venv/`, `**/__pycache__/`, `.pytest_cache/`, `apps/web/tsconfig.tsbuildinfo` | Metadados de controle de versão, caches compilados efêmeros e dependências de terceiros já fixadas por `package-lock.json` e `uv.lock`. |
| `data/kw-08/raw/*.dbc`, `sih_rd_pa_rmb_a00_a09_2025_2026.csv`, `kw08_4_sih_rd_excluded_177_nonresidents.csv`, `kw08_1_sih_2024_in_2025_lag.csv` e dados locais `Option C` | Dados individualizados ou com risco de reidentificação retidos exclusivamente no laboratório local (`.gitignore` / política `Option C`), estritamente proibidos na camada pública `RC-H01`. |
| `data/kw-04/raw/`, `data/kw-08/raw/inmet/inmet_A201_*`, `inmet_A202_*` | Arquivos brutos de ingestão local já cobertos pelos manifestos específicos e testes offline `test_kw04_integrity.py` e `test_kw08_integrity.py`. |
| `data/kw-01..08/processed/*` e `knowledge/kw-01..08/*`, `product/discovery/*`, `product/ux-ui/*`, `product/architecture/*`, `product/audit/*`, `evaluations/kw-*`, `evaluations/pd-*` | Séries processadas e documentação de ondas anteriores/auditoria já protegidas por `test_kw04_integrity.py` e `test_kw08_integrity.py` (congeladas sem mutação em `H-02`). |
| `evaluations/homologation/checklist-h02.md` e `evaluations/homologation/h-02-execution-report.md` | Registros vivos da própria missão `H-02` atualizados durante/ao fim da preparação operacional (não integram o código/bundle congelado da `RC-H01`). |

---

## 5. Procedimento de Verificação Pré e Pós-Sessão (`Bloco 1.7` e `Bloco 5`)

Executar antes do início (`T-15min`) e após o encerramento (`T+15min`) de cada sessão empírica com participante real:

```bash
# 1. Verificar ausencia de staging ou mutacao de codigo/bundle na RC-H01
test -z "$(git diff --cached --stat)" && echo "STAGING_EMPTY=True"
git status --short -- apps/web/src/ apps/web/public/data/ apps/web/dist/ packages/iara-contracts/ projects/kw-07/iara_hub/release/

# 2. Conferir espelho public/data == dist/data, SDC APPROVED, permissoes e hashes contra este manifesto
projects/kw-05/.venv/bin/python - <<'PY'
import hashlib, json, re
from pathlib import Path
manifest_txt = Path('product/homologation/rc-h01-manifest.md').read_text(encoding='utf-8')
pairs = re.findall(r'^\| `([^`]+)` \| `(\d+)` \| `([0-9a-f]{64})` \|$', manifest_txt, re.M)
assert pairs, 'Nenhuma entrada encontrada no manifesto'
for rel, sz_s, expected_sha in pairs:
    fp = Path(rel)
    assert fp.is_file(), f'AUSENTE: {rel}'
    assert fp.stat().st_size == int(sz_s), f'TAMANHO DIVERGENTE: {rel}'
    actual = hashlib.sha256(fp.read_bytes()).hexdigest()
    assert actual == expected_sha, f'SHA-256 DIVERGENTE: {rel}'
pub = {p.relative_to('apps/web/public/data').as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('apps/web/public/data').rglob('*')) if p.is_file()}
dist = {p.relative_to('apps/web/dist/data').as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('apps/web/dist/data').rglob('*')) if p.is_file()}
assert pub == dist, 'DIVERGENCIA public/data vs dist/data'
sdc = json.loads(Path('apps/web/public/data/v1/2026-12-kw08-6/sdc-gate-report.json').read_text())
assert sdc['status'] == 'APPROVED'
print(f'RC-H01_INTEGRITY_VERIFIED=OK ({len(pairs)} manifest files + {len(pub)} mirror files)')
PY
```

### Protocolo de Interrupção Imediata (`Bloco 5`: `STOP-01` a `STOP-05`)
Interromper imediatamente a sessão e colocar a versão em quarentena se ocorrer **qualquer** uma das condições abaixo:
- **`STOP-01` — Divergência de manifesto:** qualquer falha na verificação `SHA-256`, tamanho ou ausência de arquivo listado acima.
- **`STOP-02` — Falha do Portão SDC:** `sdc-gate-report.json` com status diferente de `APPROVED` ou reprovação de barreira `B1`–`B4`.
- **`STOP-03` — Exposição `Option C`:** detecção de arquivo `.dbc`, CSV restrito ou nome nominal em `public/data/`, `dist/` ou rede do navegador.
- **`STOP-04` — Mutação inesperada de dados científicos:** alteração não rastreada em `data/kw-08/processed/`, payloads JSON ou cálculos em `M6`.
- **`STOP-05` — Defeito bloqueante de tarefa essencial:** exceção JS, erro HTTP `4xx/5xx`, tela em branco ou bloqueio que impeça concluir fluxo principal (`T-01`..`T-10`).
