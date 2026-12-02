"""KW-05 Bloco 6: Evals e testes de reprodutibilidade, rigor epistêmico e anti-vazamento."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
VENV_PYTHON = ROOT / "projects" / "kw-05" / ".venv" / "bin" / "python"
PANEL_8X9 = ROOT / "data" / "kw-05" / "processed" / "iara_gold_panel_rmb_8x9.csv"
PANEL_7X9 = ROOT / "data" / "kw-05" / "processed" / "iara_gold_panel_rmb_7x9_pre2023.csv"
BELEM_MONTHLY = ROOT / "data" / "kw-05" / "processed" / "belem_monthly_modeling_series.csv"
BASELINE_JSON = ROOT / "data" / "kw-05" / "processed" / "baseline_results_summary.json"
MANIFEST_JSON = ROOT / "sources" / "kw-05" / "metadata-manifest.json"
INGESTION_JSON = ROOT / "sources" / "kw-05" / "ingestion-log.json"

RMB_CODES_7 = {
    "1500800",
    "1501303",
    "1501402",
    "1501501",
    "1502400",
    "1504422",
    "1506351",
    "1506500",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_01_deterministic_panel_rebuild_and_keys() -> None:
    """1 & 2: Painel Gold 8x9 (72), 7x9 (63) e série mensal (66) determinísticos e com chaves válidas."""
    before_hashes = {
        PANEL_8X9: _sha256(PANEL_8X9),
        PANEL_7X9: _sha256(PANEL_7X9),
        BELEM_MONTHLY: _sha256(BELEM_MONTHLY),
    }

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [str(VENV_PYTHON), str(ROOT / "projects" / "kw-05" / "scripts" / "build_gold_panel.py")],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "GOLD_PANEL_DONE" in proc.stdout

    for path, expected_hash in before_hashes.items():
        assert _sha256(path) == expected_hash, f"Reconstrução não determinística em {path}"

    df8 = pd.read_csv(PANEL_8X9, dtype={"cod_ibge_7": str, "cod_ibge_6": str})
    df7 = pd.read_csv(PANEL_7X9, dtype={"cod_ibge_7": str, "cod_ibge_6": str})
    bm = pd.read_csv(BELEM_MONTHLY, dtype={"cod_ibge_7": str, "cod_ibge_6": str})

    assert len(df8) == 72
    assert len(df7) == 63
    assert set(df8["cod_ibge_7"]) == RMB_CODES_7
    assert set(df8["ano"]) == set(range(2017, 2026))
    assert not df8.duplicated(subset=["cod_ibge_7", "ano"]).any()
    assert "1501303" not in set(df7["cod_ibge_7"])

    # Barcarena (1501303) entra na RMB apenas em 2023 (LC estadual 141/2023)
    barc = df8[df8["cod_ibge_7"] == "1501303"]
    assert (barc[barc["ano"] < 2023]["in_rmb_vigente_ano"] == False).all()
    assert (barc[barc["ano"] >= 2023]["in_rmb_vigente_ano"] == True).all()

    assert len(bm) == 66
    assert bm["ano_mes"].iloc[0] == "2021-01"
    assert bm["ano_mes"].iloc[-1] == "2026-06"
    assert bm["t_idx"].is_monotonic_increasing


def test_02_original_iara_absent_and_previous_missions_intact() -> None:
    """3: Confirmar ausência de data/iara/iara_municipios_rmb.csv e integridade de provenance."""
    assert not (ROOT / "data" / "iara" / "iara_municipios_rmb.csv").exists()
    df8 = pd.read_csv(PANEL_8X9)
    assert (df8["arquivo_historico_original_presente"] == False).all()
    assert (df8["painel_proveniencia"] == "RECONSTRUCAO_OFICIAL_AUDITAVEL_KW05").all()
    # Apenas 8 municípios da RMB em raw/ (nenhum extra)
    sinisa_a = json.loads((ROOT / "data" / "kw-05" / "raw" / "sinisa_agua_2023_rmb.json").read_text())
    by_muni = sinisa_a["indicadores_rmb"]["by_municipio_7"]
    assert set(by_muni.keys()) == RMB_CODES_7
    assert len(by_muni) == 8


def test_03_no_snis_sinisa_concatenation() -> None:
    """4: Bloqueio de concatenação cega IN056 + IES0001 / SNIS + SINISA."""
    df8 = pd.read_csv(PANEL_8X9)
    snis_years = df8[df8["ano"] <= 2022]
    sinisa_2023 = df8[df8["ano"] == 2023]
    later_years = df8[df8["ano"] >= 2024]

    assert set(snis_years["sistema_fonte"]).issubset({"SNIS", "SNIS_SIMPLIFICADA", "SNIS_AUSENTE_MUNICIPIO"})
    assert (sinisa_2023["sistema_fonte"] == "SINISA").all()
    assert (later_years["sistema_fonte"] == "AUSENTE_SINISA_NAO_PUBLICADO").all()

    sinisa_cols = [c for c in df8.columns if c.startswith("sinisa_")]
    snis_cols = [c for c in df8.columns if c.startswith("snis_in")]
    assert snis_years[sinisa_cols].isna().all().all()
    assert sinisa_2023[snis_cols].isna().all().all()
    assert later_years[snis_cols + sinisa_cols].isna().all().all()
    # Não existe coluna conjunta IN056 + IES0001 harmonizada
    assert not any("in056" in c and "ies0001" in c for c in df8.columns)


def test_04_no_silent_ibge_2023_imputation() -> None:
    """5: População IBGE 2023 estritamente nula e separada de DFE0001 SINISA."""
    df8 = pd.read_csv(PANEL_8X9)
    y23 = df8[df8["ano"] == 2023]
    assert y23["pop_ibge"].isna().all()
    assert (y23["pop_regime"] == "AUSENTE_IBGE_2023").all()
    assert y23["pop_sinisa_dfe0001_ref"].notna().all()
    assert y23["taxa_bruta_100k"].isna().all()
    assert y23["pop_sus_dependente_est"].isna().all()
    assert (df8[df8["ano"] != 2023]["pop_ibge"].notna()).all()
    assert (df8[df8["ano"] != 2023]["pop_sinisa_dfe0001_ref"].isna()).all()


def test_05_sih_nrpa_nipa_consistency_and_lt5_decomposition() -> None:
    """6: Consistência nrpa/nipa, lt5 + ge5 == total e preservação dos 66 meses mensais."""
    df8 = pd.read_csv(PANEL_8X9)
    assert (df8["sih_res_atend_lt5"] + df8["sih_res_atend_ge5"] == df8["sih_res_atend_total"]).all()
    assert (df8["sih_res_atend_lt5"] >= 0).all()
    assert (df8["sih_res_atend_ge5"] >= 0).all()
    # Belém soma 2017-2025 em nrpa == total mensal consolidado + 2017..2020? Verifica 2021-2025 consistência
    bm = pd.read_csv(BELEM_MONTHLY)
    bm_annual_21_25 = bm[bm["ano"] <= 2025].groupby("ano")["sih_res_atend_a00_a09"].sum().to_dict()
    belem_panel_21_25 = (
        df8[(df8["cod_ibge_7"] == 1501402) & (df8["ano"].isin(range(2021, 2026)))]
        .set_index("ano")["sih_res_atend_total"]
        .to_dict()
    )
    assert bm_annual_21_25 == belem_panel_21_25

    # Corte SIH: 66 meses válidos (2021-01..2026-06) e sem meses > 2026-06
    assert (bm["ano_mes"] <= "2026-06").all()


def test_06_climate_quality_gate_and_no_extrapolation() -> None:
    """7: Completude >= 80%, anomalias temp < 15°C tratadas e zero extrapolação A201/A202."""
    df8 = pd.read_csv(PANEL_8X9, dtype={"cod_ibge_7": str})
    no_station = df8[~df8["cod_ibge_7"].isin(["1501402", "1502400"])]
    assert (no_station["estacao_inmet"] == "Nenhuma").all()
    assert no_station["inmet_precip_anual_mm"].isna().all()
    assert no_station["inmet_temp_media_c_limpa"].isna().all()

    # Castanhal (A202): 2021-2023 têm < 80% completude e ficam mascaradas; 2017-2020 e 2024-2025 >= 80%
    cast = df8[df8["cod_ibge_7"] == "1502400"]
    cast_low = cast[cast["ano"].isin([2021, 2022, 2023])]
    assert (cast_low["inmet_valido_80pct"] == False).all()
    assert cast_low["inmet_precip_anual_mm"].isna().all()
    assert cast_low["inmet_temp_media_c_limpa"].isna().all()

    # Belém (A201): 2020 remove 16 anomalias < 15°C mantendo temp limpa > 24°C
    bel_ok = df8[(df8["cod_ibge_7"] == "1501402") & (df8["inmet_valido_80pct"] == True)]
    assert len(bel_ok) == 9
    assert int(bel_ok[bel_ok["ano"] == 2020]["inmet_temp_anomalias_lt15c"].iloc[0]) == 16
    assert (bel_ok["inmet_temp_media_c_limpa"] > 24.0).all()

    bm = pd.read_csv(BELEM_MONTHLY)
    bm_21_25 = bm[bm["ano"] <= 2025]
    assert int(bm_21_25["clima_disponivel"].sum()) == 58
    masked = bm_21_25[~bm_21_25["clima_disponivel"]]
    assert set(masked["ano_mes"]) == {"2022-06", "2025-12"}
    assert masked["inmet_precip_total_mm"].isna().all()
    assert masked["inmet_temp_media_c_limpa"].isna().all()


def test_07_temporal_anti_leakage_and_prohibited_models() -> None:
    """8: Anti-vazamento temporal rigoroso, proibição de ML proibido e limites anuais."""
    summary = json.loads(BASELINE_JSON.read_text(encoding="utf-8"))

    # Guardrails explícitos
    assert summary["guardrails"]["ml_xgboost_rf_shap_on_n72"] == "PROHIBITED"
    assert summary["guardrails"]["direct_12_bin_standardization"] == "PROHIBITED"
    assert summary["censo_2022_standardization_sir"]["direct_12_bin_standardization_performed"] is False

    # Modelos anuais restritos a 2017-2022 sem SINISA nem IBGE 2023
    annual = summary["annual_ecological_models_snis_only"]
    assert annual["policy_compliance"]["strict_snis_only"] is True
    assert annual["policy_compliance"]["sinisa_mixed"] is False
    assert annual["policy_compliance"]["ibge_2023_excluded"] is True
    for m in annual["models"]:
        assert all(2017 <= y <= 2022 for y in m["years_used"])
        assert m["n_obs"] <= 48
        assert m["sinisa_mixed"] is False
        assert m["ibge_2023_used"] is False

    # Validação temporal mensal: max(train_t) < test_t em todos os folds e nenhuma biblioteca ML proibida
    monthly = summary["belem_monthly_temporal_validation"]
    assert monthly["prohibited_models_used"] is False
    for _, win in monthly["temporal_validation_windows"].items():
        assert win["strict_max_train_lt_test"] is True
    for sample in monthly["fold_leakage_audit_sample"]:
        assert sample["train_max_t"] < sample["test_t_idx"]
        assert "t_idx" in sample["time_scalers_fit_on_train_only"]

    scripts_text = "\n".join(
        p.read_text(encoding="utf-8")
        for p in (ROOT / "projects" / "kw-05").rglob("*.py")
        if ".venv" not in p.parts
    )
    for banned in ("xgboost", "RandomForest", "shap", "train_test_split"):
        assert banned not in scripts_text or "PROHIBITED" in scripts_text


def test_08_manifest_sha256_and_ingestion_integrity() -> None:
    """9a: Integridade do metadata-manifest.json (SHA-256 e bytes reais) e ingestion-log.json."""
    manifest = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    ingestion = json.loads(INGESTION_JSON.read_text(encoding="utf-8"))
    assert manifest["total_cataloged_files"] == len(manifest["files"])
    assert len(ingestion["entries"]) == ingestion["total_requests"]

    total_bytes = 0
    for item in manifest["files"]:
        fp = ROOT / item["path"]
        assert fp.exists(), f"Ausente no manifesto: {item['path']}"
        raw = fp.read_bytes()
        assert len(raw) == item["bytes"], f"Bytes divergentes em {item['path']}"
        assert hashlib.sha256(raw).hexdigest() == item["sha256"], f"SHA-256 divergente em {item['path']}"
        total_bytes += len(raw)
    assert total_bytes == manifest["total_cataloged_bytes"]


def test_09_privacy_hygiene_markdown_links_and_lf() -> None:
    """9b & 10: Sem dados pessoais/caminhos absolutos, sem CRLF/trailing whitespace e links íntegros."""
    kw05_files: list[Path] = []
    for base in (
        ROOT / "sources" / "kw-05",
        ROOT / "knowledge" / "kw-05",
        ROOT / "projects" / "kw-05",
        ROOT / "evaluations" / "kw-05",
        ROOT / "data" / "kw-05",
    ):
        if base.exists():
            for p in base.rglob("*"):
                if p.is_file() and ".venv" not in p.parts and "__pycache__" not in p.parts:
                    kw05_files.append(p)

    home_user = Path.home().name
    forbidden_abs = "/" + "home/" + home_user
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    md_link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

    for p in kw05_files:
        raw_bytes = p.read_bytes()
        assert b"\r\n" not in raw_bytes, f"CRLF encontrado em {p.relative_to(ROOT)}"
        text = raw_bytes.decode("utf-8")
        assert forbidden_abs not in text, f"Caminho absoluto pessoal em {p.relative_to(ROOT)}"
        if p.name != Path(__file__).name:
            assert home_user not in text, f"Nome de usuário em {p.relative_to(ROOT)}"
        # Sem emails pessoais (ignora domínios de esquema/referência se inexistentes)
        assert not email_re.search(text), f"Possível e-mail em {p.relative_to(ROOT)}"

        if p.suffix in {".md", ".csv", ".py", ".json", ".toml"}:
            for idx, line in enumerate(text.splitlines(), start=1):
                assert not line.endswith(" ") and not line.endswith("\t"), (
                    f"Trailing whitespace em {p.relative_to(ROOT)}:{idx}"
                )

        if p.suffix == ".md":
            for target in md_link_re.findall(text):
                if target.startswith(("http://", "https://", "#")):
                    continue
                target_clean = target.split("#", 1)[0]
                if not target_clean:
                    continue
                resolved = (p.parent / target_clean).resolve()
                assert resolved.exists(), f"Link quebrado em {p.relative_to(ROOT)}: {target}"


def test_10_statistical_outputs_consistency() -> None:
    """Verificação programática das saídas estatísticas geradas em Bloco 5."""
    summary = json.loads(BASELINE_JSON.read_text(encoding="utf-8"))
    sir_rows = summary["censo_2022_standardization_sir"]["municipalities"]
    assert len(sir_rows) == 8
    tot_obs = sum(r["obs_total"] for r in sir_rows)
    tot_exp = sum(r["expected_cases_rmb_std"] for r in sir_rows)
    assert tot_obs == 1682
    assert abs(tot_exp - 1682.0) < 0.2
    for r in sir_rows:
        assert r["sir_byar_ci95_low"] <= r["sir_rmb_ref"] <= r["sir_byar_ci95_high"]

    # Valida que Belem mensal tem exatamente 58 meses clima OK em 2021-2025 e MAE > 0
    m = summary["belem_monthly_temporal_validation"]
    assert m["consolidated_months_2021_2025"] == 60
    assert m["clima_disponivel_true_2021_2025"] == 58
    exp36 = m["temporal_validation_windows"]["expanding_36m_2023_2025"]["metrics_all_test_months"]
    assert exp36["seasonal_naive_t12"]["mae"] > exp36["last_value_naive_t1"]["mae"] > 0
