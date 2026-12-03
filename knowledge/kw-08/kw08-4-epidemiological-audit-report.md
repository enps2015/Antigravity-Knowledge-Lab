# Relatório KW-08.4 — Reconciliação SIH-RD e Auditoria Epidemiológica

> **Governança e Rigor Epistêmico:** Elaborado segundo [AGENTS.md](../../AGENTS.md), preservando integralmente os dados brutos (`.dbc`) e os derivados históricos de KW-04, KW-05 e KW-08.1–KW-08.3. Unidade hospitalar mantida estritamente como **AIH (autorização/registro de internação)**, nunca como pessoas únicas ou incidência populacional.

---

## 1. Ponte de Reconciliação SIH-RD: `2.425` vs `2.248` (`177` Registros) (Bloco 1)

Ponte pública (SDC): [kw08_5_sih_rd_reconciliation_bridge_public.csv](../../data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv) (`kw08_4_sih_rd_reconciliation_bridge.csv` e `kw08_4_sih_rd_excluded_177_nonresidents.csv` mantidos apenas localmente sob Option C)

| Etapa / Universo Analisado | Filtro Aplicado (`RDPA2501..2609.dbc`) | Contagem (`n` AIHs) | Delta / Balanço | Explicação Documentada |
| :--- | :--- | :---: | :---: | :--- |
| **1. Tabela `interim` KW-08** (`data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv`, local sob Option C) | `(MUNIC_RES in RMB OU MUNIC_MOV in RMB) E (DIAG_PRINC ou DIAG_SEC in A00–A09)` | **`2.425`** | Base | Inclui residentes da RMB atendidos fora da RMB e residentes de fora da RMB atendidos em hospitais da RMB. |
| **2. Diagnóstico secundário apenas** | `DIAG_PRINC` não `A00–A09` e `DIAGSEC*` em `A00–A09` | **`0`** | `0` | Todos os `2.425` registros têm `DIAG_PRINC` em `A00–A09` (apenas `1` acumula também secundário `A0x`). |
| **3. Duplicidades ou exclusões por `DT_INTER`** | Reconciliação direta nos `21` `.dbc` por `ANO_CMPT` | **`0`** | `0` | Nenhuma duplicidade nem corte por data de internação aplicado na caracterização. |
| **4. Excluídos na caracterização de residentes (KW-08.3)** | `MUNIC_RES NOT in RMB` **E** `MUNIC_MOV in RMB` | **`177`** | **`-177`** | **Origem exata dos 177:** internações de moradores de fora da RMB atendidos em hospitais de Belém (`118`), Castanhal (`44`), Barcarena (`6`) e Marituba + Ananindeua (`9`, reagrupado por SDC `k >= 5`), sendo `84` em `2025` e `93` em `2026*`. |
| **5. Universo caracterizado na KW-08.3** | `MUNIC_RES in RMB` **E** `DIAG_PRINC A00–A09` | **`2.248`** | `2.425 - 177` | Soma **`1.318`** (`CMPT 2025`, 12m) + **`930`** (`CMPT 2026*`, 9m parciais) = `2.204` em hospitais da RMB + `44` em hospitais do Pará fora da RMB. |

- **Conferência de identidades matemáticas verificadas:**
  - `2.204` (res RMB + mov RMB) `+ 44` (res RMB + mov PA fora RMB) `+ 177` (res fora RMB + mov RMB) `== 2.425`.
  - `2.204 + 177 == 2.381` (`1.378` AIHs em hospitais RMB em `2025` + `1.003` em `2026*`).
  - **Adequação da unidade:** a `AIH` é unidade adequada para caracterização assistencial e faturamento hospitalar (`MUNIC_MOV` e `MUNIC_RES`), mas **inadequada** para estimar incidência ou número de pacientes distintos devido a possíveis reinternações sem vínculo nominal público.

---

## 2. Auditoria Independente da Caracterização Epidemiológica (Bloco 2)

Arquivo público de auditoria (controle de divulgação `k >= 5`): [kw08_5_epi_audit_check_public.csv](../../data/kw-08/processed/kw08_5_epi_audit_check_public.csv) (detalhe completo com células `< 5` em `data/kw-08/processed/kw08_4_epi_audit_check.csv`, mantido apenas localmente sob Option C)

- **Recomputação independente direta dos `21` arquivos `.dbc`:** todas as **`36` verificações** cruzadas contra `kw08_3_sih_epi_characterization.csv` e `kw08_3_sih_cid10_subgroups.csv` (faixa etária, sexo, caráter de atendimento, óbitos e subgrupos CID-10 para `2025` e `2026*`) fecharam com **`delta = 0`** (`100% CONFERIDO_EXATO`); na versão pública (`30` linhas), as mesmas identidades permanecem preservadas sob supressão/reagrupamento de células `< 5`.
- **Dados ausentes, ignorados e zeros operacionais:**
  - Zero valores ignorados para idade (`COD_IDADE`/`IDADE`) e sexo (`1=Masculino`, `3=Feminino`) nos `2.248` registros.
  - Permanência `DIAS_PERM == 0` observada em `46` AIHs de `2025` (`3,49%`) e `59` AIHs de `2026*` (`6,34%`) — representa altas/óbitos/transferências com permanência `< 24h` válidas no SIH, não dado ausente.
- **Revisões conceituais e semânticas obrigatórias:**
  1. **Mortalidade em AIH vs letalidade epidemiológica:** os `23` óbitos em `2025` (`1,75%` de `1.318`) e `15` em `2026*` (`1,61%` de `930`) medem a **proporção de óbitos intra-hospitalares entre AIHs aprovadas**, não a taxa de letalidade populacional da doença (que exigiria seguimento completo de casos leves/ambulatoriais e óbitos domiciliares via SIM).
  2. **Valor financeiro SIH vs custo econômico total:** os montantes aprovados (`R\$ 834.005,26` em `2025` e `R\$ 684.177,97` em `2026*`) correspondem exclusivamente ao **repasse federal faturado na tabela SUS/SIH (`VAL_TOT = VAL_SH + VAL_SP`)**, não refletindo custo econômico completo (que inclui contrapartidas estaduais/municipais, atenção básica, pronto-atendimento não internado e perdas produtivas).
  3. **Interpretação das categorias CID-10 (`A00–A09`):** `A09` (`80,65%` em `2025`; `76,77%` em `2026*`) é diagnóstico sindrômico inespecífico sem confirmação laboratorial no SIH-RD; subgrupos raros (`A00`, `A01`, `A02`, `A05`, `A06`, com `< 5` AIHs individuais em pelo menos um período, reagrupados na divulgação pública como `Outros A00–A07`: `12` AIHs em `2025`, `13` em `2026*`) expressam codificação assistencial e exigem verificação em sistemas de vigilância epidemiológica (`SINAN`) antes de afirmação clínica definitiva.
