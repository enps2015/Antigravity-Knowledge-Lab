"""KW-08.2: Auditoria da Matriz, Robustez Temporal Belem, Sensibilidade LOO Saneamento e Taxonomia de Ausencias."""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import html
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import statsmodels.api as sm
from scipy import stats
from statsmodels.regression.linear_model import GLSAR
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf, adfuller, pacf

ROOT = Path(__file__).resolve().parents[3]
PROCESSED = ROOT / "data/kw-08/processed"
FIG_DIR = ROOT / "knowledge/kw-08/figures"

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
C7_LIST = [x[0] for x in RMB_ORDER]
C7_NAME = {x[0]: x[2] for x in RMB_ORDER}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).rstrip() for k in fieldnames})


def write_svg(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = [ln.rstrip(" \t") for ln in lines]
    txt = "\n".join(cleaned) + "\n"
    ET.fromstring(txt)
    path.write_bytes(txt.encode("utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_float(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    return float(v)


def _moving_block_bootstrap_spearman(
    x: np.ndarray, y: np.ndarray, block_len: int = 6, n_boot: int = 2000, seed: int = 42
) -> dict[str, Any]:
    """Moving-block bootstrap preservando autocorrelacao de curto prazo."""
    n = len(x)
    rho_obs = float(stats.spearmanr(x, y).statistic)
    rng = np.random.default_rng(seed)
    n_blocks = math.ceil(n / block_len)
    max_start = max(1, n - block_len + 1)

    boot_rhos: list[float] = []
    # Para p-valor empirico sob H0 com estrutura serial: permutacao circular de blocos em x vs y
    k_blocks = max(2, n // block_len)
    for _ in range(n_boot):
        starts = rng.integers(0, max_start, size=n_blocks)
        idx = np.concatenate([np.arange(s, min(s + block_len, n)) for s in starts])[:n]
        xb, yb = x[idx], y[idx]
        if len(np.unique(xb)) > 2 and len(np.unique(yb)) > 2:
            boot_rhos.append(float(stats.spearmanr(xb, yb).statistic))

    # Permutacao em blocos para testar H0 preservando dependencia intra-bloco
    blocks_x = [x[i : i + block_len] for i in range(0, k_blocks * block_len, block_len)]
    rem = n - k_blocks * block_len
    if rem > 0:
        blocks_x.append(x[k_blocks * block_len :])
    perm_rhos: list[float] = []
    for _ in range(n_boot):
        order = rng.permutation(len(blocks_x))
        xp = np.concatenate([blocks_x[i] for i in order])
        perm_rhos.append(float(stats.spearmanr(xp, y).statistic))

    ci_lo, ci_hi = np.percentile(boot_rhos, [2.5, 97.5])
    perm_arr = np.asarray(perm_rhos)
    p_emp = float((np.sum(np.abs(perm_arr) >= abs(rho_obs)) + 1.0) / (len(perm_arr) + 1.0))
    return {
        "rho": round(rho_obs, 4),
        "mbb_ci95_low": round(float(ci_lo), 4),
        "mbb_ci95_high": round(float(ci_hi), 4),
        "block_perm_p": round(p_emp, 4),
    }


def _load_inmet_a201_2026_monthly() -> dict[str, dict[str, Any]]:
    """Extrai precipitacao mensal observada de Jan-Out 2026 a partir de data/kw-08/raw/inmet/inmet_A201_2026.csv."""
    p = ROOT / "data/kw-08/raw/inmet/inmet_A201_2026.csv"
    if not p.is_file():
        return {}
    by_ym: dict[str, dict[str, float]] = defaultdict(lambda: {"total_hours": 0, "valid_hours": 0, "precip_mm": 0.0})
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    hdr_idx = next(i for i, ln in enumerate(lines[:15]) if ln.startswith("Data;Hora UTC"))
    for ln in lines[hdr_idx + 1 :]:
        if not ln.strip():
            continue
        parts = ln.split(";")
        dt_str = parts[0].strip()  # YYYY/MM/DD
        if len(dt_str) < 7:
            continue
        ym = dt_str[:4] + "-" + dt_str[5:7]
        by_ym[ym]["total_hours"] += 1
        pv = parts[2].strip().replace(",", ".") if len(parts) > 2 else ""
        if pv and pv not in ("-9999", "-9999.0"):
            try:
                val = float(pv)
                if val >= 0:
                    by_ym[ym]["valid_hours"] += 1
                    by_ym[ym]["precip_mm"] += val
            except ValueError:
                pass
    out = {}
    for ym, d in sorted(by_ym.items()):
        comp = round(100.0 * d["valid_hours"] / d["total_hours"], 2) if d["total_hours"] else 0.0
        out[ym] = {"precip_mm": round(d["precip_mm"], 1), "completude_pct": comp, "valido_80pct": comp >= 80.0}
    return out


def bloco1_matrix_audit() -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Bloco 1: Auditoria estrutural de kw08_1_municipal_scientific_matrix.csv e derivacao wide."""
    long_path = PROCESSED / "kw08_1_municipal_scientific_matrix.csv"
    long_rows = list(csv.DictReader(long_path.open("r", encoding="utf-8")))
    panel_v2 = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))

    assert len(long_rows) == 640
    keys = [(r["cod_ibge_7"], r["ano_referencia"], r["variavel"]) for r in long_rows]
    dup_count = len(keys) - len(set(keys))
    assert dup_count == 0, f"Chaves duplicadas detectadas: {dup_count}"

    muns = sorted({r["cod_ibge_7"] for r in long_rows})
    years = sorted({int(r["ano_referencia"]) for r in long_rows})
    vars_set = sorted({r["variavel"] for r in long_rows})

    # Distincao entre ausentes vs zeros reais
    zero_rows = [r for r in long_rows if r["valor"] in ("0", "0.0") and r["dado_ausente"] == "False"]
    miss_rows = [r for r in long_rows if r["dado_ausente"] == "True"]
    bad_miss = [r for r in long_rows if (r["valor"] == "") != (r["dado_ausente"] == "True")]
    assert len(bad_miss) == 0

    # Verificar unidades e fontes por variavel
    var_profiles: dict[str, dict[str, Any]] = {}
    for v in vars_set:
        sub = [r for r in long_rows if r["variavel"] == v]
        var_profiles[v] = {
            "total_rows": len(sub),
            "observed_count": sum(1 for r in sub if r["dado_ausente"] == "False"),
            "missing_count": sum(1 for r in sub if r["dado_ausente"] == "True"),
            "explicit_zero_count": sum(1 for r in sub if r["valor"] in ("0", "0.0")),
            "units": sorted({r["unidade"] for r in sub}),
            "systems": sorted({r["sistema_origem"] for r in sub}),
            "sources": sorted({r["fonte"] for r in sub}),
            "comparabilities": sorted({r["status_comparabilidade"] for r in sub}),
        }

    # Derivar matriz wide analitica (80 linhas) sem descartar metadados de sistema/ano_incompleto/denominador
    grouped: dict[tuple[str, int], dict[str, dict[str, str]]] = defaultdict(dict)
    for r in long_rows:
        grouped[(r["cod_ibge_7"], int(r["ano_referencia"]))][r["variavel"]] = r
    pmap = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel_v2}

    wide_rows: list[dict[str, str]] = []
    for c7 in C7_LIST:
        for yr in range(2017, 2027):
            cell = grouped[(c7, yr)]
            pv2 = pmap[(c7, yr)]
            pop_r = cell["populacao"]
            ag_r = cell["abastecimento_agua"]
            es_r = cell["coleta_esgoto"]
            tr_r = cell["tratamento_esgoto"]
            res_r = cell["internacoes_a00_a09_residencia"]
            loc_r = cell["internacoes_a00_a09_local_atendimento"]
            pr_r = cell["precipitacao"]
            cov_r = cell["cobertura_variaveis_pct"]

            wide_rows.append(
                {
                    "cod_ibge_7": c7,
                    "cod_ibge_6": pop_r["cod_ibge_6"],
                    "municipio": pop_r["municipio"],
                    "ano_referencia": str(yr),
                    "ano_incompleto": pop_r["ano_incompleto"],
                    "populacao": pop_r["valor"],
                    "populacao_fonte": pop_r["fonte"],
                    "populacao_regime": pop_r["sistema_origem"],
                    "abastecimento_agua_pct": ag_r["valor"],
                    "abastecimento_agua_sistema": ag_r["sistema_origem"],
                    "abastecimento_agua_fonte": ag_r["fonte"],
                    "abastecimento_agua_comparabilidade": ag_r["status_comparabilidade"],
                    "coleta_esgoto_pct": es_r["valor"],
                    "coleta_esgoto_sistema": es_r["sistema_origem"],
                    "coleta_esgoto_fonte": es_r["fonte"],
                    "coleta_esgoto_comparabilidade": es_r["status_comparabilidade"],
                    "tratamento_esgoto_agua_pct": tr_r["valor"],
                    "tratamento_esgoto_sistema": tr_r["sistema_origem"],
                    "internacoes_a00_a09_residencia_aih": res_r["valor"],
                    "internacoes_residencia_fonte": res_r["fonte"],
                    "internacoes_residencia_granularidade": res_r["granularidade_temporal"],
                    "internacoes_a00_a09_local_atendimento_aih": loc_r["valor"],
                    "internacoes_local_fonte": loc_r["fonte"],
                    "taxa_bruta_res_100k": pv2["taxa_bruta_100k"] if yr < 2026 else pv2["taxa_bruta_sih_rd_res_cmpt_100k"],
                    "taxa_sus_dep_res_100k": pv2["taxa_bruta_sus_dep_100k"],
                    "sih_res_atend_lt5": pv2["sih_res_atend_lt5"] if yr < 2026 else pv2["sih_rd_res_lt5_cmpt_a00_a09"],
                    "pop_0_4_censo_2022_ref": pv2["pop_0_4_censo_2022"],
                    "precipitacao_mm": pr_r["valor"],
                    "precipitacao_fonte": pr_r["fonte"],
                    "precipitacao_granularidade": pr_r["granularidade_temporal"],
                    "cobertura_variaveis_pct": cov_r["valor"],
                }
            )

    wide_path = PROCESSED / "kw08_2_municipal_analytical_matrix_wide.csv"
    write_csv(wide_path, list(wide_rows[0].keys()), wide_rows)

    audit_meta = {
        "mission": "KW-08.2",
        "block": "B1",
        "audited_file": "data/kw-08/processed/kw08_1_municipal_scientific_matrix.csv",
        "audited_file_sha256": sha256_file(long_path),
        "long_rows": len(long_rows),
        "wide_rows": len(wide_rows),
        "unique_municipalities": len(muns),
        "years_covered": years,
        "variables_count": len(vars_set),
        "duplicate_composite_keys": dup_count,
        "independent_observations_warning": (
            "As 640 linhas da matriz long NAO representam 640 observacoes independentes: "
            "sao 8 unidades municipais observadas longitudinalmente em 10 anos e 8 conceitos/variaveis."
        ),
        "missing_vs_zero_audit": {
            "missing_cells_total": len(miss_rows),
            "explicit_zero_cells_total": len(zero_rows),
            "explicit_zero_variables": dict(Counter(r["variavel"] for r in zero_rows)),
            "strict_null_vs_zero_consistency": True,
        },
        "variable_metadata": var_profiles,
    }
    (PROCESSED / "kw08_2_municipal_matrix_wide_metadata.json").write_bytes(
        (json.dumps(audit_meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return audit_meta, wide_rows


def bloco2_belem_time_series() -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    """Bloco 2: Diagnostico temporal de Belem (STL, ACF/PACF, HAC, GLSAR, MBB) para lags 0..3."""
    rows = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    n = len(rows)
    assert n == 66

    y = np.array([float(r["sih_res_atend_a00_a09"]) for r in rows])
    y_log = np.log(y)
    t_idx = np.array([float(r["t_idx"]) for r in rows])
    pos22 = np.array([1.0 if r["is_pos_2022_nivel"] == "True" else 0.0 for r in rows])
    months_num = np.array([int(r["mes"]) for r in rows])
    ym_list = [r["ano_mes"] for r in rows]

    # Matriz de desenho para tendencia + quebra 2023 + sazonalidade harmonica (k=1,2)
    sin1 = np.sin(2.0 * np.pi * months_num / 12.0)
    cos1 = np.cos(2.0 * np.pi * months_num / 12.0)
    sin2 = np.sin(4.0 * np.pi * months_num / 12.0)
    cos2 = np.cos(4.0 * np.pi * months_num / 12.0)
    X_ts = np.column_stack([np.ones(n), t_idx, pos22, sin1, cos1, sin2, cos2])

    # 1. Decomposicao STL em y e y_log
    stl_y = STL(y, period=12, robust=True).fit()
    ols_ts_y = sm.OLS(y, X_ts).fit()
    ols_ts_log = sm.OLS(y_log, X_ts).fit()
    y_resid = ols_ts_y.resid
    y_log_resid = ols_ts_log.resid

    # Teste de estacionariedade (ADF) & Ljung-Box antes/depois do ajuste
    adf_orig = adfuller(y_log, autolag="AIC")
    adf_res = adfuller(y_log_resid, autolag="AIC")
    lb_orig = acorr_ljungbox(y_log, lags=[6, 12], return_df=True)
    lb_res = acorr_ljungbox(y_log_resid, lags=[6, 12], return_df=True)

    acf_orig = acf(y_log, nlags=18, fft=False)
    pacf_orig = pacf(y_log, nlags=18, method="ywm")
    acf_res = acf(y_log_resid, nlags=18, fft=False)
    pacf_res = pacf(y_log_resid, nlags=18, method="ywm")

    # Precipitacao primaria KW-05 (58 meses validos) e sensibilidade 2026 com A201_2026
    inmet_2026 = _load_inmet_a201_2026_monthly()
    precip_58 = np.array([float(r["inmet_precip_total_mm"]) if (r["clima_disponivel"] == "True" and r["inmet_precip_total_mm"] != "") else np.nan for r in rows])
    precip_64 = precip_58.copy()
    for i, r in enumerate(rows):
        ym = r["ano_mes"]
        if np.isnan(precip_64[i]) and ym in inmet_2026 and inmet_2026[ym]["valido_80pct"]:
            precip_64[i] = float(inmet_2026[ym]["precip_mm"])

    # Dessazonalizar/detrendizar precipitacao apenas nos indices observados (sem imputar lacunas)
    def _lag_analysis(p_arr: np.ndarray, dataset_label: str) -> list[dict[str, Any]]:
        valid_p_mask = ~np.isnan(p_arr)
        ols_p = sm.OLS(p_arr[valid_p_mask], X_ts[valid_p_mask]).fit()
        p_resid_full = np.full(n, np.nan)
        p_resid_full[valid_p_mask] = ols_p.resid
        p_acf1 = float(acf(ols_p.resid, nlags=1, fft=False)[1])

        lag_records = []
        for lag in (0, 1, 2, 3):
            p_lag = np.full(n, np.nan)
            pr_lag = np.full(n, np.nan)
            if lag == 0:
                p_lag[:] = p_arr
                pr_lag[:] = p_resid_full
            else:
                p_lag[lag:] = p_arr[:-lag]
                pr_lag[lag:] = p_resid_full[:-lag]
            m = ~np.isnan(p_lag)
            idx_m = np.where(m)[0]
            # Nota: manter apenas indice contiguo para GLSAR; para Spearmans usar m exato
            xk = p_lag[m]
            yk = y[m]
            yk_log = y_log[m]
            xrk = pr_lag[m]
            yrk = y_resid[m]
            yrk_log = y_log_resid[m]

            # 1. Spearman original nao ajustado (reproducao KW-08.1)
            sp_orig = stats.spearmanr(xk, yk)
            mbb_orig = _moving_block_bootstrap_spearman(xk, yk, block_len=6, n_boot=2000, seed=42 + lag)

            # 2. Spearman ajustado (residuos de tendencia + nivel + sazonalidade)
            sp_adj = stats.spearmanr(xrk, yrk)
            mbb_adj = _moving_block_bootstrap_spearman(xrk, yrk, block_len=6, n_boot=2000, seed=142 + lag)

            # 3. OLS com Erros Padrao Newey-West HAC (maxlags=3) em log(AIH) por +100mm
            X_full = np.column_stack([X_ts[m], xk / 100.0])
            ols_hac = sm.OLS(yk_log, X_full).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
            b_hac = float(ols_hac.params[-1])
            se_hac = float(ols_hac.bse[-1])
            p_hac = float(ols_hac.pvalues[-1])
            ci_hac = ols_hac.conf_int()[-1]
            pct_hac = (math.exp(b_hac) - 1.0) * 100.0
            pct_hac_lo = (math.exp(float(ci_hac[0])) - 1.0) * 100.0
            pct_hac_hi = (math.exp(float(ci_hac[1])) - 1.0) * 100.0

            # 4. GLSAR(2) nos erros do modelo ajustado (controlando AR(1)+AR(2))
            glsar_mod = GLSAR(yk_log, X_full, rho=2).iterative_fit(maxiter=15)
            b_ar = float(glsar_mod.params[-1])
            p_ar = float(glsar_mod.pvalues[-1])
            ci_ar = glsar_mod.conf_int()[-1]
            pct_ar = (math.exp(b_ar) - 1.0) * 100.0
            pct_ar_lo = (math.exp(float(ci_ar[0])) - 1.0) * 100.0
            pct_ar_hi = (math.exp(float(ci_ar[1])) - 1.0) * 100.0
            # Ljung-Box nos residuos pre-branqueados (whitened) do GLSAR
            lb_glsar = acorr_ljungbox(glsar_mod.wresid, lags=[6], return_df=True)
            lb_glsar_p = float(lb_glsar["lb_pvalue"].iloc[0])

            # 5. Sensibilidade restrita ao periodo pos-2022 (2023-01..2025-11/2026-06)
            m_pos = m & (pos22 == 1.0)
            if np.sum(m_pos) >= 18:
                sp_pos_adj = stats.spearmanr(pr_lag[m_pos], y_log_resid[m_pos])
                pos_rho = round(float(sp_pos_adj.statistic), 4)
                pos_p = round(float(sp_pos_adj.pvalue), 4)
                pos_n = int(np.sum(m_pos))
            else:
                pos_rho, pos_p, pos_n = None, None, int(np.sum(m_pos))

            lag_records.append(
                {
                    "serie_clima": dataset_label,
                    "lag_meses": lag,
                    "n_observacoes": int(len(idx_m)),
                    "spearman_orig_rho": round(float(sp_orig.statistic), 4),
                    "spearman_orig_p_ingenuo": round(float(sp_orig.pvalue), 4),
                    "mbb_orig_ci95": f"[{mbb_orig['mbb_ci95_low']}, {mbb_orig['mbb_ci95_high']}]",
                    "mbb_orig_block_p": mbb_orig["block_perm_p"],
                    "spearman_ajustado_rho": round(float(sp_adj.statistic), 4),
                    "spearman_ajustado_p_ingenuo": round(float(sp_adj.pvalue), 4),
                    "mbb_ajustado_ci95": f"[{mbb_adj['mbb_ci95_low']}, {mbb_adj['mbb_ci95_high']}]",
                    "mbb_ajustado_block_p": mbb_adj["block_perm_p"],
                    "hac_pct_por_100mm": round(pct_hac, 2),
                    "hac_ci95_pct": f"[{round(pct_hac_lo, 2)}, {round(pct_hac_hi, 2)}]",
                    "hac_p_valor": round(p_hac, 4),
                    "glsar2_pct_por_100mm": round(pct_ar, 2),
                    "glsar2_ci95_pct": f"[{round(pct_ar_lo, 2)}, {round(pct_ar_hi, 2)}]",
                    "glsar2_p_valor": round(p_ar, 4),
                    "glsar2_ar_coefs": f"({round(float(glsar_mod.model.rho[0]), 3)}, {round(float(glsar_mod.model.rho[1]), 3)})",
                    "glsar2_ljungbox_lag6_p": round(lb_glsar_p, 4),
                    "pos2022_n": pos_n,
                    "pos2022_adj_rho": pos_rho if pos_rho is not None else "",
                    "pos2022_adj_p_ingenuo": pos_p if pos_p is not None else "",
                    "precip_resid_acf1": round(p_acf1, 4),
                }
            )
        return lag_records

    res_58 = _lag_analysis(precip_58, "KW05_A201_58m_2021_2025")
    res_64 = _lag_analysis(precip_64, "KW08_A201_64m_2021_2026_06")
    all_lag_rows = res_58 + res_64
    write_csv(PROCESSED / "kw08_2_belem_lag_robustness_comparison.csv", list(all_lag_rows[0].keys()), all_lag_rows)

    diag = {
        "n_total_aih_months": n,
        "n_climate_kw05": int(np.sum(~np.isnan(precip_58))),
        "n_climate_kw08_ext": int(np.sum(~np.isnan(precip_64))),
        "missing_climate_months_kw05": [r["ano_mes"] for r in rows if r["clima_disponivel"] != "True"],
        "ols_trend_seasonality_log_r2": round(float(ols_ts_log.rsquared), 4),
        "trend_slope_log_per_month": round(float(ols_ts_log.params[1]), 4),
        "pos2022_step_log": round(float(ols_ts_log.params[2]), 4),
        "adf_log_orig_stat": round(float(adf_orig[0]), 4),
        "adf_log_orig_p": round(float(adf_orig[1]), 4),
        "adf_log_resid_stat": round(float(adf_res[0]), 4),
        "adf_log_resid_p": round(float(adf_res[1]), 4),
        "ljungbox_log_orig_lag6_p": round(float(lb_orig["lb_pvalue"].iloc[0]), 6),
        "ljungbox_log_orig_lag12_p": round(float(lb_orig["lb_pvalue"].iloc[1]), 6),
        "ljungbox_log_resid_lag6_p": round(float(lb_res["lb_pvalue"].iloc[0]), 6),
        "ljungbox_log_resid_lag12_p": round(float(lb_res["lb_pvalue"].iloc[1]), 6),
        "acf_orig": [round(float(x), 4) for x in acf_orig],
        "pacf_orig": [round(float(x), 4) for x in pacf_orig],
        "acf_resid": [round(float(x), 4) for x in acf_res],
        "pacf_resid": [round(float(x), 4) for x in pacf_res],
        "lags_kw05_58m": res_58,
        "lags_kw08_64m": res_64,
    }
    series_arrays = {
        "ym": ym_list,
        "y": y,
        "stl_trend": stl_y.trend,
        "stl_seasonal": stl_y.seasonal,
        "stl_resid": stl_y.resid,
        "y_resid": y_resid,
        "precip_58": precip_58,
        "precip_64": precip_64,
    }
    return diag, all_lag_rows, series_arrays


def bloco3_sanitation_sensitivity(wide_rows: list[dict[str, str]]) -> dict[str, Any]:
    """Bloco 3: Sensibilidade LOO, potencia estatistica e comparacao de taxas (n=8 / n=5)."""
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    pmap = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel}

    # Calcular potencia via simulacao normal bivariada para Spearman (alpha=0.05, bicaudal)
    rng = np.random.default_rng(42)

    def _sim_power(n_obs: int, rho_true: float, sims: int = 3000) -> float:
        cov = np.array([[1.0, rho_true], [rho_true, 1.0]])
        hits = 0
        for _ in range(sims):
            z = rng.multivariate_normal([0.0, 0.0], cov, size=n_obs)
            p = float(stats.spearmanr(z[:, 0], z[:, 1]).pvalue)
            if p < 0.05:
                hits += 1
        return round(hits / sims, 3)

    power_diag = {
        "n8_alpha05": {
            "min_abs_spearman_p05": 0.738,
            "power_at_rho_0.30": _sim_power(8, 0.30),
            "power_at_rho_0.50": _sim_power(8, 0.50),
            "power_at_rho_0.70": _sim_power(8, 0.70),
        },
        "n5_alpha05": {
            "min_abs_spearman_p05": 0.900,
            "power_at_rho_0.30": _sim_power(5, 0.30),
            "power_at_rho_0.50": _sim_power(5, 0.50),
            "power_at_rho_0.70": _sim_power(5, 0.70),
        },
    }

    # Construir taxonomia de taxas 2024 e 2025 por municipio
    # Taxa <5 anos usa pop_0_4_censo_2022 como proxy de padronizacao etaria pediatrica
    specs = [
        ("Censo2022_Agua_Rede", "2025", "censo2022_agua_rede_principal_pct", 2022, "taxa_bruta_100k", "Taxa Bruta 100k"),
        ("Censo2022_Agua_Rede", "2025", "censo2022_agua_rede_principal_pct", 2022, "taxa_bruta_sus_dep_100k", "Taxa SUS-Dep 100k"),
        ("Censo2022_Agua_Rede", "2025", "censo2022_agua_rede_principal_pct", 2022, "taxa_lt5_100k_censo2022", "Taxa Pediatrica <5 (Censo 2022)"),
        ("Censo2022_Esgoto_Ligado", "2025", "censo2022_esgoto_rede_fossa_lig_pct", 2022, "taxa_bruta_100k", "Taxa Bruta 100k"),
        ("Censo2022_Esgoto_Ligado", "2025", "censo2022_esgoto_rede_fossa_lig_pct", 2022, "taxa_bruta_sus_dep_100k", "Taxa SUS-Dep 100k"),
        ("Censo2022_Esgoto_Ligado", "2025", "censo2022_esgoto_rede_fossa_lig_pct", 2022, "taxa_lt5_100k_censo2022", "Taxa Pediatrica <5 (Censo 2022)"),
        ("Censo2022_Fossa_Rudimentar", "2025", "censo2022_esgoto_fossa_rudimentar_pct", 2022, "taxa_bruta_100k", "Taxa Bruta 100k"),
        ("Censo2022_Fossa_Rudimentar", "2025", "censo2022_esgoto_fossa_rudimentar_pct", 2022, "taxa_bruta_sus_dep_100k", "Taxa SUS-Dep 100k"),
        ("Censo2022_Fossa_Rudimentar", "2025", "censo2022_esgoto_fossa_rudimentar_pct", 2022, "taxa_lt5_100k_censo2022", "Taxa Pediatrica <5 (Censo 2022)"),
        ("SINISA2024_IAG0001", "2024", "sinisa_iag0001", 2024, "taxa_bruta_100k", "Taxa Bruta 100k"),
        ("SINISA2024_IAG0001", "2024", "sinisa_iag0001", 2024, "taxa_bruta_sus_dep_100k", "Taxa SUS-Dep 100k"),
        ("SINISA2024_IAG0001", "2024", "sinisa_iag0001", 2024, "taxa_lt5_100k_censo2022", "Taxa Pediatrica <5 (Censo 2022)"),
        ("SINISA2024_IES0001_n5", "2024", "sinisa_ies0001", 2024, "taxa_bruta_100k", "Taxa Bruta 100k"),
        ("SINISA2024_IES0001_n5", "2024", "sinisa_ies0001", 2024, "taxa_bruta_sus_dep_100k", "Taxa SUS-Dep 100k"),
        ("SINISA2024_IES0001_n5", "2024", "sinisa_ies0001", 2024, "taxa_lt5_100k_censo2022", "Taxa Pediatrica <5 (Censo 2022)"),
    ]

    loo_rows: list[dict[str, Any]] = []
    pair_summaries: list[dict[str, Any]] = []

    for label, rate_yr_str, x_col, x_yr, rate_col, rate_desc in specs:
        rate_yr = int(rate_yr_str)
        items = []
        for c7 in C7_LIST:
            row_r = pmap[(c7, rate_yr)]
            xv = _safe_float(pmap[(c7, x_yr)][x_col])
            yv = _safe_float(row_r[rate_col])
            if yv is None and rate_col == "taxa_lt5_100k_censo2022":
                lt5_v = _safe_float(row_r["sih_res_atend_lt5"])
                pop04_v = _safe_float(row_r["pop_0_4_censo_2022"])
                if lt5_v is not None and pop04_v:
                    yv = 100_000.0 * lt5_v / pop04_v
            if xv is not None and yv is not None:
                items.append((c7, C7_NAME[c7], xv, yv))
        n_obs = len(items)
        xs = np.array([it[2] for it in items])
        ys = np.array([it[3] for it in items])
        full_sp = stats.spearmanr(xs, ys)
        full_rho = float(full_sp.statistic)
        full_p = float(full_sp.pvalue)
        pear = stats.pearsonr(xs, ys)

        loo_rhos = []
        for i in range(n_obs):
            c7_drop, mun_drop, _, _ = items[i]
            xs_l = np.delete(xs, i)
            ys_l = np.delete(ys, i)
            sp_l = stats.spearmanr(xs_l, ys_l)
            r_l = float(sp_l.statistic)
            p_l = float(sp_l.pvalue)
            loo_rhos.append((mun_drop, r_l, abs(r_l - full_rho)))
            loo_rows.append(
                {
                    "indicador_saneamento": label,
                    "ano_desfecho": rate_yr_str,
                    "tipo_taxa": rate_desc,
                    "n_total": n_obs,
                    "municipio_removido": mun_drop,
                    "cod_ibge_7_removido": c7_drop,
                    "rho_amostra_completa": round(full_rho, 4),
                    "p_amostra_completa": round(full_p, 4),
                    "rho_sem_municipio": round(r_l, 4),
                    "p_sem_municipio": round(p_l, 4),
                    "delta_rho_loo": round(r_l - full_rho, 4),
                    "inversao_sinal": "True" if (full_rho * r_l < 0) else "False",
                }
            )

        min_r = min(x[1] for x in loo_rhos)
        max_r = max(x[1] for x in loo_rhos)
        most_inf = max(loo_rhos, key=lambda x: x[2])
        pair_summaries.append(
            {
                "indicador": label,
                "ano_taxa": rate_yr,
                "tipo_taxa": rate_desc,
                "n": n_obs,
                "spearman_rho": round(full_rho, 4),
                "spearman_p": round(full_p, 4),
                "pearson_r": round(float(pear.statistic), 4),
                "loo_rho_min": round(min_r, 4),
                "loo_rho_max": round(max_r, 4),
                "loo_sign_flip": any(full_rho * x[1] < 0 for x in loo_rhos),
                "most_influential_municipality": most_inf[0],
                "max_abs_delta_rho": round(most_inf[2], 4),
            }
        )

    write_csv(PROCESSED / "kw08_2_sanitation_sensitivity_loo.csv", list(loo_rows[0].keys()), loo_rows)
    return {"power_diagnostics": power_diag, "pair_summaries": pair_summaries}


def bloco4_missing_taxonomy_and_inmet() -> dict[str, Any]:
    """Bloco 4: Taxonomia de dados ausentes e impacto da cobertura INMET na RMB."""
    long_rows = list(csv.DictReader((PROCESSED / "kw08_1_municipal_scientific_matrix.csv").open("r", encoding="utf-8")))
    wide_rows = list(csv.DictReader((PROCESSED / "kw08_2_municipal_analytical_matrix_wide.csv").open("r", encoding="utf-8")))
    inmet_pa = list(csv.DictReader((ROOT / "data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv").open("r", encoding="utf-8")))

    def _classify_mechanism(r: dict[str, str]) -> str:
        var = r["variavel"]
        yr = int(r["ano_referencia"])
        motivo = r["motivo_ausencia"].lower()
        if var == "populacao" and yr == 2023:
            return "ausencia_estrutural"
        if var in ("abastecimento_agua", "coleta_esgoto", "tratamento_esgoto"):
            if yr >= 2025:
                return "ausencia_estrutural"
            if "inexistencia de prestador" in motivo or "ausente" in motivo or "simplificado" in motivo:
                return "ausencia_de_declaracao"
        if var == "precipitacao":
            if "sem estacao" in motivo:
                return "indisponibilidade_de_estacao"
            return "falha_de_coleta"
        return "ausencia_estrutural"

    # Agregar por (variavel, fonte, periodo, mecanismo, municipio) e tambem resumo por variavel x periodo
    tax_rows: list[dict[str, Any]] = []
    for r in long_rows:
        if r["dado_ausente"] != "True":
            continue
        yr = int(r["ano_referencia"])
        periodo = "2017-2022 (SNIS)" if yr <= 2022 else ("2023 (Transicao SINISA)" if yr == 2023 else ("2024 (SINISA Ref2024)" if yr == 2024 else ("2025 (Completo)" if yr == 2025 else "2026 (Parcial)")))
        mech = _classify_mechanism(r)
        tax_rows.append(
            {
                "cod_ibge_7": r["cod_ibge_7"],
                "municipio": r["municipio"],
                "variavel": r["variavel"],
                "fonte": r["fonte"],
                "ano": r["ano_referencia"],
                "periodo": periodo,
                "tipo_ausencia": mech,
                "detalhe": r["motivo_ausencia"],
            }
        )
    # Incluir ANA HydroWeb explicitamente como ausencia estrutural/acesso
    for c7 in C7_LIST:
        tax_rows.append(
            {
                "cod_ibge_7": c7,
                "municipio": C7_NAME[c7],
                "variavel": "ana_hidrologia_vazao_cota",
                "fonte": "ANA/SNIRH",
                "ano": "2017-2026",
                "periodo": "Todo o painel",
                "tipo_ausencia": "ausencia_estrutural",
                "detalhe": "Endpoints publicos retornaram HTTP 401/404/500 sem autenticacao.",
            }
        )

    # Incluir falhas parciais de coleta INMET 2021-2026 em A201/A202 (ex: 2022-06 e 2025-12 em Belem, completude < 100%)
    belem_m = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    failed_a201 = [r["ano_mes"] for r in belem_m if r["clima_disponivel"] != "True" and int(r["ano"]) <= 2025]
    for ym in failed_a201:
        tax_rows.append(
            {
                "cod_ibge_7": "1501402",
                "municipio": "Belém",
                "variavel": "precipitacao_mensal_a201",
                "fonte": "INMET_A201",
                "ano": ym,
                "periodo": "Mensal Belem 2021-2025",
                "tipo_ausencia": "falha_de_coleta",
                "detalhe": "Completude horaria < 80% no mes (portao de qualidade KW-04/KW-05).",
            }
        )

    write_csv(PROCESSED / "kw08_2_missing_data_taxonomy.csv", list(tax_rows[0].keys()), tax_rows)

    # Impacto quantitativo da cobertura INMET na RMB (2025)
    pop_2025_tot = sum(int(r["populacao"]) for r in wide_rows if r["ano_referencia"] == "2025")
    pop_2025_inmet = sum(int(r["populacao"]) for r in wide_rows if r["ano_referencia"] == "2025" and r["precipitacao_mm"] != "")
    sih_2025_tot = sum(int(r["internacoes_a00_a09_residencia_aih"]) for r in wide_rows if r["ano_referencia"] == "2025")
    sih_2025_inmet = sum(int(r["internacoes_a00_a09_residencia_aih"]) for r in wide_rows if r["ano_referencia"] == "2025" and r["precipitacao_mm"] != "")

    ext_stations_26 = [r for r in inmet_pa if r["ano"] == "2026" and r["codigo_estacao"] in ("A227", "A213", "A236")]
    return {
        "counts_by_mechanism": dict(Counter(r["tipo_ausencia"] for r in tax_rows)),
        "counts_by_municipality_missing_annual_cells": dict(Counter(r["municipio"] for r in long_rows if r["dado_ausente"] == "True")),
        "inmet_rmb_coverage_2025": {
            "municipalities_with_station": "2/8 (25.0%: Belém A201, Castanhal A202)",
            "population_covered_pct": round(100.0 * pop_2025_inmet / pop_2025_tot, 2),
            "aih_res_covered_pct": round(100.0 * sih_2025_inmet / sih_2025_tot, 2),
            "population_unmonitored_pct": round(100.0 * (pop_2025_tot - pop_2025_inmet) / pop_2025_tot, 2),
            "external_pa_top3_2026_status": [
                {
                    "codigo": r["codigo_estacao"],
                    "estacao": r["estacao"],
                    "distancia_belem_km": float(r["distancia_belem_km"]),
                    "precip_completude_pct_2026": float(r["precip_completude_pct"]),
                }
                for r in ext_stations_26
            ],
        },
    }


def build_evidence_matrix(ts_diag: dict[str, Any], san_diag: dict[str, Any], miss_diag: dict[str, Any]) -> list[dict[str, Any]]:
    """Classifica os achados IARA estritamente em: robusta, sugestiva, inconclusiva, nao avaliavel."""
    l0 = ts_diag["lags_kw05_58m"][0]
    l1 = ts_diag["lags_kw05_58m"][1]
    l0_64 = ts_diag["lags_kw08_64m"][0]

    # Regra objetiva para Belem precipitacao lag 0:
    # Se p ajustado por MBB e HAC permanecem < 0.05 e consistentes nas series 58m e 64m -> sugestiva (ou robusta intra-Belem se tambem GLSAR < 0.05)
    l0_adj_sig = (l0["mbb_ajustado_block_p"] < 0.05) and (l0["hac_p_valor"] < 0.05) and (l0["glsar2_p_valor"] < 0.05)
    l0_verdict = "robusta" if (l0_adj_sig and abs(l0["spearman_ajustado_rho"]) >= 0.25 and l0_64["hac_p_valor"] < 0.05) else (
        "sugestiva" if (l0["spearman_ajustado_p_ingenuo"] < 0.10 or l0["hac_p_valor"] < 0.10) else "inconclusiva"
    )
    l1_adj_sig = (l1["mbb_ajustado_block_p"] < 0.05) and (l1["hac_p_valor"] < 0.05)
    l1_verdict = "sugestiva" if (l1["spearman_ajustado_p_ingenuo"] < 0.10 or l1["hac_p_valor"] < 0.10) else "inconclusiva"

    # Regra objetiva para saneamento transversal:
    p_esg = next(x for x in san_diag["pair_summaries"] if x["indicador"] == "Censo2022_Esgoto_Ligado" and x["tipo_taxa"] == "Taxa Bruta 100k")
    p_fossa = next(x for x in san_diag["pair_summaries"] if x["indicador"] == "Censo2022_Fossa_Rudimentar" and x["tipo_taxa"] == "Taxa Bruta 100k")
    p_sin = next(x for x in san_diag["pair_summaries"] if x["indicador"] == "SINISA2024_IES0001_n5" and x["tipo_taxa"] == "Taxa Bruta 100k")

    ev_rows = [
        {
            "eixo_analitico": "SIH-RD vs TabNet 2025 (fluxo hospitalar e lag 2024->2025)",
            "escopo": "8 municipios RMB (RDPA2501..2609)",
            "resultado_kw08_1": "8/8 MUNIC_MOV exatos; 7/8 MUNIC_RES exatos; 188 AIHs 2024->2025 em Belem",
            "resultado_robustez_kw08_2": "Consistencia estrutural confirmada; diferenca de -4 AIHs em Belem isolada fora de MUNIC_MOV PA.",
            "classificacao": "robusta",
            "justificativa_metodologica": "Conferencia deterministica integral sobre 21 arquivos .dbc decodificados e conciliacao exata por DT_INTER.",
        },
        {
            "eixo_analitico": "Ruptura metodologica SNIS (IN056) -> SINISA (IES0001)",
            "escopo": "RMB (especialmente Ananindeua e 3 municipios sem IES0001)",
            "resultado_kw08_1": "Ananindeua 3.42% -> 37.39%; 3 municipios sem prestador declarado em GM 2024",
            "resultado_robustez_kw08_2": "Formulas ACERTAR/Glossarios 2024 e GM 2024 confirmam que nao equivalencia e ausencia institucional sao estruturais.",
            "classificacao": "robusta",
            "justificativa_metodologica": "Evidencia documental primaria (Glossarios + GM 2024) e descontinuidade numerica observada sem imputacao.",
        },
        {
            "eixo_analitico": "Sazonalidade e tendencia secular de AIHs A00-A09 em Belem",
            "escopo": "Belem mensal (n=66 meses, 2021-01..2026-06)",
            "resultado_kw08_1": "Queda 2021->2025 e oscilacao sazonal",
            "resultado_robustez_kw08_2": f"Ljung-Box original p={ts_diag['ljungbox_log_orig_lag6_p']} (forte dependencia serial); STL+harmonicos+nivel explicam R2={ts_diag['ols_trend_seasonality_log_r2']}.",
            "classificacao": "robusta",
            "justificativa_metodologica": "Decomposicao STL e testes ADF/Ljung-Box demonstram estrutura temporal forte nos dados de AIH de Belem.",
        },
        {
            "eixo_analitico": "Precipitacao A201 vs AIHs A00-A09 em Belem — Lag 0",
            "escopo": "Belem mensal (n=58m KW-05 / n=64m KW-08)",
            "resultado_kw08_1": f"Spearman orig rho={l0['spearman_orig_rho']} (p={l0['spearman_orig_p_ingenuo']})",
            "resultado_robustez_kw08_2": (
                f"Ajustado por tendencia+sazonalidade: rho={l0['spearman_ajustado_rho']} (MBB p={l0['mbb_ajustado_block_p']}, CI={l0['mbb_ajustado_ci95']}); "
                f"HAC={l0['hac_pct_por_100mm']}%/100mm (p={l0['hac_p_valor']}); GLSAR(2)={l0['glsar2_pct_por_100mm']}% (p={l0['glsar2_p_valor']}); "
                f"64m HAC={l0_64['hac_pct_por_100mm']}% (p={l0_64['hac_p_valor']})."
            ),
            "classificacao": l0_verdict,
            "justificativa_metodologica": "Avalia se a co-variacao sobrevive a tendencia secular, sazonalidade anual e erros autocorrelacionados (HAC/GLSAR/MBB), restrita a Belem.",
        },
        {
            "eixo_analitico": "Precipitacao A201 vs AIHs A00-A09 em Belem — Lag 1 (e Lags 2-3)",
            "escopo": "Belem mensal (n=57..55m)",
            "resultado_kw08_1": f"Lag 1 orig rho={l1['spearman_orig_rho']} (p={l1['spearman_orig_p_ingenuo']})",
            "resultado_robustez_kw08_2": (
                f"Lag 1 ajustado: rho={l1['spearman_ajustado_rho']} (MBB p={l1['mbb_ajustado_block_p']}), "
                f"HAC={l1['hac_pct_por_100mm']}% (p={l1['hac_p_valor']}), GLSAR(2) p={l1['glsar2_p_valor']}."
            ),
            "classificacao": l1_verdict,
            "justificativa_metodologica": "Sinal nao ajustado depende majoritariamente da sazonalidade comum e autocorrelacao; perda de forca apos ajuste.",
        },
        {
            "eixo_analitico": "Saneamento transversal vs Taxa AIH municipal (Censo 2022 e SINISA 2024)",
            "escopo": "8 municipios RMB (ou n=5 em IES0001)",
            "resultado_kw08_1": f"Esgoto Censo22 rho={p_esg['spearman_rho']} (p={p_esg['spearman_p']}); Fossa rud. rho={p_fossa['spearman_rho']}",
            "resultado_robustez_kw08_2": (
                f"LOO esgoto Censo22 oscila [{p_esg['loo_rho_min']}, {p_esg['loo_rho_max']}] (flip={p_esg['loo_sign_flip']}, influente={p_esg['most_influential_municipality']}); "
                f"SINISA IES0001 n=5 oscila [{p_sin['loo_rho_min']}, {p_sin['loo_rho_max']}] (flip={p_sin['loo_sign_flip']}); potencia n=8 para rho=0.50 e apenas {san_diag['power_diagnostics']['n8_alpha05']['power_at_rho_0.50']}."
            ),
            "classificacao": "inconclusiva",
            "justificativa_metodologica": "Potencia estatistica muito baixa, alta sensibilidade a retirada de 1 municipio (inversao de sinal em LOO) e confundimento por acesso hospitalar.",
        },
        {
            "eixo_analitico": "Efeito climatico espacializado nos 6 municipios sem estacao INMET",
            "escopo": "Ananindeua, Marituba, Benevides, Sta Barbara, Sta Izabel, Barcarena",
            "resultado_kw08_1": "6/8 municipios sem dados INMET locais",
            "resultado_robustez_kw08_2": f"{miss_diag['inmet_rmb_coverage_2025']['population_unmonitored_pct']}% da populacao fora de Belem/Castanhal; A227 e A236 falharam (0% em 2026).",
            "classificacao": "nao avaliavel",
            "justificativa_metodologica": "Indisponibilidade fisica de estacoes locais (proibida extrapolacao espacial de A201/A202).",
        },
        {
            "eixo_analitico": "Associacao hidrologica (vazao/cota fluvial ANA HydroWeb) vs AIHs",
            "escopo": "8/8 municipios RMB",
            "resultado_kw08_1": "Endpoints publicos ANA retornaram HTTP 401/404/500",
            "resultado_robustez_kw08_2": "Zero observacoes hidrologicas adquiridas sem credenciais.",
            "classificacao": "nao avaliavel",
            "justificativa_metodologica": "Ausencia total de serie observada (bloqueio de acesso documentado em ana_availability_probe.json).",
        },
    ]
    write_csv(PROCESSED / "kw08_2_evidence_matrix.csv", list(ev_rows[0].keys()), ev_rows)
    return ev_rows


def _svg_base(w: int, h: int, title: str, subtitle: str) -> list[str]:
    return [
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
        f'  <text x="24" y="25" class="title">{html.escape(title)}</text>',
        f'  <text x="24" y="42" class="sub">{html.escape(subtitle)}</text>',
    ]


def render_svg_diagnostics(ts_diag: dict[str, Any], arrays: dict[str, Any]) -> None:
    # Fig 06: ACF / PACF Original vs Residuos Ajustados (4 paineis)
    lines = _svg_base(
        960,
        500,
        "Fig. 6 — Diagnostico ACF e PACF de Belem (log AIH A00-A09, n=66 meses: 2021-01..2026-06)",
        f"Compara dependencia serial original (Ljung-Box lag6 p={ts_diag['ljungbox_log_orig_lag6_p']}) vs residuos apos tendencia+nivel+sazonalidade (p={ts_diag['ljungbox_log_resid_lag6_p']}).",
    )
    band_ci = 1.96 / math.sqrt(66.0)
    panels = [
        ("A. ACF — Serie Original log(AIH)", 60, 450, 75, 230, ts_diag["acf_orig"][1:]),
        ("B. PACF — Serie Original log(AIH)", 530, 920, 75, 230, ts_diag["pacf_orig"][1:]),
        ("C. ACF — Residuos Ajustados (Tend.+Saz.)", 60, 450, 285, 440, ts_diag["acf_resid"][1:]),
        ("D. PACF — Residuos Ajustados (Tend.+Saz.)", 530, 920, 285, 440, ts_diag["pacf_resid"][1:]),
    ]
    for title, x0, x1, y0, y1, vals in panels:
        lines.append(f'  <text x="{x0}" y="{y0-8}" class="pt">{html.escape(title)}</text>')
        lines.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#f8fafc" stroke="#cbd2d9" />')
        ymin, ymax = -0.6, 1.0
        zero_y = y1 - (0.0 - ymin) / (ymax - ymin) * (y1 - y0)
        ci_hi = y1 - (band_ci - ymin) / (ymax - ymin) * (y1 - y0)
        ci_lo = y1 - (-band_ci - ymin) / (ymax - ymin) * (y1 - y0)
        lines.append(f'  <line x1="{x0}" y1="{zero_y:.1f}" x2="{x1}" y2="{zero_y:.1f}" stroke="#486581" />')
        lines.append(f'  <line x1="{x0}" y1="{ci_hi:.1f}" x2="{x1}" y2="{ci_hi:.1f}" stroke="#d64545" stroke-dasharray="4,3" />')
        lines.append(f'  <line x1="{x0}" y1="{ci_lo:.1f}" x2="{x1}" y2="{ci_lo:.1f}" stroke="#d64545" stroke-dasharray="4,3" />')
        for tv in (-0.5, 0.0, 0.5, 1.0):
            yy = y1 - (tv - ymin) / (ymax - ymin) * (y1 - y0)
            lines.append(f'  <text x="{x0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tv:.1f}</text>')
        step = (x1 - x0) / 18.0
        for i, v in enumerate(vals, start=1):
            bx = x0 + (i - 0.5) * step - 4.0
            vy = y1 - (max(min(v, ymax), ymin) - ymin) / (ymax - ymin) * (y1 - y0)
            ry = min(zero_y, vy)
            rh = max(1.0, abs(vy - zero_y))
            col = "#2b6cb0" if abs(v) <= band_ci else "#c53030"
            lines.append(f'  <rect x="{bx:.1f}" y="{ry:.1f}" width="8" height="{rh:.1f}" fill="{col}" />')
            if i in (1, 3, 6, 9, 12, 15, 18):
                lines.append(f'  <text x="{bx+4:.1f}" y="{y1+13}" text-anchor="middle" class="ax">{i}</text>')
    lines.append('  <text x="24" y="485" class="foot">Faixas tracejadas em +/- 0.241 (+/- 1.96/raiz(66)). Barras em vermelho excedem o limite de ruido branco.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig06_belem_acf_pacf_diagnostics.svg", lines)

    # Fig 07: Decomposicao STL (Observado + Tendencia, Sazonalidade, Residuos AIH vs Precipitacao)
    ym = arrays["ym"]
    y = arrays["y"]
    tr = arrays["stl_trend"]
    seas = arrays["stl_seasonal"]
    y_res = arrays["y_resid"]
    n = len(ym)
    lines = _svg_base(
        960,
        520,
        "Fig. 7 — Decomposicao Temporal em Belem: Tendencia, Sazonalidade e Residuos (2021-01..2026-06)",
        "STL robusto (periodo=12m) sobre AIHs A00-A09; evidencia queda secular pos-2021, pico sazonal chuvoso (Jan-Mai) e residuos.",
    )
    x0, x1 = 70, 930
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]

    # Painel A: Observado + Tendencia STL
    ay0, ay1 = 72, 200
    lines.append(f'  <text x="{x0}" y="64" class="pt">A. AIHs Observadas e Tendencia STL (Jan/2021 - Jun/2026)</text>')
    lines.append(f'  <rect x="{x0}" y="{ay0}" width="{x1-x0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    ymax_a = 350.0
    for tv in (0, 100, 200, 300):
        yy = ay1 - tv / ymax_a * (ay1 - ay0)
        lines.append(f'  <line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{x0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tv}</text>')
    pts_obs = " ".join(f"{xs[i]:.1f},{ay1 - y[i]/ymax_a*(ay1-ay0):.1f}" for i in range(n))
    pts_tr = " ".join(f"{xs[i]:.1f},{ay1 - tr[i]/ymax_a*(ay1-ay0):.1f}" for i in range(n))
    lines.append(f'  <polyline fill="none" stroke="#829ab1" stroke-width="1.6" points="{pts_obs}" />')
    lines.append(f'  <polyline fill="none" stroke="#c53030" stroke-width="2.4" points="{pts_tr}" />')

    # Painel B: Componente Sazonal STL
    by0, by1 = 228, 338
    lines.append(f'  <text x="{x0}" y="220" class="pt">B. Componente Sazonal STL (AIHs)</text>')
    lines.append(f'  <rect x="{x0}" y="{by0}" width="{x1-x0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    smin, smax = float(np.min(seas)) - 8, float(np.max(seas)) + 8
    z_b = by1 - (0.0 - smin) / (smax - smin) * (by1 - by0)
    lines.append(f'  <line x1="{x0}" y1="{z_b:.1f}" x2="{x1}" y2="{z_b:.1f}" stroke="#9fb3c8" />')
    pts_s = " ".join(f"{xs[i]:.1f},{by1 - (seas[i]-smin)/(smax-smin)*(by1-by0):.1f}" for i in range(n))
    lines.append(f'  <polyline fill="none" stroke="#1b9e77" stroke-width="2" points="{pts_s}" />')
    lines.append(f'  <text x="{x0-6}" y="{z_b+3:.1f}" text-anchor="end" class="ax">0</text>')

    # Painel C: Residuos OLS (tendencia + nivel + harmonicos)
    cy0, cy1 = 366, 476
    lines.append(f'  <text x="{x0}" y="358" class="pt">C. Residuos Ajustados de AIHs (apos remover tendencia, quebra 2023 e sazonalidade)</text>')
    lines.append(f'  <rect x="{x0}" y="{cy0}" width="{x1-x0}" height="{cy1-cy0}" fill="#f8fafc" stroke="#cbd2d9" />')
    rmin, rmax = float(np.min(y_res)) - 10, float(np.max(y_res)) + 10
    z_c = cy1 - (0.0 - rmin) / (rmax - rmin) * (cy1 - cy0)
    lines.append(f'  <line x1="{x0}" y1="{z_c:.1f}" x2="{x1}" y2="{z_c:.1f}" stroke="#9fb3c8" />')
    pts_r = " ".join(f"{xs[i]:.1f},{cy1 - (y_res[i]-rmin)/(rmax-rmin)*(cy1-cy0):.1f}" for i in range(n))
    lines.append(f'  <polyline fill="none" stroke="#2b6cb0" stroke-width="1.8" points="{pts_r}" />')
    for i in (0, 12, 24, 36, 48, 60, 65):
        lines.append(f'  <text x="{xs[i]:.1f}" y="{cy1+14}" text-anchor="middle" class="ax">{ym[i]}</text>')
    lines.append('  <text x="24" y="508" class="foot">Fonte: data/kw-05/processed/belem_monthly_modeling_series.csv (zero imputacao nas lacunas climaticas 2022-06 e 2025-12).</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig07_belem_trend_seasonality_residuals.svg", lines)

    # Fig 08: Comparacao Lags 0..3 Original vs Ajustado (MBB + HAC + GLSAR)
    l58 = ts_diag["lags_kw05_58m"]
    lines = _svg_base(
        960,
        440,
        "Fig. 8 — Belem: Associacoes Originais vs Ajustadas por Dependencia Temporal (Lags 0 a 3 meses)",
        "Comparacao sem selecao seletiva de lag (lags 0..3): Spearman com IC95% Moving-Block Bootstrap (L=6m) e efeito % por +100mm (HAC/GLSAR).",
    )
    # Painel A: Spearman original vs ajustado + MBB CI
    ax0, ax1, ay0, ay1 = 75, 465, 85, 355
    lines.append(f'  <text x="{ax0}" y="68" class="pt">A. Spearman Original vs Ajustado (Residuos) + IC95% MBB</text>')
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    rmin_p, rmax_p = -0.35, 0.70
    zy_a = ay1 - (0.0 - rmin_p) / (rmax_p - rmin_p) * (ay1 - ay0)
    lines.append(f'  <line x1="{ax0}" y1="{zy_a:.1f}" x2="{ax1}" y2="{zy_a:.1f}" stroke="#486581" />')
    for tv in (-0.2, 0.0, 0.2, 0.4, 0.6):
        yy = ay1 - (tv - rmin_p) / (rmax_p - rmin_p) * (ay1 - ay0)
        lines.append(f'  <text x="{ax0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tv:.1f}</text>')
    band_a = (ax1 - ax0) / 4.0
    for i, d in enumerate(l58):
        cx = ax0 + (i + 0.5) * band_a
        lines.append(f'  <text x="{cx:.1f}" y="{ay1+15}" text-anchor="middle" class="ax">Lag {d["lag_meses"]}</text>')
        for val_s, ci_s, dx, col in (
            (d["spearman_orig_rho"], d["mbb_orig_ci95"], -14, "#d97706"),
            (d["spearman_ajustado_rho"], d["mbb_ajustado_ci95"], 14, "#1f4e78"),
        ):
            lo, hi = [float(z) for z in ci_s.strip("[]").split(",")]
            yv = ay1 - (val_s - rmin_p) / (rmax_p - rmin_p) * (ay1 - ay0)
            ylo = ay1 - (lo - rmin_p) / (rmax_p - rmin_p) * (ay1 - ay0)
            yhi = ay1 - (hi - rmin_p) / (rmax_p - rmin_p) * (ay1 - ay0)
            lines.append(f'  <line x1="{cx+dx:.1f}" y1="{ylo:.1f}" x2="{cx+dx:.1f}" y2="{yhi:.1f}" stroke="{col}" stroke-width="2" />')
            lines.append(f'  <circle cx="{cx+dx:.1f}" cy="{yv:.1f}" r="4.5" fill="{col}" />')

    # Painel B: % variacao AIH por +100mm (OLS HAC vs GLSAR2)
    bx0, bx1, by0, by1 = 530, 925, 85, 355
    lines.append(f'  <text x="{bx0}" y="68" class="pt">B. Efeito Ajustado (% AIH por +100mm): HAC vs GLSAR(2)</text>')
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    pmin_b, pmax_b = -10.0, 20.0
    zy_b = by1 - (0.0 - pmin_b) / (pmax_b - pmin_b) * (by1 - by0)
    lines.append(f'  <line x1="{bx0}" y1="{zy_b:.1f}" x2="{bx1}" y2="{zy_b:.1f}" stroke="#486581" />')
    for tv in (-5, 0, 5, 10, 15):
        yy = by1 - (tv - pmin_b) / (pmax_b - pmin_b) * (by1 - by0)
        lines.append(f'  <text x="{bx0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tv}%</text>')
    band_b = (bx1 - bx0) / 4.0
    for i, d in enumerate(l58):
        cx = bx0 + (i + 0.5) * band_b
        lines.append(f'  <text x="{cx:.1f}" y="{by1+15}" text-anchor="middle" class="ax">Lag {d["lag_meses"]}</text>')
        for val_s, ci_s, dx, col in (
            (d["hac_pct_por_100mm"], d["hac_ci95_pct"], -14, "#2f855a"),
            (d["glsar2_pct_por_100mm"], d["glsar2_ci95_pct"], 14, "#7570b3"),
        ):
            lo, hi = [float(z) for z in ci_s.strip("[]").split(",")]
            yv = by1 - (max(min(val_s, pmax_b), pmin_b) - pmin_b) / (pmax_b - pmin_b) * (by1 - by0)
            ylo = by1 - (max(min(lo, pmax_b), pmin_b) - pmin_b) / (pmax_b - pmin_b) * (by1 - by0)
            yhi = by1 - (max(min(hi, pmax_b), pmin_b) - pmin_b) / (pmax_b - pmin_b) * (by1 - by0)
            lines.append(f'  <line x1="{cx+dx:.1f}" y1="{ylo:.1f}" x2="{cx+dx:.1f}" y2="{yhi:.1f}" stroke="{col}" stroke-width="2" />')
            lines.append(f'  <circle cx="{cx+dx:.1f}" cy="{yv:.1f}" r="4.5" fill="{col}" />')

    lines.append('  <circle cx="85" cy="395" r="4" fill="#d97706" /><text x="95" y="399" class="lbl">Spearman Original (nao ajustado)</text>')
    lines.append('  <circle cx="290" cy="395" r="4" fill="#1f4e78" /><text x="300" y="399" class="lbl">Spearman Ajustado (residuos)</text>')
    lines.append('  <circle cx="540" cy="395" r="4" fill="#2f855a" /><text x="550" y="399" class="lbl">OLS Newey-West HAC (maxlags=3)</text>')
    lines.append('  <circle cx="760" cy="395" r="4" fill="#7570b3" /><text x="770" y="399" class="lbl">GLSAR(2) erros autorregressivos</text>')
    lines.append('  <text x="24" y="428" class="foot">Restrito a Belem (estacao A201, n=58 meses KW-05); intervalos de 95% indicam incerteza sob dependencia temporal.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig08_belem_original_vs_adjusted_lags.svg", lines)


def main() -> None:
    print("== KW-08.2: Validacao Estatistica e Robustez ==", flush=True)
    b1_audit, wide_rows = bloco1_matrix_audit()
    print(f"  Bloco 1 OK: long={b1_audit['long_rows']}, wide={b1_audit['wide_rows']}, dups={b1_audit['duplicate_composite_keys']}", flush=True)

    ts_diag, _, arrays = bloco2_belem_time_series()
    print(
        f"  Bloco 2 OK: lag0_orig={ts_diag['lags_kw05_58m'][0]['spearman_orig_rho']}, "
        f"lag0_adj={ts_diag['lags_kw05_58m'][0]['spearman_ajustado_rho']} (HAC p={ts_diag['lags_kw05_58m'][0]['hac_p_valor']}, GLSAR p={ts_diag['lags_kw05_58m'][0]['glsar2_p_valor']})",
        flush=True,
    )

    san_diag = bloco3_sanitation_sensitivity(wide_rows)
    print(f"  Bloco 3 OK: LOO pairs={len(san_diag['pair_summaries'])}, power_n8_0.5={san_diag['power_diagnostics']['n8_alpha05']['power_at_rho_0.50']}", flush=True)

    miss_diag = bloco4_missing_taxonomy_and_inmet()
    print(f"  Bloco 4 OK: mechanisms={miss_diag['counts_by_mechanism']}", flush=True)

    ev_rows = build_evidence_matrix(ts_diag, san_diag, miss_diag)
    print(f"  Evidence Matrix OK: {dict(Counter(r['classificacao'] for r in ev_rows))}", flush=True)

    render_svg_diagnostics(ts_diag, arrays)
    print("  SVGs fig06..fig08 gerados e validados.", flush=True)

    summary = {
        "mission": "KW-08.2",
        "generated_at": now_iso(),
        "bloco1_matrix_audit": b1_audit,
        "bloco2_belem_time_series": ts_diag,
        "bloco3_sanitation_sensitivity": san_diag,
        "bloco4_missing_taxonomy_and_inmet": miss_diag,
        "evidence_matrix": ev_rows,
    }
    (PROCESSED / "kw08_2_robustness_summary.json").write_bytes(
        (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print("KW08_2_DONE", flush=True)


if __name__ == "__main__":
    main()
