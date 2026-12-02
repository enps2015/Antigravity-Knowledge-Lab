#!/usr/bin/env python3
"""Construtor deterministico do Painel Gold IARA (8x9 e 7x9) e serie mensal de Belem (KW-05).

Le exclusivamente snapshots auditados de data/kw-04/raw/ e data/kw-05/raw/.
Nao interpola 2023 silenciosamente, nao concatena IN056 com IES0001 e nao extrapola INMET.
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
RAW04 = ROOT / "data" / "kw-04" / "raw"
RAW05 = ROOT / "data" / "kw-05" / "raw"
PROC05 = ROOT / "data" / "kw-05" / "processed"

RMB_META = [
    {"cod7": "1501402", "cod6": "150140", "nome": "Belém", "inicio": 1995, "hist7": True, "inmet": "A201"},
    {"cod7": "1500800", "cod6": "150080", "nome": "Ananindeua", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1504422", "cod6": "150442", "nome": "Marituba", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1501501", "cod6": "150150", "nome": "Benevides", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1506351", "cod6": "150635", "nome": "Santa Bárbara do Pará", "inicio": 2010, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1506500", "cod6": "150650", "nome": "Santa Izabel do Pará", "inicio": 2010, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1502400", "cod6": "150240", "nome": "Castanhal", "inicio": 2011, "hist7": True, "inmet": "A202"},
    {"cod7": "1501303", "cod6": "150130", "nome": "Barcarena", "inicio": 2023, "hist7": False, "inmet": "Nenhuma"},
]

PT_MONTHS = {
    "Jan": 1, "Fev": 2, "Mar": 3, "Abr": 4, "Mai": 5, "Jun": 6,
    "Jul": 7, "Ago": 8, "Set": 9, "Out": 10, "Nov": 11, "Dez": 12,
}


def parse_pt_int(s: str) -> int:
    v = s.strip().strip('"')
    return 0 if v in ("-", "", "...") else int(v.replace(".", ""))


def parse_pt_float(s: str) -> float | None:
    v = s.strip().strip('"')
    if v in ("-", "", "..."):
        return None
    return float(v.replace(".", "").replace(",", ".")) if "," in v else float(v)


def to_clean_float(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if s in ("", "-", "...") or s.startswith("Não Calc") or s.startswith("Nao Calc"):
        return None
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def load_tabnet_int(path: Path) -> dict[str, dict[str, int]]:
    rows = [r for r in csv.reader(path.read_text(encoding="utf-8").splitlines(), delimiter=";", quotechar='"') if r]
    hdr = rows[0][1:]
    return {
        r[0].split(" ", 1)[0]: {hdr[i]: parse_pt_int(r[i + 1]) for i in range(len(hdr))}
        for r in rows[1:]
        if not r[0].strip().lower().startswith("total")
    }


def load_ans_csv(path: Path) -> dict[str, dict[int, float | None]]:
    rows = [r for r in csv.reader(path.read_text(encoding="utf-8").splitlines(), delimiter=";", quotechar='"') if r]
    hdr = rows[0][1:]
    out: dict[str, dict[int, float | None]] = {}
    for r in rows[1:]:
        if r[0].strip().lower().startswith("total"):
            continue
        c6 = r[0].split(" ", 1)[0]
        out[c6] = {}
        for i, col in enumerate(hdr):
            if "/" in col:
                yr = int(col.split("/")[1])
                out[c6][yr] = parse_pt_float(r[i + 1])
    return out


def compute_inmet_annual_clean() -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for st in ("A201", "A202"):
        for yr in range(2017, 2026):
            p = RAW04 / f"inmet_{st}_{yr}.csv"
            if not p.exists():
                continue
            lines = p.read_bytes().decode("iso-8859-1").splitlines()
            header = lines[8].split(";")
            data_lines = lines[9:]
            idx_p = next(i for i, h in enumerate(header) if "PRECIPITA" in h.upper())
            idx_t = next(i for i, h in enumerate(header) if "BULBO SECO" in h.upper())
            is_leap = yr % 4 == 0 and (yr % 100 != 0 or yr % 400 == 0)
            exp_h = 8784 if is_leap else 8760
            p_vals: list[float] = []
            t_clean: list[float] = []
            n_lt15 = 0
            for ln in data_lines:
                cols = ln.split(";")
                if len(cols) <= max(idx_p, idx_t):
                    continue
                sp, sv = cols[idx_p].strip(), cols[idx_t].strip()
                if sp not in ("", "-9999") and not sp.startswith("-9999"):
                    p_vals.append(float(sp.replace(",", ".")))
                if sv not in ("", "-9999") and not sv.startswith("-9999"):
                    tv = float(sv.replace(",", "."))
                    if tv < 15.0:
                        n_lt15 += 1
                    else:
                        t_clean.append(tv)
            pct = round(100.0 * len(p_vals) / exp_h, 2)
            valid_80 = pct >= 80.0
            out[(st, yr)] = {
                "completude_pct": pct,
                "valid_80": valid_80,
                "anomalias_lt15c": n_lt15,
                "precip_mm": round(sum(p_vals), 1) if valid_80 and p_vals else None,
                "temp_media_c_limpa": round(statistics.mean(t_clean), 3) if valid_80 and t_clean else None,
            }
    return out


def compute_belem_a201_monthly() -> dict[str, dict[str, Any]]:
    import calendar
    monthly: dict[str, dict[str, Any]] = {}
    for yr in range(2021, 2026):
        p = RAW04 / f"inmet_A201_{yr}.csv"
        if not p.exists():
            continue
        lines = p.read_bytes().decode("iso-8859-1").splitlines()
        header = lines[8].split(";")
        idx_p = next(i for i, h in enumerate(header) if "PRECIPITA" in h.upper())
        idx_t = next(i for i, h in enumerate(header) if "BULBO SECO" in h.upper())
        buckets: dict[int, dict[str, Any]] = {m: {"p": [], "t": [], "anoms": 0} for m in range(1, 13)}
        for ln in lines[9:]:
            cols = ln.split(";")
            if len(cols) <= max(idx_p, idx_t):
                continue
            dt = cols[0].strip().replace("-", "/")
            mon = int(dt.split("/")[1])
            sp, sv = cols[idx_p].strip(), cols[idx_t].strip()
            if sp not in ("", "-9999") and not sp.startswith("-9999"):
                buckets[mon]["p"].append(float(sp.replace(",", ".")))
            if sv not in ("", "-9999") and not sv.startswith("-9999"):
                tv = float(sv.replace(",", "."))
                if tv < 15.0:
                    buckets[mon]["anoms"] += 1
                else:
                    buckets[mon]["t"].append(tv)
        for mon in range(1, 13):
            exp_h = calendar.monthrange(yr, mon)[1] * 24
            pv = buckets[mon]["p"]
            tv = buckets[mon]["t"]
            comp = round(100.0 * len(pv) / exp_h, 2)
            ym = f"{yr}-{mon:02d}"
            valid = comp >= 80.0
            monthly[ym] = {
                "completude_pct": comp,
                "valido_80pct": valid,
                "precip_total_mm": round(sum(pv), 1) if valid else None,
                "temp_media_c_limpa": round(statistics.mean(tv), 3) if valid and tv else None,
                "dias_chuva_ge10mm": None,
            }
    return monthly


def build() -> None:
    PROC05.mkdir(parents=True, exist_ok=True)
    assert not (ROOT / "data" / "iara" / "iara_municipios_rmb.csv").exists()

    # 1. IBGE Demography + Socioeconomic Censo 2022
    s6579 = json.loads((RAW04 / "ibge_sidra_6579_pop_est_rmb.json").read_text(encoding="utf-8"))
    pop_est = {s["localidade"]["id"]: {k: int(v) for k, v in s["serie"].items() if v not in ("-", "...")} for s in s6579[0]["resultados"][0]["series"]}
    s4714 = json.loads((RAW04 / "ibge_sidra_4714_censo2022_pop_area_rmb.json").read_text(encoding="utf-8"))
    pop_c22 = {s["localidade"]["id"]: int(s["serie"]["2022"]) for s in s4714[0]["resultados"][0]["series"]}
    s6803 = json.loads((RAW04 / "ibge_sidra_6803_censo2022_agua_rmb.json").read_text(encoding="utf-8"))
    agua_c22 = {}
    for res in s6803[1]["resultados"]:
        cat = next(iter(res["classificacoes"][0]["categoria"].values()))
        if "utiliza como forma principal" in cat:
            agua_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in res["series"]}
    s6805 = json.loads((RAW04 / "ibge_sidra_6805_censo2022_esgoto_rmb.json").read_text(encoding="utf-8"))
    esg_rede_c22 = {}
    esg_rud_c22 = {}
    for res in s6805[1]["resultados"]:
        cat = next(iter(res["classificacoes"][0]["categoria"].values()))
        if "Rede geral, rede pluvial ou fossa ligada" in cat:
            esg_rede_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in res["series"]}
        elif "Fossa rudimentar" in cat:
            esg_rud_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in res["series"]}
    s9514 = json.loads((RAW04 / "ibge_sidra_9514_censo2022_idade_sexo_rmb.json").read_text(encoding="utf-8"))
    pop_0_4_c22 = {}
    for res in s9514[0]["resultados"]:
        sx = next(iter(res["classificacoes"][0]["categoria"].values()))
        id_g = next(iter(res["classificacoes"][1]["categoria"].values()))
        if sx == "Total" and id_g == "0 a 4 anos":
            pop_0_4_c22 = {s["localidade"]["id"]: int(s["serie"]["2022"]) for s in res["series"]}

    s9543 = json.loads((RAW05 / "ibge_sidra_9543_censo2022_alfabetizacao_rmb.json").read_text(encoding="utf-8"))
    alfab_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in s9543[0]["resultados"][0]["series"]}
    s10295 = json.loads((RAW05 / "ibge_sidra_10295_censo2022_renda_rmb.json").read_text(encoding="utf-8"))
    renda_media_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in s10295[0]["resultados"][0]["series"]}
    renda_mediana_c22 = {s["localidade"]["id"]: float(s["serie"]["2022"]) for s in s10295[1]["resultados"][0]["series"]}

    # 2. SNIS (2017-2022) & SINISA (2023)
    snis = json.loads((RAW05 / "snis_ae_2017_2022_rmb.json").read_text(encoding="utf-8"))["years"]
    sinisa_a = json.loads((RAW05 / "sinisa_agua_2023_rmb.json").read_text(encoding="utf-8"))
    sinisa_e = json.loads((RAW05 / "sinisa_esgoto_2023_rmb.json").read_text(encoding="utf-8"))

    # 3. DATASUS & ANS
    nrpa_atend = load_tabnet_int(RAW04 / "datasus_tabnet_nrpa_a00_a09_anual.csv")
    nrpa_proc = load_tabnet_int(RAW04 / "datasus_tabnet_nrpa_a00_a09_anual_proc.csv")
    nipa_atend = load_tabnet_int(RAW04 / "datasus_tabnet_nipa_a00_a09_anual.csv")
    nrpa_lt5 = load_tabnet_int(RAW05 / "datasus_tabnet_nrpa_a00_a09_anual_lt5.csv")
    ans_cob = load_ans_csv(RAW05 / "ans_tabnet_cobertura_rmb_2017_2025.csv")

    # 4. INMET clean annual
    inmet_ann = compute_inmet_annual_clean()

    panel_8x9: list[dict[str, Any]] = []
    for m in RMB_META:
        c7, c6 = m["cod7"], m["cod6"]
        for yr in range(2017, 2026):
            sy = str(yr)
            # Demography (no silent interpolation)
            sinisa_dfe = to_clean_float(
                sinisa_a["gestao_tecnica_rmb"]["by_municipio_7"].get(c7, {}).get("Gestão Técnica de Água", {}).get("DFE0001")
            ) if yr == 2023 else None
            if sy in pop_est[c7]:
                pop_ibge = pop_est[c7][sy]
                pop_fonte = "IBGE_SIDRA_6579_PRE_CENSO" if yr <= 2021 else "IBGE_SIDRA_6579_POS_CENSO"
                pop_reg = "PRE_CENSO_2022" if yr <= 2021 else "POS_CENSO_2022"
                pop_ref = sy
            elif yr == 2022:
                pop_ibge = pop_c22[c7]
                pop_fonte = "IBGE_SIDRA_4714_CENSO_2022"
                pop_reg = "CENSO_2022"
                pop_ref = "2022"
            else:
                pop_ibge = None
                pop_fonte = "AUSENTE_IBGE_2023_NAO_PUBLICADO"
                pop_reg = "AUSENTE_IBGE_2023"
                pop_ref = ""

            # Sanitation (strictly separated regimes; NEVER concatenate IN056 with IES0001)
            sn_in055 = sn_in023 = sn_in049 = sn_in056 = sn_in046 = sn_in016 = None
            si_iag0001 = si_iag0002 = si_iag2013 = si_ies0001 = si_ies2003 = si_ies2004 = None
            prestador = None
            if yr <= 2022:
                rec = snis.get(sy, {}).get("records_by_cod6", {}).get(c6)
                if rec:
                    sist_fonte = "SNIS_SIMPLIFICADA" if rec.get("pesquisa_simplificada") else "SNIS"
                    prestador = rec.get("sigla_prestador") or ("SIMPLIFICADA" if rec.get("pesquisa_simplificada") else None)
                    sn_in055 = to_clean_float(rec.get("IN055"))
                    sn_in023 = to_clean_float(rec.get("IN023"))
                    sn_in049 = to_clean_float(rec.get("IN049"))
                    sn_in056 = to_clean_float(rec.get("IN056"))
                    sn_in046 = to_clean_float(rec.get("IN046"))
                    sn_in016 = to_clean_float(rec.get("IN016"))
                else:
                    sist_fonte = "SNIS_AUSENTE_MUNICIPIO"
            elif yr == 2023:
                sist_fonte = "SINISA"
                sa = sinisa_a["indicadores_rmb"]["by_municipio_7"].get(c7, {})
                se = sinisa_e["indicadores_rmb"]["by_municipio_7"].get(c7, {})
                prestador = sa.get("Atendimento", {}).get("CAD0006") or sa.get("Atendimento", {}).get("CAD0005")
                si_iag0001 = to_clean_float(sa.get("Atendimento", {}).get("IAG0001"))
                si_iag0002 = to_clean_float(sa.get("Atendimento", {}).get("IAG0002"))
                si_iag2013 = to_clean_float(sa.get("Estruturais e Operacionais", {}).get("IAG2013"))
                si_ies0001 = to_clean_float(se.get("Atendimento", {}).get("IES0001"))
                si_ies2003 = to_clean_float(se.get("Estruturais e Operacionais", {}).get("IES2003"))
                si_ies2004 = to_clean_float(se.get("Estruturais e Operacionais", {}).get("IES2004"))
            else:
                sist_fonte = "AUSENTE_SINISA_NAO_PUBLICADO"

            # Permitted pairs only (excluding IN056 <-> IES0001!)
            h_agua_tot = sn_in055 if yr <= 2022 else (si_iag0001 if yr == 2023 else None)
            h_agua_urb = sn_in023 if yr <= 2022 else (si_iag0002 if yr == 2023 else None)
            h_perdas = sn_in049 if yr <= 2022 else (si_iag2013 if yr == 2023 else None)
            h_esg_agua = sn_in046 if yr <= 2022 else (si_ies2003 if yr == 2023 else None)
            h_esg_col = sn_in016 if yr <= 2022 else (si_ies2004 if yr == 2023 else None)

            # Health (residence nrpa vs location nipa + <5 / >=5)
            res_tot = nrpa_atend[c6].get(sy, 0)
            res_proc = nrpa_proc[c6].get(sy, 0)
            loc_tot = nipa_atend[c6].get(sy, 0)
            lt5 = nrpa_lt5[c6].get(sy, 0)
            ge5 = res_tot - lt5
            pct_lt5 = round(100.0 * lt5 / res_tot, 2) if res_tot > 0 else None
            taxa_100k = round(100000.0 * res_tot / pop_ibge, 2) if pop_ibge else None
            taxa_lt5_c22 = round(100000.0 * lt5 / pop_0_4_c22[c7], 2) if yr == 2022 else None

            # Confounders (ANS, COVID, Censo 2022)
            ans_pct = ans_cob.get(c6, {}).get(yr)
            pop_sus = round(pop_ibge * (1.0 - ans_pct / 100.0), 1) if (pop_ibge is not None and ans_pct is not None) else None
            taxa_sus = round(100000.0 * res_tot / pop_sus, 2) if (pop_sus and pop_sus > 0) else None
            per_cov = "pre_covid_2017_2019" if yr <= 2019 else ("covid_2020_2022" if yr <= 2022 else "pos_covid_2023_2025")

            # Climate (NO spatial extrapolation!)
            inmet_rec = inmet_ann.get((m["inmet"], yr)) if m["inmet"] != "Nenhuma" else None

            panel_8x9.append({
                "painel_proveniencia": "RECONSTRUCAO_OFICIAL_AUDITAVEL_KW05",
                "arquivo_historico_original_presente": False,
                "cod_ibge_7": c7,
                "cod_ibge_6": c6,
                "municipio": m["nome"],
                "ano": yr,
                "in_rmb_vigente_ano": yr >= m["inicio"],
                "in_historico_7_pre2023": m["hist7"],
                "pop_ibge": pop_ibge,
                "pop_fonte": pop_fonte,
                "pop_ano_ref": pop_ref,
                "pop_regime": pop_reg,
                "pop_sinisa_dfe0001_ref": int(sinisa_dfe) if sinisa_dfe is not None else None,
                "pop_0_4_censo_2022": pop_0_4_c22[c7],
                "sistema_fonte": sist_fonte,
                "snis_sinisa_prestador": prestador,
                "snis_in055": sn_in055,
                "snis_in023": sn_in023,
                "snis_in049": sn_in049,
                "snis_in056": sn_in056,
                "snis_in046": sn_in046,
                "snis_in016": sn_in016,
                "sinisa_iag0001": si_iag0001,
                "sinisa_iag0002": si_iag0002,
                "sinisa_iag2013": si_iag2013,
                "sinisa_ies0001": si_ies0001,
                "sinisa_ies2003": si_ies2003,
                "sinisa_ies2004": si_ies2004,
                "harm_agua_total_in055_iag0001": h_agua_tot,
                "harm_agua_urbana_in023_iag0002": h_agua_urb,
                "harm_perdas_in049_iag2013": h_perdas,
                "harm_esg_trat_agua_in046_ies2003": h_esg_agua,
                "harm_esg_trat_col_in016_ies2004": h_esg_col,
                "censo2022_agua_rede_principal_pct": agua_c22[c7],
                "censo2022_esgoto_rede_fossa_lig_pct": esg_rede_c22[c7],
                "censo2022_esgoto_fossa_rudimentar_pct": esg_rud_c22[c7],
                "sih_res_atend_total": res_tot,
                "sih_res_proc_total": res_proc,
                "sih_loc_atend_total": loc_tot,
                "sih_res_atend_lt5": lt5,
                "sih_res_atend_ge5": ge5,
                "sih_pct_lt5": pct_lt5,
                "taxa_bruta_100k": taxa_100k,
                "taxa_lt5_100k_censo2022": taxa_lt5_c22,
                "ans_cobertura_medica_pct": ans_pct,
                "pop_sus_dependente_est": pop_sus,
                "taxa_bruta_sus_dep_100k": taxa_sus,
                "censo2022_alfabetizacao_15m_pct": alfab_c22[c7],
                "censo2022_renda_media_pc_brl": renda_media_c22[c7],
                "censo2022_renda_mediana_pc_brl": renda_mediana_c22[c7],
                "periodo_covid": per_cov,
                "is_covid_2020_2022": 2020 <= yr <= 2022,
                "estacao_inmet": m["inmet"],
                "inmet_precip_completude_pct": inmet_rec["completude_pct"] if inmet_rec else None,
                "inmet_valido_80pct": inmet_rec["valid_80"] if inmet_rec else None,
                "inmet_temp_anomalias_lt15c": inmet_rec["anomalias_lt15c"] if inmet_rec else None,
                "inmet_precip_anual_mm": inmet_rec["precip_mm"] if inmet_rec else None,
                "inmet_temp_media_c_limpa": inmet_rec["temp_media_c_limpa"] if inmet_rec else None,
            })

    with (PROC05 / "iara_gold_panel_rmb_8x9.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(panel_8x9[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(panel_8x9)

    panel_7x9 = [r for r in panel_8x9 if r["in_historico_7_pre2023"]]
    with (PROC05 / "iara_gold_panel_rmb_7x9_pre2023.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(panel_7x9[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(panel_7x9)

    # 5. Belem consolidated monthly series (66 months: 2021-01 to 2026-06, excluding Jul-Sep/2026 lag!)
    m21 = load_tabnet_int(RAW04 / "datasus_tabnet_nrpa_a00_a09_mensal_2021_2023.csv")["150140"]
    m24 = load_tabnet_int(RAW04 / "datasus_tabnet_nrpa_a00_a09_mensal_2024_2026.csv")["150140"]
    all_keys = sorted(
        {k for k in list(m21) + list(m24) if k != "Total" and k.startswith(("2021/", "2022/", "2023/", "2024/", "2025/", "2026/")) and k not in ("2026/Jul", "2026/Ago", "2026/Set")},
        key=lambda x: (int(x.split("/")[0]), PT_MONTHS[x.split("/")[1]]),
    )
    a201_m = compute_belem_a201_monthly()
    monthly_rows: list[dict[str, Any]] = []
    for idx_t, mk in enumerate(all_keys):
        yr_s, mon_pt = mk.split("/")
        yr_i, mon_i = int(yr_s), PT_MONTHS[mon_pt]
        ym = f"{yr_i}-{mon_i:02d}"
        aihs = m21.get(mk, 0) + m24.get(mk, 0)
        cl = a201_m.get(ym)
        monthly_rows.append({
            "cod_ibge_7": "1501402",
            "cod_ibge_6": "150140",
            "municipio": "Belém",
            "ano_mes": ym,
            "ano": yr_i,
            "mes": mon_i,
            "t_idx": idx_t,
            "sih_res_atend_a00_a09": aihs,
            "is_pos_2022_nivel": yr_i >= 2022,
            "ans_cobertura_medica_pct": ans_cob["150140"].get(yr_i),
            "inmet_estacao": "A201",
            "clima_disponivel": bool(cl and cl["valido_80pct"]),
            "inmet_completude_pct": cl["completude_pct"] if cl else None,
            "inmet_precip_total_mm": cl["precip_total_mm"] if cl else None,
            "inmet_temp_media_c_limpa": cl["temp_media_c_limpa"] if cl else None,
        })

    with (PROC05 / "belem_monthly_modeling_series.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(monthly_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(monthly_rows)

    print(f"GOLD_PANEL_DONE: 8x9={len(panel_8x9)} rows, 7x9={len(panel_7x9)} rows, belem_monthly={len(monthly_rows)} rows")


if __name__ == "__main__":
    build()
