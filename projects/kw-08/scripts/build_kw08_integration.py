"""Bloco D (KW-08): Integracao analitica v2 (painel RMB 2017-2026, matriz de cobertura e sumario)."""

from __future__ import annotations

import csv
import datetime as dt
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
PROCESSED = ROOT / "data/kw-08/processed"
INTERIM = ROOT / "data/kw-08/interim"
SRC08 = ROOT / "sources/kw-08"

NEW_COLS = [
    "ano_incompleto",
    "ibge_pop_dou_arquivo",
    "ibge_pop_ultima_revisao",
    "ibge_revisoes_match_sidra6579",
    "sinisa_gm_2024_abas_respondidas",
    "sinisa_status_completude",
    "meses_sih_rd_disponiveis",
    "sih_rd_res_cmpt_a00_a09",
    "sih_rd_mov_cmpt_a00_a09",
    "sih_rd_res_dt_inter_a00_a09",
    "sih_rd_res_lt5_cmpt_a00_a09",
    "sih_rd_res_sec_apenas_a00_a09",
    "taxa_bruta_sih_rd_res_cmpt_100k",
    "inmet_kw08_periodo",
    "inmet_kw08_precip_acumulada_mm",
    "inmet_kw08_precip_completude_pct",
    "inmet_kw08_temp_media_c_limpa",
    "ana_hidrologia_disponivel",
]


def _empty_new_cols() -> dict[str, str]:
    return {k: "" for k in NEW_COLS}


def main() -> None:
    print("== D: Construindo dataset integrado IARA v2 (2017-2026, 8x10) ==", flush=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    # 1. Carregar base preservada KW-05 (8x9 = 72 linhas)
    kw05_path = ROOT / "data/kw-05/processed/iara_gold_panel_rmb_8x9.csv"
    with kw05_path.open("r", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        base_cols = list(rd.fieldnames or [])
        kw05_rows = list(rd)
    assert len(kw05_rows) == 72, f"Esperadas 72 linhas KW-05, obtidas {len(kw05_rows)}"

    # 2. Carregar IBGE revisoes 2024-2026
    ibge_revs: dict[tuple[str, int], list[dict[str, str]]] = defaultdict(list)
    with (INTERIM / "ibge_estimativas_2024_2026_revisoes_rmb.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ibge_revs[(r["cod_ibge_7"], int(r["ano"]))].append(r)

    # Verifica divergencias internas entre edicoes de um mesmo ano ou contra SIDRA 6579
    ibge_rev_deltas: list[dict[str, Any]] = []
    for (c7, yr), items in sorted(ibge_revs.items()):
        pops = sorted({int(x["pop_estimada"]) for x in items})
        sidras = sorted({x["pop_sidra_6579"] for x in items if x["pop_sidra_6579"] != ""})
        if len(pops) > 1 or (sidras and str(pops[0]) not in sidras):
            ibge_rev_deltas.append({"cod_ibge_7": c7, "ano": yr, "pops": pops, "sidra": sidras})

    # 3. Carregar SINISA 2024 RMB consolidado
    sinisa_2024: dict[str, dict[str, str]] = {}
    with (INTERIM / "sinisa_2024_rmb_consolidado.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sinisa_2024[r["cod_ibge_7"]] = r

    # 4. Carregar SIH-RD cobertura mensal + microdados DT_INTER
    sih_cmpt_annual: dict[tuple[str, int], dict[str, int]] = defaultdict(
        lambda: {
            "meses": 0,
            "res_princ": 0,
            "mov_princ": 0,
            "res_sec": 0,
            "res_lt5": 0,
        }
    )
    tabnet_vs_rd_monthly_belem: list[dict[str, Any]] = []
    with (INTERIM / "sih_rd_pa_cobertura_competencia_municipio.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c7 = r["cod_ibge_7"]
            yr = int(r["ano_cmpt"])
            agg = sih_cmpt_annual[(c7, yr)]
            agg["meses"] += 1
            agg["res_princ"] += int(r["aih_res_diag_princ_a00_a09"])
            agg["mov_princ"] += int(r["aih_mov_diag_princ_a00_a09"])
            agg["res_sec"] += int(r["aih_res_diag_sec_apenas_a00_a09"])
            agg["res_lt5"] += int(r["aih_res_lt5_a00_a09"])
            if c7 == "1501402" and r["kw05_tabnet_belem_a00_a09"] != "":
                tabnet_vs_rd_monthly_belem.append(
                    {
                        "ano_mes": r["ano_mes"],
                        "sih_rd_res": int(r["aih_res_diag_princ_a00_a09"]),
                        "kw05_tabnet": int(r["kw05_tabnet_belem_a00_a09"]),
                        "diff": int(r["diff_sih_rd_menos_kw05_tabnet"]),
                    }
                )

    sih_dt_inter_counts: dict[tuple[str, int], int] = defaultdict(int)
    sih_cmpt_by_dt_inter_belem: dict[tuple[str, str], int] = defaultdict(int)
    with (INTERIM / "sih_rd_pa_rmb_a00_a09_2025_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["diag_princ_a00_a09"] == "True" and r["munic_res_6"] and r["dt_inter"]:
                # Map cod6 via lookup
                c6 = r["munic_res_6"]
                dt_yr_s = r["dt_inter"][:4]
                if dt_yr_s.isdigit():
                    sih_dt_inter_counts[(c6, int(dt_yr_s))] += 1
                if c6 == "150140":
                    sih_cmpt_by_dt_inter_belem[(r["ano_cmpt"], dt_yr_s)] += 1

    # 5. Carregar INMET cobertura PA
    inmet_by_st_yr: dict[tuple[str, int], dict[str, str]] = {}
    inmet_extra_summary: list[dict[str, Any]] = []
    with (INTERIM / "inmet_pa_rmb_cobertura_distancias.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            st = r["codigo_estacao"]
            yr = int(r["ano"])
            inmet_by_st_yr[(st, yr)] = r
            if st in ("A201", "A202", "A227", "A213", "A236"):
                inmet_extra_summary.append(
                    {
                        "ano": yr,
                        "codigo_estacao": st,
                        "estacao": r["estacao"],
                        "distancia_belem_km": float(r["distancia_belem_km"]),
                        "municipio_rmb_mais_proximo": r["municipio_rmb_mais_proximo"],
                        "distancia_rmb_min_km": float(r["distancia_rmb_min_km"]),
                        "periodo": f"{r['data_inicio']}..{r['data_fim']}",
                        "precip_completude_pct": float(r["precip_completude_pct"]),
                        "precip_total_mm": float(r["precip_total_mm"]),
                        "temp_media_c_limpa": float(r["temp_media_c_limpa"]) if r["temp_media_c_limpa"] else None,
                    }
                )

    ana_probe = json.loads((SRC08 / "ana_availability_probe.json").read_text(encoding="utf-8"))
    ana_avail_flag = "True" if ana_probe.get("usable_data_obtained") else "False"

    # 6. Construir painel v2 (8x10 = 80 linhas)
    panel_rows: list[dict[str, str]] = []
    mun_latest_2025: dict[str, dict[str, str]] = {}

    for base_r in kw05_rows:
        r = dict(base_r)
        r.update(_empty_new_cols())
        c7 = r["cod_ibge_7"]
        c6 = r["cod_ibge_6"]
        yr = int(r["ano"])
        r["ano_incompleto"] = "False"
        r["ana_hidrologia_disponivel"] = ana_avail_flag

        if yr in (2024, 2025) and (c7, yr) in ibge_revs:
            revs = ibge_revs[(c7, yr)]
            dou_rec = next((x for x in revs if "estimativa_dou" in x["arquivo_origem"]), revs[0])
            last_rec = revs[-1]
            r["ibge_pop_dou_arquivo"] = dou_rec["pop_estimada"]
            r["ibge_pop_ultima_revisao"] = last_rec["pop_estimada"]
            sidra_ok = all(x["diff_vs_sidra_6579"] in ("0", "") for x in revs)
            r["ibge_revisoes_match_sidra6579"] = "True" if sidra_ok else "False"

        if yr == 2024 and c7 in sinisa_2024:
            s24 = sinisa_2024[c7]
            r["painel_proveniencia"] = "KW05_MAIS_KW08_SINISA2024"
            r["sistema_fonte"] = "SINISA"
            r["snis_sinisa_prestador"] = "" if s24["prestador_agua"] == "AUSENTE" else s24["prestador_agua"]
            r["pop_sinisa_dfe0001_ref"] = s24["dfe0001_pop_sinisa"]
            r["sinisa_iag0001"] = s24["iag0001_agua_total_pct"]
            r["sinisa_iag0002"] = s24["iag0002_agua_urbana_pct"]
            r["sinisa_iag2013"] = s24["iag2013_perdas_dist_pct"]
            r["sinisa_ies0001"] = s24["ies0001_esgoto_total_pct"]
            r["sinisa_ies2003"] = s24["ies2003_esgoto_trat_agua_pct"]
            r["sinisa_ies2004"] = s24["ies2004_esgoto_trat_col_pct"]
            # Harmonizados preservam separacao estrita (IN056/IES0001 NAO e harmonizado!)
            r["harm_agua_total_in055_iag0001"] = s24["iag0001_agua_total_pct"]
            r["harm_agua_urbana_in023_iag0002"] = s24["iag0002_agua_urbana_pct"]
            r["harm_perdas_in049_iag2013"] = s24["iag2013_perdas_dist_pct"]
            r["harm_esg_trat_agua_in046_ies2003"] = s24["ies2003_esgoto_trat_agua_pct"]
            r["harm_esg_trat_col_in016_ies2004"] = s24["ies2004_esgoto_trat_col_pct"]
            r["sinisa_gm_2024_abas_respondidas"] = s24["gm_2024_abas_respondidas"]
            r["sinisa_status_completude"] = s24["status_completude_sinisa_2024"]

        elif yr == 2025:
            r["painel_proveniencia"] = "KW05_MAIS_KW08_SIHRD2025"
            r["sinisa_status_completude"] = "NAO_PUBLICADO_SINISA_2025"
            agg = sih_cmpt_annual[(c7, 2025)]
            r["meses_sih_rd_disponiveis"] = str(agg["meses"])
            r["sih_rd_res_cmpt_a00_a09"] = str(agg["res_princ"])
            r["sih_rd_mov_cmpt_a00_a09"] = str(agg["mov_princ"])
            r["sih_rd_res_dt_inter_a00_a09"] = str(sih_dt_inter_counts.get((c6, 2025), 0))
            r["sih_rd_res_lt5_cmpt_a00_a09"] = str(agg["res_lt5"])
            r["sih_rd_res_sec_apenas_a00_a09"] = str(agg["res_sec"])
            if r["pop_ibge"]:
                r["taxa_bruta_sih_rd_res_cmpt_100k"] = str(round(100_000.0 * agg["res_princ"] / float(r["pop_ibge"]), 2))
            st = r["estacao_inmet"]
            if st in ("A201", "A202") and (st, 2025) in inmet_by_st_yr:
                im = inmet_by_st_yr[(st, 2025)]
                r["inmet_kw08_periodo"] = f"{im['data_inicio']}..{im['data_fim']}"
                r["inmet_kw08_precip_acumulada_mm"] = im["precip_total_mm"]
                r["inmet_kw08_precip_completude_pct"] = im["precip_completude_pct"]
                r["inmet_kw08_temp_media_c_limpa"] = im["temp_media_c_limpa"]
            mun_latest_2025[c7] = base_r

        else:
            r["painel_proveniencia"] = "KW05_PRESERVADO"
            if yr <= 2022:
                r["sinisa_status_completude"] = "REGIME_SNIS"
            elif yr == 2023:
                r["sinisa_status_completude"] = "SINISA_2023_KW04"

        panel_rows.append(r)

    # Adicionar 8 linhas de 2026 (ano em curso / parcial)
    for c7 in sorted(mun_latest_2025.keys(), key=lambda k: ["1501402", "1500800", "1504422", "1501501", "1506351", "1506500", "1502400", "1501303"].index(k)):
        ref25 = mun_latest_2025[c7]
        c6 = ref25["cod_ibge_6"]
        revs26 = ibge_revs[(c7, 2026)]
        dou26 = next((x for x in revs26 if "estimativa_dou" in x["arquivo_origem"]), revs26[0])
        last26 = revs26[-1]
        pop26 = int(last26["pop_estimada"])

        r26: dict[str, str] = {col: "" for col in base_cols + NEW_COLS}
        r26["painel_proveniencia"] = "KW08_EXPANSAO_PARCIAL_2026"
        r26["arquivo_historico_original_presente"] = "False"
        r26["cod_ibge_7"] = c7
        r26["cod_ibge_6"] = c6
        r26["municipio"] = ref25["municipio"]
        r26["ano"] = "2026"
        r26["in_rmb_vigente_ano"] = "True"
        r26["in_historico_7_pre2023"] = ref25["in_historico_7_pre2023"]
        r26["pop_ibge"] = str(pop26)
        r26["pop_fonte"] = "IBGE_EST_POP2026_20261029"
        r26["pop_ano_ref"] = "2026"
        r26["pop_regime"] = "POS_CENSO_2022"
        r26["pop_0_4_censo_2022"] = ref25["pop_0_4_censo_2022"]
        r26["sistema_fonte"] = "AUSENTE_SINISA_2025_2026_NAO_PUBLICADO"
        # Baseline estatico Censo 2022 preservado
        for cc in (
            "censo2022_agua_rede_principal_pct",
            "censo2022_esgoto_rede_fossa_lig_pct",
            "censo2022_esgoto_fossa_rudimentar_pct",
            "censo2022_alfabetizacao_15m_pct",
            "censo2022_renda_media_pc_brl",
            "censo2022_renda_mediana_pc_brl",
        ):
            r26[cc] = ref25[cc]
        r26["periodo_covid"] = "pos_covid_2026_parcial"
        r26["is_covid_2020_2022"] = "False"
        st = ref25["estacao_inmet"]
        r26["estacao_inmet"] = st

        r26["ano_incompleto"] = "True"
        r26["ibge_pop_dou_arquivo"] = dou26["pop_estimada"]
        r26["ibge_pop_ultima_revisao"] = last26["pop_estimada"]
        r26["ibge_revisoes_match_sidra6579"] = "NA_2026_EXCEL_OFICIAL"
        r26["sinisa_status_completude"] = "NAO_PUBLICADO_SINISA_2026"

        agg26 = sih_cmpt_annual[(c7, 2026)]
        r26["meses_sih_rd_disponiveis"] = str(agg26["meses"])
        r26["sih_rd_res_cmpt_a00_a09"] = str(agg26["res_princ"])
        r26["sih_rd_mov_cmpt_a00_a09"] = str(agg26["mov_princ"])
        r26["sih_rd_res_dt_inter_a00_a09"] = str(sih_dt_inter_counts.get((c6, 2026), 0))
        r26["sih_rd_res_lt5_cmpt_a00_a09"] = str(agg26["res_lt5"])
        r26["sih_rd_res_sec_apenas_a00_a09"] = str(agg26["res_sec"])
        r26["taxa_bruta_sih_rd_res_cmpt_100k"] = str(round(100_000.0 * agg26["res_princ"] / pop26, 2))

        if st in ("A201", "A202") and (st, 2026) in inmet_by_st_yr:
            im = inmet_by_st_yr[(st, 2026)]
            # Mantem inmet_precip_anual_mm vazio para nao confundir parcial Jan-Out com acumulado anual!
            r26["inmet_precip_completude_pct"] = im["precip_completude_pct"]
            r26["inmet_valido_80pct"] = "True" if float(im["precip_completude_pct"]) >= 80.0 else "False"
            r26["inmet_temp_anomalias_lt15c"] = im["temp_anomalias_lt15c"]
            r26["inmet_temp_media_c_limpa"] = im["temp_media_c_limpa"]
            r26["inmet_kw08_periodo"] = f"{im['data_inicio']}..{im['data_fim']}"
            r26["inmet_kw08_precip_acumulada_mm"] = im["precip_total_mm"]
            r26["inmet_kw08_precip_completude_pct"] = im["precip_completude_pct"]
            r26["inmet_kw08_temp_media_c_limpa"] = im["temp_media_c_limpa"]

        r26["ana_hidrologia_disponivel"] = ana_avail_flag
        panel_rows.append(r26)

    # Ordena por cod_ibge_7 na ordem RMB e ano 2017..2026
    rmb_order = ["1501402", "1500800", "1504422", "1501501", "1506351", "1506500", "1502400", "1501303"]
    panel_rows.sort(key=lambda r: (rmb_order.index(r["cod_ibge_7"]), int(r["ano"])))
    assert len(panel_rows) == 80, f"Esperadas 80 linhas no painel v2, obtidas {len(panel_rows)}"

    out_panel = PROCESSED / "iara_panel_v2_rmb_2017_2026.csv"
    with out_panel.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=base_cols + NEW_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(panel_rows)

    # 7. Gerar matriz de cobertura por dominio/variavel e ano (2017-2026)
    tracked_vars = [
        ("pop_ibge", "Demografia IBGE Estimativas/Censo"),
        ("snis_in055", "SNIS Agua (2017-2022)"),
        ("sinisa_iag0001", "SINISA Agua (2023-2024)"),
        ("sinisa_iag2013", "SINISA Perdas Distribuicao (2023-2024)"),
        ("sinisa_ies0001", "SINISA Esgoto Atendimento (2023-2024)"),
        ("sih_res_atend_total", "DATASUS TabNet AIH Res (2017-2025)"),
        ("sih_rd_res_cmpt_a00_a09", "DATASUS SIH-RD Microdados DBC Res (2025-2026p)"),
        ("ans_cobertura_medica_pct", "ANS Cobertura Suplementar (2017-2025)"),
        ("inmet_precip_completude_pct", "INMET Precipitacao A201/A202 (2017-2026p)"),
    ]
    cov_rows: list[dict[str, Any]] = []
    for var_col, desc in tracked_vars:
        row_c: dict[str, Any] = {"variavel": var_col, "descricao": desc}
        for yr in range(2017, 2027):
            sub = [r for r in panel_rows if int(r["ano"]) == yr]
            n_ok = sum(1 for r in sub if r[var_col] != "")
            row_c[f"y_{yr}"] = f"{n_ok}/8"
        cov_rows.append(row_c)

    out_cov = PROCESSED / "kw08_coverage_matrix.csv"
    with out_cov.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(cov_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(cov_rows)

    # 8. Resumo JSON de integracao e achados empiricos
    sinisa24_summary = [
        {
            "municipio": sinisa_2024[c7]["municipio"],
            "iag0001": float(sinisa_2024[c7]["iag0001_agua_total_pct"]) if sinisa_2024[c7]["iag0001_agua_total_pct"] else None,
            "iag2013": float(sinisa_2024[c7]["iag2013_perdas_dist_pct"]) if sinisa_2024[c7]["iag2013_perdas_dist_pct"] else None,
            "ies0001": float(sinisa_2024[c7]["ies0001_esgoto_total_pct"]) if sinisa_2024[c7]["ies0001_esgoto_total_pct"] else None,
            "gm_abas": int(sinisa_2024[c7]["gm_2024_abas_respondidas"]),
            "status": sinisa_2024[c7]["status_completude_sinisa_2024"],
        }
        for c7 in rmb_order
    ]

    sih_reconcil_2025 = []
    for c7 in rmb_order:
        r25 = next(r for r in panel_rows if r["cod_ibge_7"] == c7 and r["ano"] == "2025")
        tab = int(r25["sih_res_atend_total"])
        rd_cmpt = int(r25["sih_rd_res_cmpt_a00_a09"])
        rd_dt = int(r25["sih_rd_res_dt_inter_a00_a09"])
        sih_reconcil_2025.append(
            {
                "municipio": r25["municipio"],
                "kw05_tabnet_atend_2025": tab,
                "sih_rd_cmpt_2025": rd_cmpt,
                "diff_cmpt_vs_tabnet": rd_cmpt - tab,
                "sih_rd_dt_inter_2025_em_2501_2609": rd_dt,
                "sih_rd_mov_cmpt_2025": int(r25["sih_rd_mov_cmpt_a00_a09"]),
            }
        )

    summary = {
        "mission": "KW-08",
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "panel_v2_shape": {"rows": len(panel_rows), "columns": len(base_cols + NEW_COLS), "municipalities": 8, "years": "2017-2026"},
        "epistemic_guarantees": {
            "ibge_2023_null_preserved": all(r["pop_ibge"] == "" for r in panel_rows if r["ano"] == "2023"),
            "year_2026_flagged_incomplete": all(r["ano_incompleto"] == "True" for r in panel_rows if r["ano"] == "2026"),
            "snis_sinisa_separated": True,
            "sih_res_vs_mov_separated": True,
        },
        "ibge_revisions_2024_2026_deltas_count": len(ibge_rev_deltas),
        "sinisa_2024_rmb": sinisa24_summary,
        "sih_rd_2025_reconciliation_rmb": sih_reconcil_2025,
        "sih_rd_belem_cmpt_by_dt_inter_year": {f"CMPT_{k[0]}_DTINTER_{k[1]}": v for k, v in sorted(sih_cmpt_by_dt_inter_belem.items())},
        "sih_rd_belem_monthly_vs_kw05_tabnet": tabnet_vs_rd_monthly_belem,
        "inmet_key_stations": inmet_extra_summary,
        "ana_usable_data_obtained": bool(ana_probe.get("usable_data_obtained")),
    }
    (PROCESSED / "kw08_integration_summary.json").write_bytes(
        (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print("D_INTEGRATION_DONE: panel_v2=80x" + str(len(base_cols + NEW_COLS)), flush=True)


if __name__ == "__main__":
    main()
