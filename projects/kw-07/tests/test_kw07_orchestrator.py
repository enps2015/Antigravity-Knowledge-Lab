"""Suíte de testes automatizados do pacote operacional IARA Data Hub (KW-07)."""

from __future__ import annotations

import getpass
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest

KW07_DIR = Path(__file__).resolve().parents[1]
if str(KW07_DIR) not in sys.path:
    sys.path.insert(0, str(KW07_DIR))

from iara_hub.cli import main as cli_main  # noqa: E402
from iara_hub.config import load_config  # noqa: E402
from iara_hub.query import query_baselines, query_monthly, query_panel, query_sir  # noqa: E402
from iara_hub.report import build_operational_dashboard  # noqa: E402
from iara_hub.runner import OfflinePolicyViolation, PipelineOrchestrator  # noqa: E402
from iara_hub.verify import run_preflight, sha256_file  # noqa: E402


def test_01_config_loading_and_stage_order() -> None:
    """1: pipeline.toml carrega corretamente com ordem canônica e caminhos existentes."""
    cfg = load_config()
    assert cfg.name == "iara-data-hub"
    assert cfg.default_offline is True
    assert cfg.preserve_historical_outputs is True
    assert cfg.stages == (
        "preflight",
        "diagnostics_kw04",
        "gold_panel_kw05",
        "baselines_kw05",
        "evals",
        "publish_artifacts",
    )
    assert set(cfg.expected_hashes) == {
        "iara_gold_panel_rmb_8x9.csv",
        "iara_gold_panel_rmb_7x9_pre2023.csv",
        "belem_monthly_modeling_series.csv",
    }
    assert cfg.kw05_python.is_file()


def test_02_preflight_and_manifest_verification() -> None:
    """2: preflight valida manifestos KW-04/KW-05, 18 CSVs INMET e guardas Gold."""
    cfg = load_config()
    pre = run_preflight(cfg)
    assert pre["ok"] is True
    assert pre["missing_paths"] == []
    assert pre["kw04_manifest"]["tracked_verified"] == 24
    assert pre["kw05_manifest"]["tracked_verified"] == 9
    assert pre["inmet_present"] in (0, 18)
    assert pre["gold_verification"]["ok"] is True


def test_03_dry_run_no_side_effects(tmp_path: Path) -> None:
    """3: modo dry-run simula todos os estágios sem criar arquivos ou rodar subprocessos."""
    cfg = load_config()
    orch = PipelineOrchestrator(cfg)
    res = orch.run(dry_run=True, output_dir=tmp_path)
    assert res["dry_run"] is True
    assert res["overall_status"] == "DRY_RUN_READY"
    assert [s["stage"] for s in res["stages"]] == list(cfg.stages)
    assert all(s["status"] == "DRY_RUN" for s in res["stages"])
    assert list(tmp_path.iterdir()) == []


def test_04_offline_blocks_rehydrate_network(capsys: pytest.CaptureFixture[str]) -> None:
    """4: tentativa de --rehydrate-inmet sem --allow-network é bloqueada explicitamente."""
    cfg = load_config()
    orch = PipelineOrchestrator(cfg)
    with pytest.raises(OfflinePolicyViolation):
        orch.run(offline=True, rehydrate_inmet=True)

    rc = cli_main(["run", "--rehydrate-inmet"])
    assert rc == 2
    err = capsys.readouterr().err
    assert "BLOQUEIO OFFLINE" in err


def test_05_failure_handling_and_atomic_restore(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """5: falhas controladas por estágio e KeyboardInterrupt restauram protegidos e abortam estágios seguintes."""
    cfg = load_config()
    bsum_path = cfg.path("baseline_summary")
    gold8_path = cfg.path("gold_8x9")
    diag_path = cfg.path("kw04_derived_dir") / "quality_metrics_summary.json"
    orig_bsum = bsum_path.read_bytes()
    orig_gold8 = gold8_path.read_bytes()
    orig_diag = diag_path.read_bytes()

    # 5a. Falha em diagnostics_kw04 restaura derivados e interrompe antes de gold_panel_kw05
    orch_diag = PipelineOrchestrator(cfg)

    def _fail_diag(cmd: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        if "run_diagnostics.py" in " ".join(cmd):
            diag_path.write_text('{"corrupted": true}\n', encoding="utf-8")
            return subprocess.CompletedProcess(cmd, returncode=1, stdout="", stderr="diag failure")
        return subprocess.CompletedProcess(cmd, returncode=0, stdout="OK", stderr="")

    monkeypatch.setattr(orch_diag, "_run_subprocess", _fail_diag)
    res_diag = orch_diag.run(stages=["preflight", "diagnostics_kw04", "gold_panel_kw05"], output_dir=tmp_path)
    assert res_diag["overall_status"] == "FAILED"
    assert [s["stage"] for s in res_diag["stages"]] == ["preflight", "diagnostics_kw04"]
    assert diag_path.read_bytes() == orig_diag

    # 5b. Falha em gold_panel_kw05 restaura CSVs Gold e interrompe antes de baselines_kw05
    orch_gold = PipelineOrchestrator(cfg)

    def _fail_gold(cmd: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        if "build_gold_panel.py" in " ".join(cmd):
            gold8_path.write_text("corrupted\n", encoding="utf-8")
            return subprocess.CompletedProcess(cmd, returncode=1, stdout="", stderr="gold failure")
        return subprocess.CompletedProcess(cmd, returncode=0, stdout="OK", stderr="")

    monkeypatch.setattr(orch_gold, "_run_subprocess", _fail_gold)
    res_gold = orch_gold.run(stages=["preflight", "gold_panel_kw05", "baselines_kw05"], output_dir=tmp_path)
    assert res_gold["overall_status"] == "FAILED"
    assert [s["stage"] for s in res_gold["stages"]] == ["preflight", "gold_panel_kw05"]
    assert gold8_path.read_bytes() == orig_gold8

    # 5c. Falha em baselines_kw05 restaura baseline_results_summary.json e aborta publish_artifacts
    orch_base = PipelineOrchestrator(cfg)

    def _fail_base(cmd: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        if "run_statistical_baselines.py" in " ".join(cmd):
            bsum_path.write_text('{"corrupted_temp": true}\n', encoding="utf-8")
            return subprocess.CompletedProcess(cmd, returncode=1, stdout="", stderr="simulated failure")
        return subprocess.CompletedProcess(cmd, returncode=0, stdout="OK", stderr="")

    monkeypatch.setattr(orch_base, "_run_subprocess", _fail_base)
    res = orch_base.run(
        stages=["preflight", "baselines_kw05", "publish_artifacts"],
        preserve_historical=True,
        output_dir=tmp_path,
    )
    assert res["overall_status"] == "FAILED"
    assert [s["stage"] for s in res["stages"]] == ["preflight", "baselines_kw05"]
    assert res["stages"][1]["status"] == "FAILED"
    assert bsum_path.read_bytes() == orig_bsum

    # 5d. Falha em evals impede publish_artifacts
    orch_eval = PipelineOrchestrator(cfg)

    def _fail_eval(cmd: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        if "pytest" in " ".join(cmd):
            return subprocess.CompletedProcess(cmd, returncode=1, stdout="1 failed, 9 passed", stderr="")
        return subprocess.CompletedProcess(cmd, returncode=0, stdout="OK", stderr="")

    monkeypatch.setattr(orch_eval, "_run_subprocess", _fail_eval)
    res_eval = orch_eval.run(stages=["evals", "publish_artifacts"], output_dir=tmp_path)
    assert res_eval["overall_status"] == "FAILED"
    assert [s["stage"] for s in res_eval["stages"]] == ["evals"]

    # 5e. Interrupção KeyboardInterrupt (SIGINT simulado) restaura snapshot via finally
    orch_int = PipelineOrchestrator(cfg)

    def _interrupt_base(cmd: list[str], extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        bsum_path.write_text('{"partial_write_before_sigint": true}\n', encoding="utf-8")
        raise KeyboardInterrupt("simulated SIGINT")

    monkeypatch.setattr(orch_int, "_run_subprocess", _interrupt_base)
    with pytest.raises(KeyboardInterrupt):
        orch_int.run(stages=["baselines_kw05"], preserve_historical=True, output_dir=tmp_path)
    assert bsum_path.read_bytes() == orig_bsum


def test_06_integrated_pipeline_run_and_determinism(tmp_path: Path) -> None:
    """6: orquestrador executa estágios reais preservando KW-04/KW-05 byte a byte e gerando artefatos."""
    cfg = load_config()
    bsum_before = sha256_file(cfg.path("baseline_summary"))
    diag_before = {
        p.name: sha256_file(p) for p in sorted(cfg.path("kw04_derived_dir").glob("*")) if p.is_file()
    }

    orch = PipelineOrchestrator(cfg)
    res = orch.run(
        stages=["preflight", "diagnostics_kw04", "gold_panel_kw05", "baselines_kw05", "publish_artifacts"],
        offline=True,
        preserve_historical=True,
        output_dir=tmp_path,
    )
    assert res["overall_status"] == "PASSED"
    assert all(s["status"] in ("PASSED", "SKIPPED") for s in res["stages"])

    # Preservação byte a byte de históricos KW-04/KW-05
    assert sha256_file(cfg.path("baseline_summary")) == bsum_before
    for name, expected in diag_before.items():
        assert sha256_file(cfg.path("kw04_derived_dir") / name) == expected

    manifest_file = tmp_path / "latest_run_manifest.json"
    html_file = tmp_path / "operational_dashboard.html"
    assert manifest_file.is_file() and html_file.is_file()
    manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
    assert manifest_data["overall_status"] == "PASSED"
    assert manifest_data["gold_verification"]["ok"] is True


def test_07_cli_query_interface_and_nan_preservation(capsys: pytest.CaptureFixture[str]) -> None:
    """7: interface de consulta retorna dados reais preservando ausência IBGE 2023 e salvaguardas."""
    cfg = load_config()
    panel_2023 = query_panel(cfg, municipio="Belém", ano_inicio=2023, ano_fim=2023)
    assert panel_2023["count"] == 1
    assert panel_2023["rows"][0]["pop_ibge"] is None
    assert panel_2023["rows"][0]["taxa_bruta_100k"] is None
    assert "AIHs" in panel_2023["note"]

    sir = query_sir(cfg)
    assert len(sir["municipalities"]) == 8
    assert "A00-A09" in sir["note"]

    monthly = query_monthly(cfg, ano=2022)
    assert monthly["count"] == 12
    jun = next(r for r in monthly["rows"] if r["ano_mes"] == "2022-06")
    assert jun["clima_disponivel"] is False
    assert jun["inmet_precip_total_mm"] is None

    base = query_baselines(cfg)
    assert len(base["annual_models_2017_2022"]) == 5

    assert cli_main(["status"]) == 0
    assert cli_main(["verify"]) == 0
    out = capsys.readouterr().out
    assert "Pipeline: iara-data-hub" in out
    assert "Manifesto KW-05: 9/9" in out


def test_08_dashboard_html_offline_and_privacy(tmp_path: Path) -> None:
    """8: dashboard HTML é autossuficiente (sem URL externa), contém métricas reais e sem dados pessoais."""
    cfg = load_config()
    html_out = tmp_path / "dash.html"
    build_operational_dashboard(cfg, None, html_out)
    text = html_out.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in text
    assert "http://" not in text and "https://" not in text
    assert "1.367" in text or "1,367" in text
    assert "28,982" in text or "28.982" in text
    assert "AIHs representam eventos administrativos" in text
    assert text.endswith("\n")


def test_09_kw07_hygiene_lf_eof_and_privacy() -> None:
    """9: arquivos KW-07 em UTF-8, LF, EOF newline, zero trailing whitespace e sem dados pessoais."""
    cfg = load_config()
    root = cfg.root
    targets: list[Path] = []
    for base in (root / "projects" / "kw-07", root / "evaluations" / "kw-07", root / "data" / "kw-07"):
        if base.exists():
            for p in base.rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts and ".venv" not in p.parts:
                    targets.append(p)

    os_user = getpass.getuser()
    host = socket.gethostname()
    forbidden_abs = "/" + "home/"
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

    assert len(targets) >= 10
    for p in targets:
        raw = p.read_bytes()
        assert b"\r\n" not in raw, f"CRLF em {p.relative_to(root)}"
        txt = raw.decode("utf-8")
        assert txt.endswith("\n"), f"Sem EOF newline em {p.relative_to(root)}"
        assert forbidden_abs not in txt, f"Caminho absoluto em {p.relative_to(root)}"
        assert not re.search(rf"\b{re.escape(os_user)}\b", txt), f"Usuario OS em {p.relative_to(root)}"
        assert not re.search(rf"\b{re.escape(host)}\b", txt), f"Hostname em {p.relative_to(root)}"
        assert not email_re.search(txt), f"Possivel email em {p.relative_to(root)}"
        for idx, line in enumerate(txt.splitlines(), start=1):
            assert not line.endswith((" ", "\t")), f"Trailing whitespace em {p.relative_to(root)}:{idx}"


def test_10_clean_clone_first_use_without_data_kw07(tmp_path: Path) -> None:
    """10: primeiro uso em clone limpo sem data/kw-07/ executa status, verify e run (6/6 estágios)."""
    cfg = load_config()
    root = cfg.root
    clone_dir = tmp_path / "clean_clone"
    subprocess.run(
        ["git", "clone", "--no-hardlinks", str(root), str(clone_dir)],
        check=True,
        capture_output=True,
    )

    # Prepara cenário de primeiro uso sem sobrescrever diretórios já rastreados no HEAD
    if not (clone_dir / "projects" / "kw-07").exists():
        shutil.copytree(
            root / "projects" / "kw-07",
            clone_dir / "projects" / "kw-07",
            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".venv"),
        )
    if not (clone_dir / "evaluations" / "kw-07").exists():
        shutil.copytree(root / "evaluations" / "kw-07", clone_dir / "evaluations" / "kw-07")
    if (clone_dir / "data" / "kw-07").exists():
        shutil.rmtree(clone_dir / "data" / "kw-07")

    # Prepara .venv symlinks locais e os 18 CSVs INMET (simulando ambiente pós-sync + pós-reidratação)
    kw04_venv = clone_dir / "projects" / "kw-04" / ".venv"
    kw05_venv = clone_dir / "projects" / "kw-05" / ".venv"
    if not kw04_venv.exists():
        kw04_venv.symlink_to(root / "projects" / "kw-04" / ".venv")
    if not kw05_venv.exists():
        kw05_venv.symlink_to(root / "projects" / "kw-05" / ".venv")
    for csv_path in sorted((root / "data" / "kw-04" / "raw").glob("inmet_A20*.csv")):
        shutil.copy2(csv_path, clone_dir / "data" / "kw-04" / "raw" / csv_path.name)

    assert not (clone_dir / "data" / "kw-07").exists()

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = str(clone_dir / "projects" / "kw-07")
    py = str(clone_dir / "projects" / "kw-05" / ".venv" / "bin" / "python")

    p_status = subprocess.run(
        [py, "-m", "iara_hub", "status", "--json"],
        cwd=clone_dir,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    st_json = json.loads(p_status.stdout)
    assert st_json["preflight_ok"] is True
    assert st_json["latest_run_status"] == "NAO_EXECUTADO"

    p_verify = subprocess.run(
        [py, "-m", "iara_hub", "verify", "--json"],
        cwd=clone_dir,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    vf_json = json.loads(p_verify.stdout)
    assert vf_json["ok"] is True
    assert vf_json["gold_verification"]["ok"] is True

    p_run = subprocess.run(
        [py, "-m", "iara_hub", "run", "--json"],
        cwd=clone_dir,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    run_json = json.loads(p_run.stdout)
    assert run_json["overall_status"] == "PASSED"
    assert [s["stage"] for s in run_json["stages"]] == list(cfg.stages)
    assert all(s["status"] == "PASSED" for s in run_json["stages"])
    assert (clone_dir / "data" / "kw-07" / "latest_run_manifest.json").is_file()
    assert (clone_dir / "data" / "kw-07" / "operational_dashboard.html").is_file()
