#!/usr/bin/env python3
"""Bloco B1 (KW-08): Inventario inicial auditado dos dados ja existentes no repositorio."""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
OUT_PATH = ROOT / "sources" / "kw-08" / "baseline-data-inventory.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _index_logs() -> dict[str, dict[str, Any]]:
    by_path: dict[str, dict[str, Any]] = {}
    for rel in ("sources/kw-04/ingestion-log.json", "sources/kw-05/ingestion-log.json"):
        p = ROOT / rel
        if not p.is_file():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for entry in data.get("entries", []):
            out = entry.get("output_file") or entry.get("output")
            if isinstance(out, str):
                by_path[out] = entry
    return by_path


def _infer_meta(rel: str, log_entry: dict[str, Any] | None) -> dict[str, str]:
    agency = (log_entry or {}).get("agency")
    if rel.startswith("data/kw-04/raw/ibge_") or rel.startswith("data/kw-05/raw/ibge_"):
        return {
            "fonte_dataset": agency or "IBGE (SIDRA / Localidades)",
            "periodo_disponivel": "2022 (Censo) ou 2017-2026 excl. 2022-2023 (SIDRA 6579)",
            "municipios_cobertos": "8 RMB",
            "granularidade": "Municipal anual / censitaria",
            "versao_ref": "SIDRA API v3",
            "limitacoes": "SIDRA 6579 omite 2022/2023; Censo 2022 revisa tendencia populacional.",
        }
    if rel.startswith("data/kw-04/raw/datasus_") or rel.startswith("data/kw-05/raw/datasus_"):
        return {
            "fonte_dataset": agency or "DATASUS SIH/TabNet (nrpa/nipa)",
            "periodo_disponivel": "2016-2026 (anual) e 2021-01..2026-06 (mensal Belem)",
            "municipios_cobertos": "8 RMB (anual) / Belem (mensal)",
            "granularidade": "Agregado TabNet A00-A09",
            "versao_ref": "TabNet agregados (sem microdados .dbc)",
            "limitacoes": "Sem DIAGSEC, sem DT_INTER diaria, faixas etarias limitadas (<5 vs total).",
        }
    if rel.startswith("data/kw-04/raw/inmet_"):
        return {
            "fonte_dataset": agency or "INMET BDMEP / Dados Historicos",
            "periodo_disponivel": "2017-01..2025-11 (A201/A202); catalogos PA",
            "municipios_cobertos": "Belem (A201) e Castanhal (A202)",
            "granularidade": "Horaria UTC (CSVs) / Cadastro PA (JSON)",
            "versao_ref": "Dados historicos ZIP anuais INMET",
            "limitacoes": "6/8 RMB sem estacao; A202 <80% em 2021-2023; A201 sem 2025-12 e 2026.",
        }
    if "sinisa" in rel or "snis" in rel:
        return {
            "fonte_dataset": agency or "MCID / SNSA (SNIS / SINISA)",
            "periodo_disponivel": "SNIS 2017-2022; SINISA 2023; PDFs 2024 v2",
            "municipios_cobertos": "8 RMB (parcial fora COSANPA)",
            "granularidade": "Municipal anual",
            "versao_ref": "SNIS AE / SINISA Ref 2023",
            "limitacoes": "Sem dados tabulares SINISA 2024 na KW-05; ruptura conceitual IN056->IES0001.",
        }
    if "ans_" in rel:
        return {
            "fonte_dataset": agency or "ANS TabNet (tabnet_tx.def)",
            "periodo_disponivel": "dez/2017 - dez/2025",
            "municipios_cobertos": "8 RMB",
            "granularidade": "Municipal anual (dezembro)",
            "versao_ref": "TabNet ANS",
            "limitacoes": "Sem competencia 2026; taxa agregada por municipio.",
        }
    return {
        "fonte_dataset": agency or "Sonda / Referencia tecnica interna",
        "periodo_disponivel": "Snapshot pontual",
        "municipios_cobertos": "8 RMB",
        "granularidade": "Metadados JSON",
        "versao_ref": "KW-04/KW-05",
        "limitacoes": "Artefato tecnico de auditoria.",
    }


def main() -> None:
    logs = _index_logs()
    catalog: list[dict[str, Any]] = []

    for mission, man_rel in (
        ("KW-04", "sources/kw-04/metadata-manifest.json"),
        ("KW-05", "sources/kw-05/metadata-manifest.json"),
    ):
        man = json.loads((ROOT / man_rel).read_text(encoding="utf-8"))
        for entry in man["files"]:
            rel = str(entry["path"])
            fp = ROOT / rel
            exists = fp.is_file()
            actual_sha = sha256_file(fp) if exists else None
            actual_bytes = fp.stat().st_size if exists else None
            log_e = logs.get(rel)
            meta = _infer_meta(rel, log_e)
            catalog.append(
                {
                    "missao": mission,
                    "path": rel,
                    "exists": exists,
                    "sha256_manifest": entry["sha256"],
                    "sha256_actual": actual_sha,
                    "sha256_match": actual_sha == entry["sha256"] if exists else False,
                    "bytes": actual_bytes,
                    "formato": fp.suffix.lstrip(".").lower() or "desconhecido",
                    "git_tracked": bool(entry.get("git_tracked", True)),
                    "collected_at": (log_e or {}).get("timestamp", man.get("generated_at")),
                    "source_url": (log_e or {}).get("url"),
                    "fonte_dataset": meta["fonte_dataset"],
                    "periodo_disponivel": meta["periodo_disponivel"],
                    "municipios_cobertos": meta["municipios_cobertos"],
                    "granularidade": meta["granularidade"],
                    "versao_ref": meta["versao_ref"],
                    "limitacoes": meta["limitacoes"],
                }
            )

    processed_summary = []
    for rel in (
        "data/kw-05/processed/iara_gold_panel_rmb_8x9.csv",
        "data/kw-05/processed/iara_gold_panel_rmb_7x9_pre2023.csv",
        "data/kw-05/processed/belem_monthly_modeling_series.csv",
        "data/kw-05/processed/baseline_results_summary.json",
    ):
        fp = ROOT / rel
        rows_count = None
        if fp.suffix == ".csv":
            with fp.open("r", encoding="utf-8", newline="") as f:
                rows_count = sum(1 for _ in csv.reader(f)) - 1
        processed_summary.append(
            {
                "path": rel,
                "sha256": sha256_file(fp),
                "bytes": fp.stat().st_size,
                "rows": rows_count,
            }
        )

    payload = {
        "mission": "KW-08",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "existing_manifest_files_count": len(catalog),
        "existing_manifest_total_bytes": sum(x["bytes"] or 0 for x in catalog),
        "all_hashes_verified": all(x["sha256_match"] for x in catalog),
        "identified_gaps_for_kw08": [
            "IBGE: baixar planilhas oficiais 2024, 2025 e 2026 do FTP para auditar revisoes e integracoes (sem substituir Censo 2022 nem interpolar 2023).",
            "SINISA: adquirir resultados 2025 (ano-base 2024) de Agua, Esgoto e Gestao Municipal + tabela oficial De-Para SNIS-SINISA (ACERTAR).",
            "DATASUS/SIH: adquirir arquivos .dbc AIH Reduzida (RDPA) para 2025-01..2026-09 com DIAG_PRINC, DIAGSEC, DT_INTER, MUNIC_RES e MUNIC_MOV.",
            "INMET: verificar atualizacao de 2025 (dez/2025), extrair A201/A202 de 2026 e avaliar estacoes adicionais do PA por distancia Haversine.",
            "ANA HydroWeb: inventariar disponibilidade de series fluviometricas/pluviometricas/qualidade da agua para a RMB.",
        ],
        "gold_processed_baseline": processed_summary,
        "raw_and_probe_inventory": catalog,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"B1_INVENTORY_OK: files={len(catalog)}, verified={payload['all_hashes_verified']}, bytes={payload['existing_manifest_total_bytes']}")


if __name__ == "__main__":
    main()
