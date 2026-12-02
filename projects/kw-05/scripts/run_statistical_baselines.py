#!/usr/bin/env python3
"""KW-05 Bloco 5: Parsimonious statistical baselines and temporal validation.

Strictly enforces KW-05 epistemic and methodological guardrails:
- No ecological causal claims.
- No 12-bin direct standardization (uses <5 / >=5 age-specific rates and SIR).
- No SNIS + SINISA indicator mixing or silent IBGE 2023 population imputation.
- No XGBoost, RandomForest, SHAP, or non-linear black-box ML on N=72.
- Strict temporal ordering (max(train_t) < test_t) and train-only scaler fitting.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
PANEL_8X9 = ROOT / "data/kw-05/processed/iara_gold_panel_rmb_8x9.csv"
PANEL_7X9 = ROOT / "data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv"
BELEM_MONTHLY = ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv"
OUT_JSON = ROOT / "data/kw-05/processed/baseline_results_summary.json"


def _round(val: float | int | None, digits: int = 4) -> float | None:
    if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
        return None
    return round(float(val), digits)


def byar_ci_95(observed: float, expected: float) -> tuple[float | None, float | None]:
    """Compute Byar's 95% confidence interval for Standardized Incidence Ratio (SIR)."""
    if expected <= 0:
        return (None, None)
    if observed <= 0:
        # Exact Poisson 95% upper bound divided by expected
        upper = 0.5 * stats.chi2.ppf(0.975, 2) / expected
        return (0.0, float(upper))
    z = 1.959963984540054
    o_low = observed * (1.0 - 1.0 / (9.0 * observed) - z / (3.0 * math.sqrt(observed))) ** 3
    o_high = (observed + 1.0) * (
        1.0 - 1.0 / (9.0 * (observed + 1.0)) + z / (3.0 * math.sqrt(observed + 1.0))
    ) ** 3
    return (float(max(0.0, o_low / expected)), float(o_high / expected))


def compute_descriptive_and_spatial(df8: pd.DataFrame, df7: pd.DataFrame) -> dict[str, Any]:
    """Compute descriptive statistics, breaks, and Censo 2022 Spearman correlations."""
    per_muni = []
    for (cod, muni), g in df8.groupby(["cod_ibge_7", "municipio"], sort=True):
        valid_rate = g["taxa_bruta_100k"].dropna()
        per_muni.append(
            {
                "cod_ibge_7": str(cod),
                "municipio": muni,
                "sih_total_2017_2025": int(g["sih_res_atend_total"].sum()),
                "sih_lt5_2017_2025": int(g["sih_res_atend_lt5"].sum()),
                "sih_ge5_2017_2025": int(g["sih_res_atend_ge5"].sum()),
                "sih_pct_lt5_mean": _round(g["sih_pct_lt5"].mean(), 2),
                "sih_total_median_annual": _round(g["sih_res_atend_total"].median(), 2),
                "sih_total_iqr_annual": _round(
                    g["sih_res_atend_total"].quantile(0.75) - g["sih_res_atend_total"].quantile(0.25),
                    2,
                ),
                "taxa_bruta_100k_mean_excl2023": _round(valid_rate.mean(), 2),
                "taxa_bruta_100k_min_excl2023": _round(valid_rate.min(), 2),
                "taxa_bruta_100k_max_excl2023": _round(valid_rate.max(), 2),
                "ans_cobertura_mean_pct": _round(g["ans_cobertura_medica_pct"].mean(), 2),
            }
        )

    period_summary = {}
    for periodo, g in df8.groupby("periodo_covid", sort=False):
        period_summary[periodo] = {
            "years": sorted(int(y) for y in g["ano"].unique()),
            "sih_res_atend_total": int(g["sih_res_atend_total"].sum()),
            "sih_res_atend_lt5": int(g["sih_res_atend_lt5"].sum()),
            "sih_res_atend_ge5": int(g["sih_res_atend_ge5"].sum()),
            "pct_lt5": _round(100.0 * g["sih_res_atend_lt5"].sum() / g["sih_res_atend_total"].sum(), 2),
        }

    # Censo 2022 transversal Spearman correlations (M=8)
    c22 = df8[df8["ano"] == 2022].copy()
    c22["taxa_lt5_100k"] = 100000.0 * c22["sih_res_atend_lt5"] / c22["pop_0_4_censo_2022"]
    spearman_2022 = []
    covs = [
        ("censo2022_agua_rede_principal_pct", "Rede geral de agua Censo 2022 (%)"),
        ("censo2022_esgoto_rede_fossa_lig_pct", "Rede ou fossa ligada a rede Censo 2022 (%)"),
        ("censo2022_esgoto_fossa_rudimentar_pct", "Fossa rudimentar/outro Censo 2022 (%)"),
        ("censo2022_alfabetizacao_15m_pct", "Alfabetizacao 15+ anos Censo 2022 (%)"),
        ("censo2022_renda_media_pc_brl", "Renda domiciliar per capita media Censo 2022 (BRL)"),
        ("censo2022_renda_mediana_pc_brl", "Renda domiciliar per capita mediana Censo 2022 (BRL)"),
        ("ans_cobertura_medica_pct", "Cobertura ANS dez/2022 (%)"),
    ]
    for col, label in covs:
        for outcome in ("taxa_bruta_100k", "taxa_lt5_100k", "taxa_bruta_sus_dep_100k"):
            rho, pval = stats.spearmanr(c22[col], c22[outcome])
            spearman_2022.append(
                {
                    "year": 2022,
                    "n_municipalities": int(len(c22)),
                    "covariate": col,
                    "covariate_label": label,
                    "outcome": outcome,
                    "spearman_rho": _round(rho, 4),
                    "p_value": _round(pval, 4),
                }
            )

    # Noteworthy structural breaks
    belem_years = (
        df8[df8["cod_ibge_7"].astype(str) == "1501402"]
        .set_index("ano")["sih_res_atend_total"]
        .to_dict()
    )
    ananindeua_years = (
        df8[df8["cod_ibge_7"].astype(str) == "1500800"]
        .set_index("ano")[["sih_res_atend_total", "sih_res_atend_lt5", "sih_res_atend_ge5"]]
        .to_dict(orient="index")
    )

    return {
        "panel_8x9_rows": int(len(df8)),
        "panel_7x9_rows": int(len(df7)),
        "panel_8x9_sih_total": int(df8["sih_res_atend_total"].sum()),
        "panel_8x9_sih_lt5": int(df8["sih_res_atend_lt5"].sum()),
        "panel_8x9_sih_ge5": int(df8["sih_res_atend_ge5"].sum()),
        "panel_7x9_sih_total": int(df7["sih_res_atend_total"].sum()),
        "panel_7x9_sih_lt5": int(df7["sih_res_atend_lt5"].sum()),
        "per_municipality_summary": per_muni,
        "covid_period_summary": period_summary,
        "structural_breaks": {
            "belem_sih_by_year": {str(k): int(v) for k, v in belem_years.items()},
            "ananindeua_sih_by_year": {
                str(k): {kk: int(vv) for kk, vv in v.items()} for k, v in ananindeua_years.items()
            },
        },
        "spearman_censo_2022_transversal": {
            "method_note": "Transversal M=8 em 2022; baixo poder estatistico e risco de falacia ecologica; associacao descritiva apenas.",
            "correlations": spearman_2022,
        },
    }


def compute_censo_2022_sir(df8: pd.DataFrame) -> dict[str, Any]:
    """Compute Censo 2022 age-specific (<5 and >=5) rates and Indirect Standardization (SIR)."""
    c22 = df8[df8["ano"] == 2022].copy().sort_values("cod_ibge_7")
    c22["pop_5p"] = c22["pop_ibge"] - c22["pop_0_4_censo_2022"]

    std_pop_lt5 = float(c22["pop_0_4_censo_2022"].sum())
    std_pop_ge5 = float(c22["pop_5p"].sum())
    std_cases_lt5 = float(c22["sih_res_atend_lt5"].sum())
    std_cases_ge5 = float(c22["sih_res_atend_ge5"].sum())
    r_std_lt5 = std_cases_lt5 / std_pop_lt5
    r_std_ge5 = std_cases_ge5 / std_pop_ge5

    rows = []
    for _, r in c22.iterrows():
        o_tot = int(r["sih_res_atend_total"])
        o_lt5 = int(r["sih_res_atend_lt5"])
        o_ge5 = int(r["sih_res_atend_ge5"])
        p_lt5 = int(r["pop_0_4_censo_2022"])
        p_ge5 = int(r["pop_5p"])
        p_tot = int(r["pop_ibge"])
        exp_lt5 = p_lt5 * r_std_lt5
        exp_ge5 = p_ge5 * r_std_ge5
        exp_tot = exp_lt5 + exp_ge5
        sir = o_tot / exp_tot
        ci_lo, ci_hi = byar_ci_95(o_tot, exp_tot)
        rows.append(
            {
                "cod_ibge_7": str(r["cod_ibge_7"]),
                "municipio": str(r["municipio"]),
                "pop_total_censo2022": p_tot,
                "pop_0_4": p_lt5,
                "pop_5p": p_ge5,
                "obs_total": o_tot,
                "obs_lt5": o_lt5,
                "obs_ge5": o_ge5,
                "taxa_bruta_100k": _round(100000.0 * o_tot / p_tot, 2),
                "taxa_lt5_100k": _round(100000.0 * o_lt5 / p_lt5, 2),
                "taxa_ge5_100k": _round(100000.0 * o_ge5 / p_ge5, 2),
                "expected_cases_rmb_std": _round(exp_tot, 2),
                "sir_rmb_ref": _round(sir, 4),
                "sir_byar_ci95_low": _round(ci_lo, 4),
                "sir_byar_ci95_high": _round(ci_hi, 4),
            }
        )

    return {
        "reference_year": 2022,
        "direct_12_bin_standardization_performed": False,
        "rationale_against_12_bin_direct": (
            "Dados anuais SIH TabNet disponiveis neste recorte possuem 2 estratos (<5 e >=5) e contagens "
            "muito baixas/esparsas em municipios menores (ex.: Santa Barbara n=3 em 2022), tornando a "
            "padronizacao direta em 12 faixas instavel e vedada pela politica metodologica."
        ),
        "rmb_standard_rates_per_100k": {
            "lt5": _round(r_std_lt5 * 100000.0, 2),
            "ge5": _round(r_std_ge5 * 100000.0, 2),
            "crude_total": _round((std_cases_lt5 + std_cases_ge5) / (std_pop_lt5 + std_pop_ge5) * 100000.0, 2),
        },
        "municipalities": rows,
    }


def _fit_count_suite(
    df_sub: pd.DataFrame,
    outcome_col: str,
    offset_col: str,
    predictor_cols: list[str],
    muni_fe: bool,
    model_id: str,
    description: str,
) -> dict[str, Any]:
    """Fit Poisson, Quasi-Poisson (scale='X2') and Negative Binomial MLE with offset."""
    work = df_sub.dropna(subset=[outcome_col, offset_col] + predictor_cols).copy()
    work = work[work[offset_col] > 0].copy()

    # Build design matrix strictly from predictors
    X_parts = [pd.Series(1.0, index=work.index, name="const")]
    center_means: dict[str, float] = {}
    for col in predictor_cols:
        vals = work[col].astype(float)
        if set(vals.unique()).issubset({0.0, 1.0}):
            X_parts.append(vals.rename(col))
        else:
            m = float(vals.mean())
            center_means[col] = m
            # Scale per 10 pp for sanitation / ANS coverage so IRR is interpretable
            scale = 10.0 if ("in0" in col or "ans_" in col) else 1.0
            suffix = "_per10pp" if scale == 10.0 else "_c"
            X_parts.append(((vals - m) / scale).rename(f"{col}{suffix}"))

    if muni_fe:
        dummies = pd.get_dummies(work["municipio"], prefix="muni", drop_first=True, dtype=float)
        X_parts.append(dummies)

    X = pd.concat(X_parts, axis=1)
    y = work[outcome_col].astype(float)
    offset = np.log(work[offset_col].astype(float))

    pois = sm.GLM(y, X, family=sm.families.Poisson(), offset=offset).fit()
    pearson_chi2 = float(pois.pearson_chi2)
    df_resid = int(pois.df_resid)
    dispersion = pearson_chi2 / df_resid if df_resid > 0 else float("nan")

    qpois = sm.GLM(y, X, family=sm.families.Poisson(), offset=offset).fit(scale="X2")

    nb_info: dict[str, Any]
    try:
        nb_mod = sm.NegativeBinomial(y, X, offset=offset).fit(disp=False, maxiter=200)
        alpha = float(nb_mod.params.get("alpha", float("nan")))
        alpha_se = float(nb_mod.bse.get("alpha", float("nan")))
        nb_terms = {}
        for term in X.columns:
            coef = float(nb_mod.params[term])
            se = float(nb_mod.bse[term])
            pval = float(nb_mod.pvalues[term])
            nb_terms[term] = {
                "coef": _round(coef, 4),
                "se": _round(se, 4),
                "irr": _round(math.exp(coef), 4),
                "irr_ci95_low": _round(math.exp(coef - 1.96 * se), 4),
                "irr_ci95_high": _round(math.exp(coef + 1.96 * se), 4),
                "p_value": _round(pval, 4),
            }
        nb_info = {
            "converged": bool(getattr(nb_mod, "mle_retvals", {}).get("converged", True)),
            "aic": _round(float(nb_mod.aic), 2),
            "bic": _round(float(nb_mod.bic), 2),
            "llf": _round(float(nb_mod.llf), 2),
            "alpha": _round(alpha, 4),
            "alpha_se": _round(alpha_se, 4),
            "terms": nb_terms,
        }
    except Exception as exc:
        nb_info = {"converged": False, "error": str(exc)}

    qpois_terms = {}
    for term in X.columns:
        coef = float(qpois.params[term])
        se = float(qpois.bse[term])
        pval = float(qpois.pvalues[term])
        qpois_terms[term] = {
            "coef": _round(coef, 4),
            "se_quasi": _round(se, 4),
            "irr": _round(math.exp(coef), 4),
            "irr_ci95_low": _round(math.exp(coef - 1.96 * se), 4),
            "irr_ci95_high": _round(math.exp(coef + 1.96 * se), 4),
            "p_value_quasi": _round(pval, 4),
        }

    return {
        "model_id": model_id,
        "description": description,
        "years_used": sorted(int(v) for v in work["ano"].unique()),
        "municipalities_used": sorted(str(v) for v in work["municipio"].unique()),
        "n_obs": int(len(work)),
        "outcome": outcome_col,
        "offset_denominator": offset_col,
        "sinisa_mixed": False,
        "ibge_2023_used": False,
        "predictor_centering_means": {k: _round(v, 3) for k, v in center_means.items()},
        "poisson": {
            "aic": _round(float(pois.aic), 2),
            "llf": _round(float(pois.llf), 2),
            "pearson_chi2": _round(pearson_chi2, 2),
            "df_resid": df_resid,
            "dispersion_phi": _round(dispersion, 3),
        },
        "quasi_poisson": {
            "scale_phi": _round(dispersion, 3),
            "terms": qpois_terms,
        },
        "negative_binomial_mle": nb_info,
    }


def compute_annual_ecological_models(df8: pd.DataFrame) -> dict[str, Any]:
    """Run annual count regressions strictly restricted to 2017-2022 (SNIS + IBGE + ANS)."""
    snis_window = df8[(df8["ano"] >= 2017) & (df8["ano"] <= 2022)].copy()
    assert not snis_window["pop_ibge"].isna().any(), "IBGE pop unexpectedly missing in 2017-2022"
    assert (snis_window["ano"] != 2023).all(), "2023 must not enter SNIS annual models"

    models = [
        _fit_count_suite(
            snis_window,
            outcome_col="sih_res_atend_total",
            offset_col="pop_ibge",
            predictor_cols=["snis_in055", "ans_cobertura_medica_pct", "is_covid_2020_2022"],
            muni_fe=True,
            model_id="A1_snis_water_cosanpa_fe_2017_2022",
            description="4 municipios COSANPA (n=24), agua IN055 + ANS + periodo COVID + efeito fixo municipio",
        ),
        _fit_count_suite(
            snis_window,
            outcome_col="sih_res_atend_total",
            offset_col="pop_ibge",
            predictor_cols=["snis_in055", "snis_in056", "is_covid_2020_2022"],
            muni_fe=True,
            model_id="A2_snis_water_sewage_cosanpa_fe_2017_2022",
            description="Subconjunto completo agua IN055 + esgoto IN056 (n=20) + COVID + efeito fixo municipio",
        ),
        _fit_count_suite(
            snis_window,
            outcome_col="sih_res_atend_total",
            offset_col="pop_sus_dependente_est",
            predictor_cols=["snis_in055", "snis_in056", "is_covid_2020_2022"],
            muni_fe=True,
            model_id="A2_sens_sus_dep_offset_2017_2022",
            description="Sensibilidade de A2 usando denominador estimado SUS-dependente (IBGE*(1-ANS))",
        ),
        _fit_count_suite(
            snis_window,
            outcome_col="sih_res_atend_lt5",
            offset_col="pop_ibge",
            predictor_cols=["snis_in055", "is_covid_2020_2022"],
            muni_fe=True,
            model_id="A1_lt5_exploratory_pop_total_offset",
            description="Exploratorio <5 anos com offset pop total (nao ha pop <5 anual intercensitaria 2017-2021)",
        ),
        _fit_count_suite(
            snis_window,
            outcome_col="sih_res_atend_total",
            offset_col="pop_ibge",
            predictor_cols=["ans_cobertura_medica_pct", "is_covid_2020_2022"],
            muni_fe=True,
            model_id="A3_all_8_rmb_ans_covid_fe_2017_2022",
            description="Todos os 8 municipios RMB em 2017-2022 (n=48) sem imputar SNIS ausente",
        ),
    ]

    return {
        "policy_compliance": {
            "strict_snis_only": True,
            "sinisa_mixed": False,
            "ibge_2023_excluded": True,
            "causal_inference_claimed": False,
            "disclaimer": (
                "Modelos ecologicos longitudinais restritos a 2017-2022; evidenciam associacoes "
                "descritivas e forte sobredispersao residual. Nao sustentam inferencia causal nem "
                "extrapolacao para municipios fora da amostra COSANPA."
            ),
        },
        "models": models,
    }


def _eval_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float | None]:
    err = y_pred - y_true
    mae = float(np.mean(np.abs(err)))
    rmse = float(math.sqrt(np.mean(err**2)))
    denom = np.abs(y_true) + np.abs(y_pred)
    smape = float(np.mean(np.where(denom > 0, 200.0 * np.abs(err) / denom, 0.0)))
    return {"mae": _round(mae, 3), "rmse": _round(rmse, 3), "smape_pct": _round(smape, 2)}


def _build_monthly_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create purely causal / observable-at-t features for monthly Belem series."""
    out = df.sort_values("t_idx").reset_index(drop=True).copy()
    out["y"] = out["sih_res_atend_a00_a09"].astype(float)
    out["y_lag1"] = out["y"].shift(1)
    out["y_lag12"] = out["y"].shift(12)
    out["log_y_lag1"] = np.log1p(out["y_lag1"])
    out["sin1"] = np.sin(2.0 * math.pi * out["mes"] / 12.0)
    out["cos1"] = np.cos(2.0 * math.pi * out["mes"] / 12.0)
    out["precip_lag1"] = out["inmet_precip_total_mm"].shift(1)
    out["temp_lag1"] = out["inmet_temp_media_c_limpa"].shift(1)
    out["clima_lag1_ok"] = out["clima_disponivel"].shift(1).fillna(False).astype(bool)
    return out


def _fit_glm_predict_one(
    train_df: pd.DataFrame,
    test_row: pd.Series,
    feature_cols: list[str],
    scale_cols: list[str],
) -> tuple[float, dict[str, Any]]:
    """Fit Poisson/NB GLM strictly on train_df, scaling continuous cols using train mean/std only."""
    scaler_stats: dict[str, dict[str, float]] = {}
    X_train = pd.DataFrame({"const": np.ones(len(train_df), dtype=float)}, index=train_df.index)
    X_test_dict: dict[str, float] = {"const": 1.0}

    for col in feature_cols:
        vals = train_df[col].astype(float)
        # Drop predictors that are constant inside this training fold to keep full column rank
        if vals.nunique(dropna=True) <= 1:
            continue
        if col in scale_cols:
            mu = float(vals.mean())
            sd = float(vals.std(ddof=0))
            if sd <= 1e-9:
                continue
            scaler_stats[col] = {"mean": mu, "std": sd}
            X_train[col] = (vals - mu) / sd
            X_test_dict[col] = (float(test_row[col]) - mu) / sd
        else:
            X_train[col] = vals
            X_test_dict[col] = float(test_row[col])

    X_test = pd.DataFrame([X_test_dict], columns=X_train.columns)
    y_train = train_df["y"].astype(float)

    # Fit Poisson first, then NegativeBinomial with fixed-dispersion/MLE fallback
    pois = sm.GLM(y_train, X_train, family=sm.families.Poisson()).fit(maxiter=100)
    pred = float(pois.predict(X_test).iloc[0])
    try:
        nb = sm.NegativeBinomial(y_train, X_train).fit(disp=False, maxiter=100)
        if getattr(nb, "mle_retvals", {}).get("converged", True):
            nb_pred = float(nb.predict(X_test).iloc[0])
            if np.isfinite(nb_pred) and 0.0 <= nb_pred <= max(500.0, float(y_train.max()) * 5.0):
                pred = nb_pred
    except Exception:
        pass
    return float(max(0.0, pred)), scaler_stats


def run_monthly_belem_validation(bm: pd.DataFrame) -> dict[str, Any]:
    """Run expanding-origin and rolling-origin strict out-of-sample validation on Belem monthly."""
    df = _build_monthly_features(bm)

    # Evaluation origins: 36 consolidated months 2023-01..2025-12 (t_idx 24..59)
    # and extended 42 months 2023-01..2026-06 (t_idx 24..65).
    windows = [
        {"name": "expanding_36m_2023_2025", "mode": "expanding", "start_t": 24, "end_t": 59},
        {"name": "rolling24_36m_2023_2025", "mode": "rolling24", "start_t": 24, "end_t": 59},
        {"name": "expanding_42m_2023_2026jun", "mode": "expanding", "start_t": 24, "end_t": 65},
    ]

    window_results: dict[str, Any] = {}
    fold_audit_sample: list[dict[str, Any]] = []

    for spec in windows:
        rows_eval = []
        for test_t in range(spec["start_t"], spec["end_t"] + 1):
            if spec["mode"] == "expanding":
                train_raw = df[(df["t_idx"] < test_t)].copy()
            else:
                train_raw = df[(df["t_idx"] < test_t) & (df["t_idx"] >= test_t - 24)].copy()

            test_row = df[df["t_idx"] == test_t].iloc[0]
            assert int(train_raw["t_idx"].max()) < int(test_row["t_idx"]), "Temporal leakage!"

            y_true = float(test_row["y"])
            pred_snaive = float(test_row["y_lag12"])
            pred_last = float(test_row["y_lag1"])

            # Seasonal Poisson/NB without climate: needs y_lag1 defined (drops t_idx=0 only)
            train_time = train_raw.dropna(subset=["y_lag1"]).copy()
            pred_nb_time, time_scalers = _fit_glm_predict_one(
                train_time,
                test_row,
                feature_cols=["t_idx", "sin1", "cos1", "is_pos_2022_nivel", "log_y_lag1"],
                scale_cols=["t_idx", "log_y_lag1"],
            )

            # Seasonal Poisson/NB + Climate lag-1 (only where clima_lag1_ok is True for test and train)
            pred_nb_clima = None
            pred_nb_time_on_clima = None
            clima_scalers = None
            if bool(test_row["clima_lag1_ok"]) and pd.notna(test_row["precip_lag1"]) and pd.notna(test_row["temp_lag1"]):
                train_clima = train_time[
                    train_time["clima_lag1_ok"]
                    & train_time["precip_lag1"].notna()
                    & train_time["temp_lag1"].notna()
                ].copy()
                pred_nb_clima, clima_scalers = _fit_glm_predict_one(
                    train_clima,
                    test_row,
                    feature_cols=[
                        "t_idx",
                        "sin1",
                        "cos1",
                        "is_pos_2022_nivel",
                        "log_y_lag1",
                        "precip_lag1",
                        "temp_lag1",
                    ],
                    scale_cols=["t_idx", "log_y_lag1", "precip_lag1", "temp_lag1"],
                )
                pred_nb_time_on_clima, _ = _fit_glm_predict_one(
                    train_clima,
                    test_row,
                    feature_cols=["t_idx", "sin1", "cos1", "is_pos_2022_nivel", "log_y_lag1"],
                    scale_cols=["t_idx", "log_y_lag1"],
                )

            rec = {
                "t_idx": int(test_t),
                "ano_mes": str(test_row["ano_mes"]),
                "train_max_t": int(train_raw["t_idx"].max()),
                "train_n_time": int(len(train_time)),
                "y_true": y_true,
                "pred_seasonal_naive_t12": pred_snaive,
                "pred_last_value_t1": pred_last,
                "pred_seasonal_nb_time": pred_nb_time,
                "pred_seasonal_nb_clima_lag1": pred_nb_clima,
                "pred_seasonal_nb_time_common_clima_train": pred_nb_time_on_clima,
            }
            rows_eval.append(rec)

            if spec["name"] == "expanding_36m_2023_2025" and test_t in (24, 36, 48, 59):
                fold_audit_sample.append(
                    {
                        "test_t_idx": int(test_t),
                        "test_ano_mes": str(test_row["ano_mes"]),
                        "train_max_t": int(train_raw["t_idx"].max()),
                        "train_n": int(len(train_time)),
                        "time_scalers_fit_on_train_only": {
                            k: {kk: _round(vv, 4) for kk, vv in v.items()} for k, v in time_scalers.items()
                        },
                        "clima_scalers_fit_on_train_only": {
                            k: {kk: _round(vv, 4) for kk, vv in v.items()}
                            for k, v in (clima_scalers or {}).items()
                        },
                    }
                )

        ev = pd.DataFrame(rows_eval)
        y_true_arr = ev["y_true"].to_numpy()
        metrics_all = {
            "n_test_months": int(len(ev)),
            "seasonal_naive_t12": _eval_metrics(y_true_arr, ev["pred_seasonal_naive_t12"].to_numpy()),
            "last_value_naive_t1": _eval_metrics(y_true_arr, ev["pred_last_value_t1"].to_numpy()),
            "seasonal_nb_time": _eval_metrics(y_true_arr, ev["pred_seasonal_nb_time"].to_numpy()),
        }

        ev_clima = ev.dropna(subset=["pred_seasonal_nb_clima_lag1"])
        y_cl = ev_clima["y_true"].to_numpy()
        metrics_clima_subset = {
            "n_test_months_clima_lag1_valid": int(len(ev_clima)),
            "excluded_test_months_no_clima_lag1": ev[ev["pred_seasonal_nb_clima_lag1"].isna()]["ano_mes"].tolist(),
            "seasonal_naive_t12": _eval_metrics(y_cl, ev_clima["pred_seasonal_naive_t12"].to_numpy()),
            "last_value_naive_t1": _eval_metrics(y_cl, ev_clima["pred_last_value_t1"].to_numpy()),
            "seasonal_nb_time_same_train": _eval_metrics(
                y_cl, ev_clima["pred_seasonal_nb_time_common_clima_train"].to_numpy()
            ),
            "seasonal_nb_clima_lag1": _eval_metrics(y_cl, ev_clima["pred_seasonal_nb_clima_lag1"].to_numpy()),
        }

        window_results[spec["name"]] = {
            "mode": spec["mode"],
            "test_range": f"{ev['ano_mes'].iloc[0]}..{ev['ano_mes'].iloc[-1]}",
            "strict_max_train_lt_test": bool((ev["train_max_t"] < ev["t_idx"]).all()),
            "metrics_all_test_months": metrics_all,
            "metrics_clima_lag1_subset": metrics_clima_subset,
        }

    # Descriptive In-Sample / Full consolidated check 2021-2025 for regime levels (descriptive only)
    cons = df[df["ano"] <= 2025]
    pre_2023 = cons[cons["ano"] <= 2022]["y"]
    pos_2022 = cons[cons["ano"] >= 2023]["y"]

    return {
        "series_rows": int(len(df)),
        "consolidated_months_2021_2025": int(len(cons)),
        "clima_disponivel_true_2021_2025": int(cons["clima_disponivel"].sum()),
        "months_below_80pct_2021_2025": cons[cons["clima_disponivel"] != True]["ano_mes"].tolist(),
        "regime_descriptive_belem": {
            "2021_2022_mean_monthly": _round(pre_2023.mean(), 2),
            "2021_2022_median_monthly": _round(pre_2023.median(), 2),
            "2023_2025_mean_monthly": _round(pos_2022.mean(), 2),
            "2023_2025_median_monthly": _round(pos_2022.median(), 2),
            "2026_jan_jun_mean_monthly_provisional": _round(df[df["ano"] == 2026]["y"].mean(), 2),
        },
        "prohibited_models_used": False,
        "temporal_validation_windows": window_results,
        "fold_leakage_audit_sample": fold_audit_sample,
    }


def main() -> None:
    df8 = pd.read_csv(PANEL_8X9)
    df7 = pd.read_csv(PANEL_7X9)
    bm = pd.read_csv(BELEM_MONTHLY)

    summary = {
        "mission": "KW-05",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "guardrails": {
            "ecological_causal_inference": "PROHIBITED",
            "direct_12_bin_standardization": "PROHIBITED",
            "ml_xgboost_rf_shap_on_n72": "PROHIBITED",
            "snis_sinisa_mixing": "PROHIBITED",
            "ibge_2023_silent_imputation": "PROHIBITED",
        },
        "descriptive_and_spatial": compute_descriptive_and_spatial(df8, df7),
        "censo_2022_standardization_sir": compute_censo_2022_sir(df8),
        "annual_ecological_models_snis_only": compute_annual_ecological_models(df8),
        "belem_monthly_temporal_validation": run_monthly_belem_validation(bm),
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("BASELINES_DONE:", OUT_JSON.relative_to(ROOT))


if __name__ == "__main__":
    main()
