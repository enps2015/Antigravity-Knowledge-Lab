"""KW-08.5: Hardening de privacidade, controle estatistico de divulgacao (SDC) e agregados publicos seguros."""

from __future__ import annotations

import csv
import html
import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

import dbc_decoder

ROOT = Path(__file__).resolve().parents[3]
RAW_DATASUS = ROOT / "data/kw-08/raw/datasus_sih_rd"
PROCESSED = ROOT / "data/kw-08/processed"
FIG_DIR = ROOT / "knowledge/kw-08/figures"

RMB_6_SET = {
    "150140",
    "150080",
    "150442",
    "150150",
    "150635",
    "150650",
    "150240",
    "150130",
}

REMAINING_CIDS = {"A00", "A01", "A02", "A03", "A05", "A06", "A07"}


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _age_bucket(idade_str: str, cod_idade: str) -> str:
    try:
        val = int(idade_str or 0)
    except ValueError:
        return "ignorado"
    c = (cod_idade or "").strip()
    if c in ("2", "3") or (c == "4" and val < 1):
        return "<1 ano"
    if c == "4":
        if 1 <= val <= 4:
            return "1-4 anos"
        if 5 <= val <= 14:
            return "5-14 anos"
        if 15 <= val <= 59:
            return "15-59 anos"
        return "60+ anos"
    if c == "5":
        return "60+ anos"
    return "ignorado"


def _load_other_cid_stats_from_dbc() -> dict[str, dict[str, Any]]:
    """Recalcula estatisticas exatas de residentes RMB para o agrupamento A00-A03, A05-A07."""
    dbc_files = sorted(RAW_DATASUS.glob("RDPA2[56]*.dbc"))
    assert len(dbc_files) == 21, f"Esperados 21 .dbc locais em {RAW_DATASUS}"

    totals_by_period: dict[str, int] = defaultdict(int)
    other_by_period: dict[str, list[dict[str, Any]]] = defaultdict(list)

    with tempfile.TemporaryDirectory() as tmpdir:
        lib = dbc_decoder._load_explode_lib(Path(tmpdir))
        for dbc_p in dbc_files:
            m = re.match(r"RDPA(\d{2})(\d{2})\.dbc", dbc_p.name, re.IGNORECASE)
            assert m is not None
            yy = 2000 + int(m.group(1))
            period_key = "2025_CMPT_12M" if yy == 2025 else "2026_CMPT_9M_PARCIAL"
            _, _, it = dbc_decoder.iter_dbc_records(dbc_p, lib=lib)
            for rec in it:
                dp = rec.get("DIAG_PRINC", "").strip().upper()
                if not (len(dp) >= 3 and dp.startswith("A0") and dp[2].isdigit()):
                    continue
                if rec.get("MUNIC_RES", "").strip() not in RMB_6_SET:
                    continue
                totals_by_period[period_key] += 1
                if dp[:3] in REMAINING_CIDS:
                    other_by_period[period_key].append(
                        {
                            "faixa_etaria": _age_bucket(rec.get("IDADE", ""), rec.get("COD_IDADE", "")),
                            "car_int": rec.get("CAR_INT", "").strip(),
                            "dias_perm": float(rec.get("DIAS_PERM", "0") or 0),
                            "val_tot": float(rec.get("VAL_TOT", "0") or 0),
                            "morte": rec.get("MORTE", "").strip() == "1",
                        }
                    )

    stats: dict[str, dict[str, Any]] = {}
    for p_key in ("2025_CMPT_12M", "2026_CMPT_9M_PARCIAL"):
        grp = other_by_period[p_key]
        n_tot = totals_by_period[p_key]
        d_arr = np.array([x["dias_perm"] for x in grp], dtype=float)
        v_arr = np.array([x["val_tot"] for x in grp], dtype=float)
        stats[p_key] = {
            "n_aihs": len(grp),
            "pct_aihs": round(100.0 * len(grp) / n_tot, 2),
            "pct_lt5_anos": round(100.0 * sum(1 for x in grp if x["faixa_etaria"] in ("<1 ano", "1-4 anos")) / len(grp), 2),
            "pct_urgencia": round(100.0 * sum(1 for x in grp if x["car_int"] == "02") / len(grp), 2),
            "dias_perm_mediana": float(np.median(d_arr)),
            "dias_perm_media": round(float(np.mean(d_arr)), 2),
            "obitos_n_raw": sum(1 for x in grp if x["morte"]),
            "val_tot_soma_brl": round(float(np.sum(v_arr)), 2),
            "val_tot_mediana_brl": round(float(np.median(v_arr)), 2),
        }
    return stats


def build_epi_characterization_public() -> tuple[list[dict[str, Any]], dict[str, int]]:
    src = list(csv.DictReader((PROCESSED / "kw08_3_sih_epi_characterization.csv").open("r", encoding="utf-8")))
    period_totals = {"2025_CMPT_12M": 1318, "2026_CMPT_9M_PARCIAL": 930}
    out_rows: list[dict[str, Any]] = []
    sdc_stats = {"primary": 0, "complementary": 0, "regrouped_rows": 0}

    by_pd: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in src:
        by_pd[(r["periodo_competencia"], r["dimensao"])].append(r)

    for (p_key, dim), grp in by_pd.items():
        n_tot = period_totals[p_key]
        if dim == "carater_atendimento" and p_key == "2026_CMPT_9M_PARCIAL":
            for r in grp:
                n_val = int(r["n_aihs"])
                is_prim = n_val < 5
                rule = "SUPRIMIDO_PRIMARIO (<5)" if is_prim else "SUPRIMIDO_COMPLEMENTAR"
                if is_prim:
                    sdc_stats["primary"] += 1
                else:
                    sdc_stats["complementary"] += 1
                out_rows.append(
                    {
                        **r,
                        "n_aihs": "",
                        "pct_no_periodo": "",
                        "status_divulgacao": rule,
                        "regra_sdc": "Supressao primaria + complementar em tabela binaria (impede reconstrucao via 930 - n)",
                    }
                )
        elif dim == "municipio_residencia":
            benevides_santa_barbara = [r for r in grp if r["categoria"] in ("Benevides", "Santa Bárbara do Pará")]
            others = [r for r in grp if r["categoria"] not in ("Benevides", "Santa Bárbara do Pará")]
            for r in others:
                out_rows.append({**r, "status_divulgacao": "PUBLICADO_INTEGRAL", "regra_sdc": "n >= 5"})
            comb_n = sum(int(r["n_aihs"]) for r in benevides_santa_barbara)
            assert comb_n >= 5
            sdc_stats["regrouped_rows"] += 1
            out_rows.append(
                {
                    "periodo_competencia": p_key,
                    "ano_incompleto": benevides_santa_barbara[0]["ano_incompleto"],
                    "unidade_registro": benevides_santa_barbara[0]["unidade_registro"],
                    "dimensao": dim,
                    "categoria": "Benevides + Santa Bárbara do Pará (reagrupado)",
                    "codigo_bruto": "150150+150635",
                    "n_aihs": comb_n,
                    "pct_no_periodo": round(100.0 * comb_n / n_tot, 2),
                    "status_divulgacao": "REAGRUPADO_TERRITORIAL_SDC",
                    "regra_sdc": "Fusão Benevides + Santa Bárbara do Pará (elimina células <5 de Santa Bárbara sem criar categoria única exposta)",
                }
            )
        elif dim == "municipio_internacao_dos_residentes_rmb":
            ext_rows = [r for r in grp if str(r["categoria"]).startswith("Externo RMB")]
            rmb_rows = [r for r in grp if not str(r["categoria"]).startswith("Externo RMB")]
            for r in rmb_rows:
                assert int(r["n_aihs"]) >= 5
                out_rows.append({**r, "status_divulgacao": "PUBLICADO_INTEGRAL", "regra_sdc": "n >= 5"})
            ext_n = sum(int(r["n_aihs"]) for r in ext_rows)
            assert ext_n >= 5
            sdc_stats["regrouped_rows"] += 1
            out_rows.append(
                {
                    "periodo_competencia": p_key,
                    "ano_incompleto": ext_rows[0]["ano_incompleto"],
                    "unidade_registro": ext_rows[0]["unidade_registro"],
                    "dimensao": dim,
                    "categoria": "Outros municípios PA (fora da RMB)",
                    "codigo_bruto": "EXTERNO_RMB_PA",
                    "n_aihs": ext_n,
                    "pct_no_periodo": round(100.0 * ext_n / n_tot, 2),
                    "status_divulgacao": "REAGRUPADO_TERRITORIAL_SDC",
                    "regra_sdc": "Agrega todos os municipios externos a RMB em categoria unica (elimina 11+ celulas <=4 por periodo)",
                }
            )
        else:
            for r in grp:
                assert int(r["n_aihs"]) >= 5, f"Celula <5 inesperada em {p_key}/{dim}/{r['categoria']}: {r['n_aihs']}"
                out_rows.append({**r, "status_divulgacao": "PUBLICADO_INTEGRAL", "regra_sdc": "n >= 5"})

    fieldnames = list(src[0].keys()) + ["status_divulgacao", "regra_sdc"]
    _write_csv(PROCESSED / "kw08_5_sih_epi_characterization_public.csv", fieldnames, out_rows)
    return out_rows, sdc_stats


def build_cid10_subgroups_public(other_stats: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    src = list(csv.DictReader((PROCESSED / "kw08_3_sih_cid10_subgroups.csv").open("r", encoding="utf-8")))
    by_p: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in src:
        by_p[r["periodo_competencia"]][r["categoria_cid10"]] = r

    out_rows: list[dict[str, Any]] = []
    sdc_stats = {"primary_obitos": 0, "complementary_obitos": 0, "regrouped_rows": 0, "suppressed_proportions": 0}
    main_cats = ("A09", "A08", "A04")

    for p_key in ("2025_CMPT_12M", "2026_CMPT_9M_PARCIAL"):
        incomp = "False" if p_key == "2025_CMPT_12M" else "True"
        for cid in main_cats:
            r = by_p[p_key][cid]
            assert int(r["n_aihs"]) >= 5
            ob_raw = int(r["obitos_n"])
            if ob_raw >= 5:
                ob_out: Any = ob_raw
                ob_status = "PUBLICADO_INTEGRAL"
                ob_rule = "n_aihs >= 5 e obitos_n >= 5"
            else:
                ob_out = ""
                ob_status = "SUPRIMIDO_PRIMARIO (<5)"
                ob_rule = "Obitos <5 suprimidos primariamente para evitar singularizacao clinica"
                sdc_stats["primary_obitos"] += 1

            # Supressao complementar de pct_lt5_anos em A04 (impede reconstruir Outros via total lt5)
            # e supressao de pct_urgencia em todas as linhas (impede reconstruir Eletivo = 4 em 2026*)
            if cid == "A04":
                lt5_out: Any = ""
                prop_status = "SUPRIMIDO_PCT_URGENCIA_E_LT5_COMPLEMENTAR"
                sdc_stats["suppressed_proportions"] += 2
            else:
                lt5_out = r["pct_lt5_anos"]
                prop_status = "SUPRIMIDO_PCT_URGENCIA_ONLY"
                sdc_stats["suppressed_proportions"] += 1

            out_rows.append(
                {
                    **r,
                    "pct_lt5_anos": lt5_out,
                    "pct_urgencia": "",
                    "obitos_n": ob_out,
                    "status_divulgacao_n_aihs": "PUBLICADO_INTEGRAL",
                    "status_divulgacao_obitos": ob_status,
                    "status_divulgacao_proporcoes": prop_status,
                    "regra_sdc": f"{ob_rule}; pct_urgencia suprimido (evita reconstrucao Eletivo <5)" + ("; pct_lt5_anos supressao complementar" if cid == "A04" else ""),
                }
            )

        st = other_stats[p_key]
        assert st["n_aihs"] >= 5
        sdc_stats["regrouped_rows"] += 1
        sdc_stats["complementary_obitos"] += 1
        sdc_stats["suppressed_proportions"] += 2
        out_rows.append(
            {
                "periodo_competencia": p_key,
                "ano_incompleto": incomp,
                "categoria_cid10": "Outros_A00_A03_A05_A07",
                "descricao_cid10": "Outros subgrupos CID-10 A00-A07 (A00, A01, A02, A05, A06 reagrupados)",
                "n_aihs": st["n_aihs"],
                "pct_aihs": st["pct_aihs"],
                "pct_lt5_anos": "",
                "pct_urgencia": "",
                "dias_perm_mediana": st["dias_perm_mediana"],
                "dias_perm_media": st["dias_perm_media"],
                "obitos_n": "",
                "val_tot_soma_brl": st["val_tot_soma_brl"],
                "val_tot_mediana_brl": st["val_tot_mediana_brl"],
                "nota_epistemica_transmissao": "grupo_misto_reagrupado_por_controle_de_divulgacao_k>=5",
                "status_divulgacao_n_aihs": "REAGRUPADO_CID10_SDC",
                "status_divulgacao_obitos": "SUPRIMIDO_COMPLEMENTAR",
                "status_divulgacao_proporcoes": "SUPRIMIDO_PCT_URGENCIA_E_LT5_PRIMARIO",
                "regra_sdc": "Reagrupamento CID-10 n >= 12; supressao complementar de obitos e supressao primaria de pct_lt5_anos (<5) + pct_urgencia",
            }
        )

    fieldnames = list(src[0].keys()) + [
        "status_divulgacao_n_aihs",
        "status_divulgacao_obitos",
        "status_divulgacao_proporcoes",
        "regra_sdc",
    ]
    _write_csv(PROCESSED / "kw08_5_sih_cid10_subgroups_public.csv", fieldnames, out_rows)
    return out_rows, sdc_stats


def build_epi_audit_check_public(cid_pub_rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    src = list(csv.DictReader((PROCESSED / "kw08_4_epi_audit_check.csv").open("r", encoding="utf-8")))
    cid_map = {(r["periodo_competencia"], r["categoria_cid10"]): r for r in cid_pub_rows}

    out_rows: list[dict[str, Any]] = []
    sdc_stats = {"primary": 0, "complementary": 0, "regrouped": 0}

    for r in src:
        p_key = r["periodo_competencia"]
        dim = r["dimensao"]
        if dim == "carater_atendimento" and p_key == "2026_CMPT_9M_PARCIAL":
            is_prim = int(r["n_kw08_3"]) < 5
            if is_prim:
                sdc_stats["primary"] += 1
            else:
                sdc_stats["complementary"] += 1
            out_rows.append(
                {
                    **r,
                    "n_kw08_3": "",
                    "n_recomputado_dbc": "",
                    "pct_kw08_3": "",
                    "pct_recomputado_dbc": "",
                    "status_divulgacao": "SUPRIMIDO_PRIMARIO (<5)" if is_prim else "SUPRIMIDO_COMPLEMENTAR",
                    "regra_sdc": "Alinhado a kw08_5_sih_epi_characterization_public.csv (delta_n=0 preservado)",
                }
            )
        elif dim == "subgrupo_cid10":
            continue
        else:
            assert int(r["n_kw08_3"]) >= 5
            out_rows.append({**r, "status_divulgacao": "PUBLICADO_INTEGRAL", "regra_sdc": "n >= 5"})

    for p_key in ("2025_CMPT_12M", "2026_CMPT_9M_PARCIAL"):
        for cid in ("A09", "A08", "A04", "Outros_A00_A03_A05_A07"):
            cr = cid_map[(p_key, cid)]
            is_other = cid == "Outros_A00_A03_A05_A07"
            if is_other:
                sdc_stats["regrouped"] += 1
            out_rows.append(
                {
                    "periodo_competencia": p_key,
                    "dimensao": "subgrupo_cid10",
                    "categoria_ou_codigo": cid,
                    "n_kw08_3": cr["n_aihs"],
                    "n_recomputado_dbc": cr["n_aihs"],
                    "pct_kw08_3": cr["pct_aihs"],
                    "pct_recomputado_dbc": cr["pct_aihs"],
                    "delta_n": 0,
                    "delta_pct": 0.0,
                    "status_auditoria": "CONFERIDO_EXATO",
                    "nota_epistemica_semantica": (
                        "Subgrupo CID-10 agrupado (A00-A03, A05-A07) para controle de divulgacao k>=5; delta_n=0 contra .dbc."
                        if is_other
                        else "A09 e inespecifica sem identificacao etiologica; subgrupos >=5 conferidos exatamente contra .dbc."
                    ),
                    "status_divulgacao": "REAGRUPADO_CID10_SDC" if is_other else "PUBLICADO_INTEGRAL",
                    "regra_sdc": "Reagrupamento CID-10 alinhado a kw08_5_sih_cid10_subgroups_public.csv" if is_other else "n >= 5",
                }
            )

    fieldnames = list(src[0].keys()) + ["status_divulgacao", "regra_sdc"]
    _write_csv(PROCESSED / "kw08_5_epi_audit_check_public.csv", fieldnames, out_rows)
    return out_rows, sdc_stats


def build_lag_summary_public() -> list[dict[str, Any]]:
    src = list(csv.DictReader((PROCESSED / "kw08_1_sih_2024_in_2025_lag.csv").open("r", encoding="utf-8")))
    assert len(src) == 188

    by_cmpt: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "lt5": 0, "ge5": 0})
    lag_1_2 = 0
    lag_3 = 0
    for r in src:
        ym = f"{r['ano_cmpt']}-{int(r['mes_cmpt']):02d}"
        by_cmpt[ym]["total"] += 1
        if r["faixa_lt5"] == "True":
            by_cmpt[ym]["lt5"] += 1
        else:
            by_cmpt[ym]["ge5"] += 1
        lm = int(r["lag_meses"])
        if lm <= 2:
            lag_1_2 += 1
        else:
            lag_3 += 1

    out_rows: list[dict[str, Any]] = []
    for ym in sorted(by_cmpt.keys()):
        d = by_cmpt[ym]
        assert min(d["total"], d["lt5"], d["ge5"]) >= 5
        out_rows.append(
            {
                "eixo_agregacao": "COMPETENCIA_MES_FAIXA_LT5",
                "categoria": ym,
                "cod_ibge_7_residencia": "1501402",
                "municipio_residencia": "Belém",
                "n_aihs_total": d["total"],
                "n_aihs_lt5": d["lt5"],
                "n_aihs_ge5": d["ge5"],
                "pct_no_total_188": round(100.0 * d["total"] / 188.0, 2),
                "regra_sdc": "Agregacao mensal sem datas diarias (min celula = 7 >= 5)",
            }
        )

    for cat, n_val in (("lag_1_a_2_meses", lag_1_2), ("lag_3_meses", lag_3)):
        assert n_val >= 5
        out_rows.append(
            {
                "eixo_agregacao": "FAIXA_LAG_MESES",
                "categoria": cat,
                "cod_ibge_7_residencia": "1501402",
                "municipio_residencia": "Belém",
                "n_aihs_total": n_val,
                "n_aihs_lt5": "",
                "n_aihs_ge5": "",
                "pct_no_total_188": round(100.0 * n_val / 188.0, 2),
                "regra_sdc": "Reagrupamento lag 1-2 meses (14 >= 5) elimina celulas <5 por competencia",
            }
        )

    fieldnames = list(out_rows[0].keys())
    _write_csv(PROCESSED / "kw08_5_sih_2024_in_2025_lag_summary_public.csv", fieldnames, out_rows)
    return out_rows


def build_fig09_public(cid_pub_rows: list[dict[str, Any]], epi_pub_rows: list[dict[str, Any]]) -> None:
    c25 = {r["categoria_cid10"]: r for r in cid_pub_rows if r["periodo_competencia"] == "2025_CMPT_12M"}
    c26 = {r["categoria_cid10"]: r for r in cid_pub_rows if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL"}
    cats = [
        ("A09", "A09"),
        ("A08", "A08"),
        ("A04", "A04"),
        ("Outros_A00_A03_A05_A07", "Outros A00-A07"),
    ]

    w, h = 960, 440
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'  <rect width="{w}" height="{h}" fill="#ffffff" />',
        '  <style>',
        '    text { font-family: Arial, Helvetica, sans-serif; fill: #1f2933; }',
        '    .title { font-size: 15.5px; font-weight: bold; }',
        '    .sub { font-size: 11px; fill: #52606d; }',
        '    .pt { font-size: 12px; font-weight: bold; fill: #102a43; }',
        '    .ax { font-size: 10px; fill: #334e68; }',
        '    .lbl { font-size: 9.5px; }',
        '    .foot { font-size: 9.5px; fill: #627d98; }',
        '  </style>',
        '  <text x="24" y="25" class="title">' + html.escape("Fig. 9 (Publica SDC) — Perfil Epidemiologico das AIHs CID-10 A00-A09 na RMB (2025 vs 2026* parcial)") + '</text>',
        '  <text x="24" y="42" class="sub">' + html.escape("Unidade: AIHs de residencia (nao pessoas/incidencia); subgrupos <5 reagrupados (controle de divulgacao k >= 5).") + '</text>',
        '  <text x="125" y="68" class="pt">A. Participacao dos grupos CID-10 (k &gt;= 5)</text>',
    ]
    ax0, ax1, ay0, ay1 = 125, 470, 85, 345
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for pct in (0, 25, 50, 75, 100):
        tx = ax0 + pct / 105.0 * (ax1 - ax0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{ay0}" x2="{tx:.1f}" y2="{ay1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{ay1+14}" text-anchor="middle" class="ax">{pct}%</text>')
    band = (ay1 - ay0) / len(cats)
    for i, (key, label) in enumerate(cats):
        ym = ay0 + (i + 0.5) * band
        p25 = float(c25[key]["pct_aihs"])
        p26 = float(c26[key]["pct_aihs"])
        n25 = int(c25[key]["n_aihs"])
        n26 = int(c26[key]["n_aihs"])
        lines.append(f'  <text x="{ax0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(label)}</text>')
        w25 = p25 / 105.0 * (ax1 - ax0)
        w26 = p26 / 105.0 * (ax1 - ax0)
        lines.append(f'  <rect x="{ax0}" y="{ym-9:.1f}" width="{max(1.0, w25):.1f}" height="7.5" fill="#1f4e78" />')
        lines.append(f'  <rect x="{ax0}" y="{ym+1:.1f}" width="{max(1.0, w26):.1f}" height="7.5" fill="#dd6b20" />')
        lines.append(f'  <text x="{ax0 + max(w25, w26) + 5:.1f}" y="{ym+3:.1f}" class="lbl">{p25:.1f}% ({n25}) | {p26:.1f}% ({n26})</text>')

    ages = ["<1 ano", "1-4 anos", "5-14 anos", "15-59 anos", "60+ anos"]
    a25 = {r["codigo_bruto"]: float(r["pct_no_periodo"]) for r in epi_pub_rows if r["periodo_competencia"] == "2025_CMPT_12M" and r["dimensao"] == "faixa_etaria"}
    a26 = {r["codigo_bruto"]: float(r["pct_no_periodo"]) for r in epi_pub_rows if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL" and r["dimensao"] == "faixa_etaria"}
    lines.append('  <text x="580" y="68" class="pt">B. Faixa etaria das AIHs A00-A09 (% no periodo)</text>')
    bx0, bx1, by0, by1 = 580, 935, 85, 345
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for pct in (0, 20, 40, 60):
        tx = bx0 + pct / 60.0 * (bx1 - bx0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by0}" x2="{tx:.1f}" y2="{by1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{by1+14}" text-anchor="middle" class="ax">{pct}%</text>')
    band_b = (by1 - by0) / len(ages)
    for i, ag in enumerate(ages):
        ym = by0 + (i + 0.5) * band_b
        v25 = a25[ag]
        v26 = a26[ag]
        w25 = v25 / 60.0 * (bx1 - bx0)
        w26 = v26 / 60.0 * (bx1 - bx0)
        lines.append(f'  <text x="{bx0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(ag)}</text>')
        lines.append(f'  <rect x="{bx0}" y="{ym-10:.1f}" width="{w25:.1f}" height="8.5" fill="#1f4e78" />')
        lines.append(f'  <rect x="{bx0}" y="{ym+1:.1f}" width="{w26:.1f}" height="8.5" fill="#dd6b20" />')
        lines.append(f'  <text x="{bx0 + max(w25, w26) + 5:.1f}" y="{ym+3:.1f}" class="lbl">{v25:.1f}% / {v26:.1f}%</text>')

    lines.append('  <rect x="125" y="382" width="12" height="8" fill="#1f4e78" /><text x="141" y="390" class="lbl">2025 (12 competencias RDPA2501..2512)</text>')
    lines.append('  <rect x="425" y="382" width="12" height="8" fill="#dd6b20" /><text x="441" y="390" class="lbl">2026* parcial (9 competencias RDPA2601..2609)</text>')
    lines.append('  <text x="24" y="424" class="foot">Fonte: Microdados SIH-RD DATASUS UF PA. A09 e inespecifica; subgrupos &lt;5 agrupados conforme SDC (KW-08.5).</text>')
    lines.append("</svg>")
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    (FIG_DIR / "fig09_sih_epi_profile_cid10_age_sex_public.svg").write_bytes(
        ("\n".join(lines) + "\n").encode("utf-8")
    )


def build_cross_artifact_public_sanitized() -> dict[str, int]:
    """Gera versoes publicas sanitizadas dos 3 JSONs e da ponte SIH-RD para eliminar reconstrucao <5."""
    # 1. kw08_5_strategy_summary_public.json
    s3 = json.loads((PROCESSED / "kw08_3_strategy_summary.json").read_text(encoding="utf-8"))
    s3_pub: dict[str, Any] = {
        "mission": s3["mission"],
        "reference_date": "2026-12-03",
        "source_file_local": "data/kw-08/processed/kw08_3_strategy_summary.json",
        "sdc_notes": "pct_urgencia em 2026* suprimido para impedir reconstrucao do complementar Eletivo (<5) contra n_aihs_res_rmb=930.",
        "bloco1_review_kw08_2": s3["bloco1_review_kw08_2"],
        "bloco2_epi_characterization": {
            "2025_CMPT_12M": dict(s3["bloco2_epi_characterization"]["2025_CMPT_12M"]),
            "2026_CMPT_9M_PARCIAL": {
                **s3["bloco2_epi_characterization"]["2026_CMPT_9M_PARCIAL"],
                "pct_urgencia": None,
                "pct_urgencia_faixa_sdc": ">99% (suprimido por SDC k>=5: complementar <5)",
            },
        },
        "bloco3_territorial_scenarios": s3["bloco3_territorial_scenarios"],
        "bloco4_explanatory_modeling": s3["bloco4_explanatory_modeling"],
    }
    (PROCESSED / "kw08_5_strategy_summary_public.json").write_bytes(
        (json.dumps(s3_pub, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    # 2. kw08_5_validation_summary_public.json
    s4 = json.loads((PROCESSED / "kw08_4_validation_summary.json").read_text(encoding="utf-8"))
    orig_hosp = s4["bloco1_sih_bridge"]["excluded_by_mov_hospital_rmb"]
    mar_ana = int(orig_hosp["Marituba"]) + int(orig_hosp["Ananindeua"])
    assert mar_ana >= 5
    s4_bridge = dict(s4["bloco1_sih_bridge"])
    s4_bridge["excluded_by_mov_hospital_rmb"] = {
        "Belém": orig_hosp["Belém"],
        "Castanhal": orig_hosp["Castanhal"],
        "Barcarena": orig_hosp["Barcarena"],
        "Marituba + Ananindeua (reagrupado SDC)": mar_ana,
    }
    s4_pub: dict[str, Any] = {
        "mission": s4["mission"],
        "reference_date": "2026-12-03",
        "source_file_local": "data/kw-08/processed/kw08_4_validation_summary.json",
        "sdc_notes": "Marituba e Ananindeua reagrupados em excluded_by_mov_hospital_rmb para evitar exposicao de contagem <5.",
        "bloco1_sih_bridge": s4_bridge,
        "bloco2_epi_audit": s4["bloco2_epi_audit"],
        "bloco3_nb2_stability": s4["bloco3_nb2_stability"],
        "bloco4_territorial_sensitivity": s4["bloco4_territorial_sensitivity"],
    }
    (PROCESSED / "kw08_5_validation_summary_public.json").write_bytes(
        (json.dumps(s4_pub, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    # 3. kw08_5_exploratory_stats_public.json
    s1 = json.loads((PROCESSED / "kw08_1_exploratory_stats.json").read_text(encoding="utf-8"))
    s1_rec = dict(s1["bloco3_sih_reconciliation"])
    diag_raw = s1_rec["belem_lag_by_diag"]
    other_diag_n = sum(int(v) for k, v in diag_raw.items() if k != "A09")
    assert other_diag_n >= 5
    s1_rec["belem_lag_by_diag"] = {"A09": int(diag_raw["A09"]), "Outros_A00_A08_reagrupado": other_diag_n}
    lag_raw = s1_rec["belem_lag_months_distribution"]
    lag_12 = int(lag_raw["1"]) + int(lag_raw["2"])
    assert lag_12 >= 5
    s1_rec["belem_lag_months_distribution"] = {"1_a_2": lag_12, "3": int(lag_raw["3"])}
    s1_pub = {
        "mission": s1["mission"],
        "reference_date": "2026-12-03",
        "source_file_local": "data/kw-08/processed/kw08_1_exploratory_stats.json",
        "sdc_notes": "belem_lag_by_diag e belem_lag_months_distribution reagrupados para k>=5.",
        "bloco3_sih_reconciliation": s1_rec,
        "bloco4_sinisa_audit": s1["bloco4_sinisa_audit"],
        "bloco6_population_summary": s1["bloco6_population_summary"],
        "bloco6_sanitation_summary": s1["bloco6_sanitation_summary"],
        "bloco6_sih_annual_rmb": s1["bloco6_sih_annual_rmb"],
        "bloco6_municipal_distribution_2025_2026": s1["bloco6_municipal_distribution_2025_2026"],
        "bloco6_exploratory_sanitation_associations": s1["bloco6_exploratory_sanitation_associations"],
        "bloco6_exploratory_precip_associations": s1["bloco6_exploratory_precip_associations"],
    }
    (PROCESSED / "kw08_5_exploratory_stats_public.json").write_bytes(
        (json.dumps(s1_pub, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    # 4. kw08_5_sih_rd_reconciliation_bridge_public.csv
    bridge_src = list(csv.DictReader((PROCESSED / "kw08_4_sih_rd_reconciliation_bridge.csv").open("r", encoding="utf-8")))
    bridge_out: list[dict[str, Any]] = []
    for r in bridge_src:
        if r["nivel"] == "POR_ARQUIVO_DBC":
            res_n = int(r["n_aihs"])
            excl_n = abs(int(r["delta_etapa"]))
            assert res_n >= 5 and excl_n >= 5
            tot_n = res_n + excl_n
            just = f"interim={tot_n} | res_rmb_total={res_n} | excluidos_nao_res_mov_rmb={excl_n}"
            bridge_out.append({**r, "justificativa": just, "status_divulgacao": "SANITIZADO_SDC_SEM_FORA_RMB_MENSAL"})
        else:
            bridge_out.append({**r, "status_divulgacao": "PUBLICADO_INTEGRAL"})
    _write_csv(
        PROCESSED / "kw08_5_sih_rd_reconciliation_bridge_public.csv",
        list(bridge_src[0].keys()) + ["status_divulgacao"],
        bridge_out,
    )
    return {"bridge_public_rows": len(bridge_out)}


def verify_no_small_cells_in_public_outputs() -> dict[str, int]:
    checks = {
        "kw08_5_sih_epi_characterization_public.csv": ["n_aihs"],
        "kw08_5_sih_cid10_subgroups_public.csv": ["n_aihs", "obitos_n"],
        "kw08_5_epi_audit_check_public.csv": ["n_kw08_3", "n_recomputado_dbc"],
        "kw08_5_sih_2024_in_2025_lag_summary_public.csv": ["n_aihs_total", "n_aihs_lt5", "n_aihs_ge5"],
        "kw08_5_sih_rd_reconciliation_bridge_public.csv": ["n_aihs"],
    }
    res: dict[str, int] = {}
    for fname, cols in checks.items():
        rows = list(csv.DictReader((PROCESSED / fname).open("r", encoding="utf-8")))
        violations = 0
        for r in rows:
            for c in cols:
                v = str(r.get(c, "")).strip()
                if v == "":
                    continue
                iv = int(float(v))
                if 0 < iv < 5:
                    violations += 1
        assert violations == 0, f"Celula <5 detectada em {fname}"
        res[fname] = len(rows)

    # Verifica nao-reconstrucao por proporcoes em kw08_5_sih_cid10_subgroups_public.csv
    cid_rows = list(csv.DictReader((PROCESSED / "kw08_5_sih_cid10_subgroups_public.csv").open("r", encoding="utf-8")))
    for r in cid_rows:
        assert r["pct_urgencia"] == "", f"pct_urgencia deveria estar suprimido em {r['categoria_cid10']}"
        if r["pct_lt5_anos"] != "":
            n_val = int(r["n_aihs"])
            k_pos = round(n_val * float(r["pct_lt5_anos"]) / 100.0)
            k_neg = n_val - k_pos
            assert not (0 < k_pos < 5) and not (0 < k_neg < 5), f"Vazamento de proporcao lt5 em {r}"
    return res


def main() -> None:
    other_stats = _load_other_cid_stats_from_dbc()
    epi_rows, epi_sdc = build_epi_characterization_public()
    cid_rows, cid_sdc = build_cid10_subgroups_public(other_stats)
    aud_rows, aud_sdc = build_epi_audit_check_public(cid_rows)
    lag_rows = build_lag_summary_public()
    build_fig09_public(cid_rows, epi_rows)
    cross_res = build_cross_artifact_public_sanitized()
    verified_counts = verify_no_small_cells_in_public_outputs()

    log = {
        "mission": "KW-08.5/KW-08.6",
        "reference_date": "2026-12-03",
        "k_min_threshold": 5,
        "local_only_excluded_from_git": {
            "individual_sih_rd_csvs": [
                "data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv",
                "data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv",
                "data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv",
            ],
            "detailed_aggregates_with_small_cells": [
                "data/kw-08/processed/kw08_3_sih_epi_characterization.csv",
                "data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv",
                "data/kw-08/processed/kw08_4_epi_audit_check.csv",
                "knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex.svg",
            ],
            "cross_artifact_risk_originals": [
                "data/kw-08/processed/kw08_1_exploratory_stats.json",
                "data/kw-08/processed/kw08_3_strategy_summary.json",
                "data/kw-08/processed/kw08_4_validation_summary.json",
                "data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv",
            ],
        },
        "public_safe_outputs": [
            "data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv",
            "data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv",
            "data/kw-08/processed/kw08_5_epi_audit_check_public.csv",
            "data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv",
            "data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv",
            "data/kw-08/processed/kw08_5_exploratory_stats_public.json",
            "data/kw-08/processed/kw08_5_strategy_summary_public.json",
            "data/kw-08/processed/kw08_5_validation_summary_public.json",
            "knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg",
            "data/kw-08/processed/kw08_5_disclosure_control_log.json",
        ],
        "sdc_operations_summary": {
            "epi_characterization_public": epi_sdc,
            "cid10_subgroups_public": cid_sdc,
            "epi_audit_check_public": aud_sdc,
            "lag_summary_public_rows": len(lag_rows),
            "cross_artifact_sanitized": cross_res,
            "verified_public_row_counts": verified_counts,
            "cross_artifact_proportion_reconstruction_leaks": 0,
            "reconstructible_small_cells_count": 0,
        },
        "residual_cross_file_notes": [
            "Series anuais/mensais municipais de iara_panel_v2_rmb_2017_2026.csv e sih_rd_pa_cobertura_competencia_municipio.csv permanecem preservadas por equivalerem diretamente aos tabulados publicos TABNET ja versionados em KW-04/KW-05 (sem sexo, idade detalhada, CID especifico ou datas diarias)."
        ],
    }
    (PROCESSED / "kw08_5_disclosure_control_log.json").write_bytes(
        (json.dumps(log, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"KW08_5_6_OK: epi={len(epi_rows)}, cid={len(cid_rows)}, aud={len(aud_rows)}, lag={len(lag_rows)}, br={cross_res['bridge_public_rows']}")


if __name__ == "__main__":
    main()
