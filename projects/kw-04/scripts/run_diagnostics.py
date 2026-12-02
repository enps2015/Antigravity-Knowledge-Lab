#!/usr/bin/env python3
"""Motor reproduzivel de diagnostico quantitativo de qualidade e viabilidade (KW-04).

Le exclusivamente os snapshots oficiais em data/kw-04/raw/ (nunca modifica raw/)
e gera tabelas e metricas verificaveis em data/kw-04/derived/.
Nao realiza imputacao automatica nem exclusao de outliers.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "kw-04" / "raw"
DERIVED_DIR = ROOT / "data" / "kw-04" / "derived"

RMB_META = [
    {"cod7": "1501402", "cod6": "150140", "nome": "Belém", "lc": "LC 027/1995", "inicio": 1995, "hist7": True, "inmet": "A201"},
    {"cod7": "1500800", "cod6": "150080", "nome": "Ananindeua", "lc": "LC 027/1995", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1504422", "cod6": "150442", "nome": "Marituba", "lc": "LC 027/1995", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1501501", "cod6": "150150", "nome": "Benevides", "lc": "LC 027/1995", "inicio": 1995, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1506351", "cod6": "150635", "nome": "Santa Bárbara do Pará", "lc": "LC 072/2010", "inicio": 2010, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1506500", "cod6": "150650", "nome": "Santa Izabel do Pará", "lc": "LC 072/2010", "inicio": 2010, "hist7": True, "inmet": "Nenhuma"},
    {"cod7": "1502400", "cod6": "150240", "nome": "Castanhal", "lc": "LC 076/2011", "inicio": 2011, "hist7": True, "inmet": "A202"},
    {"cod7": "1501303", "cod6": "150130", "nome": "Barcarena", "lc": "LC 164/2023", "inicio": 2023, "hist7": False, "inmet": "Nenhuma"},
]

PT_MONTHS = {
    "Jan": 1, "Fev": 2, "Mar": 3, "Abr": 4, "Mai": 5, "Jun": 6,
    "Jul": 7, "Ago": 8, "Set": 9, "Out": 10, "Nov": 11, "Dez": 12,
}


def parse_tabnet_val(val: str) -> int:
    s = val.strip().strip('"')
    if s in ("-", "", "..."):
        return 0
    return int(s.replace(".", ""))


def load_tabnet_table(path: Path) -> tuple[list[str], dict[str, dict[str, int]]]:
    rows: list[list[str]] = []
    with path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=";", quotechar='"')
        for row in reader:
            if row:
                rows.append(row)
    headers = rows[0][1:]
    data: dict[str, dict[str, int]] = {}
    for row in rows[1:]:
        key = row[0].strip()
        data[key] = {headers[i]: parse_tabnet_val(row[i + 1]) for i in range(len(headers))}
    return headers, data


def key6_from_tabnet_label(label: str) -> str:
    return label.split(" ", 1)[0]


def detect_encoding(raw_bytes: bytes) -> str:
    try:
        raw_bytes.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "iso-8859-1"


def parse_inmet_csv(path: Path) -> dict[str, Any]:
    raw_bytes = path.read_bytes()
    enc = detect_encoding(raw_bytes)
    text = raw_bytes.decode(enc)
    lines = text.splitlines()
    # Lines 0..7 are station metadata, line 8 is header, lines 9.. are hourly data
    meta = {}
    for ln in lines[:8]:
        parts = ln.split(";")
        if len(parts) >= 2:
            meta[parts[0].rstrip(":")] = parts[1].strip()
    header = lines[8].split(";")
    data_lines = lines[9:]

    year = int(path.stem.split("_")[-1])
    station = path.stem.split("_")[1]
    is_leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    expected_hours = 8784 if is_leap else 8760

    # Identify column indices dynamically (headers changed slightly across years!)
    idx_precip = next(i for i, h in enumerate(header) if "PRECIPITA" in h.upper())
    idx_temp = next(i for i, h in enumerate(header) if "BULBO SECO" in h.upper())
    idx_umid = next(i for i, h in enumerate(header) if "UMIDADE RELATIVA DO AR" in h.upper())

    precip_vals: list[float] = []
    temp_vals: list[float] = []
    umid_vals: list[float] = []
    temp_anoms_lt15: list[dict[str, Any]] = []
    p_empty = p_9999 = t_empty = t_9999 = u_empty = u_9999 = 0

    for line_no, ln in enumerate(data_lines, start=10):
        cols = ln.split(";")
        if len(cols) <= max(idx_precip, idx_temp, idx_umid):
            continue
        sp = cols[idx_precip].strip()
        st = cols[idx_temp].strip()
        su = cols[idx_umid].strip()

        p_val_num: float | None = None
        if sp == "":
            p_empty += 1
        elif sp.startswith("-9999"):
            p_9999 += 1
        else:
            p_val_num = float(sp.replace(",", "."))
            precip_vals.append(p_val_num)

        u_val_num: float | None = None
        if su == "":
            u_empty += 1
        elif su.startswith("-9999"):
            u_9999 += 1
        else:
            u_val_num = float(su.replace(",", "."))
            umid_vals.append(u_val_num)

        if st == "":
            t_empty += 1
        elif st.startswith("-9999"):
            t_9999 += 1
        else:
            t_val_num = float(st.replace(",", "."))
            temp_vals.append(t_val_num)
            if t_val_num < 15.0:
                temp_anoms_lt15.append(
                    {
                        "csv_line": line_no,
                        "datetime_utc": f"{cols[0].strip()} {cols[1].strip()}",
                        "temp_c": t_val_num,
                        "precip_mm": p_val_num,
                        "umid_pct": u_val_num,
                    }
                )

    n_rows = len(data_lines)
    temp_vals_ge15 = [t for t in temp_vals if t >= 15.0]
    row_dict: dict[str, Any] = {
        "estacao": station,
        "municipio": "Belém" if station == "A201" else "Castanhal",
        "ano": year,
        "encoding_detectado": enc,
        "cabecalho_data": header[0],
        "cabecalho_hora": header[1],
        "n_colunas_header": len([h for h in header if h != ""]),
        "linhas_esperadas_ano": expected_hours,
        "linhas_arquivo": n_rows,
        "precip_validos": len(precip_vals),
        "precip_ausentes_vazio": p_empty,
        "precip_ausentes_9999": p_9999,
        "precip_completude_pct": round(100.0 * len(precip_vals) / expected_hours, 2),
        "temp_validos": len(temp_vals),
        "temp_ausentes_vazio": t_empty,
        "temp_ausentes_9999": t_9999,
        "temp_completude_pct": round(100.0 * len(temp_vals) / expected_hours, 2),
        "umid_validos": len(umid_vals),
        "umid_ausentes_vazio": u_empty,
        "umid_ausentes_9999": u_9999,
        "umid_completude_pct": round(100.0 * len(umid_vals) / expected_hours, 2),
        "precip_anual_mm": round(sum(precip_vals), 1) if precip_vals else None,
        "precip_max_horaria_mm": round(max(precip_vals), 1) if precip_vals else None,
        "temp_media_c": round(statistics.mean(temp_vals), 2) if temp_vals else None,
        "temp_min_c": round(min(temp_vals), 1) if temp_vals else None,
        "temp_max_c": round(max(temp_vals), 1) if temp_vals else None,
        "temp_anomalias_lt15c": len(temp_anoms_lt15),
        "temp_media_c_sem_lt15c": round(statistics.mean(temp_vals_ge15), 2) if temp_vals_ge15 else None,
        "meta_lat": meta.get("LATITUDE", ""),
        "meta_lon": meta.get("LONGITUDE", ""),
    }
    if temp_anoms_lt15:
        row_dict["_anomalias_detalhe"] = temp_anoms_lt15
        row_dict["_temp_mean_all_4d"] = round(statistics.mean(temp_vals), 4)
        row_dict["_temp_mean_ge15_4d"] = round(statistics.mean(temp_vals_ge15), 4)
        row_dict["_n_temp_all"] = len(temp_vals)
        row_dict["_n_temp_ge15"] = len(temp_vals_ge15)
    return row_dict


def compute_monthly_stats(
    month_keys: list[str], all_months: dict[str, dict[str, int]]
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for m in RMB_META:
        c6 = m["cod6"]
        vals = [all_months[k][c6] for k in month_keys]
        zeros = sum(1 for v in vals if v == 0)
        mean_m = statistics.mean(vals)
        var_m = statistics.variance(vals)
        out[m["nome"]] = {
            "n_months": len(vals),
            "zeros": zeros,
            "pct_zeros": round(100.0 * zeros / len(vals), 2),
            "mean": round(mean_m, 2),
            "var": round(var_m, 2),
            "var_over_mean": round(var_m / mean_m, 2) if mean_m > 0 else None,
            "max": max(vals),
        }
    return out


def main(skip_missing_inmet: bool = False) -> None:
    DERIVED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load IBGE data
    sidra_6579 = json.loads((RAW_DIR / "ibge_sidra_6579_pop_est_rmb.json").read_text(encoding="utf-8"))
    pop_est: dict[str, dict[str, int]] = {}
    all_years_6579: set[str] = set()
    for s in sidra_6579[0]["resultados"][0]["series"]:
        c7 = s["localidade"]["id"]
        pop_est[c7] = {k: int(v) for k, v in s["serie"].items() if v not in ("-", "...")}
        all_years_6579.update(pop_est[c7].keys())
    missing_years_6579 = [y for y in [str(x) for x in range(2017, 2027)] if y not in all_years_6579]

    sidra_4714 = json.loads((RAW_DIR / "ibge_sidra_4714_censo2022_pop_area_rmb.json").read_text(encoding="utf-8"))
    pop_censo_2022 = {
        s["localidade"]["id"]: int(s["serie"]["2022"])
        for s in sidra_4714[0]["resultados"][0]["series"]
    }
    area_km2 = {
        s["localidade"]["id"]: float(s["serie"]["2022"])
        for s in sidra_4714[1]["resultados"][0]["series"]
    }

    sidra_6803 = json.loads((RAW_DIR / "ibge_sidra_6803_censo2022_agua_rmb.json").read_text(encoding="utf-8"))
    agua_cats: dict[str, dict[str, int]] = {}
    for res in sidra_6803[0]["resultados"]:
        cat_name = next(iter(res["classificacoes"][0]["categoria"].values()))
        for s in res["series"]:
            val = s["serie"]["2022"]
            agua_cats.setdefault(s["localidade"]["id"], {})[cat_name] = 0 if val in ("-", "...", None) else int(val)
    agua_pct: dict[str, dict[str, float]] = {}
    for res in sidra_6803[1]["resultados"]:
        cat_name = next(iter(res["classificacoes"][0]["categoria"].values()))
        for s in res["series"]:
            val = s["serie"]["2022"]
            agua_pct.setdefault(s["localidade"]["id"], {})[cat_name] = 0.0 if val in ("-", "...", None) else float(val)

    sidra_6805 = json.loads((RAW_DIR / "ibge_sidra_6805_censo2022_esgoto_rmb.json").read_text(encoding="utf-8"))
    esgoto_pct: dict[str, dict[str, float]] = {}
    for res in sidra_6805[1]["resultados"]:
        cat_name = next(iter(res["classificacoes"][0]["categoria"].values()))
        for s in res["series"]:
            val = s["serie"]["2022"]
            esgoto_pct.setdefault(s["localidade"]["id"], {})[cat_name] = 0.0 if val in ("-", "...", None) else float(val)

    sidra_9514 = json.loads((RAW_DIR / "ibge_sidra_9514_censo2022_idade_sexo_rmb.json").read_text(encoding="utf-8"))
    pop_0_4_2022: dict[str, int] = {}
    for res in sidra_9514[0]["resultados"]:
        sexo = next(iter(res["classificacoes"][0]["categoria"].values()))
        idade = next(iter(res["classificacoes"][1]["categoria"].values()))
        if sexo == "Total" and idade == "0 a 4 anos":
            for s in res["series"]:
                pop_0_4_2022[s["localidade"]["id"]] = int(s["serie"]["2022"])

    # 2. Load DATASUS TabNet tables
    _, nrpa_anual = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_anual.csv")
    _, nrpa_proc = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_anual_proc.csv")
    _, nipa_anual = load_tabnet_table(RAW_DIR / "datasus_tabnet_nipa_a00_a09_anual.csv")
    cid_cols, cid_data = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_cid_subgrupos.csv")
    fe_cols, fe_all = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_faixa_etaria.csv")
    fe24_cols, fe_2024 = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv")
    _, sexo_data = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_sexo.csv")
    m21_cols, m21_data = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_mensal_2021_2023.csv")
    m24_cols, m24_data = load_tabnet_table(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_mensal_2024_2026.csv")

    nrpa_by_c6 = {key6_from_tabnet_label(k): v for k, v in nrpa_anual.items() if k != "Total"}
    nrpa_proc_by_c6 = {key6_from_tabnet_label(k): v for k, v in nrpa_proc.items() if k != "Total"}
    nipa_by_c6 = {key6_from_tabnet_label(k): v for k, v in nipa_anual.items() if k != "Total"}
    fe_all_by_c6 = {key6_from_tabnet_label(k): v for k, v in fe_all.items() if k != "Total"}
    fe_2024_by_c6 = {key6_from_tabnet_label(k): v for k, v in fe_2024.items() if k != "Total"}
    m21_by_c6 = {key6_from_tabnet_label(k): v for k, v in m21_data.items() if k != "Total"}
    m24_by_c6 = {key6_from_tabnet_label(k): v for k, v in m24_data.items() if k != "Total"}

    # 3. Write rmb_territorio_reconciliacao.csv
    terr_rows = []
    for m in RMB_META:
        c7, c6 = m["cod7"], m["cod6"]
        p21 = pop_est[c7]["2021"]
        p22 = pop_censo_2022[c7]
        p24 = pop_est[c7]["2024"]
        p25 = pop_est[c7]["2025"]
        sih_res_17_25 = sum(nrpa_by_c6[c6][str(y)] for y in range(2017, 2026))
        sih_loc_17_25 = sum(nipa_by_c6[c6][str(y)] for y in range(2017, 2026))
        terr_rows.append({
            "cod_ibge_7": c7,
            "cod_ibge_6": c6,
            "municipio": m["nome"],
            "marco_legal": m["lc"],
            "vigencia_legal_inicio": m["inicio"],
            "in_historico_7_pre2023": m["hist7"],
            "area_km2_2022": area_km2[c7],
            "pop_est_2021": p21,
            "pop_censo_2022": p22,
            "delta_2021_censo2022_pct": round(100.0 * (p22 - p21) / p21, 2),
            "pop_est_2024": p24,
            "delta_2021_est2024_pct": round(100.0 * (p24 - p21) / p21, 2),
            "pop_est_2025": p25,
            "pop_0_4_censo_2022": pop_0_4_2022[c7],
            "domicilios_2022": int(agua_cats[c7]["Total"]),
            "agua_rede_principal_pct_2022": agua_pct[c7]["Possui ligação à rede geral e a utiliza como forma principal"],
            "esgoto_rede_ou_fossa_ligada_pct_2022": esgoto_pct[c7]["Rede geral, rede pluvial ou fossa ligada à rede"],
            "esgoto_fossa_rudimentar_pct_2022": esgoto_pct[c7]["Fossa rudimentar ou buraco"],
            "sih_res_2017_2025": sih_res_17_25,
            "sih_loc_2017_2025": sih_loc_17_25,
            "razao_loc_sobre_res": round(sih_loc_17_25 / sih_res_17_25, 3) if sih_res_17_25 else None,
            "estacao_inmet_oficial": m["inmet"],
        })

    with (DERIVED_DIR / "rmb_territorio_reconciliacao.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(terr_rows[0].keys()))
        w.writeheader()
        w.writerows(terr_rows)

    # 4. Write epi_a00_a09_diagnostics.csv (2017-2026) and compute overdispersion
    epi_rows = []
    annual_overdispersion: dict[str, Any] = {}
    for m in RMB_META:
        c7, c6 = m["cod7"], m["cod6"]
        counts_17_25 = []
        for yr in range(2017, 2027):
            sy = str(yr)
            res_atend = nrpa_by_c6[c6].get(sy, 0)
            res_proc = nrpa_proc_by_c6[c6].get(sy, 0)
            loc_atend = nipa_by_c6[c6].get(sy, 0)
            if 2017 <= yr <= 2025:
                counts_17_25.append(res_atend)
            if sy in pop_est[c7]:
                pop_val = pop_est[c7][sy]
                pop_src = "SIDRA_6579"
            elif yr == 2022:
                pop_val = pop_censo_2022[c7]
                pop_src = "SIDRA_4714_Censo2022"
            else:
                pop_val = None
                pop_src = "AUSENTE_6579_2023"
            is_partial = yr == 2026
            rate = round(100000.0 * res_atend / pop_val, 2) if (pop_val and not is_partial) else None
            epi_rows.append({
                "cod_ibge_7": c7,
                "cod_ibge_6": c6,
                "municipio": m["nome"],
                "ano": yr,
                "ano_incompleto": is_partial,
                "in_rmb_vigente_ano": yr >= m["inicio"],
                "in_historico_7": m["hist7"],
                "pop_ibge": pop_val,
                "pop_fonte": pop_src,
                "internacoes_res_atend": res_atend,
                "internacoes_res_proc": res_proc,
                "internacoes_loc_atend": loc_atend,
                "taxa_bruta_res_100k": rate,
            })
        mean_a = statistics.mean(counts_17_25)
        var_a = statistics.variance(counts_17_25)
        annual_overdispersion[m["nome"]] = {
            "mean_2017_2025": round(mean_a, 2),
            "var_2017_2025": round(var_a, 2),
            "var_over_mean": round(var_a / mean_a, 2) if mean_a > 0 else None,
            "min": min(counts_17_25),
            "max": max(counts_17_25),
        }

    with (DERIVED_DIR / "epi_a00_a09_diagnostics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(epi_rows[0].keys()))
        w.writeheader()
        w.writerows(epi_rows)

    # 5. Monthly 2021-01..2026-08 combined continuity & zero-inflation analysis
    # Note overlap months (2023/Out, Nov, Dez appear in both files due to late processing in 2024!)
    all_months: dict[str, dict[str, int]] = {}
    for col in m21_cols:
        if col != "Total" and col.startswith(("2021/", "2022/", "2023/")):
            all_months[col] = {c6: m21_by_c6[c6][col] for c6 in m21_by_c6}
    overlap_2023 = {}
    for col in m24_cols:
        if col == "Total":
            continue
        if col.startswith("2023/"):
            early = m21_data["Total"][col]
            late = m24_data["Total"][col]
            overlap_2023[col] = {
                "processados_ate_2023": early,
                "processados_em_2024_2026": late,
                "total_reconciliado": early + late,
                "pct_atraso_ano_seguinte": round(100.0 * late / (early + late), 2) if (early + late) else 0.0,
            }
            for c6 in all_months[col]:
                all_months[col][c6] += m24_by_c6[c6][col]
        elif col.startswith(("2024/", "2025/", "2026/")):
            all_months[col] = {c6: m24_by_c6[c6][col] for c6 in m24_by_c6}

    sorted_month_keys = sorted(
        all_months.keys(),
        key=lambda x: (int(x.split("/")[0]), PT_MONTHS[x.split("/")[1]]),
    )
    lag_3m_excluded = ["2026/Jul", "2026/Ago", "2026/Set"]
    months_consolidated = [k for k in sorted_month_keys if k not in lag_3m_excluded]
    months_sensitivity = [k for k in sorted_month_keys if k != "2026/Set"]
    monthly_stats_consolidated = compute_monthly_stats(months_consolidated, all_months)
    monthly_stats_sensitivity = compute_monthly_stats(months_sensitivity, all_months)

    # 6. Small-cell diagnostics (2024 proc age bins) and CID-10 A09 share
    bins_2024 = [c for c in fe24_cols if c != "Total"]
    total_cells_2024 = len(RMB_META) * len(bins_2024)
    zero_cells_2024 = 0
    lt5_cells_2024 = 0
    lt10_cells_2024 = 0
    for c6, row in fe_2024_by_c6.items():
        for b in bins_2024:
            v = row[b]
            if v == 0:
                zero_cells_2024 += 1
            if v < 5:
                lt5_cells_2024 += 1
            if v < 10:
                lt10_cells_2024 += 1
    total_aihs_proc_2024 = fe_2024["Total"]["Total"]
    total_aihs_atend_2024 = nrpa_anual["Total"]["2024"]

    cid_totals = {k: v["Total"] for k, v in cid_data.items() if k != "Total"}
    cid_grand_total = cid_data["Total"]["Total"]
    a09_key = next(k for k in cid_totals if "Diarr" in k)
    outras_key = next(k for k in cid_totals if "Outras" in k)

    # 7. INMET climate completeness 2017-2025 (supports clean clone when 0/18 present with --skip-missing-inmet)
    inmet_expected_paths = [RAW_DIR / f"inmet_{st_code}_{yr}.csv" for st_code in ("A201", "A202") for yr in range(2017, 2026)]
    inmet_present = [p for p in inmet_expected_paths if p.exists()]
    if len(inmet_present) == 0 and skip_missing_inmet:
        inmet_rows_full: list[dict[str, Any]] = []
    elif len(inmet_present) != len(inmet_expected_paths):
        raise FileNotFoundError(
            f"Esperados 18 CSVs INMET em data/kw-04/raw/; encontrados {len(inmet_present)}. "
            "Execute collect_official_samples.py --rehydrate-inmet ou use --skip-missing-inmet em clone limpo."
        )
    else:
        inmet_rows_full = [parse_inmet_csv(p) for p in inmet_present]

    anomaly_detail_2020 = None
    inmet_rows: list[dict[str, Any]] = []
    for row in inmet_rows_full:
        det = row.pop("_anomalias_detalhe", None)
        t_all_4d = row.pop("_temp_mean_all_4d", None)
        t_ge15_4d = row.pop("_temp_mean_ge15_4d", None)
        n_all = row.pop("_n_temp_all", None)
        n_ge15 = row.pop("_n_temp_ge15", None)
        if row["estacao"] == "A201" and row["ano"] == 2020 and det:
            line_1682 = next(x for x in det if x["csv_line"] == 1682)
            line_1691 = next(x for x in det if x["csv_line"] == 1691)
            anomaly_detail_2020 = {
                "file": "data/kw-04/raw/inmet_A201_2020.csv",
                "csv_line_range": f"{det[0]['csv_line']}-{det[-1]['csv_line']}",
                "n_hours_lt15c": len(det),
                "line_1682": line_1682,
                "line_1691": line_1691,
                "temp_mean_all_c": round(t_all_4d, 3),
                "n_all": n_all,
                "temp_mean_ge15c_c": round(t_ge15_4d, 3),
                "n_ge15c": n_ge15,
                "mean_impact_c": round(t_all_4d - t_ge15_4d, 3),
            }
        inmet_rows.append(row)

    if inmet_rows:
        with (DERIVED_DIR / "climate_completeness_a201_a202.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(inmet_rows[0].keys()))
            w.writeheader()
            w.writerows(inmet_rows)

    # 8. Quality summary JSON
    summary = {
        "iara_dataset_local": {
            "expected_path": "data/iara/iara_municipios_rmb.csv",
            "found": False,
            "historical_claim_unverified": "63 rows, 7 municipalities, 9 years (2017-2025)",
        },
        "ibge_demography": {
            "rmb_current_municipalities": 8,
            "sidra_6579_missing_years_2017_2026": missing_years_6579,
            "step_changes_2021_to_censo2022": {
                r["municipio"]: r["delta_2021_censo2022_pct"] for r in terr_rows
            },
            "step_changes_2021_to_2024": {
                r["municipio"]: r["delta_2021_est2024_pct"] for r in terr_rows
            },
        },
        "datasus_tabnet_sih": {
            "total_a00_a09_rmb_2016_2026_sep": cid_grand_total,
            "total_a00_a09_rmb_2017_2025": sum(nrpa_anual["Total"][str(y)] for y in range(2017, 2026)),
            "nipa_total_2016": nipa_anual["Total"]["2016"],
            "nipa_total_2017_2025": sum(nipa_anual["Total"][str(y)] for y in range(2017, 2026)),
            "cid_subgroups_totals": cid_totals,
            "sexo_totals_2016_2026_sep": sexo_data["Total"],
            "a09_share_pct": round(100.0 * cid_totals[a09_key] / cid_grand_total, 2),
            "outras_a02_a04_a05_a07_a08_share_pct": round(100.0 * cid_totals[outras_key] / cid_grand_total, 2),
            "under5_share_rmb_pct": round(
                100.0 * (fe_all["Total"]["Menor 1 ano"] + fe_all["Total"]["1 a 4 anos"]) / fe_all["Total"]["Total"],
                2,
            ),
            "under5_share_belem_pct": round(
                100.0 * (fe_all_by_c6["150140"]["Menor 1 ano"] + fe_all_by_c6["150140"]["1 a 4 anos"]) / fe_all_by_c6["150140"]["Total"],
                2,
            ),
            "under5_share_ananindeua_pct": round(
                100.0 * (fe_all_by_c6["150080"]["Menor 1 ano"] + fe_all_by_c6["150080"]["1 a 4 anos"]) / fe_all_by_c6["150080"]["Total"],
                2,
            ),
            "age_bins_2024_small_cells": {
                "temporal_basis": "ano_processamento_2024",
                "source_file": "data/kw-04/raw/datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv",
                "total_aihs_proc_2024": total_aihs_proc_2024,
                "reference_total_aihs_atend_2024": total_aihs_atend_2024,
                "diff_proc_minus_atend": total_aihs_proc_2024 - total_aihs_atend_2024,
                "diff_pct": round(100.0 * (total_aihs_proc_2024 - total_aihs_atend_2024) / total_aihs_atend_2024, 2),
                "total_cells_8x12": total_cells_2024,
                "zero_cells": zero_cells_2024,
                "pct_zero": round(100.0 * zero_cells_2024 / total_cells_2024, 2),
                "lt5_cells": lt5_cells_2024,
                "pct_lt5": round(100.0 * lt5_cells_2024 / total_cells_2024, 2),
                "lt10_cells": lt10_cells_2024,
                "pct_lt10": round(100.0 * lt10_cells_2024 / total_cells_2024, 2),
            },
            "late_processing_2023_q4": overlap_2023,
            "tail_drop_2026_08_to_09": {
                "2026/Ago": m24_data["Total"]["2026/Ago"],
                "2026/Set": m24_data["Total"]["2026/Set"],
                "pct_change": round(100.0 * (m24_data["Total"]["2026/Set"] - m24_data["Total"]["2026/Ago"]) / m24_data["Total"]["2026/Ago"], 2),
            },
            "annual_overdispersion_2017_2025": annual_overdispersion,
            "monthly_stats_consolidated_2021_01_to_2026_06": {
                "n_months": len(months_consolidated),
                "excluded_lag_months": lag_3m_excluded,
                "lag_buffer_rule": "Exclui os ultimos 3 meses (Jul-Set/2026) sujeitos a atraso de processamento do SIH/SUS",
                "by_municipality": monthly_stats_consolidated,
            },
            "monthly_stats_sensitivity_2021_01_to_2026_08": {
                "n_months": len(months_sensitivity),
                "lag_warning": "2026/Jul e 2026/Ago permanecem dentro da janela de 3-6 meses sujeita a atualizacao de faturamento; nao classificar como completos",
                "by_municipality": monthly_stats_sensitivity,
            },
        },
        "inmet_climate": {
            "stations_covering_rmb": 2,
            "municipalities_without_official_station": 6,
            "inmet_csvs_present_locally": len(inmet_present),
            "thermal_anomaly_a201_2020": anomaly_detail_2020,
            "records_by_station_year": inmet_rows,
            "years_below_80pct_precip_completeness": [
                {"estacao": r["estacao"], "ano": r["ano"], "pct": r["precip_completude_pct"]}
                for r in inmet_rows
                if r["precip_completude_pct"] < 80.0
            ],
        },
    }

    (DERIVED_DIR / "quality_metrics_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("DIAGNOSTICS DONE. Summary written to data/kw-04/derived/quality_metrics_summary.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Motor quantitativo de diagnostico KW-04")
    parser.add_argument(
        "--skip-missing-inmet",
        action="store_true",
        help="Permite executar apenas sobre snapshots leves em clone limpo sem os 18 CSVs horarios do INMET.",
    )
    args = parser.parse_args()
    main(skip_missing_inmet=args.skip_missing_inmet)
