"""Consolidacao de proveniencia KW-08: metadata-manifest.json e ingestion-log.json."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
SRC08 = ROOT / "sources/kw-08"

LOCAL_ONLY_EXCLUSIONS: dict[str, tuple[str, str]] = {
    "data/kw-08/interim/sih_rd_pa_rmb_a00_a09_2025_2026.csv": (
        "Option C (Hybrid - Privacidade KW-08.5): registro individual SIH-RD mantido apenas localmente; regeneravel a partir dos 21 .dbc",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/collect_datasus_sih_rd.py",
    ),
    "data/kw-08/processed/kw08_1_sih_2024_in_2025_lag.csv": (
        "Option C (Hybrid - Privacidade KW-08.5): registro individual SIH-RD mantido apenas localmente; substituido por kw08_5_sih_2024_in_2025_lag_summary_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_1_scientific_consolidation.py",
    ),
    "data/kw-08/processed/kw08_4_sih_rd_excluded_177_nonresidents.csv": (
        "Option C (Hybrid - Privacidade KW-08.5): registro individual SIH-RD mantido apenas localmente; ponte agregada preservada em kw08_5_sih_rd_reconciliation_bridge_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py",
    ),
    "data/kw-08/processed/kw08_3_sih_epi_characterization.csv": (
        "Option C (Hybrid - Controle de Divulgacao KW-08.5): detalhado com celulas <5 mantido localmente; versao segura em kw08_5_sih_epi_characterization_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_3_strategy_and_modeling.py",
    ),
    "data/kw-08/processed/kw08_3_sih_cid10_subgroups.csv": (
        "Option C (Hybrid - Controle de Divulgacao KW-08.5): detalhado com celulas <5 mantido localmente; versao segura em kw08_5_sih_cid10_subgroups_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_3_strategy_and_modeling.py",
    ),
    "data/kw-08/processed/kw08_4_epi_audit_check.csv": (
        "Option C (Hybrid - Controle de Divulgacao KW-08.5): detalhado com celulas <5 mantido localmente; versao segura em kw08_5_epi_audit_check_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py",
    ),
    "knowledge/kw-08/figures/fig09_sih_epi_profile_cid10_age_sex.svg": (
        "Option C (Hybrid - Controle de Divulgacao KW-08.5): figura com contagens <5 mantida localmente; versao segura em fig09_sih_epi_profile_cid10_age_sex_public.svg",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_3_strategy_and_modeling.py",
    ),
    "data/kw-08/processed/kw08_1_exploratory_stats.json": (
        "Option C (Hybrid - Controle Cruzado KW-08.6): contem lag_by_diag/lag_months <5 mantidos apenas localmente; versao segura em kw08_5_exploratory_stats_public.json",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_1_scientific_consolidation.py",
    ),
    "data/kw-08/processed/kw08_3_strategy_summary.json": (
        "Option C (Hybrid - Controle Cruzado KW-08.6): contem pct_urgencia=99.57 em 2026* mantido apenas localmente; versao segura em kw08_5_strategy_summary_public.json",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_3_strategy_and_modeling.py",
    ),
    "data/kw-08/processed/kw08_4_validation_summary.json": (
        "Option C (Hybrid - Controle Cruzado KW-08.6): contem Ananindeua=4 em excluded_by_mov_hospital_rmb mantido apenas localmente; versao segura em kw08_5_validation_summary_public.json",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py",
    ),
    "data/kw-08/processed/kw08_4_sih_rd_reconciliation_bridge.csv": (
        "Option C (Hybrid - Controle Cruzado KW-08.6): justificativa mensal cita mov_fora_rmb=1..3 mantido apenas localmente; versao segura em kw08_5_sih_rd_reconciliation_bridge_public.csv",
        "projects/kw-05/.venv/bin/python projects/kw-08/scripts/run_kw08_4_reconciliation_and_validation.py",
    ),
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _infer_category(rec: dict[str, Any]) -> str:
    if rec.get("category"):
        return str(rec["category"])
    path = str(rec.get("path", ""))
    method = str(rec.get("method", ""))
    if path.startswith("data/kw-08/interim/"):
        return "derived_interim_table"
    if path.startswith("data/kw-08/processed/"):
        return "processed_analytical_output"
    if path.startswith("sources/kw-08/"):
        return "script_generated_probe"
    if "transcod" in str(rec.get("transformations", "")).lower():
        return "official_extracted_transcoded"
    if "Range" in method or path.endswith(".json") or path.endswith(".csv.gz"):
        return "filtered_repackaged_catalog"
    return "official_raw_response"


def main() -> None:
    SRC08.mkdir(parents=True, exist_ok=True)
    raw_records: list[dict[str, Any]] = []
    for rec_file in ("records_ibge_sinisa.json", "records_datasus.json", "records_inmet_ana.json"):
        p = SRC08 / rec_file
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, list):
                raw_records.extend(data)

    all_entries: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    for rec in raw_records:
        rel_path = str(rec["path"])
        if rel_path in seen_paths:
            continue
        seen_paths.add(rel_path)
        fpath = ROOT / rel_path
        assert fpath.is_file(), f"Arquivo catalogado ausente: {rel_path}"
        actual_bytes = fpath.stat().st_size
        actual_sha = sha256_file(fpath)
        entry = dict(rec)
        entry["bytes"] = actual_bytes
        entry["sha256"] = actual_sha
        entry["category"] = _infer_category(entry)
        if rel_path in LOCAL_ONLY_EXCLUSIONS:
            pol, cmd = LOCAL_ONLY_EXCLUSIONS[rel_path]
            entry["git_tracked"] = False
            entry["git_exclusion_policy"] = pol
            entry["rehydration_command"] = cmd
        else:
            entry["git_tracked"] = bool(entry.get("git_tracked", True))
        all_entries.append(entry)

    # Cataloga arquivos de sonda e tabelas interim / processed produzidos em KW-08
    extra_specs: list[tuple[str, Path, str, str, str]] = [
        (
            "KW08-BASELINE-INVENTORY",
            SRC08 / "baseline-data-inventory.json",
            "script_generated_probe",
            "Inventario pre-coleta das bases KW-04 e KW-05 com verificacao SHA-256",
            "KW-08 local audit",
        ),
        (
            "KW08-ANA-PROBE",
            SRC08 / "ana_availability_probe.json",
            "script_generated_probe",
            "Sonda tecnica de disponibilidade dos endpoints publicos ANA/SNIRH",
            "ANA/SNIRH HTTP probe",
        ),
    ]
    for subdir, cat, agency_desc in (
        ("data/kw-08/interim", "derived_interim_table", "KW-08 harmonizacao/decodificacao"),
        ("data/kw-08/processed", "processed_analytical_output", "KW-08 integracao analitica IARA v2 e KW-08.1"),
        ("knowledge/kw-08/figures", "exploratory_svg_figure", "KW-08.1 graficos exploratorios SVG"),
    ):
        dpath = ROOT / subdir
        if dpath.is_dir():
            for fp in sorted(dpath.iterdir()):
                if fp.is_file():
                    sid = f"KW08-{fp.stem.upper().replace('_', '-')}"
                    extra_specs.append((sid, fp, cat, f"Artefato gerado na KW-08 ({fp.name})", agency_desc))

    for sid, fp, cat, desc, agency in extra_specs:
        if not fp.is_file():
            continue
        rel_path = str(fp.relative_to(ROOT))
        if rel_path in seen_paths:
            continue
        seen_paths.add(rel_path)
        entry: dict[str, Any] = {
            "source_id": sid,
            "agency": agency,
            "url": "local-pipeline://projects/kw-08/scripts/",
            "original_name": fp.name,
            "path": rel_path,
            "collected_at": now_iso(),
            "reference_date": "2026-12-03",
            "period": "2017-2026 (conforme arquivo)",
            "coverage": "RMB / UF PA",
            "format": fp.suffix.lstrip("."),
            "bytes": fp.stat().st_size,
            "sha256": sha256_file(fp),
            "method": "PIPELINE-DERIVED",
            "license": "Derivado de fontes publicas oficiais (IBGE, SINISA, DATASUS, INMET)",
            "transformations": desc,
            "limitations": "Dependente da completude e revisoes das fontes primarias",
            "category": cat,
            "git_tracked": rel_path not in LOCAL_ONLY_EXCLUSIONS,
        }
        if rel_path in LOCAL_ONLY_EXCLUSIONS:
            pol, cmd = LOCAL_ONLY_EXCLUSIONS[rel_path]
            entry["git_exclusion_policy"] = pol
            entry["rehydration_command"] = cmd
        all_entries.append(entry)

    all_entries.sort(key=lambda e: e["path"])
    versioned = [e for e in all_entries if e["git_tracked"] is True]
    excluded = [e for e in all_entries if e["git_tracked"] is False]

    manifest = {
        "mission": "KW-08",
        "generated_at": now_iso(),
        "versioning_policy": "Option C (Hybrid)",
        "policy_notes": (
            "Arquivos brutos pesados (.dbc DATASUS SIH-RD e CSVs horarios INMET A201/A202), "
            "CSVs individuais SIH-RD (3), detalhados com celulas <5 (4) e originais de risco cruzado (4) "
            "permanecem apenas localmente listados no .gitignore com hash SHA-256 e comando de reidratacao/regeneracao; "
            "tabelas agregadas e sumarios seguros (*_public.*), sondas e fontes compactas ficam rastreadas em Git."
        ),
        "total_cataloged_files": len(all_entries),
        "versioned_files_count": len(versioned),
        "gitignored_rehydratable_files_count": len(excluded),
        "versioned_bytes": sum(int(e["bytes"]) for e in versioned),
        "gitignored_rehydratable_bytes": sum(int(e["bytes"]) for e in excluded),
        "files": all_entries,
    }
    (SRC08 / "metadata-manifest.json").write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    ingestion_log = {
        "mission": "KW-08",
        "generated_at": now_iso(),
        "total_events": len(all_entries),
        "summary_by_category": {
            cat: sum(1 for e in all_entries if e["category"] == cat)
            for cat in sorted({e["category"] for e in all_entries})
        },
        "summary_by_method": {
            m: sum(1 for e in all_entries if e["method"] == m)
            for m in sorted({e["method"] for e in all_entries})
        },
        "events": [
            {
                "source_id": e["source_id"],
                "path": e["path"],
                "method": e["method"],
                "collected_at": e["collected_at"],
                "bytes": e["bytes"],
                "sha256": e["sha256"],
                "git_tracked": e["git_tracked"],
            }
            for e in all_entries
        ],
    }
    (SRC08 / "ingestion-log.json").write_bytes(
        (json.dumps(ingestion_log, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(
        f"MANIFEST_OK: total={len(all_entries)}, tracked={len(versioned)} ({manifest['versioned_bytes']} B), "
        f"gitignored={len(excluded)} ({manifest['gitignored_rehydratable_bytes']} B)",
        flush=True,
    )


if __name__ == "__main__":
    main()
