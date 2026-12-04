"""Portao SDC automatizado em quatro barreiras (fail-closed) — PD-05 Bloco B."""

from __future__ import annotations

import csv
import getpass
import hashlib
import json
import re
import socket
from pathlib import Path
from typing import Any

from .contracts import validate_bundle_contracts

K_MIN_DEFAULT = 5

DEFAULT_ALLOWLIST_FILES = {
    "overview.json",
    "territorial.json",
    "health.json",
    "sanitation.json",
    "climate.json",
    "laboratory.json",
    "quality.json",
    "evidence.json",
    "rmb-8mun.topojson",
    "public-manifest.json",
    "sdc-gate-report.json",
}

OPTION_C_BLOCKLIST_NAMES = {
    "sih_rd_pa_rmb_a00_a09_2025_2026.csv",
    "kw08_1_sih_2024_in_2025_lag.csv",
    "kw08_4_sih_rd_excluded_177_nonresidents.csv",
    "kw08_3_sih_epi_characterization.csv",
    "kw08_3_sih_cid10_subgroups.csv",
    "kw08_4_epi_audit_check.csv",
    "fig09_sih_epi_profile_cid10_age_sex.svg",
    "kw08_1_exploratory_stats.json",
    "kw08_3_strategy_summary.json",
    "kw08_4_validation_summary.json",
    "kw08_4_sih_rd_reconciliation_bridge.csv",
}

FORBIDDEN_INDIVIDUAL_COLUMNS = {"n_aih", "cpf", "cns", "nome_pac", "dt_nasc"}
FORBIDDEN_PAIR_COLUMNS = ("dt_inter", "dt_saida")

CLINICAL_COUNT_KEYS = {
    "n_aihs",
    "obitos_n",
    "count",
    "contagem",
    "cases",
    "casos",
    "eletivo_n",
    "urgencia_n",
    "marituba_n",
    "ananindeua_n",
}

SMALL_CELL_TEXT_PATTERNS = (
    re.compile(r"99[.,]57"),
    re.compile(r"mov_fora_rmb\s*="),
    re.compile(r"Ananindeua\s*\(`?4`?\)"),
)

OPTION_C_TEXT_PATTERNS = (
    re.compile(r"sih_rd_pa_rmb_a00_a09_2025_2026\.csv", re.I),
    re.compile(r"kw08_4_sih_rd_excluded_177_nonresidents\.csv", re.I),
    re.compile(r"kw08_1_sih_2024_in_2025_lag\.csv", re.I),
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _privacy_regexes() -> list[re.Pattern[str]]:
    os_user = getpass.getuser()
    host = socket.gethostname()
    pats = [
        r"/" + r"(?:home|Users)/",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        r"BEGIN (?:RSA |OPENSSH |EC |PGP )?PRIVATE KEY",
        r"gh" + r"p_",
        r"AI" + r"za",
    ]
    if len(os_user) >= 3:
        pats.append(rf"\b{re.escape(os_user)}\b")
    if len(host) >= 3:
        pats.append(rf"\b{re.escape(host)}\b")
    return [re.compile(p, re.I) for p in pats]


def _check_primary_and_complementary_json(obj: Any, k_min: int, file_label: str, path_prefix: str = "$") -> tuple[list[str], list[str]]:
    b1_errors: list[str] = []
    b2_errors: list[str] = []
    b3_errors: list[str] = []

    if isinstance(obj, dict):
        # Barreira 1: celulas clinicas nomeadas com 1 <= v < k_min
        for k, v in obj.items():
            kl = str(k).lower()
            if kl in CLINICAL_COUNT_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool):
                iv = int(round(float(v)))
                if 0 < iv < k_min:
                    b1_errors.append(f"{file_label}:{path_prefix}.{k} expoe contagem clinica < {k_min}")

        # Barreira 2: bloco explicito de subtotais / celulas irmaas (complementary check)
        if isinstance(obj.get("cells"), dict) and isinstance(obj.get("total"), (int, float)):
            total = int(round(float(obj["total"])))
            cells = obj["cells"]
            suppressed = [ck for ck, cv in cells.items() if cv is None or str(cv).upper().startswith("SUPRIMIDO")]
            known_vals = [int(round(float(cv))) for cv in cells.values() if isinstance(cv, (int, float)) and not isinstance(cv, bool)]
            for kv in known_vals:
                if 0 < kv < k_min:
                    b1_errors.append(f"{file_label}:{path_prefix}.cells contem celula primaria < {k_min}")
            if len(suppressed) == 1:
                remainder = total - sum(known_vals)
                if 0 < remainder < k_min:
                    b2_errors.append(
                        f"{file_label}:{path_prefix} supressao complementar insuficiente (unico suprimido recuperavel < {k_min})"
                    )

        # Barreira 3: reconstrucao cruzada percentual * denominador
        denom = None
        for dk in ("denominator", "denominador", "n_total", "n_aihs_res_rmb", "total"):
            dv = obj.get(dk)
            if isinstance(dv, (int, float)) and not isinstance(dv, bool) and int(dv) > 0:
                denom = int(dv)
                break
        if denom is not None:
            for pk, pv in obj.items():
                pkl = str(pk).lower()
                if (pkl.startswith("pct_") or pkl.endswith("_pct") or "percent" in pkl) and isinstance(pv, (int, float)) and not isinstance(pv, bool):
                    rec = round(denom * float(pv) / 100.0)
                    comp = denom - rec
                    if (0 < rec < k_min) or (0 < comp < k_min):
                        b3_errors.append(
                            f"{file_label}:{path_prefix}.{pk} sobre denominador {denom} permite reconstrucao < {k_min}"
                        )

        for k, v in obj.items():
            e1, e2_and_3 = _check_primary_and_complementary_json(v, k_min, file_label, f"{path_prefix}.{k}")
            b1_errors.extend(e1)
            for item in e2_and_3:
                if "complementar" in item:
                    b2_errors.append(item)
                else:
                    b3_errors.append(item)

    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            e1, e2_and_3 = _check_primary_and_complementary_json(item, k_min, file_label, f"{path_prefix}[{idx}]")
            b1_errors.extend(e1)
            for err in e2_and_3:
                if "complementar" in err:
                    b2_errors.append(err)
                else:
                    b3_errors.append(err)

    return b1_errors, b2_errors + b3_errors


def _inspect_csv_file(path: Path, rel: str, k_min: int) -> tuple[list[str], list[str], list[str], list[str]]:
    b1: list[str] = []
    b2: list[str] = []
    b3: list[str] = []
    b4: list[str] = []

    with path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return b1, b2, b3, b4

    hdr_l = {str(c).lower() for c in rows[0].keys() if c is not None}
    for col in FORBIDDEN_INDIVIDUAL_COLUMNS:
        if col in hdr_l:
            b4.append(f"{rel}: contem coluna identificadora proibida '{col}'")
    if set(FORBIDDEN_PAIR_COLUMNS).issubset(hdr_l):
        b4.append(f"{rel}: contem par de datas individuais proibido {FORBIDDEN_PAIR_COLUMNS}")

    # Se houver coluna clinica conhecida e coluna pct + denom
    for idx, row in enumerate(rows, 1):
        for ck in CLINICAL_COUNT_KEYS:
            if ck in hdr_l:
                raw_v = next((v for k, v in row.items() if k and k.lower() == ck), "")
                if str(raw_v).strip() not in ("", "None", "null"):
                    try:
                        iv = int(round(float(raw_v)))
                        if 0 < iv < k_min:
                            b1.append(f"{rel}:linha {idx} coluna '{ck}' expoe contagem < {k_min}")
                    except ValueError:
                        pass
        # Cruzamento percentual x n_aihs/total dentro da mesma linha CSV
        denom = None
        for dk in ("n_aihs", "n_aihs_total", "total"):
            raw_d = next((v for k, v in row.items() if k and k.lower() == dk), "")
            if str(raw_d).strip().isdigit() and int(raw_d) > 0:
                denom = int(raw_d)
                break
        if denom is not None:
            for k, v in row.items():
                if not k:
                    continue
                kl = k.lower()
                if (kl.startswith("pct_") or kl.endswith("_pct")) and str(v).strip() not in ("", "None", "null"):
                    try:
                        pv = float(v)
                        rec = round(denom * pv / 100.0)
                        comp = denom - rec
                        if (0 < rec < k_min) or (0 < comp < k_min):
                            b3.append(f"{rel}:linha {idx} coluna '{k}' permite reconstrucao < {k_min}")
                    except ValueError:
                        pass
    return b1, b2, b3, b4


def run_sdc_gate(
    candidate_dir: Path,
    *,
    allowlist: set[str] | None = None,
    schemas_dir: Path | None = None,
    k_min: int = K_MIN_DEFAULT,
    require_contracts: bool = True,
) -> dict[str, Any]:
    """Executa Portao SDC em 4 barreiras de forma fail-closed."""
    if not candidate_dir.is_dir():
        return {
            "status": "BLOCKED",
            "k_min_threshold": k_min,
            "guarantee_disclaimer": "k >= 5 e requisito minimo operacional, nao garantia absoluta de anonimizacao.",
            "barriers": {
                "B1_primary_suppression": {"passed": False, "issues": ["Diretorio candidato ausente"]},
                "B2_complementary_suppression": {"passed": False, "issues": []},
                "B3_cross_reconstruction": {"passed": False, "issues": []},
                "B4_residual_allowlist_schema_privacy": {"passed": False, "issues": []},
            },
            "inspected_files": [],
        }

    effective_allowlist = allowlist if allowlist is not None else DEFAULT_ALLOWLIST_FILES
    b1_issues: list[str] = []
    b2_issues: list[str] = []
    b3_issues: list[str] = []
    b4_issues: list[str] = []
    inspected: list[dict[str, Any]] = []
    priv_patterns = _privacy_regexes()

    all_files = sorted(p for p in candidate_dir.rglob("*") if p.is_file())
    if not all_files:
        b4_issues.append("Nenhum artefato encontrado no diretorio candidato (fail-closed)")

    for fp in all_files:
        rel = fp.relative_to(candidate_dir).as_posix()
        name = fp.name
        ext = fp.suffix.lower()

        if ext == ".dbc" or name in OPTION_C_BLOCKLIST_NAMES or name.startswith(("inmet_A201_", "inmet_A202_")):
            b4_issues.append(f"{rel}: arquivo restrito Option C presente na arvore de publicacao")
            continue

        if rel not in effective_allowlist:
            b4_issues.append(f"{rel}: arquivo nao autorizado fora da allowlist de publicacao")
            continue

        raw = fp.read_bytes()
        inspected.append({"path": rel, "bytes": len(raw), "sha256": _sha256_file(fp)})

        if ext in (".json", ".topojson", ".csv", ".svg", ".md", ".txt"):
            try:
                txt = raw.decode("utf-8")
            except UnicodeDecodeError:
                b4_issues.append(f"{rel}: codificacao nao UTF-8")
                continue

            for pat in priv_patterns:
                if pat.search(txt):
                    b4_issues.append(f"{rel}: padrao de dado pessoal/caminho sensivel detectado ({pat.pattern})")

            for op_pat in OPTION_C_TEXT_PATTERNS:
                if op_pat.search(txt):
                    b4_issues.append(f"{rel}: referencia nominal a arquivo local Option C detectada ({op_pat.pattern})")

            for sp in SMALL_CELL_TEXT_PATTERNS:
                if sp.search(txt):
                    b3_issues.append(f"{rel}: vetor conhecido de exposicao <5 detectado ({sp.pattern})")

            if ext == ".csv":
                c1, c2, c3, c4 = _inspect_csv_file(fp, rel, k_min)
                b1_issues.extend(c1)
                b2_issues.extend(c2)
                b3_issues.extend(c3)
                b4_issues.extend(c4)
            elif ext in (".json", ".topojson"):
                try:
                    parsed = json.loads(txt)
                except json.JSONDecodeError as exc:
                    b4_issues.append(f"{rel}: JSON invalido ({exc})")
                    continue
                e1, e23 = _check_primary_and_complementary_json(parsed, k_min, rel)
                b1_issues.extend(e1)
                for err in e23:
                    if "complementar" in err:
                        b2_issues.append(err)
                    else:
                        b3_issues.append(err)

    if require_contracts:
        contract_errors = validate_bundle_contracts(candidate_dir, schemas_dir=schemas_dir)
        b4_issues.extend(contract_errors)

    b1_ok = len(b1_issues) == 0
    b2_ok = len(b2_issues) == 0
    b3_ok = len(b3_issues) == 0
    b4_ok = len(b4_issues) == 0
    approved = b1_ok and b2_ok and b3_ok and b4_ok

    return {
        "status": "APPROVED" if approved else "BLOCKED",
        "k_min_threshold": k_min,
        "guarantee_disclaimer": (
            "k >= 5 atua como requisito minimo de divulgacao segura e NAO como garantia absoluta "
            "de anonimizacao; exige supressao complementar, auditoria cruzada e revisao residual."
        ),
        "inspected_files_count": len(inspected),
        "inspected_files": inspected,
        "barriers": {
            "B1_primary_suppression": {"passed": b1_ok, "issues_count": len(b1_issues), "issues": b1_issues},
            "B2_complementary_suppression": {"passed": b2_ok, "issues_count": len(b2_issues), "issues": b2_issues},
            "B3_cross_reconstruction": {"passed": b3_ok, "issues_count": len(b3_issues), "issues": b3_issues},
            "B4_residual_allowlist_schema_privacy": {"passed": b4_ok, "issues_count": len(b4_issues), "issues": b4_issues},
        },
    }
