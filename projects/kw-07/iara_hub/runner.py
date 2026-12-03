"""Orquestrador determinístico com preservação histórica e recuperação segura (KW-07)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import PipelineConfig, sanitize_obj, sanitize_text
from .report import build_operational_dashboard
from .verify import run_preflight, sha256_file, verify_gold_and_guards


class OfflinePolicyViolation(RuntimeError):
    """Lançada quando uma etapa de rede é solicitada em modo offline."""


def _parse_pytest_counts(output: str) -> dict[str, int]:
    passed = sum(int(m) for m in re.findall(r"(\d+)\s+passed", output))
    skipped = sum(int(m) for m in re.findall(r"(\d+)\s+skipped", output))
    failed = sum(int(m) for m in re.findall(r"(\d+)\s+failed", output))
    return {"passed": passed, "skipped": skipped, "failed": failed}


def _snapshot_files(paths: list[Path]) -> dict[Path, bytes]:
    return {p: p.read_bytes() for p in paths if p.is_file()}


def _atomic_write_bytes(path: Path, content: bytes) -> None:
    """Grava arquivo via temporário no mesmo diretório seguido de `os.replace`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.{os.getpid()}.tmp"
    try:
        tmp_path.write_bytes(content)
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def _atomic_write_text(path: Path, text: str) -> None:
    """Grava texto UTF-8 LF de forma atômica por arquivo via `os.replace`."""
    _atomic_write_bytes(path, text.encode("utf-8"))


def _restore_snapshot(snapshot: dict[Path, bytes]) -> None:
    """Restaura snapshots mantidos em memória (best-effort; não crash-safe para SIGKILL)."""
    for path, content in snapshot.items():
        _atomic_write_bytes(path, content)


class PipelineOrchestrator:
    """Executa estágios do IARA Data Hub com logs estruturados e proteção contra falhas."""

    def __init__(self, cfg: PipelineConfig) -> None:
        self.cfg = cfg

    def _run_subprocess(
        self,
        cmd: list[str],
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            cmd,
            cwd=self.cfg.root,
            env=env,
            capture_output=True,
            text=True,
            timeout=self.cfg.timeout_seconds,
            check=False,
        )

    def _select_stages(
        self,
        stages: list[str] | None,
        from_stage: str | None,
        skip_evals: bool,
    ) -> list[str]:
        ordered = list(self.cfg.stages)
        if stages:
            unknown = [s for s in stages if s not in ordered]
            if unknown:
                raise ValueError(f"Estagios desconhecidos: {unknown}")
            selected = [s for s in ordered if s in stages]
        elif from_stage:
            if from_stage not in ordered:
                raise ValueError(f"Estagio inicial desconhecido: {from_stage}")
            selected = ordered[ordered.index(from_stage) :]
        else:
            selected = ordered
        if skip_evals:
            selected = [s for s in selected if s != "evals"]
        return selected

    def run(
        self,
        stages: list[str] | None = None,
        from_stage: str | None = None,
        dry_run: bool = False,
        offline: bool | None = None,
        rehydrate_inmet: bool = False,
        simulate_clean_clone: bool = False,
        preserve_historical: bool | None = None,
        skip_evals: bool = False,
        continue_on_error: bool = False,
        output_dir: Path | None = None,
    ) -> dict[str, Any]:
        """Executa o pipeline completo ou parcial retornando manifesto sanitizado."""
        is_offline = self.cfg.default_offline if offline is None else offline
        preserve = self.cfg.preserve_historical_outputs if preserve_historical is None else preserve_historical
        out_dir = (output_dir or self.cfg.path("operational_output_dir")).resolve()

        if rehydrate_inmet and is_offline:
            raise OfflinePolicyViolation(
                "Politica offline ativa: --rehydrate-inmet exige --allow-network explicitamente."
            )

        selected = self._select_stages(stages=stages, from_stage=from_stage, skip_evals=skip_evals)
        started_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        stage_records: list[dict[str, Any]] = []
        overall_ok = True
        latest_preflight: dict[str, Any] | None = None

        if dry_run:
            preflight = run_preflight(self.cfg)
            for st in selected:
                stage_records.append(
                    {
                        "stage": st,
                        "status": "DRY_RUN",
                        "duration_seconds": 0.0,
                        "summary": f"Execucao simulada sem escrita (offline={is_offline}, preserve={preserve})",
                    }
                )
            return sanitize_obj(
                {
                    "pipeline": self.cfg.name,
                    "version": self.cfg.version,
                    "started_at": started_at,
                    "finished_at": started_at,
                    "dry_run": True,
                    "offline": is_offline,
                    "preserve_historical": preserve,
                    "overall_status": "DRY_RUN_READY" if preflight["ok"] else "DRY_RUN_BLOCKED",
                    "preflight_ok": preflight["ok"],
                    "stages": stage_records,
                },
                self.cfg.root,
            )

        if rehydrate_inmet:
            t0 = time.monotonic()
            proc = self._run_subprocess(
                [str(self.cfg.kw04_python), str(self.cfg.path("collect_kw04_script")), "--rehydrate-inmet"]
            )
            ok_rehyd = proc.returncode == 0
            stage_records.append(
                {
                    "stage": "rehydrate_inmet",
                    "status": "PASSED" if ok_rehyd else "FAILED",
                    "duration_seconds": round(time.monotonic() - t0, 3),
                    "summary": sanitize_text((proc.stdout or proc.stderr).strip()[:240], self.cfg.root),
                }
            )
            if not ok_rehyd:
                overall_ok = False
                if not continue_on_error:
                    selected = []

        for st in selected:
            t0 = time.monotonic()
            rec: dict[str, Any] = {"stage": st}

            if st == "preflight":
                latest_preflight = run_preflight(self.cfg)
                ok = bool(latest_preflight["ok"])
                rec["status"] = "PASSED" if ok else "FAILED"
                rec["summary"] = (
                    f"inmet={latest_preflight['inmet_mode']} "
                    f"({latest_preflight['inmet_present']}/{latest_preflight['inmet_expected']}); "
                    f"kw04_tracked={latest_preflight['kw04_manifest']['tracked_verified']}; "
                    f"kw05_tracked={latest_preflight['kw05_manifest']['tracked_verified']}"
                )
            elif st == "diagnostics_kw04":
                derived_files = sorted(self.cfg.path("kw04_derived_dir").glob("*"))
                snap = _snapshot_files(derived_files)
                stage_completed_ok = False
                try:
                    cmd = [str(self.cfg.kw04_python), str(self.cfg.path("diagnostics_kw04_script"))]
                    if simulate_clean_clone or (latest_preflight and latest_preflight["inmet_mode"] == "clean_clone"):
                        cmd.append("--skip-missing-inmet")
                    proc = self._run_subprocess(cmd)
                    if proc.returncode != 0:
                        ok = False
                        rec["status"] = "FAILED"
                        rec["summary"] = sanitize_text((proc.stderr or proc.stdout).strip()[:240], self.cfg.root)
                    else:
                        same_bytes = all(p.is_file() and p.read_bytes() == b for p, b in snap.items())
                        ok = True
                        stage_completed_ok = True
                        rec["status"] = "PASSED"
                        rec["summary"] = f"run_diagnostics executado (bytes_identicos={same_bytes}, arquivos={len(snap)})"
                finally:
                    if snap and (preserve or not stage_completed_ok):
                        _restore_snapshot(snap)
            elif st == "gold_panel_kw05":
                if simulate_clean_clone or (latest_preflight and latest_preflight["inmet_mode"] == "clean_clone"):
                    ok = True
                    rec["status"] = "SKIPPED"
                    rec["summary"] = "Clone limpo sem 18 CSVs INMET; reconstrucao Gold exige INMET hidratado"
                else:
                    gold_paths = [self.cfg.path("gold_8x9"), self.cfg.path("gold_7x9"), self.cfg.path("belem_monthly")]
                    gold_snap = _snapshot_files(gold_paths)
                    pre_hashes = {p.name: sha256_file(p) for p in gold_paths if p.is_file()}
                    stage_completed_ok = False
                    try:
                        proc = self._run_subprocess([str(self.cfg.kw05_python), str(self.cfg.path("build_gold_script"))])
                        if proc.returncode != 0:
                            ok = False
                            rec["status"] = "FAILED"
                            rec["summary"] = sanitize_text((proc.stderr or proc.stdout).strip()[:240], self.cfg.root)
                        else:
                            gold_check = verify_gold_and_guards(self.cfg)
                            ok = bool(gold_check["ok"]) and (
                                not pre_hashes or pre_hashes == gold_check["hashes_observed"]
                            )
                            stage_completed_ok = ok
                            rec["status"] = "PASSED" if ok else "FAILED"
                            rec["summary"] = f"Gold reconstruido (deterministico={ok}, linhas={gold_check['row_counts']})"
                    finally:
                        if gold_snap and (preserve or not stage_completed_ok):
                            _restore_snapshot(gold_snap)
            elif st == "baselines_kw05":
                bsum_path = self.cfg.path("baseline_summary")
                snap_bytes = bsum_path.read_bytes() if bsum_path.is_file() else None
                stage_completed_ok = False
                try:
                    proc = self._run_subprocess([str(self.cfg.kw05_python), str(self.cfg.path("baselines_kw05_script"))])
                    if proc.returncode != 0:
                        ok = False
                        rec["status"] = "FAILED"
                        rec["summary"] = sanitize_text((proc.stderr or proc.stdout).strip()[:240], self.cfg.root)
                    else:
                        metrics_match = True
                        if snap_bytes is not None and bsum_path.is_file():
                            old_obj = json.loads(snap_bytes.decode("utf-8"))
                            new_obj = json.loads(bsum_path.read_text(encoding="utf-8"))
                            old_obj.pop("generated_at", None)
                            new_obj.pop("generated_at", None)
                            metrics_match = old_obj == new_obj
                        ok = metrics_match
                        stage_completed_ok = ok
                        rec["status"] = "PASSED" if ok else "FAILED"
                        rec["summary"] = f"Baselines executados (metricas_identicas={metrics_match}, restaurado={preserve})"
                finally:
                    if snap_bytes is not None and (preserve or not stage_completed_ok):
                        _atomic_write_bytes(bsum_path, snap_bytes)
            elif st == "evals":
                extra_env = {"KW04_SIMULATE_CLEAN_CLONE": "1"} if simulate_clean_clone else None
                p4 = self._run_subprocess(
                    [str(self.cfg.kw05_python), "-m", "pytest", "-p", "no:cacheprovider", str(self.cfg.path("test_kw04_path"))],
                    extra_env=extra_env,
                )
                p5 = self._run_subprocess(
                    [str(self.cfg.kw05_python), "-m", "pytest", "-p", "no:cacheprovider", str(self.cfg.path("test_kw05_path"))]
                )
                c4 = _parse_pytest_counts(p4.stdout)
                c5 = _parse_pytest_counts(p5.stdout)
                ok = p4.returncode == 0 and p5.returncode == 0
                rec["status"] = "PASSED" if ok else "FAILED"
                rec["summary"] = (
                    f"KW-04: {c4['passed']} passed, {c4['failed']} failed, {c4['skipped']} skipped; "
                    f"KW-05: {c5['passed']} passed, {c5['failed']} failed"
                )
            elif st == "publish_artifacts":
                out_dir.mkdir(parents=True, exist_ok=True)
                gold_now = verify_gold_and_guards(self.cfg)
                finished_now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
                manifest_payload = sanitize_obj(
                    {
                        "pipeline": self.cfg.name,
                        "version": self.cfg.version,
                        "started_at": started_at,
                        "finished_at": finished_now,
                        "dry_run": False,
                        "offline": is_offline,
                        "simulate_clean_clone": simulate_clean_clone,
                        "preserve_historical": preserve,
                        "overall_status": "PASSED" if overall_ok else "FAILED",
                        "stages": stage_records + [
                            {
                                "stage": "publish_artifacts",
                                "status": "PASSED",
                                "duration_seconds": round(time.monotonic() - t0, 3),
                                "summary": f"Manifesto e painel HTML gerados em {out_dir.relative_to(self.cfg.root) if out_dir.is_relative_to(self.cfg.root) else '<external-out>'}",
                            }
                        ],
                        "gold_verification": gold_now,
                    },
                    self.cfg.root,
                )
                manifest_path = out_dir / "latest_run_manifest.json"
                html_path = out_dir / "operational_dashboard.html"
                _atomic_write_text(
                    manifest_path,
                    json.dumps(manifest_payload, indent=2, ensure_ascii=False) + "\n",
                )
                build_operational_dashboard(self.cfg, manifest_payload, html_path)
                ok = manifest_path.is_file() and html_path.is_file()
                rec["status"] = "PASSED" if ok else "FAILED"
                rec["summary"] = "Manifesto latest_run_manifest.json e painel operational_dashboard.html gerados"
            else:
                ok = False
                rec["status"] = "FAILED"
                rec["summary"] = f"Estagio nao suportado: {st}"

            rec["duration_seconds"] = round(time.monotonic() - t0, 3)
            stage_records.append(rec)
            if not ok:
                overall_ok = False
                if not continue_on_error:
                    break

        finished_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        return sanitize_obj(
            {
                "pipeline": self.cfg.name,
                "version": self.cfg.version,
                "started_at": started_at,
                "finished_at": finished_at,
                "dry_run": False,
                "offline": is_offline,
                "simulate_clean_clone": simulate_clean_clone,
                "preserve_historical": preserve,
                "overall_status": "PASSED" if overall_ok else "FAILED",
                "stages": stage_records,
            },
            self.cfg.root,
        )
