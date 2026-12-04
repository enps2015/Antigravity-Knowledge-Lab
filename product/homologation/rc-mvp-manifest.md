# Manifesto da Versão Final Pública (MVP) — `RC-MVP`

> **Rastreabilidade (`AGENTS.md` §2.5):** Este manifesto registra criptograficamente a versão final pública consolidada na `RELEASE-01` (após polimento completo de acentuação em `apps/web/` mantendo intacto o bundle científico `2026-12-kw08-6`). O manifesto histórico pré-redesign permanece preservado integralmente em [rc-h01-manifest.md](rc-h01-manifest.md).

## 1. Resumo Criptográfico e Estado de Publicação (`Validado`)

- **Bundle científico:** `release_id = 2026-12-kw08-6` · Portão SDC `APPROVED` (`k >= 5`, `0` arquivos `Option C`).
- **Espelho Bundle x Build:** `apps/web/public/data/` (`12` arquivos) idêntico byte-a-byte a `apps/web/dist/data/` (`12` arquivos).
- **Exclusões documentadas:** `apps/web/node_modules/`, `*.tsbuildinfo`, ambientes `.venv/`, diretórios `__pycache__/` e `apps/web/dist/` (não versionado no Git para reconstrução limpa a partir do código-fonte).

| Categoria | Arquivos | Bytes Totais | SHA-256 Composto |
| :--- | :---: | :---: | :--- |
| 1. Código-Fonte Frontend e Assets (`apps/web/src/`, `index.html`) | `43` | `526095` | `5f730dfece66aaf847cc175667965b8c0d19da5410732e53961f57015c52cb8a` |
| 2. Public Release Bundle (`apps/web/public/data/`) | `12` | `563666` | `0f06dbb3c03f99cf84b1bc7d92a38599edd080d1f2be0356a3e0c64e5886f5b8` |
| 3. Build de Produção Estático (`apps/web/dist/`, exceto `dist/data` espelhado) | `24` | `1208553` | `1394a594e1359778906dd0f4c64f2ee5f42a2c593b47968aebd8ebbf71ac7e95` |
| 4. Configurações e Lockfiles Frontend (`apps/web/*.json, *.ts`) | `5` | `116668` | `a007a3bcc63e788273cf3669ceadc0b7b6f28425c830a1a7f0789063d019bf73` |
| 5. Contratos, Proveniência IBGE e Pipeline SDC (`packages/`, `sources/pd-06/`, `projects/kw-07/iara_hub/release/`) | `19` | `263177` | `f5bdeb701b93246e73e8094df6c6d6b1b425f8010afef7c62e74f5f515e28f1f` |
| **Total inventariado (exceto espelho `dist/data/`)** | **`103`** | **`2678159`** | — |

---

## 2. Inventário Completo Arquivo-a-Arquivo (`SHA-256`)

### 1. Código-Fonte Frontend e Assets (`apps/web/src/`, `index.html`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/index.html` | `432` | `77279a7f51ba957f1ae046462209314c7ef01a77f08bbae8dd34175460003a2b` |
| `apps/web/src/App.tsx` | `4102` | `02ce44b63f921ae6685368122ba2f2c6651e07fe7ca3dbff134515f4ece09c8c` |
| `apps/web/src/__tests__/app.test.tsx` | `6994` | `31f3ae51df1c679368b64d565d21843220ce2c711d0e6f8282af654a8abd8dfd` |
| `apps/web/src/__tests__/storytelling.test.tsx` | `4551` | `b49e5edf315accf0c7b72f5f114d35a959375a31aa4268d9de724e316738d871` |
| `apps/web/src/__tests__/wave5b.test.tsx` | `9623` | `2d9c682ac232d6627cc6a45421fa944a2ce5d15dce18095425cfd62cbac36bcd` |
| `apps/web/src/__tests__/wave5c.test.tsx` | `10262` | `04b7e3aff937521e0f1002f57497cb8d57efb9c0bd597a9726760846c3cf00c0` |
| `apps/web/src/assets/avatar-author.png` | `91756` | `fa435857f3251a7a0ce24bb35500590f3538f6184fe10d7f2a9a6e65df31cf33` |
| `apps/web/src/assets/iara-favicon.svg` | `479` | `3f3bbe030c9879539df16564c90d802a03516e9489ae45446dc00dae92e8dc9e` |
| `apps/web/src/assets/iara-symbol.svg` | `1256` | `1a135ff70068c7fa39424a719d2c4b89ec87bf4d83950d4c80bcf7aca889d465` |
| `apps/web/src/assets/rmb-satellite-ref.jpg` | `101182` | `6726d7618fedbce587e7c42689afeb63d4a5965db5ce98afd4446befe1dee244` |
| `apps/web/src/components/AccessibleChart.tsx` | `3801` | `f610b7b36d61b59433aae66325478d407dad682f368561fb0383c207b51416a5` |
| `apps/web/src/components/ClimateCoverageMap.tsx` | `7573` | `7b257d3c421071b060c294a4225eb7e7e09fc637d179a5e8fba3d08fba90862d` |
| `apps/web/src/components/ConsolidatedAlerts.tsx` | `1846` | `ce86eeaa0315bc510444a16662b91a53adf2fd59beea48e5e9aeccf414357121` |
| `apps/web/src/components/EditorialContrastBox.tsx` | `1256` | `3b9ad969a01f4403389508869fcde59454c0d3cdbccfcc2265b9a7a825e57e96` |
| `apps/web/src/components/GlobalHeader.tsx` | `5477` | `262652d53a984e1122ee25bf8397934df3b672b8478170a6773d5c83d310fcaf` |
| `apps/web/src/components/KpiCard.tsx` | `1196` | `2458418ad1a0b957649b0c1fd228cc6dbd9e0f69bb46aae0d1fdc9e83ec57a8c` |
| `apps/web/src/components/ModulePlaceholder.tsx` | `2152` | `25a670c317480d632aec78e9bdcdfe09812e15e7e8f00fc5a69ab2f03a34987e` |
| `apps/web/src/components/ProjectStoryHero.tsx` | `4992` | `4ffa933f392924c69328b63af8c10360b4ec5dab4cfce102d6d918f16466ad10` |
| `apps/web/src/components/ReturnBreadcrumb.tsx` | `1219` | `332392324ffbe61639e6dca92f14fde819c2b101398816a66b06f7e476904492` |
| `apps/web/src/components/StateBadge.tsx` | `2318` | `0c6af9af510e566b79cf7dadca39792fc23d67971634fe7aeb6946c747186af2` |
| `apps/web/src/components/StoryTrail.tsx` | `6497` | `9f4f9b06a9984c1c843fe8b261c9b395d81570c36cf6616dd48c213ce034ae70` |
| `apps/web/src/components/TerritorialMap.tsx` | `8173` | `26a48183f278a7a2734699d8c86107d3b172d2a2a794e57e006255710a2bf890` |
| `apps/web/src/components/TerritoryPanorama.tsx` | `10282` | `a8ae4578c85ce84acec89cf2ed944136bfea2b72ea3ff6371ee525526081a0d8` |
| `apps/web/src/components/TransparencyDrawer.tsx` | `4532` | `f473c736bf1154b0e5449e560e0e617de81cf69bc3c465e3de5cc41231cdd1ae` |
| `apps/web/src/components/echartsCore.ts` | `612` | `7e0b8c90e932d3333b3996ef36f77dfaf5189d7d53971d28ae2a256745f45634` |
| `apps/web/src/components/echartsMapCore.ts` | `2212` | `839c019e037a97652aba835c0b1542e2edad926a1b093505e6eed717bf3cdf71` |
| `apps/web/src/context/AppContext.tsx` | `4721` | `c281c22522b447021370a0139cb9c2902d39df1c2f4ea34fc95f09c0a151ad91` |
| `apps/web/src/hooks/useResolvedTheme.ts` | `5809` | `33993a89941ff1566b2595a4f77eda32319481e549cff1682b1df54e8a87d842` |
| `apps/web/src/main.tsx` | `748` | `cf8cb9c018f748c5a16e76a708a7925dfb4e7576a89f7d79a46b9fe8e100b789` |
| `apps/web/src/modules/M1Overview.tsx` | `13075` | `48c5fbaea7f43af88d0c5181a8f7b273d0f87320f62230402b82406c0777e647` |
| `apps/web/src/modules/M2Territorial.tsx` | `14653` | `90d69e01477470294edb37d97bfd1f7d1cb0c54acb78949d6b8b673fb30cce6f` |
| `apps/web/src/modules/M3Health.tsx` | `28033` | `03e10b3a385d13a601c58019869cad78c93ceb31c4cdd69eb661332ce105d8c4` |
| `apps/web/src/modules/M4Sanitation.tsx` | `26024` | `60a576109181d539d9f464efb9bd9e132a2327a82e46422ece860368d2e7310c` |
| `apps/web/src/modules/M5Climate.tsx` | `21935` | `b80e5db9918230f5ed82a24fae4afb4abea0819dbf7046a9a9e5d640f2060263` |
| `apps/web/src/modules/M6ScientificLab.tsx` | `32205` | `ad4db3873337f8a9a98991b117e24293311dcd40d8563d37265c933a6e9eeeb4` |
| `apps/web/src/modules/M7DataQuality.tsx` | `12472` | `b8867329058db07feb3d11d43bf42ed4d5aa45267ca69924e9ad0d598f77124c` |
| `apps/web/src/modules/M8EvidenceMethods.tsx` | `21971` | `756ad040b1702abd9ddeff23d027d8e0f2cd6b79fda9023e06df3d7c0ede974f` |
| `apps/web/src/services/bundleClient.ts` | `2983` | `1672cde950b073891417c6217fc3ce4ff76bffa9c54d96555527a558b4ccf5be` |
| `apps/web/src/styles/global.css` | `21916` | `5df5d298dc4bb68f472fe33801eb9079ac2afbdc1724ce952816f6319bd969c3` |
| `apps/web/src/styles/tokens.css` | `4485` | `d39c518e8c710147c6b8f28cd201eb563a5d667640e4a6bc1f67a3abc84ed9e1` |
| `apps/web/src/test/setup.ts` | `43` | `9b328c4843431fa76d8de00008fc159e95f99a840211085ff3b8f25e53d14409` |
| `apps/web/src/types/contracts.ts` | `20125` | `3f08ce9b3beeaef70cf5b0bcd304e4d86ef540fe7d3719b26614a2352efbd9e3` |
| `apps/web/src/vite-env.d.ts` | `122` | `99890266270c0f11c4c33743867c9e587f552e01cb42f414a0d7a8d679369c20` |

### 2. Public Release Bundle (`apps/web/public/data/`)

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

### 3. Build de Produção Estático (`apps/web/dist/`, exceto `dist/data` espelhado)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/dist/assets/EditorialContrastBox-DeMyfe_C.js` | `975` | `343e7e6a1fece33ff1eb7f40826f29e44d65650664f94221f68ce431dbba1595` |
| `apps/web/dist/assets/KpiCard-JimGr2os.js` | `2671` | `67cac165940077b080ac4824273b26a5e2e7026cd897612369355d59690b7d68` |
| `apps/web/dist/assets/M1Overview-CfCEqYWu.js` | `18701` | `6cdd4753e2c76fdee5ac12af6d8b64f6b103e42fec7f40ecd6f08a78278d64bb` |
| `apps/web/dist/assets/M2Territorial-BDjzr3zg.js` | `14801` | `3d2c5573fc1acbd1d739c244c6b431897dc253e1c968dad9f1e12f6e8605676a` |
| `apps/web/dist/assets/M3Health-CmTKHkkA.js` | `19689` | `094f50f2d1a3cb074925f466fae21c14e1207be7fe554201496a02f51afb1372` |
| `apps/web/dist/assets/M4Sanitation-Iyiss6KI.js` | `17603` | `9beeb9352f22cf5496d009c3ece9db8280865f99135310bd600df33ec1b617ad` |
| `apps/web/dist/assets/M5Climate-DD1Za4rL.js` | `19568` | `59ca73cc50443b087d5cca9b86dca0054fc08978fecebeb65aafed5247ab8304` |
| `apps/web/dist/assets/M6ScientificLab-QG5mWPLH.js` | `23867` | `0a64e14ddc5c534f5c7e911672c133f3aa3be65b79d0fd5a56a82af483397cd0` |
| `apps/web/dist/assets/M7DataQuality-CMYwPpL0.js` | `9616` | `e235fd04132e777daee1782a8e718347bfb545d47980ddddbe4c1397795a09b5` |
| `apps/web/dist/assets/M8EvidenceMethods-CFYIdnOP.js` | `15427` | `2cae568c1c563e8d807ae5e9b7b048db38ee5684a78f9c0c169dd0dbdc615ff8` |
| `apps/web/dist/assets/ReturnBreadcrumb-DNmVkz4I.js` | `915` | `aada5f6cf3ea8c88015a76d79283850cacbd41db91fa7b41e09231c32e91d81a` |
| `apps/web/dist/assets/StoryTrail-7521sCiO.js` | `6493` | `f017150bcbb048be8b9424a1da24889a4e2ae4139a0fa5eca6cf43358460e85e` |
| `apps/web/dist/assets/avatar-author-D9Z8PZzU.png` | `91756` | `fa435857f3251a7a0ce24bb35500590f3538f6184fe10d7f2a9a6e65df31cf33` |
| `apps/web/dist/assets/echarts-core-DtQZiAsS.js` | `619026` | `dfd94f0771dcf375edbb17a2d58e6c1b7ebcd8ff3009446c5213a142661b3055` |
| `apps/web/dist/assets/echarts-map-TRvOv_Sc.js` | `35253` | `4a46f94d3ba14ec8425c3acb249a81979c74a7f099cd2154a5351d0c4af76a9e` |
| `apps/web/dist/assets/echartsMapCore-DtRx_gE2.js` | `990` | `0869dfbd70dae4fade378525c6d171ec3919c63c37a58038334f36b016b7434c` |
| `apps/web/dist/assets/iara-favicon-BcNWw2rH.svg` | `479` | `3f3bbe030c9879539df16564c90d802a03516e9489ae45446dc00dae92e8dc9e` |
| `apps/web/dist/assets/index-CVCxXAXr.js` | `18262` | `d666918d6856ce0f03c21bbaa9144188a7a68150add686422784114fe65fa2fb` |
| `apps/web/dist/assets/index-DwfIUttI.css` | `21660` | `4e49535c6fcdd55ed9b7b3eacb98c62ba4ac1255d4b01f654526b1204248e2cf` |
| `apps/web/dist/assets/rmb-satellite-ref-Z29DrERM.jpg` | `101182` | `6726d7618fedbce587e7c42689afeb63d4a5965db5ce98afd4446befe1dee244` |
| `apps/web/dist/assets/topojson-DzWSY_RA.js` | `1560` | `32187e3dfdc2ded9444b46e142ff47dbc44cd67c16a9df4ba04255570aa0f334` |
| `apps/web/dist/assets/useResolvedTheme-BI-6FXom.js` | `2919` | `effe7f9abfd5dcaa1baa63105e20d657d579f97ff09bb165e0039d6f38b45ac0` |
| `apps/web/dist/assets/vendor-react-BG3gtVCA.js` | `164522` | `3a22d91554200ad3eb24eeb3bbb7357093f3dbff6474f822f45eb250ff504156` |
| `apps/web/dist/index.html` | `618` | `0772fed852027e8900d541977aa1bc8ea1dabb3b1fba7ee3cb87f00f39b0aa31` |

### 4. Configurações e Lockfiles Frontend (`apps/web/*.json, *.ts`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/package-lock.json` | `113992` | `3d620ffd44583e10fd5ad70f43711c8ba1857029f03e51a12b7ab38ce579eed3` |
| `apps/web/package.json` | `829` | `b4710b9dc6f7c8c20c7c3b6022d2799cbf8cbd971b3ee2fef33ca0eae5bbf48f` |
| `apps/web/tsconfig.json` | `540` | `7670815e7739f54c225be09834e6c3962b611c1a83f09c0a4f36c7995f92aa14` |
| `apps/web/vite.config.ts` | `1060` | `21b2aa866482689b8f7de4347bab8112c91ef255f37d783aa9d20a0dee4cb048` |
| `apps/web/vitest.config.ts` | `247` | `28a75e8aaa949b903322386d79aa217cc2506da1bf0781d0a15e639714bbbe33` |

### 5. Contratos, Proveniência IBGE e Pipeline SDC (`packages/`, `sources/pd-06/`, `projects/kw-07/iara_hub/release/`)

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
| `projects/kw-07/iara_hub/release/__init__.py` | `467` | `809a174a5ebc856709f1e07fadb30cc71a5ab338f39f3aca4b0872a2ac1ed5e5` |
| `projects/kw-07/iara_hub/release/bundle_builder.py` | `136886` | `ceb5e8692c70f2231217126011d0e8c7e6320bf2b6207fbcb93fad681b96b4c0` |
| `projects/kw-07/iara_hub/release/contracts.py` | `26115` | `d8c6da0994b637d6bea7413df0b97f7c737035f015a45e5972e3427b521d9759` |
| `projects/kw-07/iara_hub/release/fetch_ibge_geometry.py` | `7454` | `1fc9407a98c105bf3b9771cf0c2a956c4ed87ddea1c71ed5ab3d8f03da1e54de` |
| `projects/kw-07/iara_hub/release/sdc_gate.py` | `13365` | `4b67773b858d435c74a3ed3bd1522e924e12d87efa0dcab6fc7de24b4960aea9` |
| `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` | `15391` | `a838079e350127ce62a25180ec050657b71a65e123fd0a203ff51fdb83345084` |
| `sources/pd-06/ibge_malhas_v3_provenance.json` | `5702` | `507f0adad2ab08c6839db85f460009049152b64c4f1b47dd720b48635b5ffb3c` |
| `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson` | `39669` | `f4cd213e4a077c1ffc077d1a7c5a099bb2abb7f7044dd4f2b2604d67e800139f` |
