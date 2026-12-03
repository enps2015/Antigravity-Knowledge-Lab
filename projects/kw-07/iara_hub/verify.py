"""Verificadores de manifestos, determinismo SHA-256 e travas metodológicas (KW-07)."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

from .config import PipelineConfig


def sha256_file(path: Path) -> str:
    """Calcula SHA-256 em streaming para manter consumo baixo de memória."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest_entries(root: Path, manifest_path: Path, check_excluded: bool = True) -> dict[str, Any]:
    """Verifica tamanhos e hashes SHA-256 de um manifesto JSON oficial."""
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = data["files"]
    tracked_ok = 0
    tracked_errors: list[str] = []
    excluded_present = 0
    excluded_total = 0
    excluded_errors: list[str] = []

    for item in entries:
        rel = str(item["path"])
        fp = root / rel
        is_tracked = bool(item.get("git_tracked", True))
        if is_tracked:
            if not fp.is_file():
                tracked_errors.append(f"ausente: {rel}")
                continue
            if fp.stat().st_size != int(item["bytes"]):
                tracked_errors.append(f"tamanho divergente: {rel}")
                continue
            if sha256_file(fp) != str(item["sha256"]):
                tracked_errors.append(f"sha256 divergente: {rel}")
                continue
            tracked_ok += 1
        else:
            excluded_total += 1
            if fp.is_file():
                excluded_present += 1
                if check_excluded:
                    if fp.stat().st_size != int(item["bytes"]) or sha256_file(fp) != str(item["sha256"]):
                        excluded_errors.append(f"divergente excluido: {rel}")

    return {
        "manifest": str(manifest_path.relative_to(root)),
        "total_entries": len(entries),
        "tracked_verified": tracked_ok,
        "tracked_errors": tracked_errors,
        "excluded_present": excluded_present,
        "excluded_total": excluded_total,
        "excluded_errors": excluded_errors,
        "ok": len(tracked_errors) == 0 and len(excluded_errors) == 0,
    }


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def verify_gold_and_guards(cfg: PipelineConfig) -> dict[str, Any]:
    """Valida dimensões, SHA-256 determinístico e guardas científicos no Painel Gold."""
    errors: list[str] = []
    hashes_observed: dict[str, str] = {}

    csv_specs = [
        ("gold_8x9", "iara_gold_panel_rmb_8x9.csv", cfg.expected_counts["gold_8x9_rows"]),
        ("gold_7x9", "iara_gold_panel_rmb_7x9_pre2023.csv", cfg.expected_counts["gold_7x9_rows"]),
        ("belem_monthly", "belem_monthly_modeling_series.csv", cfg.expected_counts["belem_monthly_rows"]),
    ]

    row_counts: dict[str, int] = {}
    for path_key, hash_key, expected_rows in csv_specs:
        fp = cfg.path(path_key)
        if not fp.is_file():
            errors.append(f"gold ausente: {cfg.relative_paths[path_key]}")
            continue
        actual_hash = sha256_file(fp)
        hashes_observed[hash_key] = actual_hash
        if actual_hash != cfg.expected_hashes[hash_key]:
            errors.append(f"sha256 divergente em {hash_key}: {actual_hash}")
        rows = _read_csv_rows(fp)
        row_counts[hash_key] = len(rows)
        if len(rows) != expected_rows:
            errors.append(f"contagem divergente em {hash_key}: {len(rows)} != {expected_rows}")

    if cfg.path("legacy_iara_path").exists():
        errors.append("arquivo legado IARA inesperado presente em disco")

    p8 = cfg.path("gold_8x9")
    if p8.is_file():
        rows8 = _read_csv_rows(p8)
        cols = list(rows8[0].keys()) if rows8 else []
        if any("in056" in c and "ies0001" in c for c in cols):
            errors.append("coluna proibida in056+ies0001 encontrada")

        for row in rows8:
            yr = int(row["ano"])
            if yr == 2023:
                if row["pop_ibge"] != "" or row["pop_regime"] != "AUSENTE_IBGE_2023":
                    errors.append(f"violacao IBGE 2023 em {row['cod_ibge_7']}")
                if row["sistema_fonte"] != "SINISA":
                    errors.append(f"sistema_fonte invalido em 2023: {row['sistema_fonte']}")
                if any(row[c] != "" for c in cols if c.startswith("snis_in")):
                    errors.append(f"vazamento SNIS em linha 2023: {row['cod_ibge_7']}")
            elif yr <= 2022:
                if any(row[c] != "" for c in cols if c.startswith("sinisa_")):
                    errors.append(f"vazamento SINISA em linha <=2022: {row['cod_ibge_7']}:{yr}")
            if row["cod_ibge_7"] not in ("1501402", "1502400"):
                if row["estacao_inmet"] != "Nenhuma" or row["inmet_precip_anual_mm"] != "":
                    errors.append(f"extrapolacao climatica indevida em {row['cod_ibge_7']}:{yr}")

    baseline_fp = cfg.path("baseline_summary")
    baseline_ok = False
    if baseline_fp.is_file():
        bsum = json.loads(baseline_fp.read_text(encoding="utf-8"))
        guards = bsum.get("guardrails", {})
        baseline_ok = (
            guards.get("ecological_causal_inference") == "PROHIBITED"
            and guards.get("direct_12_bin_standardization") == "PROHIBITED"
            and guards.get("ml_xgboost_rf_shap_on_n72") == "PROHIBITED"
        )
        if not baseline_ok:
            errors.append("guardrails de baselines ausentes ou alterados")
    else:
        errors.append("baseline_results_summary.json ausente")

    return {
        "ok": len(errors) == 0,
        "row_counts": row_counts,
        "hashes_observed": hashes_observed,
        "legacy_iara_absent": not cfg.path("legacy_iara_path").exists(),
        "baseline_guardrails_ok": baseline_ok,
        "errors": errors,
    }


def run_preflight(cfg: PipelineConfig) -> dict[str, Any]:
    """Executa verificações prévias de ambiente, scripts, manifestos e guardas."""
    required_scripts = [
        "collect_kw04_script",
        "diagnostics_kw04_script",
        "build_gold_script",
        "baselines_kw05_script",
        "test_kw04_path",
        "test_kw05_path",
    ]
    missing_paths = [
        cfg.relative_paths[k] for k in required_scripts if not cfg.path(k).is_file()
    ]
    if not cfg.kw04_python.is_file():
        missing_paths.append(str(cfg.kw04_python.relative_to(cfg.root)))
    if not cfg.kw05_python.is_file():
        missing_paths.append(str(cfg.kw05_python.relative_to(cfg.root)))

    m4 = verify_manifest_entries(cfg.root, cfg.path("kw04_manifest"), check_excluded=True)
    m5 = verify_manifest_entries(cfg.root, cfg.path("kw05_manifest"), check_excluded=False)
    gold = verify_gold_and_guards(cfg)

    inmet_present = int(m4["excluded_present"])
    inmet_expected = int(cfg.inmet_expected_files)
    if inmet_present == inmet_expected:
        inmet_mode = "hydrated_complete"
    elif inmet_present == 0:
        inmet_mode = "clean_clone"
    else:
        inmet_mode = "partial_corrupted"

    ok = (
        len(missing_paths) == 0
        and m4["ok"]
        and m5["ok"]
        and m4["tracked_verified"] == cfg.expected_counts["kw04_versioned_manifest"]
        and m5["tracked_verified"] == cfg.expected_counts["kw05_versioned_manifest"]
        and inmet_mode in ("hydrated_complete", "clean_clone")
    )

    return {
        "ok": ok,
        "missing_paths": missing_paths,
        "inmet_mode": inmet_mode,
        "inmet_present": inmet_present,
        "inmet_expected": inmet_expected,
        "kw04_manifest": m4,
        "kw05_manifest": m5,
        "gold_verification": gold,
    }
