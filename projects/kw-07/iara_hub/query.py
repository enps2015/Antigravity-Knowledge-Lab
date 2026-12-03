"""Consultas operacionais sobre o Painel Gold, SIR 2022, série mensal e baselines (KW-07)."""

from __future__ import annotations

import csv
import json
from typing import Any

from .config import PipelineConfig

EPIDEMIOLOGICAL_NOTE = (
    "Nota metodologica: registros do SIH/SUS referem-se a AIHs (eventos administrativos de "
    "internacao no SUS), nao equivalendo a pessoas unicas ou incidencia populacional. "
    "CID-10 A00-A09 abrange multiplas vias de transmissao (hidrica, alimentar, fecal-oral e higiene)."
)


def _clean_cell(val: str) -> str | None:
    return None if val == "" else val


def query_panel(
    cfg: PipelineConfig,
    municipio: str | None = None,
    ano_inicio: int | None = None,
    ano_fim: int | None = None,
    recorte: str = "8x9",
) -> dict[str, Any]:
    """Filtra linhas do Painel Gold preservando ausências como None."""
    key = "gold_8x9" if recorte == "8x9" else "gold_7x9"
    fp = cfg.path(key)
    with fp.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    selected: list[dict[str, Any]] = []
    muni_filter = municipio.casefold().strip() if municipio else None
    for row in rows:
        yr = int(row["ano"])
        if muni_filter and muni_filter not in row["municipio"].casefold() and row["cod_ibge_7"] != muni_filter:
            continue
        if ano_inicio is not None and yr < ano_inicio:
            continue
        if ano_fim is not None and yr > ano_fim:
            continue
        selected.append(
            {
                "cod_ibge_7": row["cod_ibge_7"],
                "municipio": row["municipio"],
                "ano": yr,
                "in_rmb_vigente_ano": row["in_rmb_vigente_ano"],
                "pop_ibge": _clean_cell(row["pop_ibge"]),
                "pop_regime": row["pop_regime"],
                "sistema_fonte": row["sistema_fonte"],
                "snis_in055": _clean_cell(row["snis_in055"]),
                "snis_in056": _clean_cell(row["snis_in056"]),
                "sinisa_iag0001": _clean_cell(row["sinisa_iag0001"]),
                "sinisa_ies0001": _clean_cell(row["sinisa_ies0001"]),
                "sih_res_atend_total": int(row["sih_res_atend_total"]),
                "sih_res_atend_lt5": int(row["sih_res_atend_lt5"]),
                "taxa_bruta_100k": _clean_cell(row["taxa_bruta_100k"]),
            }
        )

    return {
        "recorte": recorte,
        "count": len(selected),
        "note": EPIDEMIOLOGICAL_NOTE,
        "rows": selected,
    }


def query_sir(cfg: PipelineConfig) -> dict[str, Any]:
    """Retorna tabela padronizada indireta (SIR, Censo 2022) e taxas padrão da RMB."""
    summary = json.loads(cfg.path("baseline_summary").read_text(encoding="utf-8"))
    sir = summary["censo_2022_standardization_sir"]
    return {
        "reference_year": sir["reference_year"],
        "rmb_standard_rates_per_100k": sir["rmb_standard_rates_per_100k"],
        "interpretation_label": "Razao Padronizada de Internacoes / AIHs (SIR, chave tecnica sir_rmb_ref)",
        "note": EPIDEMIOLOGICAL_NOTE,
        "municipalities": sir["municipalities"],
    }


def query_monthly(cfg: PipelineConfig, ano: int | None = None) -> dict[str, Any]:
    """Consulta série mensal consolidada e provisória de Belém."""
    with cfg.path("belem_monthly").open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    selected: list[dict[str, Any]] = []
    for row in rows:
        yr = int(row["ano"])
        if ano is not None and yr != ano:
            continue
        selected.append(
            {
                "ano_mes": row["ano_mes"],
                "sih_res_atend_a00_a09": int(row["sih_res_atend_a00_a09"]),
                "clima_disponivel": row["clima_disponivel"] == "True",
                "inmet_completude_pct": _clean_cell(row["inmet_completude_pct"]),
                "inmet_precip_total_mm": _clean_cell(row["inmet_precip_total_mm"]),
                "inmet_temp_media_c_limpa": _clean_cell(row["inmet_temp_media_c_limpa"]),
            }
        )

    return {
        "municipio": "Belem",
        "count": len(selected),
        "note": EPIDEMIOLOGICAL_NOTE,
        "rows": selected,
    }


def query_baselines(cfg: PipelineConfig) -> dict[str, Any]:
    """Extrai métricas resumidas dos modelos anuais e validação temporal em Belém."""
    summary = json.loads(cfg.path("baseline_summary").read_text(encoding="utf-8"))
    annual_compact = []
    for mod in summary["annual_ecological_models_snis_only"]["models"]:
        nb = mod["negative_binomial_mle"]
        annual_compact.append(
            {
                "model_id": mod["model_id"],
                "n_obs": mod["n_obs"],
                "years_used": mod["years_used"],
                "poisson_dispersion_phi": mod["poisson"]["dispersion_phi"],
                "nb_aic": nb.get("aic"),
                "nb_alpha": nb.get("alpha"),
                "terms_summary": {
                    k: {"rti_irr": v["irr"], "ci95": [v["irr_ci95_low"], v["irr_ci95_high"]], "p": v["p_value"]}
                    for k, v in nb.get("terms", {}).items()
                    if k != "const" and not k.startswith("muni_")
                },
            }
        )

    return {
        "guardrails": summary["guardrails"],
        "note": EPIDEMIOLOGICAL_NOTE + " IRR corresponde a Razao de Taxas de Internacao (RTI) sobre AIHs.",
        "annual_models_2017_2022": annual_compact,
        "belem_monthly_validation": summary["belem_monthly_temporal_validation"]["temporal_validation_windows"],
    }


def format_table(rows: list[dict[str, Any]], columns: list[str] | None = None) -> str:
    """Formata lista de dicionários em tabela ASCII legível sem trailing whitespace."""
    if not rows:
        return "(sem registros)"
    cols = columns or list(rows[0].keys())
    str_rows = [[("NaN" if r.get(c) is None else str(r.get(c))) for c in cols] for r in rows]
    widths = [max(len(c), *(len(sr[i]) for sr in str_rows)) for i, c in enumerate(cols)]
    lines = [
        " | ".join(c.ljust(widths[i]) for i, c in enumerate(cols)).rstrip(),
        "-+-".join("-" * widths[i] for i in range(len(cols))),
    ]
    for sr in str_rows:
        lines.append(" | ".join(sr[i].ljust(widths[i]) for i in range(len(cols))).rstrip())
    return "\n".join(lines)
