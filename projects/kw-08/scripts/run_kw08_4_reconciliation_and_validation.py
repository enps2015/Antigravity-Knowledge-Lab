"""KW-08.4: Ponte de Reconciliacao SIH-RD (2425 vs 2248), Auditoria Epi, Estabilidade NB2 e Sensibilidade Territorial."""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dbc_decoder  # noqa: E402

RAW_DATASUS = ROOT / "data/kw-08/raw/datasus_sih_rd"
INTERIM = ROOT / "data/kw-08/interim"
PROCESSED = ROOT / "data/kw-08/processed"

RMB_ORDER: list[tuple[str, str, str]] = [
    ("1501402", "150140", "Belém"),
    ("1500800", "150080", "Ananindeua"),
    ("1504422", "150442", "Marituba"),
    ("1501501", "150150", "Benevides"),
    ("1506351", "150635", "Santa Bárbara do Pará"),
    ("1506500", "150650", "Santa Izabel do Pará"),
    ("1502400", "150240", "Castanhal"),
    ("1501303", "150130", "Barcarena"),
]
C6_SET = {x[1] for x in RMB_ORDER}
C6_NAME = {x[1]: x[2] for x in RMB_ORDER}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).rstrip() for k in fieldnames})


def _age_bucket(idade_s: str, cod_s: str) -> str:
    c = cod_s.strip()
    try:
        v = int(idade_s.strip())
    except ValueError:
        return "ignorado"
    if c in ("2", "3"):
        return "<1 ano"
    if c == "4":
        if v < 1:
            return "<1 ano"
        if v <= 4:
            return "1-4 anos"
        if v <= 14:
            return "5-14 anos"
        if v <= 59:
            return "15-59 anos"
        return "60+ anos"
    if c == "5":
        return "60+ anos"
    return "ignorado"


def bloco1_sih_reconciliation_bridge() -> dict[str, Any]:
    """Bloco 1: Ponte de reconciliacao exata 2.425 (interim) = 2.248 (residentes RMB) + 177 (nao residentes)."""
    interim_rows = list(csv.DictReader((INTERIM / "sih_rd_pa_rmb_a00_a09_2025_2026.csv").open("r", encoding="utf-8")))
    assert len(interim_rows) == 2425

    excluded_rows: list[dict[str, Any]] = []
    by_dbc: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "total_interim": 0,
            "res_rmb_mov_rmb_diag_princ": 0,
            "res_rmb_mov_fora_rmb_diag_princ": 0,
            "res_rmb_total_kw08_3": 0,
            "nao_res_rmb_mov_rmb_excluidos": 0,
            "diag_sec_apenas": 0,
        }
    )

    c_res_mov_in = 0
    c_res_in_mov_out = 0
    c_res_out_mov_in = 0
    c_sec_only = 0
    c_2025_res = 0
    c_2026_res = 0

    for r in interim_rows:
        dbc = r["arquivo_dbc"]
        in_res = r["munic_res_6"] in C6_SET
        in_mov = r["munic_mov_6"] in C6_SET
        princ = r["diag_princ_a00_a09"] == "True"
        by_dbc[dbc]["total_interim"] += 1

        if not princ:
            c_sec_only += 1
            by_dbc[dbc]["diag_sec_apenas"] += 1
            continue

        if in_res and in_mov:
            c_res_mov_in += 1
            by_dbc[dbc]["res_rmb_mov_rmb_diag_princ"] += 1
            by_dbc[dbc]["res_rmb_total_kw08_3"] += 1
        elif in_res and not in_mov:
            c_res_in_mov_out += 1
            by_dbc[dbc]["res_rmb_mov_fora_rmb_diag_princ"] += 1
            by_dbc[dbc]["res_rmb_total_kw08_3"] += 1
        elif (not in_res) and in_mov:
            c_res_out_mov_in += 1
            by_dbc[dbc]["nao_res_rmb_mov_rmb_excluidos"] += 1
            excluded_rows.append(
                {
                    "arquivo_dbc": dbc,
                    "ano_cmpt": r["ano_cmpt"],
                    "mes_cmpt": r["mes_cmpt"],
                    "dt_inter": r["dt_inter"],
                    "munic_res_6": r["munic_res_6"],
                    "munic_mov_6": r["munic_mov_6"],
                    "munic_mov_nome": r["munic_mov_nome"],
                    "diag_princ": r["diag_princ"],
                    "faixa_lt5": r["faixa_lt5"],
                    "sexo": r["sexo"],
                    "ident": r["ident"],
                    "motivo_exclusao_kw08_3": "MUNIC_RES fora da RMB (nao residente internado em hospital da RMB)",
                }
            )

        if in_res and princ:
            if dbc.startswith("RDPA25"):
                c_2025_res += 1
            elif dbc.startswith("RDPA26"):
                c_2026_res += 1

    assert c_sec_only == 0
    assert c_res_mov_in == 2204
    assert c_res_in_mov_out == 44
    assert c_res_out_mov_in == 177
    assert c_2025_res == 1318 and c_2026_res == 930
    assert c_res_mov_in + c_res_in_mov_out == 2248
    assert c_res_mov_in + c_res_in_mov_out + c_res_out_mov_in == 2425
    assert c_res_mov_in + c_res_out_mov_in == 2381  # 1378 (2025) + 1003 (2026*)

    bridge_rows: list[dict[str, Any]] = [
        {
            "nivel": "RESUMO_ETAPA",
            "arquivo_dbc": "RDPA2501..2609.dbc",
            "etapa_filtro": "01_UNIVERSO_INTERIM_KW08",
            "dt_inter_abrangencia": "2024-10..2026-09 (todos em RDPA2501..2609)",
            "criterio_munic_res": "MUNIC_RES in RMB OU MUNIC_MOV in RMB",
            "criterio_diag_princ": "DIAG_PRINC A00-A09 ou DIAG_SEC A00-A09",
            "n_aihs": len(interim_rows),
            "delta_etapa": 0,
            "justificativa": "Tabela sih_rd_pa_rmb_a00_a09_2025_2026.csv (inclui residentes e nao residentes atendidos na RMB).",
        },
        {
            "nivel": "RESUMO_ETAPA",
            "arquivo_dbc": "RDPA2501..2609.dbc",
            "etapa_filtro": "02_DIAGNOSTICO_SECUNDARIO_APENAS",
            "dt_inter_abrangencia": "NA",
            "criterio_munic_res": "NA",
            "criterio_diag_princ": "DIAG_PRINC nao A00-A09 e DIAGSEC* in A00-A09",
            "n_aihs": c_sec_only,
            "delta_etapa": 0,
            "justificativa": "Zero casos na RMB: todos os 2.425 registros tem DIAG_PRINC em A00-A09 (apenas 1 registro acumula tambem secundario A0x).",
        },
        {
            "nivel": "RESUMO_ETAPA",
            "arquivo_dbc": "RDPA2501..2609.dbc",
            "etapa_filtro": "03_EXCLUIDOS_NAO_RESIDENTES_ATENDIDOS_RMB",
            "dt_inter_abrangencia": "2024-10..2026-09",
            "criterio_munic_res": "MUNIC_RES NOT in RMB AND MUNIC_MOV in RMB",
            "criterio_diag_princ": "DIAG_PRINC A00-A09",
            "n_aihs": c_res_out_mov_in,
            "delta_etapa": -c_res_out_mov_in,
            "justificativa": "Origem exata dos 177 registros: internacoes de residentes de fora da RMB (outros municipios do PA/outros estados) em hospitais da RMB.",
        },
        {
            "nivel": "RESUMO_ETAPA",
            "arquivo_dbc": "RDPA2501..2609.dbc",
            "etapa_filtro": "04_CARACTERIZADO_KW08_3_RESIDENTES_RMB_TOTAL",
            "dt_inter_abrangencia": "2024-10..2026-09",
            "criterio_munic_res": "MUNIC_RES in RMB (2.204 em hospitais RMB + 44 em hospitais PA fora da RMB)",
            "criterio_diag_princ": "DIAG_PRINC A00-A09",
            "n_aihs": c_2025_res + c_2026_res,
            "delta_etapa": 0,
            "justificativa": "Total caracterizado na KW-08.3: 1.318 (CMPT 2025, 12m) + 930 (CMPT 2026*, 9m) = 2.248 AIHs de residentes da RMB.",
        },
    ]

    for dbc in sorted(by_dbc.keys()):
        d = by_dbc[dbc]
        bridge_rows.append(
            {
                "nivel": "POR_ARQUIVO_DBC",
                "arquivo_dbc": dbc,
                "etapa_filtro": f"CMPT_20{dbc[4:6]}_{dbc[6:8]}",
                "dt_inter_abrangencia": "Variavel conforme atraso de faturamento",
                "criterio_munic_res": "MUNIC_RES vs MUNIC_MOV",
                "criterio_diag_princ": "DIAG_PRINC A00-A09",
                "n_aihs": d["res_rmb_total_kw08_3"],
                "delta_etapa": -d["nao_res_rmb_mov_rmb_excluidos"],
                "justificativa": (
                    f"interim={d['total_interim']} | res_rmb_total={d['res_rmb_total_kw08_3']} "
                    f"(mov_rmb={d['res_rmb_mov_rmb_diag_princ']} + mov_fora_rmb={d['res_rmb_mov_fora_rmb_diag_princ']}) | "
                    f"excluidos_nao_res_mov_rmb={d['nao_res_rmb_mov_rmb_excluidos']}"
                ),
            }
        )

    write_csv(PROCESSED / "kw08_4_sih_rd_reconciliation_bridge.csv", list(bridge_rows[0].keys()), bridge_rows)
    write_csv(PROCESSED / "kw08_4_sih_rd_excluded_177_nonresidents.csv", list(excluded_rows[0].keys()), excluded_rows)

    return {
        "interim_total": len(interim_rows),
        "res_rmb_total": c_2025_res + c_2026_res,
        "res_rmb_2025": c_2025_res,
        "res_rmb_2026_parcial": c_2026_res,
        "res_rmb_mov_rmb": c_res_mov_in,
        "res_rmb_mov_fora_rmb": c_res_in_mov_out,
        "excluded_nonresidents_mov_rmb": c_res_out_mov_in,
        "excluded_by_year": dict(Counter(r["ano_cmpt"] for r in excluded_rows)),
        "excluded_by_mov_hospital_rmb": dict(Counter(r["munic_mov_nome"] for r in excluded_rows)),
        "excluded_top_origin_munic_res": Counter(r["munic_res_6"] for r in excluded_rows).most_common(8),
        "diag_sec_only": c_sec_only,
    }


def bloco2_epi_audit() -> dict[str, Any]:
    """Bloco 2: Auditoria independente dos percentuais, denominadores, ignorados/zeros e semantica da KW-08.3."""
    kw08_3_freq = list(csv.DictReader((PROCESSED / "kw08_3_sih_epi_characterization.csv").open("r", encoding="utf-8")))
    kw08_3_cid = list(csv.DictReader((PROCESSED / "kw08_3_sih_cid10_subgroups.csv").open("r", encoding="utf-8")))

    dbc_files = sorted(RAW_DATASUS.glob("RDPA2[56]*.dbc"))
    recomp: dict[str, list[dict[str, Any]]] = {"2025_CMPT_12M": [], "2026_CMPT_9M_PARCIAL": []}
    missing_audit: dict[str, Counter[str]] = {p: Counter() for p in recomp}

    with tempfile.TemporaryDirectory() as tmpdir:
        lib = dbc_decoder._load_explode_lib(Path(tmpdir))
        for dbc_p in dbc_files:
            yy = 2000 + int(dbc_p.name[4:6])
            pkey = "2025_CMPT_12M" if yy == 2025 else "2026_CMPT_9M_PARCIAL"
            _, _, it = dbc_decoder.iter_dbc_records(dbc_p, lib=lib)
            for rec in it:
                dp = rec.get("DIAG_PRINC", "").strip().upper()
                if not (len(dp) >= 3 and dp.startswith("A0") and dp[2].isdigit()):
                    continue
                if rec.get("MUNIC_RES", "").strip() not in C6_SET:
                    continue
                ab = _age_bucket(rec.get("IDADE", ""), rec.get("COD_IDADE", ""))
                sx = rec.get("SEXO", "").strip()
                ci = rec.get("CAR_INT", "").strip()
                dias = float(rec.get("DIAS_PERM", "0") or 0)
                val = float(rec.get("VAL_TOT", "0") or 0)
                if ab == "ignorado":
                    missing_audit[pkey]["idade_ignorada"] += 1
                if sx not in ("1", "3"):
                    missing_audit[pkey]["sexo_ignorado"] += 1
                if ci not in ("01", "02"):
                    missing_audit[pkey]["car_int_outro"] += 1
                if dias == 0:
                    missing_audit[pkey]["dias_perm_zero"] += 1
                if val <= 0:
                    missing_audit[pkey]["val_tot_zero_ou_neg"] += 1
                recomp[pkey].append(
                    {"age": ab, "sexo": sx, "car": ci, "morte": rec.get("MORTE", "").strip() == "1", "dias": dias, "val": val, "cid3": dp[:3]}
                )

    audit_rows: list[dict[str, Any]] = []
    kw08_3_idx = {(r["periodo_competencia"], r["dimensao"], r["codigo_bruto"]): (int(r["n_aihs"]), float(r["pct_no_periodo"])) for r in kw08_3_freq}

    for pkey, recs in recomp.items():
        n = len(recs)
        # Conferir idade, sexo, carater, obitos
        checks = [
            ("faixa_etaria", Counter(r["age"] for r in recs), "Denominador = total AIHs no periodo; zero idades ignoradas."),
            ("sexo", Counter(r["sexo"] for r in recs), "Codigos 1=Masculino, 3=Feminino; zero ignorados."),
            ("carater_atendimento", Counter(r["car"] for r in recs), "01=Eletivo, 02=Urgencia; predominio >99% urgencia."),
            ("obito_hospitalar_morte", Counter("Sim" if r["morte"] else "Nao" for r in recs), "SEMANTICA: proporcao de obitos registrados em AIHs (NAO letalidade epidemiologica da doenca)."),
        ]
        for dim, cnt_map, note in checks:
            for code, cnt in sorted(cnt_map.items()):
                pct_rec = round(100.0 * cnt / n, 2)
                exp_n, exp_pct = kw08_3_idx[(pkey, dim, code)]
                audit_rows.append(
                    {
                        "periodo_competencia": pkey,
                        "dimensao": dim,
                        "categoria_ou_codigo": code,
                        "n_kw08_3": exp_n,
                        "n_recomputado_dbc": cnt,
                        "pct_kw08_3": exp_pct,
                        "pct_recomputado_dbc": pct_rec,
                        "delta_n": cnt - exp_n,
                        "delta_pct": round(pct_rec - exp_pct, 4),
                        "status_auditoria": "CONFERIDO_EXATO" if (cnt == exp_n and abs(pct_rec - exp_pct) < 1e-6) else "DIVERGENTE",
                        "nota_epistemica_semantica": note,
                    }
                )

        # Conferir subgrupos CID-10
        cid_kw = {(r["periodo_competencia"], r["categoria_cid10"]): r for r in kw08_3_cid}
        by_cid = Counter(r["cid3"] for r in recs)
        for cid3, cnt in sorted(by_cid.items()):
            pct_rec = round(100.0 * cnt / n, 2)
            kr = cid_kw[(pkey, cid3)]
            audit_rows.append(
                {
                    "periodo_competencia": pkey,
                    "dimensao": "subgrupo_cid10",
                    "categoria_ou_codigo": cid3,
                    "n_kw08_3": int(kr["n_aihs"]),
                    "n_recomputado_dbc": cnt,
                    "pct_kw08_3": float(kr["pct_aihs"]),
                    "pct_recomputado_dbc": pct_rec,
                    "delta_n": cnt - int(kr["n_aihs"]),
                    "delta_pct": round(pct_rec - float(kr["pct_aihs"]), 4),
                    "status_auditoria": "CONFERIDO_EXATO" if cnt == int(kr["n_aihs"]) else "DIVERGENTE",
                    "nota_epistemica_semantica": (
                        "A09 e inespecifica sem identificacao etiologica; A00 (Colera)/A01 (Tifoide) refletem codificacao de AIH e exigem confirmacao laboratorial/SINAN."
                    ),
                }
            )

    assert all(r["status_auditoria"] == "CONFERIDO_EXATO" for r in audit_rows)
    write_csv(PROCESSED / "kw08_4_epi_audit_check.csv", list(audit_rows[0].keys()), audit_rows)
    return {
        "total_checks": len(audit_rows),
        "all_exact_matches": True,
        "missing_or_zero_fields": {k: dict(v) for k, v in missing_audit.items()},
    }


def _load_inmet_a201_2026_monthly() -> dict[str, dict[str, Any]]:
    p = ROOT / "data/kw-08/raw/inmet/inmet_A201_2026.csv"
    by_ym: dict[str, dict[str, float]] = defaultdict(lambda: {"total": 0, "valid": 0, "mm": 0.0})
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hdr_idx = next(i for i, ln in enumerate(lines[:15]) if ln.startswith("Data;Hora UTC"))
    for ln in lines[hdr_idx + 1 :]:
        if not ln.strip():
            continue
        parts = ln.split(";")
        ym = parts[0].strip()[:4] + "-" + parts[0].strip()[5:7]
        by_ym[ym]["total"] += 1
        pv = parts[2].strip().replace(",", ".") if len(parts) > 2 else ""
        if pv and pv not in ("-9999", "-9999.0"):
            try:
                val = float(pv)
                if val >= 0:
                    by_ym[ym]["valid"] += 1
                    by_ym[ym]["mm"] += val
            except ValueError:
                pass
    return {ym: {"mm": round(d["mm"], 1), "ok": (d["valid"] / d["total"] >= 0.8) if d["total"] else False} for ym, d in by_ym.items()}


def bloco3_nb2_stability() -> dict[str, Any]:
    """Bloco 3: Estabilidade da Binomial Negativa convencional e dinamica em Belem."""
    bm = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    pop_belem = {int(r["ano"]): int(r["pop_ibge"]) for r in panel if r["cod_ibge_7"] == "1501402" and r["pop_ibge"] != ""}
    censo22 = pop_belem[2022]

    n = len(bm)
    y = np.array([float(r["sih_res_atend_a00_a09"]) for r in bm])
    t_idx = np.array([float(r["t_idx"]) for r in bm])
    pos22 = np.array([1.0 if r["is_pos_2022_nivel"] == "True" else 0.0 for r in bm])
    mes = np.array([int(r["mes"]) for r in bm])
    yrs = np.array([int(r["ano"]) for r in bm])
    ym_list = [r["ano_mes"] for r in bm]
    offsets = np.array([math.log((pop_belem.get(int(yr), censo22)) / 100_000.0) for yr in yrs])

    inmet26 = _load_inmet_a201_2026_monthly()
    p58 = np.array([float(r["inmet_precip_total_mm"]) if (r["clima_disponivel"] == "True" and r["inmet_precip_total_mm"] != "") else np.nan for r in bm])
    p64 = p58.copy()
    for i, r in enumerate(bm):
        ym = r["ano_mes"]
        if np.isnan(p64[i]) and ym in inmet26 and inmet26[ym]["ok"]:
            p64[i] = float(inmet26[ym]["mm"])

    y_lag1 = np.full(n, np.nan)
    y_lag1[1:] = np.log(y[:-1])

    def _season_cols(kind: str, m_arr: np.ndarray) -> np.ndarray:
        if kind == "harm_k2":
            return np.column_stack([
                np.sin(2 * np.pi * m_arr / 12.0), np.cos(2 * np.pi * m_arr / 12.0),
                np.sin(4 * np.pi * m_arr / 12.0), np.cos(4 * np.pi * m_arr / 12.0),
            ])
        if kind == "harm_k1":
            return np.column_stack([np.sin(2 * np.pi * m_arr / 12.0), np.cos(2 * np.pi * m_arr / 12.0)])
        if kind == "trimestral":
            q2 = np.isin(m_arr, [4, 5, 6]).astype(float)
            q3 = np.isin(m_arr, [7, 8, 9]).astype(float)
            q4 = np.isin(m_arr, [10, 11, 12]).astype(float)
            return np.column_stack([q2, q3, q4])
        if kind == "estacao_chuvosa":
            rainy = np.isin(m_arr, [12, 1, 2, 3, 4, 5]).astype(float)
            return np.column_stack([rainy])
        raise ValueError(kind)

    def _fit_nb2(yk: np.ndarray, X: np.ndarray, offk: np.ndarray) -> tuple[Any, float, float]:
        pois = sm.GLM(yk, X, family=sm.families.Poisson(), offset=offk).fit()
        disp = float(pois.pearson_chi2 / pois.df_resid)
        try:
            mle = sm.NegativeBinomial(yk, X, offset=offk).fit(disp=False, maxiter=200)
            alpha = float(np.clip(mle.params[-1], 1e-4, 5.0))
        except Exception:
            mu = pois.mu
            alpha = float(max(1e-4, np.mean(((yk - mu) ** 2 - mu) / np.maximum(mu ** 2, 1.0))))
        nb = sm.GLM(yk, X, family=sm.families.NegativeBinomial(alpha=alpha), offset=offk).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        return nb, alpha, disp

    scenarios: list[tuple[str, str, np.ndarray, np.ndarray, str]] = [
        ("JANELA_58M_KW05", "harm_k2", p58, np.ones(n, dtype=bool), "2021-01..2025-11 (KW-05)"),
        ("JANELA_64M_KW08", "harm_k2", p64, np.ones(n, dtype=bool), "2021-01..2026-06 (KW-08 estendida)"),
        ("JANELA_64M_SEM_2023", "harm_k2", p64, yrs != 2023, "Exclui 2023 (ano sem IBGE oficial)"),
        ("JANELA_POS2021_52M", "harm_k2", p64, yrs >= 2022, "Exclui pico pandemico 2021"),
        ("JANELA_POS2022_40M", "harm_k2", p64, yrs >= 2023, "Apenas nivel pos-2022 (2023-2026)"),
        ("SAZONAL_HARM_K1", "harm_k1", p64, np.ones(n, dtype=bool), "Sazonalidade harmonica simples (2 termos)"),
        ("SAZONAL_TRIMESTRAL", "trimestral", p64, np.ones(n, dtype=bool), "Dummies trimestrais (Q2, Q3, Q4)"),
        ("SAZONAL_QUADRA_CHUVOSA", "estacao_chuvosa", p64, np.ones(n, dtype=bool), "Binaria Dez-Mai vs Jun-Nov"),
    ]

    # Diagnostico de observacoes influentes na janela KW08_64M lag 0
    m0 = ~np.isnan(p64) & (~np.isnan(y_lag1))
    sc0 = _season_cols("harm_k2", mes)
    X_inf = np.column_stack([np.ones(np.sum(m0)), t_idx[m0], pos22[m0], sc0[m0], p64[m0] / 100.0, y_lag1[m0]])
    nb_inf_glm = sm.GLM(y[m0], X_inf, family=sm.families.NegativeBinomial(alpha=0.0919), offset=offsets[m0]).fit()
    inf_obj = nb_inf_glm.get_influence()
    cooks = inf_obj.cooks_distance[0]
    hats = inf_obj.hat_matrix_diag
    dev_res = nb_inf_glm.resid_deviance
    idx_m0 = np.where(m0)[0]
    top_inf_order = np.argsort(-cooks)
    top_influential = [
        {
            "ano_mes": ym_list[idx_m0[j]],
            "aih": int(y[idx_m0[j]]),
            "cooks_d": round(float(cooks[j]), 4),
            "hat": round(float(hats[j]), 4),
            "resid_deviance": round(float(dev_res[j]), 3),
        }
        for j in top_inf_order[:5]
    ]
    drop_top2_mask = np.ones(n, dtype=bool)
    for j in top_inf_order[:2]:
        drop_top2_mask[idx_m0[j]] = False
    scenarios.append(("SENS_SEM_TOP2_INFLUENTES", "harm_k2", p64, drop_top2_mask, f"Exclui top-2 influentes ({top_influential[0]['ano_mes']}, {top_influential[1]['ano_mes']})"))

    rows_out: list[dict[str, Any]] = []
    for s_name, seas_k, p_arr, base_mask, s_desc in scenarios:
        seas_mat = _season_cols(seas_k, mes)
        for is_dyn in (False, True):
            for lag in (0, 1, 2, 3):
                p_l = np.full(n, np.nan)
                if lag == 0:
                    p_l[:] = p_arr
                else:
                    p_l[lag:] = p_arr[:-lag]
                mask = base_mask & (~np.isnan(p_l))
                if is_dyn:
                    mask = mask & (~np.isnan(y_lag1))

                yk = y[mask]
                offk = offsets[mask]
                cols = [np.ones(len(yk)), t_idx[mask]]
                if np.unique(pos22[mask]).size > 1:
                    cols.append(pos22[mask])
                for c_j in range(seas_mat.shape[1]):
                    cols.append(seas_mat[mask, c_j])
                p_col_idx = len(cols)
                cols.append(p_l[mask] / 100.0)
                if is_dyn:
                    phi_col_idx = len(cols)
                    cols.append(y_lag1[mask])
                else:
                    phi_col_idx = -1
                X = np.column_stack(cols)

                nb_fit, alpha_est, pois_disp = _fit_nb2(yk, X, offk)
                b_p = float(nb_fit.params[p_col_idx])
                ci_p = nb_fit.conf_int()[p_col_idx]
                p_val = float(nb_fit.pvalues[p_col_idx])
                lb6 = float(acorr_ljungbox(nb_fit.resid_pearson, lags=[6], return_df=True)["lb_pvalue"].iloc[0])
                lb12 = float(acorr_ljungbox(nb_fit.resid_pearson, lags=[12], return_df=True)["lb_pvalue"].iloc[0]) if len(yk) > 20 else math.nan

                phi_v = float(nb_fit.params[phi_col_idx]) if is_dyn else ""
                phi_p = float(nb_fit.pvalues[phi_col_idx]) if is_dyn else ""

                rows_out.append(
                    {
                        "cenario_estabilidade": s_name,
                        "descricao": s_desc,
                        "modelo": "NB2_Dinamico_HAC" if is_dyn else "NB2_Convencional_HAC",
                        "sazonalidade": seas_k,
                        "lag_meses": lag,
                        "n_obs": int(len(yk)),
                        "poisson_dispersao": round(pois_disp, 3),
                        "nb2_alpha": round(alpha_est, 4),
                        "nb2_aic": round(float(nb_fit.aic), 2),
                        "irr_por_100mm": round(math.exp(b_p), 4),
                        "irr_ci95": f"[{round(math.exp(float(ci_p[0])), 4)}, {round(math.exp(float(ci_p[1])), 4)}]",
                        "p_valor_hac": round(p_val, 4),
                        "phi_logY_lag1": round(phi_v, 4) if is_dyn else "",
                        "phi_p_valor": round(phi_p, 4) if is_dyn else "",
                        "ljungbox_lag6_p": round(lb6, 4),
                        "ljungbox_lag12_p": round(lb12, 4) if not math.isnan(lb12) else "",
                    }
                )

    write_csv(PROCESSED / "kw08_4_nb2_stability_diagnostics.csv", list(rows_out[0].keys()), rows_out)

    # Resumir intervalos de IRR observados entre todos os 72 ajustes (9 cenarios x 2 modelos x 4 lags)
    irrs_all = [r["irr_por_100mm"] for r in rows_out]
    min_p_all = min(r["p_valor_hac"] for r in rows_out)
    sig_at_05 = sum(1 for r in rows_out if r["p_valor_hac"] < 0.05)
    return {
        "total_models_evaluated": len(rows_out),
        "irr_min": min(irrs_all),
        "irr_max": max(irrs_all),
        "min_p_valor_hac": min_p_all,
        "count_p_lt_005_uncorrected": sig_at_05,
        "top5_influential_months": top_influential,
        "note": "Em serie mensal curta (n=40..64), Ljung-Box >= 0.05 nao valida causalidade nem garante ausencia de vies de Nickell-Hurwicz na dinamica AR.",
    }


def bloco4_territorial_sensitivity() -> dict[str, Any]:
    """Bloco 4: Matriz de sensibilidade territorial (pesos, normalizacoes, exclusoes e comparabilidade)."""
    vuln = list(csv.DictReader((PROCESSED / "kw08_3_territorial_vulnerability_matrix.csv").open("r", encoding="utf-8")))
    muns = [r["municipio"] for r in vuln]
    c7s = [r["cod_ibge_7"] for r in vuln]

    def _norm_minmax(vals: list[float]) -> list[float]:
        lo, hi = min(vals), max(vals)
        return [(v - lo) / (hi - lo) if hi > lo else 0.0 for v in vals]

    def _norm_z(vals: list[float]) -> list[float]:
        arr = np.array(vals, dtype=float)
        sd = float(np.std(arr, ddof=0))
        return [float((v - np.mean(arr)) / sd) if sd > 0 else 0.0 for v in arr]

    def _norm_rank(vals: list[float]) -> list[float]:
        # Maior valor = maior score (1..n)/n
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        out = [0.0] * len(vals)
        for rk, i in enumerate(order, 1):
            out[i] = rk / len(vals)
        return out

    def _ranks(scores: list[float]) -> list[int]:
        order = sorted(range(len(scores)), key=lambda i: -scores[i])
        rks = [0] * len(scores)
        for rk, i in enumerate(order, 1):
            rks[i] = rk
        return rks

    def_ag = [float(r["censo2022_deficit_agua_rede_pct"]) for r in vuln]
    def_es = [float(r["censo2022_deficit_esgoto_ligado_pct"]) for r in vuln]
    rud_es = [float(r["censo2022_fossa_rudimentar_pct"]) for r in vuln]
    t_sus = [float(r["taxa_sus_dep_100k_2025"]) for r in vuln]
    t_lt5 = [float(r["taxa_lt5_100k_censo2022_2025"]) for r in vuln]
    pop25 = [float(r["pop_2025"]) for r in vuln]
    sih25 = [float(r["sih_res_2025"]) for r in vuln]
    gap = [100.0 - float(r["cobertura_media_7vars_2017_2026_pct"]) for r in vuln]
    no_inm = [0.0 if r["inmet_estacao_propria"] == "True" else 1.0 for r in vuln]
    no_ies = [0.0 if r["sinisa2024_ies0001_disponivel"] == "True" else 1.0 for r in vuln]
    no_hosp = [1.0 if int(r["sih_loc_2025"]) == 0 else 0.0 for r in vuln]

    def _comb(norm_fn: Any, series_list: list[list[float]], weights: list[float]) -> list[int]:
        normed = [norm_fn(s) for s in series_list]
        sc = [sum(weights[k] * normed[k][i] for k in range(len(series_list))) for i in range(8)]
        return _ranks(sc)

    # Cenario A variacoes
    rk_A_mm_eq = _comb(_norm_minmax, [def_ag, def_es, rud_es], [1 / 3, 1 / 3, 1 / 3])
    rk_A_z_eq = _comb(_norm_z, [def_ag, def_es, rud_es], [1 / 3, 1 / 3, 1 / 3])
    rk_A_rk_eq = _comb(_norm_rank, [def_ag, def_es, rud_es], [1 / 3, 1 / 3, 1 / 3])
    rk_A_mm_204040 = _comb(_norm_minmax, [def_ag, def_es, rud_es], [0.2, 0.4, 0.4])
    rk_A_mm_502525 = _comb(_norm_minmax, [def_ag, def_es, rud_es], [0.5, 0.25, 0.25])

    # Cenario B variacoes
    rk_B_mm_5050 = _comb(_norm_minmax, [t_sus, t_lt5], [0.5, 0.5])
    rk_B_z_5050 = _comb(_norm_z, [t_sus, t_lt5], [0.5, 0.5])
    rk_B_rk_5050 = _comb(_norm_rank, [t_sus, t_lt5], [0.5, 0.5])
    rk_B_mm_7030 = _comb(_norm_minmax, [t_sus, t_lt5], [0.7, 0.3])
    rk_B_mm_3070 = _comb(_norm_minmax, [t_sus, t_lt5], [0.3, 0.7])

    # Cenario C variacoes
    rk_C_mm_5050 = _comb(_norm_minmax, [pop25, sih25], [0.5, 0.5])
    rk_C_rk_5050 = _comb(_norm_rank, [pop25, sih25], [0.5, 0.5])

    # Cenario D variacoes
    serv_gap = [0.5 * (no_ies[i] + no_hosp[i]) for i in range(8)]
    rk_D_mm_eq = _comb(_norm_minmax, [gap, no_inm, serv_gap], [1 / 3, 1 / 3, 1 / 3])
    rk_D_mm_502525 = _comb(_norm_minmax, [gap, no_inm, serv_gap], [0.5, 0.25, 0.25])

    # Teste de estresse substituindo Censo 2022 por SINISA 2024 (IAG0001 + IES0001) nos 5 municipios com dado completo
    idx_sin5 = [i for i in range(8) if vuln[i]["sinisa2024_ies0001_disponivel"] == "True"]
    def_sin_ag = [100.0 - float(vuln[i]["sinisa2024_iag0001_pct"]) for i in idx_sin5]
    def_sin_es = [100.0 - float(vuln[i]["sinisa2024_ies0001_pct"]) for i in idx_sin5]
    n_ag5 = _norm_minmax(def_sin_ag)
    n_es5 = _norm_minmax(def_sin_es)
    sc_sin5 = [0.5 * (n_ag5[k] + n_es5[k]) for k in range(len(idx_sin5))]
    rks_sin5_sub = _ranks(sc_sin5)
    sin5_map = {idx_sin5[k]: rks_sin5_sub[k] for k in range(len(idx_sin5))}

    sens_rows: list[dict[str, Any]] = []
    for i in range(8):
        pos_A = [rk_A_mm_eq[i], rk_A_z_eq[i], rk_A_rk_eq[i], rk_A_mm_204040[i], rk_A_mm_502525[i]]
        pos_B = [rk_B_mm_5050[i], rk_B_z_5050[i], rk_B_rk_5050[i], rk_B_mm_7030[i], rk_B_mm_3070[i]]
        pos_base_abcd = [rk_A_mm_eq[i], rk_B_mm_5050[i], rk_C_mm_5050[i], rk_D_mm_eq[i]]
        amp_a = max(pos_A) - min(pos_A)
        amp_b = max(pos_B) - min(pos_B)
        amp_abcd = max(pos_base_abcd) - min(pos_base_abcd)
        sens_rows.append(
            {
                "cod_ibge_7": c7s[i],
                "municipio": muns[i],
                "pos_A_minmax_eq": rk_A_mm_eq[i],
                "pos_A_zscore_eq": rk_A_z_eq[i],
                "pos_A_rank_eq": rk_A_rk_eq[i],
                "pos_A_pesos_20_40_40": rk_A_mm_204040[i],
                "pos_A_pesos_50_25_25": rk_A_mm_502525[i],
                "amplitude_intra_A": amp_a,
                "pos_B_minmax_eq": rk_B_mm_5050[i],
                "pos_B_zscore_eq": rk_B_z_5050[i],
                "pos_B_rank_eq": rk_B_rk_5050[i],
                "pos_B_pesos_70_30": rk_B_mm_7030[i],
                "pos_B_pesos_30_70": rk_B_mm_3070[i],
                "amplitude_intra_B": amp_b,
                "pos_C_minmax_eq": rk_C_mm_5050[i],
                "pos_C_rank_eq": rk_C_rk_5050[i],
                "pos_D_minmax_eq": rk_D_mm_eq[i],
                "pos_D_pesos_50_25_25": rk_D_mm_502525[i],
                "pos_SINISA_2024_subamostra_n5": sin5_map.get(i, "EXCLUIDO_IES0001_AUSENTE"),
                "amplitude_entre_cenarios_A_D": amp_abcd,
                "estabilidade_intra_cenarios": "ESTAVEL (amp<=1)" if max(amp_a, amp_b) <= 1 else "SENSIVEL_A_PESOS_OU_ESCALA",
            }
        )

    write_csv(PROCESSED / "kw08_4_territorial_sensitivity_matrix.csv", list(sens_rows[0].keys()), sens_rows)
    return {"territorial_sensitivity": sens_rows}


def main() -> None:
    print("== KW-08.4: Reconciliacao Epidemiologica e Validacao IARA ==", flush=True)
    b1 = bloco1_sih_reconciliation_bridge()
    print(f"  Bloco 1 OK: {b1['interim_total']} = {b1['res_rmb_total']} res RMB + {b1['excluded_nonresidents_mov_rmb']} nao-res atendidos na RMB", flush=True)

    b2 = bloco2_epi_audit()
    print(f"  Bloco 2 OK: {b2['total_checks']} verificacoes exatas={b2['all_exact_matches']}", flush=True)

    b3 = bloco3_nb2_stability()
    print(f"  Bloco 3 OK: {b3['total_models_evaluated']} modelos avaliados, IRR=[{b3['irr_min']}, {b3['irr_max']}], min_p={b3['min_p_valor_hac']}", flush=True)

    b4 = bloco4_territorial_sensitivity()
    print(f"  Bloco 4 OK: 8 municipios na matriz de sensibilidade", flush=True)

    summary = {
        "mission": "KW-08.4",
        "generated_at": now_iso(),
        "bloco1_sih_bridge": b1,
        "bloco2_epi_audit": b2,
        "bloco3_nb2_stability": b3,
        "bloco4_territorial_sensitivity": b4["territorial_sensitivity"],
    }
    (PROCESSED / "kw08_4_validation_summary.json").write_bytes(
        (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print("KW08_4_DONE", flush=True)


if __name__ == "__main__":
    main()
