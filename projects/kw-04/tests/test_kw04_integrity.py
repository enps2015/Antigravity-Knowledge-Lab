"""Suite de testes reproduziveis de integridade, Politica Hibrida e recomputacao (Missao KW-04)."""

from __future__ import annotations

import csv
import getpass
import hashlib
import json
import os
import re
import shutil
import socket
import statistics
import subprocess
from pathlib import Path

import pytest
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "kw-04" / "raw"
DERIVED_DIR = ROOT / "data" / "kw-04" / "derived"
SOURCES_DIR = ROOT / "sources" / "kw-04"

PT_MONTHS = {
    "Jan": 1, "Fev": 2, "Mar": 3, "Abr": 4, "Mai": 5, "Jun": 6,
    "Jul": 7, "Ago": 8, "Set": 9, "Out": 10, "Nov": 11, "Dez": 12,
}


def _parse_tabnet_cell(s: str) -> int:
    v = s.strip().strip('"')
    return 0 if v in ("-", "", "...") else int(v.replace(".", ""))


def _load_tabnet_csv(path: Path) -> tuple[list[str], dict[str, dict[str, int]]]:
    with path.open("r", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f, delimiter=";", quotechar='"') if r]
    headers = rows[0][1:]
    data = {
        r[0].strip(): {headers[i]: _parse_tabnet_cell(r[i + 1]) for i in range(len(headers))}
        for r in rows[1:]
    }
    return headers, data


def _verify_manifest_subset(base_dir: Path, entries: list[dict], check_excluded: bool = False) -> None:
    for entry in entries:
        tracked = bool(entry.get("git_tracked", True))
        if not tracked and not check_excluded:
            continue
        p = base_dir / entry["path"]
        assert p.exists(), f"Missing cataloged file: {entry['path']}"
        raw = p.read_bytes()
        assert len(raw) == entry["bytes"], f"Byte mismatch in {entry['path']}"
        assert hashlib.sha256(raw).hexdigest() == entry["sha256"], f"SHA-256 mismatch in {entry['path']}"


def test_iara_not_fabricated() -> None:
    assert not (ROOT / "data" / "iara" / "iara_municipios_rmb.csv").exists()


def test_manifest_hybrid_policy_and_versioned_sha256() -> None:
    manifest = json.loads((SOURCES_DIR / "metadata-manifest.json").read_text(encoding="utf-8"))
    assert manifest["versioning_policy"] == "Option C (Hybrid)"
    assert manifest["total_cataloged_files"] == 42
    assert manifest["versioned_files_count"] == 24
    assert manifest["gitignored_rehydratable_files_count"] == 18

    valid_cats = {
        "official_raw_response",
        "official_extracted_transcoded",
        "filtered_repackaged_catalog",
        "script_generated_probe",
    }
    entries = manifest["files"]
    assert len(entries) == 42
    versioned = [e for e in entries if e["git_tracked"] is True]
    excluded = [e for e in entries if e["git_tracked"] is False]
    assert len(versioned) == 24
    assert len(excluded) == 18

    for e in entries:
        assert e["category"] in valid_cats
    for e in excluded:
        assert e["path"].startswith("data/kw-04/raw/inmet_A20") and e["path"].endswith(".csv")
        for req_key in ("station", "year", "zip_entry", "crc32", "origin_url", "acquisition_method", "git_exclusion_policy", "rehydration_command"):
            assert req_key in e and e[req_key], f"Missing {req_key} in {e['path']}"

    # Probes reposicionados em sources/kw-04/ e ausentes de data/kw-04/raw/
    for probe_name in ("inmet_rmb_range_summary.json", "sinisa_snis_catalog_probe.json"):
        assert not (RAW_DIR / probe_name).exists(), f"{probe_name} nao deve permanecer em data/kw-04/raw/"
        assert (SOURCES_DIR / probe_name).exists(), f"{probe_name} deve existir em sources/kw-04/"

    _verify_manifest_subset(ROOT, entries, check_excluded=False)
    assert sum(e["bytes"] for e in versioned) == manifest["versioned_bytes"]
    assert sum(e["bytes"] for e in excluded) == manifest["gitignored_rehydratable_bytes"]


def test_gitignore_hybrid_policy_enforced() -> None:
    manifest = json.loads((SOURCES_DIR / "metadata-manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        r = subprocess.run(["git", "check-ignore", "-q", entry["path"]], cwd=ROOT, check=False)
        if entry["git_tracked"]:
            assert r.returncode == 1, f"Arquivo versionavel foi indevidamente ignorado: {entry['path']}"
        else:
            assert r.returncode == 0, f"CSV INMET deveria ser ignorado pela Opcao C: {entry['path']}"


def test_derived_files_json_csv_and_schema() -> None:
    expected = [
        "rmb_territorio_reconciliacao.csv",
        "epi_a00_a09_diagnostics.csv",
        "climate_completeness_a201_a202.csv",
        "quality_metrics_summary.json",
    ]
    for name in expected:
        p = DERIVED_DIR / name
        assert p.exists() and p.stat().st_size > 100, f"Invalid derived artifact: {p}"
        if p.suffix == ".json":
            json.loads(p.read_text(encoding="utf-8"))
        else:
            with p.open("r", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            assert len(rows) >= 2

    summary = json.loads((DERIVED_DIR / "quality_metrics_summary.json").read_text(encoding="utf-8"))
    ab = summary["datasus_tabnet_sih"]["age_bins_2024_small_cells"]
    assert ab["temporal_basis"] == "ano_processamento_2024"
    assert ab["total_aihs_proc_2024"] == 1627
    assert ab["reference_total_aihs_atend_2024"] == 1795
    assert ab["diff_proc_minus_atend"] == -168

    ms_cons = summary["datasus_tabnet_sih"]["monthly_stats_consolidated_2021_01_to_2026_06"]
    assert ms_cons["n_months"] == 66
    assert ms_cons["excluded_lag_months"] == ["2026/Jul", "2026/Ago", "2026/Set"]
    ms_sens = summary["datasus_tabnet_sih"]["monthly_stats_sensitivity_2021_01_to_2026_08"]
    assert ms_sens["n_months"] == 68
    assert "lag_warning" in ms_sens

    anom = summary["inmet_climate"]["thermal_anomaly_a201_2020"]
    assert anom["csv_line_range"] == "1682-1699"
    assert anom["n_hours_lt15c"] == 16
    assert anom["line_1682"]["temp_c"] == -2.3 and anom["line_1682"]["precip_mm"] == 10.2 and anom["line_1682"]["umid_pct"] is None
    assert anom["line_1691"]["temp_c"] == -5.0 and anom["line_1691"]["precip_mm"] == 0.2 and anom["line_1691"]["umid_pct"] is None
    assert anom["temp_mean_all_c"] == 26.958
    assert anom["temp_mean_ge15c_c"] == 26.995


def test_markdown_utf8_and_relative_links() -> None:
    md_files = [
        p
        for p in ROOT.rglob("*.md")
        if ".git" not in p.parts and ".venv" not in p.parts and "node_modules" not in p.parts
    ]
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    checked = 0
    for mf in md_files:
        txt = mf.read_text(encoding="utf-8")
        for target in link_re.findall(txt):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel = target.split("#", 1)[0]
            resolved = (mf.parent / rel).resolve()
            assert resolved.exists(), f"Broken link in {mf.relative_to(ROOT)}: {target}"
            checked += 1
    assert checked >= 50


def test_ingestion_log_network_vs_cache_and_agencies() -> None:
    inv = (SOURCES_DIR / "source-inventory.md").read_text(encoding="utf-8")
    rows = [ln for ln in inv.splitlines() if ln.startswith("| `SRC-")]
    assert len(rows) == 11
    for ln in rows:
        cols = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))]
        assert len(cols) == 10
        assert cols[9] in ("`Exercitado`", "`Documentado`", "`Disponível`", "`Validado`")
    src06 = next(ln for ln in rows if ln.startswith("| `SRC-06`"))
    assert "2016" in src06 and "443" in src06

    log = json.loads((SOURCES_DIR / "ingestion-log.json").read_text(encoding="utf-8"))
    assert log["versioning_policy"] == "Option C (Hybrid)"
    entries = log["entries"]
    assert len(entries) == log["total_requests"] == 36
    net_sum = sum(int(e["bytes_fetched"]) for e in entries if str(e["http_status"]) != "200-cached")
    cache_sum = sum(int(e["bytes_fetched"]) for e in entries if str(e["http_status"]) == "200-cached")
    assert log["network_bytes_downloaded"] == net_sum == 5559563
    assert log["cached_bytes_read"] == cache_sum == 1863740
    assert log["total_payload_bytes"] == net_sum + cache_sum == 7423303
    assert log["probe_artifacts"] == [
        "sources/kw-04/inmet_rmb_range_summary.json",
        "sources/kw-04/sinisa_snis_catalog_probe.json",
    ]

    by_sid = {e["source_id"]: e for e in entries}
    for sid in ("SINISA-PDF-IND-AGUA", "SINISA-PDF-IND-ESGOTO", "SINISA-PDF-GLOSS-AGUA", "SINISA-PDF-GLOSS-ESGOTO"):
        assert by_sid[sid]["agency"] == "Ministério das Cidades (SNSA)"
        assert by_sid[sid]["http_status"] == "200-cached"
    assert by_sid["DATASUS-PDF-NOTA-SIH"]["agency"] == "DATASUS / Ministério da Saúde"
    assert by_sid["DATASUS-PDF-NOTA-SIH"]["http_status"] == "200-cached"
    for yr in range(2017, 2026):
        e = by_sid[f"INMET-RANGE-{yr}"]
        assert len(e.get("output_files", [])) == 2
        assert "transformation" in e


def test_territorial_keys_and_bijection() -> None:
    rmb_json = json.loads((RAW_DIR / "ibge_rmb_00601.json").read_text(encoding="utf-8"))
    official_ids = sorted(str(m["id"]) for m in rmb_json[0]["municipios"])
    assert len(official_ids) == 8

    with (DERIVED_DIR / "rmb_territorio_reconciliacao.csv").open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 8
    assert sorted(r["cod_ibge_7"] for r in rows) == official_ids
    assert len({r["cod_ibge_7"] for r in rows}) == 8
    assert len({r["cod_ibge_6"] for r in rows}) == 8
    for r in rows:
        assert r["cod_ibge_6"] == r["cod_ibge_7"][:6]
        if r["cod_ibge_7"] == "1501303":
            assert r["in_historico_7_pre2023"] == "False"
            assert r["vigencia_legal_inicio"] == "2023"
        else:
            assert r["in_historico_7_pre2023"] == "True"
    assert sum(1 for r in rows if r["in_historico_7_pre2023"] == "True") == 7

    pop_tot = sum(int(r["pop_censo_2022"]) for r in rows)
    pop_no_st = sum(int(r["pop_censo_2022"]) for r in rows if r["estacao_inmet_oficial"] == "Nenhuma")
    assert (pop_no_st, pop_tot) == (874886, 2370545)
    assert round(100.0 * pop_no_st / pop_tot, 2) == 36.91


def test_epidemiological_recomputation_full() -> None:
    summary = json.loads((DERIVED_DIR / "quality_metrics_summary.json").read_text(encoding="utf-8"))
    sih = summary["datasus_tabnet_sih"]

    # 1. CID subgroups, total 30.280, A09 = 69.95%, Sexo 14.806 + 15.474 = 30.280
    _, cid_data = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_cid_subgrupos.csv")
    cid_sub_sum = sum(v["Total"] for k, v in cid_data.items() if k != "Total")
    assert cid_sub_sum == cid_data["Total"]["Total"] == 30280
    a09_val = next(v["Total"] for k, v in cid_data.items() if "Diarr" in k)
    assert a09_val == 21181
    assert sih["a09_share_pct"] == round(100.0 * a09_val / cid_sub_sum, 2) == 69.95

    _, sexo_data = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_sexo.csv")
    assert sexo_data["Total"]["Masc"] == 14806 and sexo_data["Total"]["Fem"] == 15474
    assert sih["sexo_totals_2016_2026_sep"] == {"Masc": 14806, "Fem": 15474, "Total": 30280}

    # 2. nrpa vs nipa (2017-2025) + nipa 2016 = 443
    _, nrpa_anual = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_anual.csv")
    _, nipa_anual = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nipa_a00_a09_anual.csv")
    assert sum(nrpa_anual["Total"][str(y)] for y in range(2017, 2026)) == 28982
    assert sum(nipa_anual["Total"][str(y)] for y in range(2017, 2026)) == 29556
    assert nipa_anual["Total"]["2016"] == sih["nipa_total_2016"] == 443
    with (DERIVED_DIR / "rmb_territorio_reconciliacao.csv").open("r", encoding="utf-8") as f:
        terr = {r["cod_ibge_6"]: r for r in csv.DictReader(f)}
    nrpa_c6 = {k.split(" ", 1)[0]: v for k, v in nrpa_anual.items() if k != "Total"}
    nipa_c6 = {k.split(" ", 1)[0]: v for k, v in nipa_anual.items() if k != "Total"}
    for c6, tr in terr.items():
        r_sum = sum(nrpa_c6[c6][str(y)] for y in range(2017, 2026))
        l_sum = sum(nipa_c6[c6][str(y)] for y in range(2017, 2026))
        assert int(tr["sih_res_2017_2025"]) == r_sum
        assert int(tr["sih_loc_2017_2025"]) == l_sum
        assert float(tr["razao_loc_sobre_res"]) == round(l_sum / r_sum, 3)

    # 3. Annual Var/Mean overdispersion
    for k, row in nrpa_anual.items():
        if k == "Total":
            continue
        c6 = k.split(" ", 1)[0]
        vals = [row[str(y)] for y in range(2017, 2026)]
        mn = statistics.mean(vals)
        vr = statistics.variance(vals)
        mun_name = terr[c6]["municipio"]
        assert sih["annual_overdispersion_2017_2025"][mun_name]["var_over_mean"] == round(vr / mn, 2)
    assert sih["annual_overdispersion_2017_2025"]["Ananindeua"]["var_over_mean"] == 930.6
    assert sih["annual_overdispersion_2017_2025"]["Belém"]["var_over_mean"] == 459.32

    # 4. Age 2024 processing-year vs atendimento-year
    _, fe24 = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv")
    assert fe24["Total"]["Total"] == 1627 and nrpa_anual["Total"]["2024"] == 1795
    zeros = lt5 = 0
    for k, row in fe24.items():
        if k == "Total":
            continue
        for col, v in row.items():
            if col != "Total":
                if v == 0:
                    zeros += 1
                if v < 5:
                    lt5 += 1
    assert zeros == 21 and lt5 == 45

    # 5. Monthly lag (2023/Dez 46.34%, 2026/Ago->Set -54.42%, 66-month consolidated Var/Mean)
    m21_cols, m21 = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_mensal_2021_2023.csv")
    m24_cols, m24 = _load_tabnet_csv(RAW_DIR / "datasus_tabnet_nrpa_a00_a09_mensal_2024_2026.csv")
    assert (m21["Total"]["2023/Dez"], m24["Total"]["2023/Dez"]) == (66, 57)
    assert round(100.0 * 57 / 123, 2) == 46.34
    assert (m24["Total"]["2026/Ago"], m24["Total"]["2026/Set"]) == (147, 67)
    assert round(100.0 * (67 - 147) / 147, 2) == -54.42 == sih["tail_drop_2026_08_to_09"]["pct_change"]

    cons_st = sih["monthly_stats_consolidated_2021_01_to_2026_06"]["by_municipality"]
    assert cons_st["Santa Bárbara do Pará"]["zeros"] == 57 and cons_st["Santa Bárbara do Pará"]["pct_zeros"] == 86.36
    assert cons_st["Belém"]["var_over_mean"] == 39.0

    # 6. SIDRA 6579 gaps & epi_a00_a09_diagnostics.csv
    sidra_6579 = json.loads((RAW_DIR / "ibge_sidra_6579_pop_est_rmb.json").read_text(encoding="utf-8"))
    for s in sidra_6579[0]["resultados"][0]["series"]:
        assert "2022" not in s["serie"] and "2023" not in s["serie"]
    with (DERIVED_DIR / "epi_a00_a09_diagnostics.csv").open("r", encoding="utf-8") as f:
        epi = list(csv.DictReader(f))
    assert len(epi) == 80
    assert all(r["ano_incompleto"] == "True" and r["taxa_bruta_res_100k"] == "" for r in epi if r["ano"] == "2026")


def test_sinisa_official_pdf_agua_and_esgoto_pairings() -> None:
    agua_txt = re.sub(
        r"\s+", " ",
        " ".join(p.extract_text() or "" for p in PdfReader(RAW_DIR / "sinisa_indicadores_agua_2024_v2.pdf").pages),
    )
    esgoto_txt = re.sub(
        r"\s+", " ",
        " ".join(p.extract_text() or "" for p in PdfReader(RAW_DIR / "sinisa_indicadores_esgoto_2024_v2.pdf").pages),
    )
    assert re.search(r"IAG0001(?:(?!IAG\d{4}).){0,300}\[\(GTA0001 \+ GTA0002\) / DFE0001\](?:(?!IAG\d{4}).){0,300}IN055", agua_txt)
    assert re.search(r"IAG0002(?:(?!IAG\d{4}).){0,300}\(GTA0001 / DFE0002\)(?:(?!IAG\d{4}).){0,300}IN023", agua_txt)
    assert re.search(r"IAG2013(?:(?!IAG\d{4}).){0,320}\[\(GTA1001 \+ GTA1009.{0,80}\](?:(?!IAG\d{4}).){0,320}IN049", agua_txt)

    assert re.search(r"IES0001(?:(?!IES\d{4}).){0,300}\[\(GTE0001 \+ GTE0002\) / DFE0001\](?:(?!IES\d{4}).){0,300}IN056", esgoto_txt)
    assert re.search(r"IES2003(?:(?!IES\d{4}).){0,300}\[\(GTE1014 \+ GTE1013\) / GTA1211\](?:(?!IES\d{4}).){0,300}IN046", esgoto_txt)
    assert re.search(r"IES2004(?:(?!IES\d{4}).){0,300}\[\(GTE1014 \+ GTE1015 \+ GTE1013\) / \(GTE1002 \+ GTE1009\)\](?:(?!IES\d{4}).){0,350}IN016", esgoto_txt)
    assert "IES1008" not in esgoto_txt and "IES1009" not in esgoto_txt


def test_privacy_whitespace_eof_and_kw01_to_03_preservation() -> None:
    commit_hashes = {
        "KW-02": "28ee5a7c76b87e13a5edd2c2579f76e739191b69",
        "KW-03": "5265445da87237ac5e89decd46b87ad167796bca",
        "KW-04-main": "a81131db71dbc744b85cc6adb102d249a16defb2",
        "KW-04-docs": "165dc9d9900748c03bc7702fd4e3070ca21e2189",
    }
    for label, commit_hash in commit_hashes.items():
        exists = subprocess.run(
            ["git", "cat-file", "-e", f"{commit_hash}^{{commit}}"], cwd=ROOT, check=False
        )
        assert exists.returncode == 0, f"Commit ausente no repositorio ({label}): {commit_hash}"
        ancestor = subprocess.run(
            ["git", "merge-base", "--is-ancestor", commit_hash, "HEAD"], cwd=ROOT, check=False
        )
        assert ancestor.returncode == 0, f"Commit {label} ({commit_hash}) nao eh ancestral de HEAD"

    kw01_to_03_files = (
        "AGENTS.md",
        "docs/adr-0001-lab-architecture.md",
        "docs/rubric-v1.md",
        "evaluations/kw-01-baseline.md",
        "evaluations/kw-03-adversarial-review.md",
        "knowledge/.gitkeep",
        "knowledge/kw-03-evidence-matrix.md",
        "knowledge/kw-03-research-dossier.md",
        "projects/.gitkeep",
        "sources/.gitkeep",
        "sources/kw-03-search-log.md",
    )
    kw03_commit = commit_hashes["KW-03"]
    for rel in kw01_to_03_files:
        path = ROOT / rel
        assert path.is_file(), f"Arquivo protegido KW-01..KW-03 ausente: {rel}"
        expected_bytes = subprocess.check_output(["git", "show", f"{kw03_commit}:{rel}"], cwd=ROOT)
        assert path.read_bytes() == expected_bytes, f"Divergencia byte a byte em KW-01..KW-03: {rel}"
    unstaged_kw03 = subprocess.check_output(
        ["git", "diff", "--name-only", "--", *kw01_to_03_files], cwd=ROOT, text=True
    ).strip()
    assert unstaged_kw03 == "", f"Alteracao unstaged em KW-01..KW-03: {unstaged_kw03}"
    staged_kw03 = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only", "--", *kw01_to_03_files], cwd=ROOT, text=True
    ).strip()
    assert staged_kw03 == "", f"Alteracao staged em KW-01..KW-03: {staged_kw03}"

    kw04_commit = commit_hashes["KW-04-docs"]
    kw04_protected = subprocess.check_output(
        [
            "git",
            "ls-tree",
            "-r",
            "--name-only",
            kw04_commit,
            "--",
            "data/kw-04",
            "sources/kw-04",
            "knowledge/kw-04",
            "evaluations/kw-04",
            "projects/kw-04",
        ],
        cwd=ROOT,
        text=True,
    ).splitlines()
    for rel in kw04_protected:
        if rel == "projects/kw-04/tests/test_kw04_integrity.py":
            continue
        path = ROOT / rel
        assert path.is_file(), f"Arquivo protegido KW-04 ausente: {rel}"
        expected_bytes = subprocess.check_output(["git", "show", f"{kw04_commit}:{rel}"], cwd=ROOT)
        assert path.read_bytes() == expected_bytes, f"Divergencia byte a byte em arquivo protegido KW-04: {rel}"

    diff_check = subprocess.run(["git", "diff", "--check"], cwd=ROOT, check=False)
    assert diff_check.returncode == 0
    staged_check = subprocess.run(["git", "diff", "--cached", "--check"], cwd=ROOT, check=False)
    assert staged_check.returncode == 0

    os_user = getpass.getuser()
    host = socket.gethostname()
    bad_patterns = [
        r"/" + r"(?:home|Users)/",
        rf"\b{re.escape(os_user)}\b",
        rf"\b{re.escape(host)}\b",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        r"BEGIN " + r"(?:RSA |OPENSSH |EC |PGP )?PRIVATE KEY",
        r"gh" + r"p_",
        r"AI" + r"za",
    ]
    checked = 0
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or ".venv" in p.parts or "node_modules" in p.parts or not p.is_file():
            continue
        if p.suffix in (".md", ".py", ".json", ".toml", ".lock", ".csv"):
            if p.name.startswith(("inmet_A201_", "inmet_A202_")):
                continue  # 18 CSVs INMET brutos ignorados sao verificados no teste condicional
            txt = p.read_text(encoding="utf-8")
            for pat in bad_patterns:
                assert not re.search(pat, txt, re.I), f"Sensitive pattern {pat} in {p.relative_to(ROOT)}"
            if p.suffix in (".md", ".py", ".toml", ".lock") or p.parent in (SOURCES_DIR, DERIVED_DIR):
                assert txt.endswith("\n"), f"Missing EOF newline in {p.relative_to(ROOT)}"
            for i, ln in enumerate(txt.splitlines(), 1):
                assert not ln.endswith((" ", "\t")), f"Trailing whitespace in {p.relative_to(ROOT)}:{i}"
            checked += 1
    assert checked >= 30


def test_clean_clone_offline_behavior(tmp_path: Path) -> None:
    manifest = json.loads((SOURCES_DIR / "metadata-manifest.json").read_text(encoding="utf-8"))
    # Copia apenas os 24 arquivos versionaveis para simular um git clone limpo sem os 18 CSVs INMET
    for entry in manifest["files"]:
        if entry["git_tracked"]:
            src = ROOT / entry["path"]
            dst = tmp_path / entry["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # Cenario 1: clone limpo sem os 18 INMET passa na validacao do subconjunto versionado
    _verify_manifest_subset(tmp_path, manifest["files"], check_excluded=False)

    # Cenario 2: corrupcao de qualquer arquivo versionado deve falhar explicitamente (sem silenciar erro)
    target = next(e for e in manifest["files"] if e["git_tracked"] and e["path"].endswith(".json"))
    (tmp_path / target["path"]).write_text('{"corrupted": true}\n', encoding="utf-8")
    with pytest.raises(AssertionError):
        _verify_manifest_subset(tmp_path, manifest["files"], check_excluded=False)


def test_inmet_local_csvs_integrity_and_anomalies_when_present() -> None:
    manifest = json.loads((SOURCES_DIR / "metadata-manifest.json").read_text(encoding="utf-8"))
    inmet_entries = [e for e in manifest["files"] if not e["git_tracked"]]
    assert len(inmet_entries) == 18

    if os.environ.get("KW04_SIMULATE_CLEAN_CLONE") == "1":
        pytest.skip("Clean clone simulado (KW04_SIMULATE_CLEAN_CLONE=1): 18 CSVs INMET ignorados pela Opcao C.")

    present = [e for e in inmet_entries if (ROOT / e["path"]).exists()]
    if len(present) == 0:
        pytest.skip("Clone limpo sem os 18 CSVs INMET (use --rehydrate-inmet para reidratar e validar).")
    if len(present) != 18:
        pytest.fail(f"Conjunto INMET incompleto em disco ({len(present)}/18). Reidrate todos ou remova parciais.")

    _verify_manifest_subset(ROOT, inmet_entries, check_excluded=True)

    # Verifica contagem horaria 157.776, completude A202, mudanca de coordenadas A201/A202 e episodio A201/2020
    with (DERIVED_DIR / "climate_completeness_a201_a202.csv").open("r", encoding="utf-8") as f:
        clim_rows = list(csv.DictReader(f))
    assert len(clim_rows) == 18
    assert sum(int(r["linhas_arquivo"]) for r in clim_rows) == 157776
    by_sy = {(r["estacao"], int(r["ano"])): r for r in clim_rows}
    assert float(by_sy[("A202", 2021)]["precip_completude_pct"]) == 53.87
    assert float(by_sy[("A202", 2022)]["precip_completude_pct"]) == 57.31
    assert float(by_sy[("A202", 2023)]["precip_completude_pct"]) == 78.96
    assert by_sy[("A201", 2018)]["meta_lon"] != by_sy[("A201", 2019)]["meta_lon"]
    assert by_sy[("A201", 2024)]["meta_lon"] != by_sy[("A201", 2025)]["meta_lon"]
    assert by_sy[("A202", 2018)]["meta_lon"] != by_sy[("A202", 2019)]["meta_lon"]

    lines = (RAW_DIR / "inmet_A201_2020.csv").read_bytes().decode("iso-8859-1").splitlines()
    c1682 = lines[1681].split(";")
    c1691 = lines[1690].split(";")
    assert c1682[0] == "2020/03/10" and c1682[1] == "1600 UTC" and c1682[2] == "10,2" and c1682[7] == "-2,3" and c1682[15] == ""
    assert c1691[0] == "2020/03/11" and c1691[1] == "0100 UTC" and c1691[2] == ",2" and c1691[7] == "-5" and c1691[15] == ""
    temps_all = [float(ln.split(";")[7].replace(",", ".")) for ln in lines[9:] if ln.split(";")[7].strip()]
    temps_lt15 = [t for t in temps_all if t < 15.0]
    temps_ge15 = [t for t in temps_all if t >= 15.0]
    assert len(temps_lt15) == 16
    assert round(statistics.mean(temps_all), 3) == 26.958
    assert round(statistics.mean(temps_ge15), 3) == 26.995
