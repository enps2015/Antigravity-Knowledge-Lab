# Manifesto da Versão Final Pública (MVP) — `RC-MVP`

> **Rastreabilidade (`AGENTS.md` §2.5):** Este manifesto registra criptograficamente a versão final aprovada pelo proprietário após o redesign visual e a camada de storytelling em `apps/web/`. O manifesto histórico pré-redesign permanece preservado integralmente em [rc-h01-manifest.md](rc-h01-manifest.md). Nenhuma operação de `git commit`, `git push` ou mutação do bundle científico `2026-12-kw08-6` foi realizada.

## 1. Resumo Criptográfico e Estado de Publicação (`Validado`)

- **Bundle científico:** `release_id = 2026-12-kw08-6` · Portão SDC `APPROVED` (`k >= 5`, `0` arquivos `Option C`).
- **Espelho Bundle x Build:** `apps/web/public/data/` (`12` arquivos) idêntico byte-a-byte a `apps/web/dist/data/` (`12` arquivos).
- **Exclusões documentadas:** `apps/web/node_modules/`, ambientes `.venv/` e diretórios `__pycache__/`.

| Categoria | Arquivos | Bytes Totais | SHA-256 Composto |
| :--- | :---: | :---: | :--- |
| 1. Código-Fonte Frontend e Assets (`apps/web/src/`, `index.html`) | `43` | `524991` | `337226718f44f39e12f498292642a7c40b93208176dcd899c65700dc720cf03b` |
| 2. Public Release Bundle (`apps/web/public/data/`) | `12` | `563666` | `0f06dbb3c03f99cf84b1bc7d92a38599edd080d1f2be0356a3e0c64e5886f5b8` |
| 3. Build de Produção Estático (`apps/web/dist/`, exceto `dist/data` espelhado) | `24` | `1207574` | `9528dd5e6aadf39b91293f74ba1ec5d79a54ac61a7b86d5945a635764685f7fa` |
| 4. Configurações e Lockfiles Frontend (`apps/web/*.json, *.ts`) | `4` | `116421` | `365b2470a9a94d7358f03075ea487382542a39cfa89d4f17df2e664d13b207cd` |
| 5. Contratos, Proveniência IBGE e Pipeline SDC (`packages/`, `sources/pd-06/`, `projects/kw-07/iara_hub/release/`) | `19` | `263177` | `c22e17f7add109a834dfda8c399f7b764529d257539b8559d17a96a39ce1c8d0` |
| **Total inventariado (exceto espelho `dist/data/`)** | **`102`** | **`2675829`** | — |

---

## 2. Inventário Completo Arquivo-a-Arquivo (`SHA-256`)

### 1. Código-Fonte Frontend e Assets (`apps/web/src/`, `index.html`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/index.html` | `432` | `77279a7f51ba957f1ae046462209314c7ef01a77f08bbae8dd34175460003a2b` |
| `apps/web/src/App.tsx` | `4100` | `b6dffead3c1aa6c38c3a3faf9e1036d18a1b84587c43668e59d33ead73fd7757` |
| `apps/web/src/__tests__/app.test.tsx` | `6973` | `f3efa236a9c5ff9e237b23afccc8d472fb4eb87fdb8cee7ad7e5dc47bddadfd3` |
| `apps/web/src/__tests__/storytelling.test.tsx` | `4551` | `b49e5edf315accf0c7b72f5f114d35a959375a31aa4268d9de724e316738d871` |
| `apps/web/src/__tests__/wave5b.test.tsx` | `9585` | `dc3bea5513b72d3dd54c961b8b58f4ed8a603f61b268bc1f7d98c03ce14b6334` |
| `apps/web/src/__tests__/wave5c.test.tsx` | `10210` | `ea068e496be09ac6489a19a8ec9fba72d2dcdaef99308c5e5422d4cd6d2a500e` |
| `apps/web/src/assets/avatar-author.png` | `91756` | `fa435857f3251a7a0ce24bb35500590f3538f6184fe10d7f2a9a6e65df31cf33` |
| `apps/web/src/assets/iara-favicon.svg` | `479` | `3f3bbe030c9879539df16564c90d802a03516e9489ae45446dc00dae92e8dc9e` |
| `apps/web/src/assets/iara-symbol.svg` | `1256` | `1a135ff70068c7fa39424a719d2c4b89ec87bf4d83950d4c80bcf7aca889d465` |
| `apps/web/src/assets/rmb-satellite-ref.jpg` | `101182` | `6726d7618fedbce587e7c42689afeb63d4a5965db5ce98afd4446befe1dee244` |
| `apps/web/src/components/AccessibleChart.tsx` | `3799` | `1caa61c1b2e265c84301ba87bf50451a79df59016b61cefe8d1b0f7f6ec186c4` |
| `apps/web/src/components/ClimateCoverageMap.tsx` | `7542` | `b368085e1506b07d63e8fc5b9648a45f55cf8701637806040a871336280ffbef` |
| `apps/web/src/components/ConsolidatedAlerts.tsx` | `1844` | `23980d20c99b83d87a53588682e8065c4c5238f1f3f48a5c901b927c0581d52b` |
| `apps/web/src/components/EditorialContrastBox.tsx` | `1252` | `4dc99bbc230d54dff73675b49cbb290af382920cebdac930468396af2501ef7c` |
| `apps/web/src/components/GlobalHeader.tsx` | `5464` | `6e78fd74b77b81db91f4d73065eac9f71df86d5cc7082c536b087e31b69cf5d5` |
| `apps/web/src/components/KpiCard.tsx` | `1194` | `9a2e6424f1c04b2bcc38fbf0c6ec49667332a087ccf22dd5388bd041a4c7c8d1` |
| `apps/web/src/components/ModulePlaceholder.tsx` | `2141` | `e3a185b1982e695bb9cff881e9e06384f24efcc6914531c69096f8e5d9e146aa` |
| `apps/web/src/components/ProjectStoryHero.tsx` | `4992` | `4ffa933f392924c69328b63af8c10360b4ec5dab4cfce102d6d918f16466ad10` |
| `apps/web/src/components/ReturnBreadcrumb.tsx` | `1210` | `9bc8dc08b48e1d3408aff37305bce04f97f7a0966a9dda26d17480b40b9390e0` |
| `apps/web/src/components/StateBadge.tsx` | `2311` | `4cf8535e6876940f0ce4dba00364434530a1fcc1b18b6d91040caab3f9c14de3` |
| `apps/web/src/components/StoryTrail.tsx` | `6497` | `9f4f9b06a9984c1c843fe8b261c9b395d81570c36cf6616dd48c213ce034ae70` |
| `apps/web/src/components/TerritorialMap.tsx` | `8157` | `164f9a1b85fa2eab61b98dd35a19cfe4a3f9dca9dcb8648d8719350f6f6801c3` |
| `apps/web/src/components/TerritoryPanorama.tsx` | `10280` | `df837e8a1e579fb3b2b68659e41c7532488f1b025d408351a64a700bb79b3a55` |
| `apps/web/src/components/TransparencyDrawer.tsx` | `4512` | `c70cb14435b4e9a6d3a82ad487e4080c069770999e9f708f0d0c642bdefcd5d6` |
| `apps/web/src/components/echartsCore.ts` | `612` | `7e0b8c90e932d3333b3996ef36f77dfaf5189d7d53971d28ae2a256745f45634` |
| `apps/web/src/components/echartsMapCore.ts` | `2212` | `839c019e037a97652aba835c0b1542e2edad926a1b093505e6eed717bf3cdf71` |
| `apps/web/src/context/AppContext.tsx` | `4718` | `bb5d510e02643770e5f1927714bdce1652fafdcd25147e2d34633af57cb8bae8` |
| `apps/web/src/hooks/useResolvedTheme.ts` | `5809` | `33993a89941ff1566b2595a4f77eda32319481e549cff1682b1df54e8a87d842` |
| `apps/web/src/main.tsx` | `748` | `cf8cb9c018f748c5a16e76a708a7925dfb4e7576a89f7d79a46b9fe8e100b789` |
| `apps/web/src/modules/M1Overview.tsx` | `12989` | `e51eb9916ba218eec9958eee94918335ff351477a7365a119dfc36c3d876bf58` |
| `apps/web/src/modules/M2Territorial.tsx` | `14601` | `da5a0db6be9a6f50055b233cd3d9e88128e1883a727e1cd5e3c34f42351cfecc` |
| `apps/web/src/modules/M3Health.tsx` | `27907` | `5b0bebb70004866886e361df62471276c42a2139f7c569327b8da1591f692a39` |
| `apps/web/src/modules/M4Sanitation.tsx` | `25929` | `54d9fc5df2a87d960a3d866b145811e0198daa886699bfdaa2f8fa6557cc1918` |
| `apps/web/src/modules/M5Climate.tsx` | `21815` | `7c055769dcce212a59f70c9db122c595c9df60741380107540c22bad967b4d22` |
| `apps/web/src/modules/M6ScientificLab.tsx` | `32007` | `6f22da1b32786dba24373b9a61a04f71ceeca9d37cb2dcfa221f71c9f43e1c59` |
| `apps/web/src/modules/M7DataQuality.tsx` | `12414` | `1e07e0c9666df8cfcf046a543470dcea8e56accb5ade171f9cb4db7c54bcb614` |
| `apps/web/src/modules/M8EvidenceMethods.tsx` | `21837` | `9e60fcafff2f2bf9ea87ac4a52854cbcb685c18c418ceae3d24cc79c88e1d3c0` |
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
| `apps/web/dist/assets/EditorialContrastBox-Bm4zmI8k.js` | `971` | `da4878b5d971293f08c0226b0ebc44aba0853486e383ba45635212c062e714be` |
| `apps/web/dist/assets/KpiCard-DOpmWrnO.js` | `2667` | `4fea26d53f66fd7b11679961ea5ce46ea3c4a5d62f3970117493ac97d68545d5` |
| `apps/web/dist/assets/M1Overview-CWWbYmfY.js` | `18613` | `ea4824615322ae687df6178dc61159d48430029a9ea55166f10ff193841e2129` |
| `apps/web/dist/assets/M2Territorial-BU4MCwwp.js` | `14733` | `e433b46dc4e63e37fe2850d8b8144fa14bc9d24663c363561b591e24bb88db71` |
| `apps/web/dist/assets/M3Health-BjtLLj6j.js` | `19564` | `96ac9049be6677bd94c8611449b83775df02eeac4a24c44760e5629f1c292357` |
| `apps/web/dist/assets/M4Sanitation-BT0GcWD5.js` | `17504` | `3237457dd748d86546c28a00123e40ed569db5c72b31e7722bf0695bf70d7e70` |
| `apps/web/dist/assets/M5Climate-5hP2ClT5.js` | `19417` | `adeea5efe3617902b06c89732c0a46816745984006b3ca464ef2fb0f07d8a842` |
| `apps/web/dist/assets/M6ScientificLab-v35rnDrH.js` | `23670` | `f94544ced7579e815a5a5a94121b4a56ce5d9ad7709361b4d0c6cf2e4d3b4ba8` |
| `apps/web/dist/assets/M7DataQuality-D4nAx9rl.js` | `9558` | `6678cda80d6485fdb55f3a72286298e964633667441dc464a6a17b099d4bd3e4` |
| `apps/web/dist/assets/M8EvidenceMethods-DD5gt6ti.js` | `15298` | `e43aa4490861d7ddb45b08eccb67ec3605ace46103d53f8af1c5a849b7a7c4e1` |
| `apps/web/dist/assets/ReturnBreadcrumb-BaJ-Jw3M.js` | `906` | `9e4ed67f815b6aa425d66fc451412393bba72733c8e604187b6d822047d99498` |
| `apps/web/dist/assets/StoryTrail-lCdLvzmp.js` | `6491` | `27e116fa761003e9f55b35e6ebb946704c79db8dcad586c3817fac3f962eaa9f` |
| `apps/web/dist/assets/avatar-author-D9Z8PZzU.png` | `91756` | `fa435857f3251a7a0ce24bb35500590f3538f6184fe10d7f2a9a6e65df31cf33` |
| `apps/web/dist/assets/echarts-core-DtQZiAsS.js` | `619026` | `dfd94f0771dcf375edbb17a2d58e6c1b7ebcd8ff3009446c5213a142661b3055` |
| `apps/web/dist/assets/echarts-map-TRvOv_Sc.js` | `35253` | `4a46f94d3ba14ec8425c3acb249a81979c74a7f099cd2154a5351d0c4af76a9e` |
| `apps/web/dist/assets/echartsMapCore-DtRx_gE2.js` | `990` | `0869dfbd70dae4fade378525c6d171ec3919c63c37a58038334f36b016b7434c` |
| `apps/web/dist/assets/iara-favicon-BcNWw2rH.svg` | `479` | `3f3bbe030c9879539df16564c90d802a03516e9489ae45446dc00dae92e8dc9e` |
| `apps/web/dist/assets/index-CFT890Q1.js` | `18217` | `44974f72b00555c1c5688eee7d5ebb080abd4b9175624c7ebe888fd9b10271b7` |
| `apps/web/dist/assets/index-DwfIUttI.css` | `21660` | `4e49535c6fcdd55ed9b7b3eacb98c62ba4ac1255d4b01f654526b1204248e2cf` |
| `apps/web/dist/assets/rmb-satellite-ref-Z29DrERM.jpg` | `101182` | `6726d7618fedbce587e7c42689afeb63d4a5965db5ce98afd4446befe1dee244` |
| `apps/web/dist/assets/topojson-DzWSY_RA.js` | `1560` | `32187e3dfdc2ded9444b46e142ff47dbc44cd67c16a9df4ba04255570aa0f334` |
| `apps/web/dist/assets/useResolvedTheme-BI-6FXom.js` | `2919` | `effe7f9abfd5dcaa1baa63105e20d657d579f97ff09bb165e0039d6f38b45ac0` |
| `apps/web/dist/assets/vendor-react-BG3gtVCA.js` | `164522` | `3a22d91554200ad3eb24eeb3bbb7357093f3dbff6474f822f45eb250ff504156` |
| `apps/web/dist/index.html` | `618` | `227e463cae713dbb724d9d2090636fcf39bc6fa6f04b3eb02fc24c9d77bcf79e` |

### 4. Configurações e Lockfiles Frontend (`apps/web/*.json, *.ts`)

| Caminho Relativo | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `apps/web/package.json` | `829` | `b4710b9dc6f7c8c20c7c3b6022d2799cbf8cbd971b3ee2fef33ca0eae5bbf48f` |
| `apps/web/package-lock.json` | `113992` | `3d620ffd44583e10fd5ad70f43711c8ba1857029f03e51a12b7ab38ce579eed3` |
| `apps/web/tsconfig.json` | `540` | `7670815e7739f54c225be09834e6c3962b611c1a83f09c0a4f36c7995f92aa14` |
| `apps/web/vite.config.ts` | `1060` | `21b2aa866482689b8f7de4347bab8112c91ef255f37d783aa9d20a0dee4cb048` |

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
| `sources/pd-06/ibge_malhas_v3_provenance.json` | `5702` | `507f0adad2ab08c6839db85f460009049152b64c4f1b47dd720b48635b5ffb3c` |
| `sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson` | `39669` | `f4cd213e4a077c1ffc077d1a7c5a099bb2abb7f7044dd4f2b2604d67e800139f` |
| `projects/kw-07/iara_hub/release/__init__.py` | `467` | `809a174a5ebc856709f1e07fadb30cc71a5ab338f39f3aca4b0872a2ac1ed5e5` |
| `projects/kw-07/iara_hub/release/bundle_builder.py` | `136886` | `ceb5e8692c70f2231217126011d0e8c7e6320bf2b6207fbcb93fad681b96b4c0` |
| `projects/kw-07/iara_hub/release/contracts.py` | `26115` | `d8c6da0994b637d6bea7413df0b97f7c737035f015a45e5972e3427b521d9759` |
| `projects/kw-07/iara_hub/release/fetch_ibge_geometry.py` | `7454` | `1fc9407a98c105bf3b9771cf0c2a956c4ed87ddea1c71ed5ab3d8f03da1e54de` |
| `projects/kw-07/iara_hub/release/sdc_gate.py` | `13365` | `4b67773b858d435c74a3ed3bd1522e924e12d87efa0dcab6fc7de24b4960aea9` |
| `projects/kw-07/tests/test_pd05_sdc_gate_and_bundle.py` | `15391` | `a838079e350127ce62a25180ec050657b71a65e123fd0a203ff51fdb83345084` |
