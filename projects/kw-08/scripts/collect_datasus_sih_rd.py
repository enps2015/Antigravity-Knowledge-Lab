"""Bloco B4 (KW-08): Aquisicao e decodificacao de microdados DATASUS SIH-RD (.dbc) UF PA (2025-2026)."""

from __future__ import annotations

import csv
import datetime as dt
import ftplib
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dbc_decoder  # noqa: E402

RAW_DATASUS = ROOT / "data/kw-08/raw/datasus_sih_rd"
INTERIM = ROOT / "data/kw-08/interim"
SRC08 = ROOT / "sources/kw-08"

FTP_HOST = "ftp.datasus.gov.br"
FTP_DADOS_DIR = "/dissemin/publicos/SIHSUS/200801_/Dados"
FTP_DOC_DIR = "/dissemin/publicos/SIHSUS/200801_/Doc"
DOC_PDF = "IT_SIHSUS_1603.pdf"

RMB_6_MAP: dict[str, tuple[str, str]] = {
    "150140": ("1501402", "Belém"),
    "150080": ("1500800", "Ananindeua"),
    "150442": ("1504422", "Marituba"),
    "150150": ("1501501", "Benevides"),
    "150635": ("1506351", "Santa Bárbara do Pará"),
    "150650": ("1506500", "Santa Izabel do Pará"),
    "150240": ("1502400", "Castanhal"),
    "150130": ("1501303", "Barcarena"),
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_a00_a09(code: str) -> bool:
    c = code.strip().upper()
    return len(c) >= 3 and c.startswith("A0") and c[2].isdigit()


def _is_lt5(idade_raw: str, cod_idade: str) -> bool:
    c = cod_idade.strip()
    if c in ("2", "3"):  # dias ou meses
        return True
    if c == "4":  # anos
        try:
            return int(idade_raw.strip()) < 5
        except ValueError:
            return False
    return False


def _load_kw05_baselines() -> tuple[dict[tuple[str, str], int], dict[tuple[str, int], dict[str, int]]]:
    """Carrega referencia TabNet KW-04/KW-05 para reconciliacao."""
    belem_monthly: dict[tuple[str, str], int] = {}
    bm_path = ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv"
    with bm_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["ano"] in ("2025", "2026") and r["sih_res_atend_a00_a09"] != "":
                belem_monthly[("150140", r["ano_mes"])] = int(float(r["sih_res_atend_a00_a09"]))

    annual_8x9: dict[tuple[str, int], dict[str, int]] = {}
    p8_path = ROOT / "data/kw-05/processed/iara_gold_panel_rmb_8x9.csv"
    with p8_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yr = int(r["ano"])
            if yr == 2025:
                annual_8x9[(r["cod_ibge_6"], yr)] = {
                    "sih_res_atend_total": int(float(r["sih_res_atend_total"])) if r["sih_res_atend_total"] else 0,
                    "sih_loc_atend_total": int(float(r["sih_loc_atend_total"])) if r["sih_loc_atend_total"] else 0,
                    "sih_res_atend_lt5": int(float(r["sih_res_atend_lt5"])) if r["sih_res_atend_lt5"] else 0,
                }
    return belem_monthly, annual_8x9


def download_datasus_files() -> tuple[Path, list[tuple[str, Path, str, str]], list[str]]:
    RAW_DATASUS.mkdir(parents=True, exist_ok=True)
    ftp = ftplib.FTP(FTP_HOST, timeout=90)
    ftp.login()

    doc_dest = RAW_DATASUS / DOC_PDF
    doc_ts = now_iso()
    if doc_dest.is_file() and doc_dest.stat().st_size > 10_000:
        doc_method = "LOCAL-CACHE"
    else:
        ftp.cwd(FTP_DOC_DIR)
        with doc_dest.open("wb") as f:
            ftp.retrbinary(f"RETR {DOC_PDF}", f.write)
        doc_method = "FTP-RETR"
    print(f"  Doc {DOC_PDF}: {doc_dest.stat().st_size} B ({doc_method})", flush=True)

    ftp.cwd(FTP_DADOS_DIR)
    names = ftp.nlst("RDPA2*.dbc")
    target_names = sorted(n for n in names if re.fullmatch(r"RDPA(25|26)(0[1-9]|1[0-2])\.dbc", n, re.IGNORECASE))
    print(f"  FTP RDPA 2025-2026 disponiveis: {len(target_names)} -> {target_names[0]}..{target_names[-1]}", flush=True)

    downloaded: list[tuple[str, Path, str, str]] = []
    for fname in target_names:
        dest = RAW_DATASUS / fname
        ts = now_iso()
        if dest.is_file() and dest.stat().st_size > 100_000:
            method = "LOCAL-CACHE"
        else:
            with dest.open("wb") as f:
                ftp.retrbinary(f"RETR {fname}", f.write)
            method = "FTP-RETR"
            print(f"  FTP {fname}: {dest.stat().st_size} B", flush=True)
        downloaded.append((fname, dest, method, ts))
    ftp.quit()
    return doc_dest, downloaded, target_names


def main() -> None:
    print("== B4: Coletando e decodificando DATASUS SIH-RD UF PA (2025-2026) ==", flush=True)
    INTERIM.mkdir(parents=True, exist_ok=True)
    SRC08.mkdir(parents=True, exist_ok=True)

    doc_dest, dbc_files, _ = download_datasus_files()
    belem_kw05_monthly, kw05_2025_annual = _load_kw05_baselines()

    records: list[dict[str, Any]] = [
        {
            "source_id": "DATASUS-SIHSUS-DOC-1603",
            "agency": "Ministerio da Saude (DATASUS)",
            "url": f"ftp://{FTP_HOST}{FTP_DOC_DIR}/{DOC_PDF}",
            "original_name": DOC_PDF,
            "path": str(doc_dest.relative_to(ROOT)),
            "collected_at": now_iso(),
            "reference_date": "2016-03-01",
            "period": "Informe Tecnico SIHSUS (layout vigente)",
            "coverage": "Nacional (documentacao oficial campos SIH-RD)",
            "format": "pdf",
            "bytes": doc_dest.stat().st_size,
            "sha256": sha256_file(doc_dest),
            "method": "FTP-RETR",
            "license": "Dados publicos oficiais SUS/DATASUS",
            "transformations": "Arquivo original preservado sem alteracao",
            "limitations": "Manual tecnico de referencia de campos",
            "git_tracked": True,
        }
    ]

    micro_rows: list[dict[str, Any]] = []
    # Contagem por (c6, ano_cmpt, mes_cmpt)
    counts: dict[tuple[str, int, int], dict[str, int]] = {}
    file_totals: dict[tuple[int, int], int] = {}

    with tempfile.TemporaryDirectory() as tmpdir:
        lib = dbc_decoder._load_explode_lib(Path(tmpdir))
        for fname, dbc_path, method, ts in dbc_files:
            m = re.match(r"RDPA(\d{2})(\d{2})\.dbc", fname, re.IGNORECASE)
            assert m is not None
            yy = 2000 + int(m.group(1))
            mm = int(m.group(2))

            fields, n_rec, it = dbc_decoder.iter_dbc_records(dbc_path, lib=lib)
            field_names = [f[0] if isinstance(f, tuple) else f for f in fields]
            sec_cols = [c for c in field_names if c == "DIAG_SECUN" or re.fullmatch(r"DIAGSEC\d+", c)]
            row_count = 0

            for c6 in RMB_6_MAP:
                counts[(c6, yy, mm)] = {
                    "aih_res_diag_princ_a00_a09": 0,
                    "aih_mov_diag_princ_a00_a09": 0,
                    "aih_res_diag_sec_a00_a09": 0,
                    "aih_res_lt5_a00_a09": 0,
                }

            for rec in it:
                row_count += 1
                m_res = rec.get("MUNIC_RES", "").strip()
                m_mov = rec.get("MUNIC_MOV", "").strip()
                in_res = m_res in RMB_6_MAP
                in_mov = m_mov in RMB_6_MAP
                if not (in_res or in_mov):
                    continue

                dp = rec.get("DIAG_PRINC", "").strip().upper()
                princ_a0 = _is_a00_a09(dp)
                sec_a0_list = [
                    rec.get(sc, "").strip().upper()
                    for sc in sec_cols
                    if _is_a00_a09(rec.get(sc, ""))
                ]
                sec_a0 = len(sec_a0_list) > 0
                if not (princ_a0 or sec_a0):
                    continue

                idade = rec.get("IDADE", "").strip()
                cod_idade = rec.get("COD_IDADE", "").strip()
                lt5 = _is_lt5(idade, cod_idade)

                if in_res and princ_a0:
                    counts[(m_res, yy, mm)]["aih_res_diag_princ_a00_a09"] += 1
                    if lt5:
                        counts[(m_res, yy, mm)]["aih_res_lt5_a00_a09"] += 1
                if in_res and sec_a0 and not princ_a0:
                    counts[(m_res, yy, mm)]["aih_res_diag_sec_a00_a09"] += 1
                if in_mov and princ_a0:
                    counts[(m_mov, yy, mm)]["aih_mov_diag_princ_a00_a09"] += 1

                micro_rows.append(
                    {
                        "arquivo_dbc": fname,
                        "ano_cmpt": rec.get("ANO_CMPT", "").strip() or str(yy),
                        "mes_cmpt": rec.get("MES_CMPT", "").strip() or f"{mm:02d}",
                        "dt_inter": rec.get("DT_INTER", "").strip(),
                        "dt_saida": rec.get("DT_SAIDA", "").strip(),
                        "munic_res_6": m_res,
                        "munic_res_nome": RMB_6_MAP[m_res][1] if in_res else "",
                        "munic_mov_6": m_mov,
                        "munic_mov_nome": RMB_6_MAP[m_mov][1] if in_mov else "",
                        "diag_princ": dp,
                        "diag_princ_a00_a09": "True" if princ_a0 else "False",
                        "diag_sec_a00_a09": "|".join(sec_a0_list),
                        "idade": idade,
                        "cod_idade": cod_idade,
                        "faixa_lt5": "True" if lt5 else "False",
                        "sexo": rec.get("SEXO", "").strip(),
                        "morte": rec.get("MORTE", "").strip(),
                        "ident": rec.get("IDENT", "").strip(),
                    }
                )

            assert row_count == n_rec, f"Contagem divergente em {fname}: {row_count} != {n_rec}"
            file_totals[(yy, mm)] = row_count
            sha = sha256_file(dbc_path)
            b_size = dbc_path.stat().st_size
            print(f"  Decodificado {fname}: {row_count} AIHs PA", flush=True)

            records.append(
                {
                    "source_id": f"DATASUS-{fname.replace('.dbc', '').upper()}",
                    "agency": "Ministerio da Saude (DATASUS/SIHSUS)",
                    "url": f"ftp://{FTP_HOST}{FTP_DADOS_DIR}/{fname}",
                    "original_name": fname,
                    "path": str(dbc_path.relative_to(ROOT)),
                    "collected_at": ts,
                    "reference_date": f"{yy:04d}-{mm:02d}-01",
                    "period": f"{yy:04d}-{mm:02d}",
                    "coverage": "Para (UF PA) - microdados AIH reduzida",
                    "format": "dbc",
                    "bytes": b_size,
                    "sha256": sha,
                    "n_records_decoded": row_count,
                    "method": method,
                    "license": "Dados publicos oficiais SUS/DATASUS",
                    "transformations": "Descompressao PKWARE/DCL -> DBF em memoria; filtro RMB + CID A00-A09 sem PII em interim",
                    "limitations": "AIH reduzida conta internacoes (nao pessoas unicas); competencias finais de 2026 sujeitas a atraso de processamento",
                    "git_tracked": False,
                    "git_exclusion_policy": "Option C (Hybrid): binario .dbc pesado mantido localmente e reidratavel via FTP oficial",
                    "rehydration_command": f"curl -4 -fsSL ftp://{FTP_HOST}{FTP_DADOS_DIR}/{fname} -o {dbc_path.relative_to(ROOT)}",
                }
            )

    # Exporta microdados filtrados RMB
    out_micro = INTERIM / "sih_rd_pa_rmb_a00_a09_2025_2026.csv"
    micro_cols = [
        "arquivo_dbc", "ano_cmpt", "mes_cmpt", "dt_inter", "dt_saida",
        "munic_res_6", "munic_res_nome", "munic_mov_6", "munic_mov_nome",
        "diag_princ", "diag_princ_a00_a09", "diag_sec_a00_a09",
        "idade", "cod_idade", "faixa_lt5", "sexo", "morte", "ident",
    ]
    with out_micro.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=micro_cols, lineterminator="\n")
        w.writeheader()
        w.writerows(micro_rows)

    # Monta tabela de cobertura e reconciliacao mensal x KW-04/KW-05 TabNet
    cov_rows: list[dict[str, Any]] = []
    for (c6, yy, mm) in sorted(counts.keys(), key=lambda x: (x[1], x[2], x[0])):
        c7, nome = RMB_6_MAP[c6]
        ym = f"{yy:04d}-{mm:02d}"
        c = counts[(c6, yy, mm)]
        kw05_tab = belem_kw05_monthly.get((c6, ym))
        delta_tab = (c["aih_res_diag_princ_a00_a09"] - kw05_tab) if kw05_tab is not None else ""
        status_comp = "NOVO_POS_KW05" if (yy == 2026 and mm >= 7) else "RECONCILIACAO_KW05"
        cov_rows.append(
            {
                "cod_ibge_7": c7,
                "cod_ibge_6": c6,
                "municipio": nome,
                "ano_cmpt": yy,
                "mes_cmpt": mm,
                "ano_mes": ym,
                "ano_incompleto": "True" if yy == 2026 else "False",
                "total_registros_dbc_pa": file_totals[(yy, mm)],
                "aih_res_diag_princ_a00_a09": c["aih_res_diag_princ_a00_a09"],
                "aih_mov_diag_princ_a00_a09": c["aih_mov_diag_princ_a00_a09"],
                "aih_res_diag_sec_apenas_a00_a09": c["aih_res_diag_sec_a00_a09"],
                "aih_res_lt5_a00_a09": c["aih_res_lt5_a00_a09"],
                "kw05_tabnet_belem_a00_a09": kw05_tab if kw05_tab is not None else "",
                "diff_sih_rd_menos_kw05_tabnet": delta_tab,
                "status_competencia": status_comp,
            }
        )

    out_cov = INTERIM / "sih_rd_pa_cobertura_competencia_municipio.csv"
    with out_cov.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(cov_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(cov_rows)

    # Reconciliacao anual 2025 vs TabNet KW-05 para todos 8 municipios
    print("  Reconciliacao anual 2025 (SIH-RD res vs KW-05 TabNet res):")
    for c6, (c7, nome) in RMB_6_MAP.items():
        tot_res = sum(counts[(c6, 2025, m)]["aih_res_diag_princ_a00_a09"] for m in range(1, 13) if (c6, 2025, m) in counts)
        tot_mov = sum(counts[(c6, 2025, m)]["aih_mov_diag_princ_a00_a09"] for m in range(1, 13) if (c6, 2025, m) in counts)
        kw05_ref = kw05_2025_annual.get((c6, 2025), {}).get("sih_res_atend_total", None)
        print(f"    {nome}: RD_res={tot_res}, KW05_TabNet={kw05_ref}, diff={tot_res - kw05_ref if kw05_ref is not None else 'NA'}, RD_mov={tot_mov}")

    (SRC08 / "records_datasus.json").write_bytes(
        (json.dumps(records, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"B4_DONE: dbc_files={len(dbc_files)}, rmb_micro_rows={len(micro_rows)}, cov_rows={len(cov_rows)}", flush=True)


if __name__ == "__main__":
    main()
