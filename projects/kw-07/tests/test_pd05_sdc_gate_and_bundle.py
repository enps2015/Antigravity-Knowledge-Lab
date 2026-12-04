"""Testes positivos e negativos do Portao SDC (4 barreiras) e Release Bundle deterministico — PD-05."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

from iara_hub.release.bundle_builder import DEFAULT_RELEASE_ID, MAX_BUNDLE_BYTES, build_public_release_bundle
from iara_hub.release.sdc_gate import run_sdc_gate

ROOT = Path(__file__).resolve().parents[3]
SCHEMAS_DIR = ROOT / "packages/iara-contracts/schemas"


def _build_clean_copy(tmp_path: Path, name: str = "clean") -> Path:
    out_base = tmp_path / name
    build_public_release_bundle(ROOT, out_base, schemas_dir=SCHEMAS_DIR)
    return out_base / "v1" / DEFAULT_RELEASE_ID


def test_01_release_bundle_deterministic_under_1mb_and_sdc_approved(tmp_path: Path) -> None:
    run1 = tmp_path / "run1"
    run2 = tmp_path / "run2"
    res1 = build_public_release_bundle(ROOT, run1, schemas_dir=SCHEMAS_DIR)
    res2 = build_public_release_bundle(ROOT, run2, schemas_dir=SCHEMAS_DIR)

    assert res1["sdc_gate_status"] == "APPROVED"
    assert res1["total_bundle_bytes"] <= MAX_BUNDLE_BYTES
    assert res1["files"] == res2["files"]
    assert res1["latest_manifest_sha256"] == res2["latest_manifest_sha256"]

    # Verifica ausencia de arquivos Option C e estados tipados preservados
    release_dir = run1 / "v1" / DEFAULT_RELEASE_ID
    ov = json.loads((release_dir / "overview.json").read_text(encoding="utf-8"))
    assert ov["data"]["ana_status"]["usable_data_obtained"] is False
    y23 = next(r for r in ov["data"]["annual_series"] if r["ano"] == 2023)
    assert y23["pop_ibge"] == {"value": None, "state": "MISSING_STRUCTURAL"}

    ter = json.loads((release_dir / "territorial.json").read_text(encoding="utf-8"))
    assert len(ter["data"]["scenarios"]) == 4
    for m in ter["data"]["municipalities"]:
        if m["cod_ibge_7"] in ("1501501", "1506351", "1506500"):
            assert m["sinisa_ies0001"] == {"value": None, "state": "MISSING_DECLARATION_NEG"}

    qual = json.loads((release_dir / "quality.json").read_text(encoding="utf-8"))
    assert len(qual["data"]["coverage_matrix_8x10"]) == 80
    assert qual["data"]["local_only_summary"]["public_download_allowed"] is False


def test_02_negative_cell_below_k_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ov_path = cand / "overview.json"
    ov = json.loads(ov_path.read_text(encoding="utf-8"))
    ov["data"]["leak_sample"] = {"n_aihs": 3}
    ov_path.write_text(json.dumps(ov, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B1_primary_suppression"]["passed"] is False


def test_03_negative_cross_reconstruction_pct_denominator_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ov_path = cand / "overview.json"
    ov = json.loads(ov_path.read_text(encoding="utf-8"))
    # Mesmo vetor da KW-08.6: 99.57% de 930 recupera complementar = 4 (<5)
    ov["data"]["cross_probe"] = {"denominator": 930, "pct_urgencia": 99.57}
    ov_path.write_text(json.dumps(ov, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B3_cross_reconstruction"]["passed"] is False


def test_04_negative_insufficient_complementary_suppression_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ov_path = cand / "overview.json"
    ov = json.loads(ov_path.read_text(encoding="utf-8"))
    ov["data"]["complementary_probe"] = {
        "total": 100,
        "cells": {"A": 96, "B": None},
    }
    ov_path.write_text(json.dumps(ov, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B2_complementary_suppression"]["passed"] is False


def test_05_negative_option_c_file_in_publish_tree_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    (cand / "sih_rd_pa_rmb_a00_a09_2025_2026.csv").write_text("n_aihs\n10\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B4_residual_allowlist_schema_privacy"]["passed"] is False


def test_06_negative_unauthorized_file_outside_allowlist_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    (cand / "unexpected_notes.json").write_text('{"ok": true}\n', encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert any("allowlist" in msg for msg in rep["barriers"]["B4_residual_allowlist_schema_privacy"]["issues"])


def test_07_negative_missing_transparency_field_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ter_path = cand / "territorial.json"
    ter = json.loads(ter_path.read_text(encoding="utf-8"))
    del ter["transparency_card"]["formula"]
    ter_path.write_text(json.dumps(ter, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert any("formula" in msg for msg in rep["barriers"]["B4_residual_allowlist_schema_privacy"]["issues"])


def test_08_negative_missing_data_coerced_to_zero_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ter_path = cand / "territorial.json"
    ter = json.loads(ter_path.read_text(encoding="utf-8"))
    benevides = next(m for m in ter["data"]["municipalities"] if m["cod_ibge_7"] == "1501501")
    benevides["sinisa_ies0001"] = {"value": 0, "state": "MISSING_DECLARATION_NEG"}
    ter_path.write_text(json.dumps(ter, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert any("zero" in msg.lower() for msg in rep["barriers"]["B4_residual_allowlist_schema_privacy"]["issues"])


def test_09_negative_schema_failure_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    qual_path = cand / "quality.json"
    qual = json.loads(qual_path.read_text(encoding="utf-8"))
    bad = copy.deepcopy(qual)
    bad["module"] = "M99"
    bad["data"]["coverage_matrix_8x10"] = bad["data"]["coverage_matrix_8x10"][:5]
    qual_path.write_text(json.dumps(bad, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B4_residual_allowlist_schema_privacy"]["passed"] is False


def test_10_negative_residual_sensitive_content_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path)
    ov_path = cand / "overview.json"
    ov = json.loads(ov_path.read_text(encoding="utf-8"))
    ov["data"]["residual_leak"] = "contato" + "@servidor-local.org"
    ov_path.write_text(json.dumps(ov, indent=2) + "\n", encoding="utf-8")

    rep = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert rep["status"] == "BLOCKED"
    assert rep["barriers"]["B4_residual_allowlist_schema_privacy"]["passed"] is False

    # Tambem verifica bloqueio fail-closed se diretorio nao existir
    missing = tmp_path / "does_not_exist"
    if missing.exists():
        shutil.rmtree(missing)
    assert run_sdc_gate(missing, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"


def test_11_wave5b_official_ibge_geometry_and_m3_m4_m5_contracts(tmp_path: Path) -> None:
    release_dir = _build_clean_copy(tmp_path, "wave5b")

    # E1: TopoJSON oficial IBGE validado 8/8 dentro da RMB
    topo = json.loads((release_dir / "rmb-8mun.topojson").read_text(encoding="utf-8"))
    geoms = topo["objects"]["rmb_municipalities"]["geometries"]
    assert len(geoms) == 8
    assert all(g["properties"]["geometry_mode"] == "OFFICIAL_IBGE_MALHAS_V3_INTERMEDIARIA" for g in geoms)
    assert "API de Malhas Territoriais v3" in topo["metadata"]["geometry_provenance"]

    # M3 Saude: ponte publica e supressao SDC em celulas <5
    health = json.loads((release_dir / "health.json").read_text(encoding="utf-8"))
    assert health["data"]["reconciliation_bridge"]["interim_total"] == 2425
    assert health["data"]["reconciliation_bridge"]["excluded_nonresidents_mov_rmb"] == 177
    assert health["data"]["dias_perm_zeros_reais"] == {"2025": 46, "2026_parcial": 59}
    sbp = next(m for m in health["data"]["municipal_annual_series"] if m["cod_ibge_7"] == "1506351")
    y25 = next(r for r in sbp["series"] if r["ano"] == 2025)
    assert y25["sih_tabnet_res_atend"] == {"value": None, "state": "SUPPRESSED_SDC"}
    assert y25["sih_rd_res_cmpt"] == {"value": None, "state": "SUPPRESSED_SDC"}

    # M4 Saneamento: separacao fisica SNIS | SINISA, 3 GM 2024 = Nao e investimentos ausentes
    san = json.loads((release_dir / "sanitation.json").read_text(encoding="utf-8"))
    assert san["data"]["investments_availability"]["available"] is False
    assert san["data"]["investments_availability"]["state"] == "MISSING_STRUCTURAL"
    benev = next(m for m in san["data"]["municipal_snapshot"] if m["cod_ibge_7"] == "1501501")
    assert benev["sinisa_ies0001_pct"] == {"value": None, "state": "MISSING_DECLARATION_NEG"}

    # M5 Clima: 2/8 estacoes locais, 6/8 MISSING_NO_STATION, ANA indisponivel e falha coleta != 0 mm
    clim = json.loads((release_dir / "climate.json").read_text(encoding="utf-8"))
    assert len(clim["data"]["local_stations"]) == 2
    assert sum(1 for m in clim["data"]["municipal_coverage_status"] if not m["has_local_station"]) == 6
    assert clim["data"]["ana_hydrology_status"]["usable_data_obtained"] is False
    cameta = next(e for e in clim["data"]["external_reference_stations"] if e["codigo_estacao"] == "A236")
    assert cameta["precip_2026_parcial_mm"] == {"value": None, "state": "MISSING_COLLECTION_FAIL"}


def test_12_negative_wave5b_small_cell_or_zero_coercion_in_m3_m4_m5_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path, "neg5b")

    # Violacao M3: vazar contagem <5 em serie municipal
    hp = cand / "health.json"
    h = json.loads(hp.read_text(encoding="utf-8"))
    h["data"]["municipal_annual_series"][4]["series"][8]["sih_tabnet_res_atend"] = {"value": 2, "state": "VALID"}
    hp.write_text(json.dumps(h, indent=2) + "\n", encoding="utf-8")
    assert run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"

    # Reset e testa violacao M4: converter IES0001 ausente em 0
    cand2 = _build_clean_copy(tmp_path, "neg5b_san")
    sp = cand2 / "sanitation.json"
    s = json.loads(sp.read_text(encoding="utf-8"))
    benev = next(m for m in s["data"]["municipal_snapshot"] if m["cod_ibge_7"] == "1501501")
    benev["sinisa_ies0001_pct"] = {"value": 0, "state": "MISSING_DECLARATION_NEG"}
    sp.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    assert run_sdc_gate(cand2, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"

    # Reset e testa violacao M5: converter 0% completude de estacao externa em ZERO_REAL
    cand3 = _build_clean_copy(tmp_path, "neg5b_clim")
    cp = cand3 / "climate.json"
    c = json.loads(cp.read_text(encoding="utf-8"))
    cameta = next(e for e in c["data"]["external_reference_stations"] if e["codigo_estacao"] == "A236")
    cameta["precip_2026_parcial_mm"] = {"value": 0, "state": "ZERO_REAL"}
    cp.write_text(json.dumps(c, indent=2) + "\n", encoding="utf-8")
    assert run_sdc_gate(cand3, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"


def test_13_wave5c_laboratory_and_evidence_contracts_and_traceability(tmp_path: Path) -> None:
    release_dir = _build_clean_copy(tmp_path, "wave5c")

    # M6 Laboratorio Cientifico
    lab = json.loads((release_dir / "laboratory.json").read_text(encoding="utf-8"))
    assert len(lab["data"]["scientific_framing"]) == 9
    assert len(lab["data"]["lag_analysis"]) == 8
    assert len(lab["data"]["nb2_explanatory_models"]) == 24
    assert lab["data"]["nb2_stability_grid"]["summary"]["total_models_evaluated"] == 72
    assert lab["data"]["nb2_stability_grid"]["summary"]["models_p_ge_005"] == 70
    assert lab["data"]["nb2_stability_grid"]["summary"]["top5_influential_months"][0]["cooks_d"] == 0.9326
    assert len(lab["data"]["nb2_stability_grid"]["models"]) == 72
    assert lab["data"]["loo_sensitivity"]["power_diagnostics"]["n8_alpha05"]["power_at_rho_0_50"] == 0.221
    assert len(lab["data"]["loo_sensitivity"]["exclusions"]) == 111

    # M8 Evidencias & Metodos
    ev = json.loads((release_dir / "evidence.json").read_text(encoding="utf-8"))
    assert len(ev["data"]["evidence_matrix"]) == 8
    for item in ev["data"]["evidence_matrix"]:
        if item["categoria_original_kw08"] == "integridade_de_dados":
            assert item["natureza_b1"] != "evidencia_epidemiologica"
    assert len(ev["data"]["scientific_protocols"]) == 4
    terms = {g["termo"] for g in ev["data"]["glossary"]}
    assert {"AIH", "CID-10", "SIH", "SNIS", "SINISA", "NB2", "LOO", "Ljung-Box", "Holm-Bonferroni", "SDC", "Falacia ecologica"}.issubset(terms)
    ans = next(c for c in ev["data"]["citation_sources"] if c["id"] == "ans-tabnet")
    assert ans["data_acesso"] == {"value": None, "state": "MISSING_STRUCTURAL"}


def test_14_negative_wave5c_contract_or_evidence_misclassification_blocked(tmp_path: Path) -> None:
    cand = _build_clean_copy(tmp_path, "neg5c_lab")
    lp = cand / "laboratory.json"
    lab = json.loads(lp.read_text(encoding="utf-8"))
    lab["data"]["lag_analysis"] = lab["data"]["lag_analysis"][:2]
    lp.write_text(json.dumps(lab, indent=2) + "\n", encoding="utf-8")
    assert run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"

    cand2 = _build_clean_copy(tmp_path, "neg5c_ev")
    ep = cand2 / "evidence.json"
    ev = json.loads(ep.read_text(encoding="utf-8"))
    for item in ev["data"]["evidence_matrix"]:
        if item["categoria_original_kw08"] == "integridade_de_dados":
            item["natureza_b1"] = "evidencia_epidemiologica"
    ep.write_text(json.dumps(ev, indent=2) + "\n", encoding="utf-8")
    assert run_sdc_gate(cand2, schemas_dir=SCHEMAS_DIR)["status"] == "BLOCKED"


def test_15_pd08_security_hardening_option_c_text_and_permissions(tmp_path: Path) -> None:
    out_dir = tmp_path / "public_data"
    res = build_public_release_bundle(ROOT, out_dir, schemas_dir=SCHEMAS_DIR)
    assert res["sdc_gate_status"] == "APPROVED"
    rel_dir = out_dir / "v1" / "2026-12-kw08-6"
    assert (rel_dir.stat().st_mode & 0o777) == 0o755
    for fp in rel_dir.iterdir():
        if fp.is_file():
            assert (fp.stat().st_mode & 0o777) == 0o644
            txt = fp.read_text(encoding="utf-8")
            assert "sih_rd_pa_rmb_a00_a09_2025_2026.csv" not in txt
            assert "kw08_4_sih_rd_excluded_177_nonresidents.csv" not in txt
            assert "kw08_1_sih_2024_in_2025_lag.csv" not in txt

    # Negative check: inject Option C filename inside JSON string value -> BLOCKED
    cand = _build_clean_copy(tmp_path, "neg_optc_text")
    hp = cand / "health.json"
    h = json.loads(hp.read_text(encoding="utf-8"))
    h["data"]["reconciliation_bridge"]["bridge_steps"][0]["justificativa"] = (
        "Tabela sih_rd_pa_rmb_a00_a09_2025_2026.csv"
    )
    hp.write_text(json.dumps(h, indent=2) + "\n", encoding="utf-8")
    gate = run_sdc_gate(cand, schemas_dir=SCHEMAS_DIR)
    assert gate["status"] == "BLOCKED"
    assert not gate["barriers"]["B4_residual_allowlist_schema_privacy"]["passed"]
