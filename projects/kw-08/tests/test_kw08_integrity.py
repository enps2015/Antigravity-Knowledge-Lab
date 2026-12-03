"""Testes independentes de integridade, proveniencia, SDC e clone limpo da KW-08/KW-08.5."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC08 = ROOT / "sources/kw-08"
KW08_PRO = ROOT / "data/kw-08/processed"
KW08_INT = ROOT / "data/kw-08/interim"

EXPECTED_RMB_7 = [
    "1501402",
    "1500800",
    "1504422",
    "1501501",
    "1506351",
    "1506500",
    "1502400",
    "1501303",
]

EXCLUDED_LOCAL_ONLY_KW08_5_6 = {
    "data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv",
    "data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv",
    "data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv",
    "data/kw-08/processed/kw08_3_sih_epi_characterization.csv",
    "data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv",
    "data/kw-08/processed/kw08_4_epi_audit_check.csv",
    "knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex.svg",
    "data/kw-08/processed/kw08_1_exploratory_stats.json",
    "data/kw-08/processed/kw08_3_strategy_summary.json",
    "data/kw-08/processed/kw08_4_validation_summary.json",
    "data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv",
}


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def test_kw08_manifest_sha256_and_hybrid_policy() -> None:
    manifest = json.loads((SRC08 / "metadata-manifest.json").read_text(encoding="utf-8"))
    assert manifest["mission"] == "KW-08"
    assert manifest["versioning_policy"] == "Option C (Hybrid)"
    entries = manifest["files"]
    assert len(entries) == manifest["total_cataloged_files"] == 107

    tracked = [e for e in entries if e["git_tracked"] is True]
    ignored = [e for e in entries if e["git_tracked"] is False]
    assert len(tracked) == manifest["versioned_files_count"] == 73
    assert len(ignored) == manifest["gitignored_rehydratable_files_count"] == 34

    ignored_paths = {e["path"] for e in ignored}
    assert EXCLUDED_LOCAL_ONLY_KW08_5_6.issubset(ignored_paths)

    for entry in entries:
        p = ROOT / entry["path"]
        r = subprocess.run(["git", "check-ignore", "-q", entry["path"]], cwd=ROOT, check=False)
        if entry["git_tracked"]:
            assert p.is_file(), f"Arquivo versionavel ausente: {entry['path']}"
            assert p.stat().st_size == entry["bytes"], f"Tamanho divergente: {entry['path']}"
            assert _sha256(p) == entry["sha256"], f"SHA-256 divergente: {entry['path']}"
            assert r.returncode == 1, f"Arquivo rastreado indevidamente ignorado: {entry['path']}"
        else:
            assert r.returncode == 0, f"Arquivo local/pesado deveria estar ignorado no .gitignore: {entry['path']}"
            assert entry.get("rehydration_command"), f"Falta comando de reidratacao/regeneracao em {entry['path']}"
            # Padrao clean-clone: quando presente localmente, valida tamanho e SHA-256 exatos
            if p.is_file():
                assert p.stat().st_size == entry["bytes"], f"Tamanho local divergente: {entry['path']}"
                assert _sha256(p) == entry["sha256"], f"SHA-256 local divergente: {entry['path']}"


def test_kw08_panel_v2_dimensions_and_epistemic_guards() -> None:
    p = KW08_PRO / "iara_panel_v2_rmb_2017_2026.csv"
    with p.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 80, f"Esperadas 80 linhas (8x10), obtidas {len(rows)}"

    muns = sorted({r["cod_ibge_7"] for r in rows})
    assert muns == sorted(EXPECTED_RMB_7)
    years = sorted({int(r["ano"]) for r in rows})
    assert years == list(range(2017, 2027))

    # 1. IBGE 2023 permanece ausente/nulo (proibicao de interpolacao silenciosa)
    rows_2023 = [r for r in rows if r["ano"] == "2023"]
    assert len(rows_2023) == 8
    assert all(r["pop_ibge"] == "" for r in rows_2023)

    # 2. 2026 obrigatoriamente sinalizado como ano incompleto
    rows_2026 = [r for r in rows if r["ano"] == "2026"]
    assert len(rows_2026) == 8
    assert all(r["ano_incompleto"] == "True" for r in rows_2026)
    assert all(r["inmet_precip_anual_mm"] == "" for r in rows_2026)

    # 3. Separacao SNIS vs SINISA e lacuna oficial de esgoto 2024 nos 3 municipios nao respondentes
    rows_2024 = {r["cod_ibge_7"]: r for r in rows if r["ano"] == "2024"}
    assert all(rows_2024[m]["sistema_fonte"] == "SINISA" for m in EXPECTED_RMB_7)
    assert all(rows_2024[m]["snis_in055"] == "" and rows_2024[m]["snis_in056"] == "" for m in EXPECTED_RMB_7)
    for m_no_esg in ("1501501", "1506351", "1506500"):
        assert rows_2024[m_no_esg]["sinisa_ies0001"] == ""

    # 4. Separacao SIH-RD residencia vs movimento e contagens nao negativas
    for r in rows:
        if r["ano"] in ("2025", "2026"):
            res = int(r["sih_rd_res_cmpt_a00_a09"])
            mov = int(r["sih_rd_mov_cmpt_a00_a09"])
            lt5 = int(r["sih_rd_res_lt5_cmpt_a00_a09"])
            assert res >= 0 and mov >= 0 and 0 <= lt5 <= res


def test_kw08_interim_harmonization_and_datasus_reconciliation() -> None:
    depara_matches = json.loads((KW08_INT / "sinisa_acertar_de_para_matches.json").read_text(encoding="utf-8"))
    assert len(depara_matches) >= 70

    with (KW08_INT / "snis_sinisa_correspondencia_oficial.csv").open("r", encoding="utf-8") as f:
        pairs = list(csv.DictReader(f))
    assert len(pairs) == 6
    assert any(p["codigo_snis"] == "IN056" and p["status_equivalencia"] == "nao equivalente" for p in pairs)

    summary = json.loads((KW08_PRO / "kw08_integration_summary.json").read_text(encoding="utf-8"))
    rec_2025 = {x["municipio"]: x for x in summary["sih_rd_2025_reconciliation_rmb"]}
    for mun in ("Ananindeua", "Marituba", "Benevides", "Santa Bárbara do Pará", "Santa Izabel do Pará", "Castanhal", "Barcarena"):
        assert rec_2025[mun]["sih_rd_dt_inter_2025_em_2501_2609"] == rec_2025[mun]["kw05_tabnet_atend_2025"]

    # Verificacoes KW-08.1 e KW-08.5 publicaveis
    with (KW08_PRO / "kw08_5_sih_2024_in_2025_lag_summary_public.csv").open("r", encoding="utf-8") as f:
        lag_pub = list(csv.DictReader(f))
    assert sum(int(r["n_aihs_total"]) for r in lag_pub if r["eixo_agregacao"] == "COMPETENCIA_MES_FAIXA_LT5") == 188
    assert sum(int(r["n_aihs_total"]) for r in lag_pub if r["eixo_agregacao"] == "FAIXA_LAG_MESES") == 188

    with (KW08_PRO / "kw08_1_sih_reconciliation_table.csv").open("r", encoding="utf-8") as f:
        rec_tbl = list(csv.DictReader(f))
    loc_2025 = [r for r in rec_tbl if r["escopo"] == "ANUAL_2025_LOC_ATEND"]
    assert len(loc_2025) == 8 and all(int(r["diferenca_rd_menos_tabnet"]) == 0 for r in loc_2025)

    with (KW08_PRO / "kw08_1_snis_sinisa_comparability_matrix.csv").open("r", encoding="utf-8") as f:
        comp_tbl = list(csv.DictReader(f))
    statuses = {r["indicador_sinisa"]: r["status_comparabilidade"] for r in comp_tbl}
    assert statuses["IAG0001"] == "parcialmente equivalente"
    assert statuses["IAG2013"] == "parcialmente equivalente"
    assert statuses["IES0001"] == "nao equivalente"

    with (KW08_PRO / "kw08_1_municipal_scientific_matrix.csv").open("r", encoding="utf-8") as f:
        mat_rows = list(csv.DictReader(f))
    assert len(mat_rows) == 640

    # Figuras SVGs publicaveis (exclui fig09 detalhada local quando presente em disco)
    pub_svgs = sorted(
        p for p in (ROOT / "knowledge/kw-08/figures").glob("*.svg")
        if p.name != "fig09_sih_epi_profile_cid10_age_sex.svg"
    )
    assert len(pub_svgs) == 11
    for svg_p in pub_svgs:
        ET.fromstring(svg_p.read_text(encoding="utf-8"))

    # KW-08.2
    wide_rows = list(csv.DictReader((KW08_PRO / "kw08_2_municipal_analytical_matrix_wide.csv").open("r", encoding="utf-8")))
    assert len(wide_rows) == 80
    assert len({(r["cod_ibge_7"], r["ano_referencia"]) for r in wide_rows}) == 80

    wide_meta = json.loads((KW08_PRO / "kw08_2_municipal_matrix_wide_metadata.json").read_text(encoding="utf-8"))
    assert wide_meta["duplicate_composite_keys"] == 0
    assert wide_meta["missing_vs_zero_audit"]["strict_null_vs_zero_consistency"] is True

    lag_cmp = list(csv.DictReader((KW08_PRO / "kw08_2_belem_lag_robustness_comparison.csv").open("r", encoding="utf-8")))
    assert len(lag_cmp) == 8

    loo_tbl = list(csv.DictReader((KW08_PRO / "kw08_2_sanitation_sensitivity_loo.csv").open("r", encoding="utf-8")))
    assert len(loo_tbl) >= 100

    miss_tax = list(csv.DictReader((KW08_PRO / "kw08_2_missing_data_taxonomy.csv").open("r", encoding="utf-8")))
    valid_mechs = {"ausencia_estrutural", "ausencia_de_declaracao", "falha_de_coleta", "indisponibilidade_de_estacao"}
    assert len(miss_tax) > 0 and all(r["tipo_ausencia"] in valid_mechs for r in miss_tax)

    ev_tbl = list(csv.DictReader((KW08_PRO / "kw08_2_evidence_matrix.csv").open("r", encoding="utf-8")))
    valid_ev = {"robusta", "sugestiva", "inconclusiva", "nao avaliavel"}
    assert len(ev_tbl) >= 6 and all(r["classificacao"] in valid_ev for r in ev_tbl)

    # KW-08.3 + KW-08.5 publicaveis
    rev_tbl = list(csv.DictReader((KW08_PRO / "kw08_3_evidence_review_separated.csv").open("r", encoding="utf-8")))
    assert {r["categoria_achado"] for r in rev_tbl} >= {"integridade_de_dados", "evidencia_epidemiologica"}

    epi_pub = list(csv.DictReader((KW08_PRO / "kw08_5_sih_epi_characterization_public.csv").open("r", encoding="utf-8")))
    assert len(epi_pub) == 87 and all("AIH" in r["unidade_registro"] for r in epi_pub)

    cid_pub = list(csv.DictReader((KW08_PRO / "kw08_5_sih_cid10_subgroups_public.csv").open("r", encoding="utf-8")))
    assert len(cid_pub) == 8
    assert sum(int(r["n_aihs"]) for r in cid_pub if r["periodo_competencia"] == "2025_CMPT_12M") == 1318
    assert sum(int(r["n_aihs"]) for r in cid_pub if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL") == 930

    vuln_tbl = list(csv.DictReader((KW08_PRO / "kw08_3_territorial_vulnerability_matrix.csv").open("r", encoding="utf-8")))
    scen_tbl = list(csv.DictReader((KW08_PRO / "kw08_3_prioritization_scenarios.csv").open("r", encoding="utf-8")))
    assert len(vuln_tbl) == 8 and len(scen_tbl) == 8

    mod_tbl = list(csv.DictReader((KW08_PRO / "kw08_3_explanatory_modeling_diagnostics.csv").open("r", encoding="utf-8")))
    assert len(mod_tbl) == 24

    # KW-08.4 + KW-08.5/08.6 publicaveis
    bridge = list(csv.DictReader((KW08_PRO / "kw08_5_sih_rd_reconciliation_bridge_public.csv").open("r", encoding="utf-8")))
    assert len(bridge) == 25
    assert sum(int(r["n_aihs"]) for r in bridge if r["nivel"] == "POR_ARQUIVO_DBC") == 2248
    assert sum(int(r["delta_etapa"]) for r in bridge if r["nivel"] == "POR_ARQUIVO_DBC") == -177

    aud_pub = list(csv.DictReader((KW08_PRO / "kw08_5_epi_audit_check_public.csv").open("r", encoding="utf-8")))
    assert len(aud_pub) == 30 and all(r["status_auditoria"] == "CONFERIDO_EXATO" for r in aud_pub)

    nb_stab = list(csv.DictReader((KW08_PRO / "kw08_4_nb2_stability_diagnostics.csv").open("r", encoding="utf-8")))
    assert len(nb_stab) == 72

    t_sens = list(csv.DictReader((KW08_PRO / "kw08_4_territorial_sensitivity_matrix.csv").open("r", encoding="utf-8")))
    assert len(t_sens) == 8

    # Validacao condicional dos artefatos locais Option C quando presentes em disco
    br_local = KW08_PRO / "kw08_4_sih_rd_reconciliation_bridge.csv"
    if br_local.is_file():
        assert len(list(csv.DictReader(br_local.open("r", encoding="utf-8")))) == 25
    lag_local = KW08_PRO / "kw08_1_sih_2024_in_2025_lag.csv"
    if lag_local.is_file():
        assert len(list(csv.DictReader(lag_local.open("r", encoding="utf-8")))) == 188

    ex_local = KW08_PRO / "kw08_4_sih_rd_excluded_177_nonresidents.csv"
    if ex_local.is_file():
        ex_177 = list(csv.DictReader(ex_local.open("r", encoding="utf-8")))
        assert len(ex_177) == 177
        assert all(r["motivo_exclusao_kw08_3"].startswith("MUNIC_RES fora da RMB") for r in ex_177)

    epi_local = KW08_PRO / "kw08_3_sih_epi_characterization.csv"
    if epi_local.is_file():
        assert len(list(csv.DictReader(epi_local.open("r", encoding="utf-8")))) == 105

    cid_local = KW08_PRO / "kw08_3_sih_cid10_subgroups.csv"
    if cid_local.is_file():
        c_rows = list(csv.DictReader(cid_local.open("r", encoding="utf-8")))
        assert sum(int(r["n_aihs"]) for r in c_rows if r["periodo_competencia"] == "2025_CMPT_12M") == 1318
        assert sum(int(r["n_aihs"]) for r in c_rows if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL") == 930

    aud_local = KW08_PRO / "kw08_4_epi_audit_check.csv"
    if aud_local.is_file():
        a_rows = list(csv.DictReader(aud_local.open("r", encoding="utf-8")))
        assert len(a_rows) == 36 and all(r["status_auditoria"] == "CONFERIDO_EXATO" for r in a_rows)


def test_kw08_privacy_and_hygiene() -> None:
    scan_dirs = [
        ROOT / "sources/kw-08",
        KW08_INT,
        KW08_PRO,
        ROOT / "projects/kw-08",
        ROOT / "knowledge/kw-08",
        ROOT / "evaluations/kw-08",
    ]
    forbidden = [re.compile("/" + "home/"), re.compile(r"@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")]
    for d in scan_dirs:
        if not d.is_dir():
            continue
        for p in d.rglob("*"):
            if not p.is_file() or p.suffix not in (".py", ".md", ".json", ".csv", ".svg"):
                continue
            if p.name.startswith(("inmet_A201_", "inmet_A202_")):
                continue
            raw = p.read_bytes()
            assert b"\r\n" not in raw, f"CRLF encontrado em {p.relative_to(ROOT)}"
            txt = raw.decode("utf-8")
            assert txt.endswith("\n"), f"Sem EOF newline em {p.relative_to(ROOT)}"
            for i, line in enumerate(txt.splitlines(), 1):
                assert line == line.rstrip(" \t"), f"Trailing whitespace em {p.relative_to(ROOT)}:{i}"
                for pat in forbidden:
                    assert not pat.search(line), f"Padrao proibido ({pat.pattern}) em {p.relative_to(ROOT)}:{i}"

    # Impede que arquivos individuais SIH-RD ou detalhados/cruzados <5 ingressem no conjunto versionavel Git
    tracked = set(subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines())
    untracked = set(subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, text=True).splitlines())
    versionable = tracked | untracked
    for excluded_rel in EXCLUDED_LOCAL_ONLY_KW08_5_6:
        assert excluded_rel not in versionable, f"Arquivo local/individual apareceu como versionavel: {excluded_rel}"
    assert not any(p.startswith("data/kw-08/") and p.endswith(".dbc") for p in versionable)

    # Verifica que nenhum CSV versionavel da KW-08 contem colunas individuais dt_inter+dt_saida ou n_aih
    for rel in sorted(p for p in versionable if p.startswith("data/kw-08/") and p.endswith(".csv")):
        with (ROOT / rel).open("r", encoding="utf-8") as f:
            hdr = next(csv.reader(f), [])
        hdr_l = {c.lower() for c in hdr}
        assert "n_aih" not in hdr_l, f"Identificador N_AIH em CSV versionavel: {rel}"
        assert not ({"dt_inter", "dt_saida"}.issubset(hdr_l)), f"Datas individuais em CSV versionavel: {rel}"


def test_kw08_5_disclosure_control_and_no_small_cells() -> None:
    targets = {
        "kw08_5_sih_epi_characterization_public.csv": ["n_aihs"],
        "kw08_5_sih_cid10_subgroups_public.csv": ["n_aihs", "obitos_n"],
        "kw08_5_epi_audit_check_public.csv": ["n_kw08_3", "n_recomputado_dbc"],
        "kw08_5_sih_2024_in_2025_lag_summary_public.csv": ["n_aihs_total", "n_aihs_lt5", "n_aihs_ge5"],
        "kw08_5_sih_rd_reconciliation_bridge_public.csv": ["n_aihs"],
    }
    for fname, cols in targets.items():
        with (KW08_PRO / fname).open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) > 0
        for r in rows:
            for c in cols:
                v = str(r.get(c, "")).strip()
                if v == "":
                    continue
                iv = int(float(v))
                assert not (0 < iv < 5), f"Celula <5 detectada em {fname}:{c}={iv}"

    # Verifica supressao primaria + complementar em carater_atendimento 2026*
    with (KW08_PRO / "kw08_5_sih_epi_characterization_public.csv").open("r", encoding="utf-8") as f:
        epi_rows = list(csv.DictReader(f))
    car26 = [r for r in epi_rows if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL" and r["dimensao"] == "carater_atendimento"]
    assert len(car26) == 2 and all(r["n_aihs"] == "" for r in car26)
    assert {r["status_divulgacao"] for r in car26} == {"SUPRIMIDO_PRIMARIO (<5)", "SUPRIMIDO_COMPLEMENTAR"}

    # Verifica supressao primaria + complementar de obitos_n (>= 3 celulas suprimidas por periodo)
    with (KW08_PRO / "kw08_5_sih_cid10_subgroups_public.csv").open("r", encoding="utf-8") as f:
        cid_rows = list(csv.DictReader(f))
    for p_key in ("2025_CMPT_12M", "2026_CMPT_9M_PARCIAL"):
        sup_ob = [r for r in cid_rows if r["periodo_competencia"] == p_key and r["obitos_n"] == ""]
        assert len(sup_ob) == 3

    # Verifica SVG publico sem rotulos (<5)
    svg_txt = (ROOT / "knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex_public.svg").read_text(encoding="utf-8")
    ET.fromstring(svg_txt)
    for bad_n in (1, 2, 3, 4):
        assert f"({bad_n})" not in svg_txt

    sdc_log = json.loads((KW08_PRO / "kw08_5_disclosure_control_log.json").read_text(encoding="utf-8"))
    assert sdc_log["k_min_threshold"] == 5
    assert sdc_log["sdc_operations_summary"]["reconstructible_small_cells_count"] == 0
    assert sdc_log["sdc_operations_summary"]["cross_artifact_proportion_reconstruction_leaks"] == 0


def test_kw08_6_cross_artifact_proportion_and_json_disclosure_audit() -> None:
    """KW-08.6: garante bloqueio de reconstrucao por proporcoes, JSONs, ponte mensal e Markdown."""
    # 1. Nao-reconstrucao por proporcoes em kw08_5_sih_cid10_subgroups_public.csv
    cid_rows = list(csv.DictReader((KW08_PRO / "kw08_5_sih_cid10_subgroups_public.csv").open("r", encoding="utf-8")))
    for p_key in ("2025_CMPT_12M", "2026_CMPT_9M_PARCIAL"):
        p_rows = [r for r in cid_rows if r["periodo_competencia"] == p_key]
        assert len(p_rows) == 4
        assert all(r["pct_urgencia"] == "" for r in p_rows)
        lt5_blank = [r for r in p_rows if r["pct_lt5_anos"] == ""]
        assert len(lt5_blank) == 2
        for r in p_rows:
            if r["pct_lt5_anos"] != "":
                n_val = int(r["n_aihs"])
                k_pos = round(n_val * float(r["pct_lt5_anos"]) / 100.0)
                k_neg = n_val - k_pos
                assert k_pos >= 5 and k_neg >= 5

    # 2. Sumarios JSON publicos sem pct_urgencia=99.57 nem celulas <5
    s3_pub = json.loads((KW08_PRO / "kw08_5_strategy_summary_public.json").read_text(encoding="utf-8"))
    epi26 = s3_pub["bloco2_epi_characterization"]["2026_CMPT_9M_PARCIAL"]
    assert epi26["pct_urgencia"] is None
    assert epi26["pct_urgencia_faixa_sdc"].startswith(">99%")

    s4_pub = json.loads((KW08_PRO / "kw08_5_validation_summary_public.json").read_text(encoding="utf-8"))
    hosp_map = s4_pub["bloco1_sih_bridge"]["excluded_by_mov_hospital_rmb"]
    assert sum(int(v) for v in hosp_map.values()) == 177
    assert all(int(v) >= 5 for v in hosp_map.values())

    s1_pub = json.loads((KW08_PRO / "kw08_5_exploratory_stats_public.json").read_text(encoding="utf-8"))
    lag_diag = s1_pub["bloco3_sih_reconciliation"]["belem_lag_by_diag"]
    lag_dist = s1_pub["bloco3_sih_reconciliation"]["belem_lag_months_distribution"]
    assert sum(int(v) for v in lag_diag.values()) == 188 and all(int(v) >= 5 for v in lag_diag.values())
    assert sum(int(v) for v in lag_dist.values()) == 188 and all(int(v) >= 5 for v in lag_dist.values())

    # 3. Ponte publica sem exposicao de mov_fora_rmb mensal <5
    br_pub = list(csv.DictReader((KW08_PRO / "kw08_5_sih_rd_reconciliation_bridge_public.csv").open("r", encoding="utf-8")))
    for r in br_pub:
        if r["nivel"] == "POR_ARQUIVO_DBC":
            assert int(r["n_aihs"]) >= 66
            assert abs(int(r["delta_etapa"])) >= 5
            assert "mov_fora_rmb=" not in r["justificativa"]

    # 4. Relatorios Markdown sem valores suprimidos expostos
    for md_p in sorted((ROOT / "knowledge/kw-08").glob("*.md")):
        txt = md_p.read_text(encoding="utf-8")
        assert "99,57" not in txt and "99.57" not in txt, f"pct_urgencia 2026* exposto em {md_p.name}"
        assert "Ananindeua (`4`)" not in txt and "Ananindeua (4)" not in txt, f"Ananindeua=4 exposto em {md_p.name}"


def test_kw08_5_clean_clone_reproducibility_without_local_sih_files(tmp_path: Path) -> None:
    if os.environ.get("KW08_IN_CLEAN_CLONE_TEST") == "1":
        return

    clone_dir = tmp_path / "kw08_clean_clone"
    subprocess.run(["git", "clone", "--no-hardlinks", str(ROOT), str(clone_dir)], check=True, capture_output=True)

    # Replica estado versionavel KW-08 (.gitignore + tracked_only do manifesto + docs/scripts/tests), SEM nenhum dos 30 arquivos locais
    shutil.copy2(ROOT / ".gitignore", clone_dir / ".gitignore")
    manifest = json.loads((SRC08 / "metadata-manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        if entry["git_tracked"]:
            dst = clone_dir / entry["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / entry["path"], dst)

    for rel_dir in ("projects/kw-08", "evaluations/kw-08", "sources/kw-08"):
        shutil.copytree(
            ROOT / rel_dir,
            clone_dir / rel_dir,
            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
            dirs_exist_ok=True,
        )
    (clone_dir / "knowledge/kw-08").mkdir(parents=True, exist_ok=True)
    for md_p in (ROOT / "knowledge/kw-08").glob("*.md"):
        shutil.copy2(md_p, clone_dir / "knowledge/kw-08" / md_p.name)

    # Garante ausencia real de todos os 30 arquivos local-only (individuais, detalhados <5 e .dbc/INMET 2026)
    for entry in manifest["files"]:
        if not entry["git_tracked"]:
            assert not (clone_dir / entry["path"]).exists(), f"Arquivo local vazou no clone limpo: {entry['path']}"

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["KW08_IN_CLEAN_CLONE_TEST"] = "1"

    subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "projects/kw-08/tests/test_kw08_integrity.py"],
        cwd=clone_dir,
        env=env,
        check=True,
    )
    subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "projects/kw-04/tests/test_kw04_integrity.py", "-k", "test_markdown_utf8_and_relative_links"],
        cwd=clone_dir,
        env=env,
        check=True,
    )
