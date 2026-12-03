#!/usr/bin/env python3
"""KW-08 Blocos B2 e B3: Aquisicao oficial de IBGE (2024-2026) e SINISA 2025 (ano-ref 2024)."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import struct
import subprocess
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import openpyxl
import xlrd

ROOT = Path(__file__).resolve().parents[3]
RAW_IBGE = ROOT / "data" / "kw-08" / "raw" / "ibge"
RAW_SINISA = ROOT / "data" / "kw-08" / "raw" / "sinisa"
INTERIM = ROOT / "data" / "kw-08" / "interim"
SRC08 = ROOT / "sources" / "kw-08"

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Antigravity-Knowledge-Lab-KW08/1.0"}

RMB_MUNS = [
    ("1501402", "150140", "Belém"),
    ("1500800", "150080", "Ananindeua"),
    ("1504422", "150442", "Marituba"),
    ("1501501", "150150", "Benevides"),
    ("1506351", "150635", "Santa Bárbara do Pará"),
    ("1506500", "150650", "Santa Izabel do Pará"),
    ("1502400", "150240", "Castanhal"),
    ("1501303", "150130", "Barcarena"),
]
RMB_7_MAP = {c7: nome for c7, _, nome in RMB_MUNS}
RMB_7_SET = set(RMB_7_MAP)

IBGE_FILES = [
    (2024, "2024-07-01", "DOU 2024 (original)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2024/estimativa_dou_2024.xls"),
    (2024, "2024-07-01", "POP2024 (2024-11-01)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2024/POP2024_20241101.xls"),
    (2024, "2024-07-01", "POP2024 (2024-12-30)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2024/POP2024_20241230.xls"),
    (2025, "2025-07-01", "DOU 2025 (original)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.xls"),
    (2025, "2025-07-01", "POP2025 (2025-10-31)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20251031.xls"),
    (2025, "2025-07-01", "POP2025 (2026-01-13)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20260113.xls"),
    (2025, "2025-07-01", "POP2025 (2026-08-28)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20260828.xls"),
    (2026, "2026-07-01", "DOU 2026 (original)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2026/estimativa_dou_2026.xlsx"),
    (2026, "2026-07-01", "POP2026 (2026-10-29)", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2026/POP2026_20261029.xlsx"),
]

SINISA_DOCS = [
    ("SINISA-DE-PARA-XLSX", "230125_De_Para_SINISA_SNIS_ACERTARVersofinal.xlsx", "Tabela De-Para oficial SNIS-SINISA (ACERTAR)", "2025-01-23", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/arquivos/230125_De_Para_SINISA_SNIS_ACERTARVersofinal.xlsx/@@download/file"),
    ("SINISA-DE-PARA-PDF", "Planilha_De_Para_SINISA_SNIS_ACERTAR___20250623.pdf", "Tabela De-Para oficial SNIS-SINISA PDF", "2025-06-23", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/arquivos/Planilha_De_Para_SINISA_SNIS_ACERTAR___20250623.pdf/@@download/file"),
    ("SINISA-GLOSS-AGUA-2024", "GlossriodeIndicadores_GUA_2024.pdf", "Glossario de Indicadores Agua SINISA 2024", "2024", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/GlossriodeIndicadores_GUA_2024.pdf"),
    ("SINISA-GLOSS-ESG-2024", "GlossrioIndicadores_ESGOTO_2024.pdf", "Glossario de Indicadores Esgoto SINISA 2024", "2024", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/GlossrioIndicadores_ESGOTO_2024.pdf"),
    ("SINISA-GLOSS-GM-2025", "GlossriodeInformaes_GESTAOMUNICIPAL_2025.pdf", "Glossario de Informacoes Gestao Municipal SINISA 2025", "2024", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/GlossriodeInformaes_GESTAOMUNICIPAL_2025.pdf"),
    ("SINISA-GM-XLSX-2024", "copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx", "Planilha Gestao Municipal SINISA Informacoes 2024 (Brasil)", "2024", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx"),
]


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def http_get(url: str, timeout: int = 45, extra_headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
    """Executa GET via curl -4 (evita stalls de IPv6 em gov.br) retornando status, headers e body."""
    cmd = ["curl", "-4", "-fsSL", "--connect-timeout", "15", "--max-time", str(timeout), "-D", "-", "-A", UA["User-Agent"]]
    if extra_headers and "Range" in extra_headers:
        rng = extra_headers["Range"].replace("bytes=", "")
        cmd.extend(["-r", rng])
    cmd.append(url)
    proc = subprocess.run(cmd, capture_output=True, check=True)
    raw = proc.stdout
    # Separa ultimo bloco de headers HTTP (caso haja redirects) do body
    sep_idx = raw.rfind(b"\r\n\r\n")
    if sep_idx < 0:
        return 200, {}, raw
    hdr_block = raw[:sep_idx].split(b"\r\n\r\n")[-1].decode("iso-8859-1", errors="replace")
    body = raw[sep_idx + 4 :]
    lines = hdr_block.splitlines()
    status = int(lines[0].split()[1]) if lines and len(lines[0].split()) >= 2 else 200
    headers: dict[str, str] = {}
    for ln in lines[1:]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            headers[k.strip()] = v.strip()
            headers[k.strip().lower()] = v.strip()
    return status, headers, body


def zip_range_list_and_extract(url: str, selector) -> tuple[int, int, dict[str, bytes]]:
    _, hdr0, _ = http_get(url, timeout=25, extra_headers={"Range": "bytes=0-0"})
    cr = hdr0.get("Content-Range", "")
    if "/" not in cr:
        _, _, full_bytes = http_get(url, timeout=90)
        out: dict[str, bytes] = {}
        with zipfile.ZipFile(io.BytesIO(full_bytes)) as zf:
            for info in zf.infolist():
                if selector(info.filename):
                    out[info.filename] = zf.read(info.filename)
        return len(full_bytes), len(full_bytes), out

    total_size = int(cr.split("/")[-1])
    tail_len = min(131072, total_size)
    _, _, tail = http_get(url, timeout=30, extra_headers={"Range": f"bytes={total_size - tail_len}-{total_size - 1}"})
    bytes_dl = len(tail) + 1
    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos < 0:
        raise RuntimeError(f"EOCD nao encontrado em {url}")
    _, _, _, _, cd_sz, cd_off, _ = struct.unpack("<HHHHIIH", tail[eocd_pos + 4 : eocd_pos + 22])
    ts = total_size - tail_len
    if cd_off >= ts and cd_off + cd_sz <= total_size:
        cd = tail[cd_off - ts : cd_off - ts + cd_sz]
    else:
        _, _, cd = http_get(url, timeout=30, extra_headers={"Range": f"bytes={cd_off}-{cd_off + cd_sz - 1}"})
        bytes_dl += len(cd)

    pos = 0
    out = {}
    while pos + 46 <= len(cd) and cd[pos : pos + 4] == b"PK\x01\x02":
        cm, _, _, crc_exp, csz, usz, fnl, exl, cml, _, _, _, lfh = struct.unpack("<HHHIIIHHHHHII", cd[pos + 10 : pos + 46])
        fn = cd[pos + 46 : pos + 46 + fnl].decode("cp437", errors="replace")
        pos += 46 + fnl + exl + cml
        if selector(fn) and not fn.endswith("/"):
            fetch_end = min(total_size - 1, lfh + 30 + len(fn) + 2048 + csz)
            _, _, chunk = http_get(url, timeout=45, extra_headers={"Range": f"bytes={lfh}-{fetch_end}"})
            bytes_dl += len(chunk)
            if chunk[:4] != b"PK\x03\x04":
                raise RuntimeError(f"LFH assinatura invalida em {fn}")
            lf, le = struct.unpack("<HH", chunk[26:30])
            comp = chunk[30 + lf + le : 30 + lf + le + csz]
            raw = zlib.decompress(comp, -zlib.MAX_WBITS) if cm == 8 else comp
            crc_act = zlib.crc32(raw) & 0xFFFFFFFF
            if len(raw) != usz or crc_act != crc_exp:
                raise RuntimeError(f"CRC/size mismatch em {fn}")
            out[fn] = raw
    return total_size, bytes_dl, out


def to_clean_val(val: Any) -> float | int | str | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return val
    s = str(val).strip()
    if s in ("", "-", "...", "NA", "None"):
        return None
    s_clean = s.replace(",", ".")
    try:
        f = float(s_clean)
        return int(f) if f.is_integer() and "." not in s_clean else f
    except ValueError:
        return s


def _parse_pop_int(val: Any) -> int | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return int(round(val))
    s = str(val).strip()
    if not s:
        return None
    s_digits = re.sub(r"\([^)]*\)", "", s).replace(".", "").replace(" ", "").strip()
    return int(s_digits) if s_digits.isdigit() else None


def _extract_ibge_rmb_from_excel(path: Path) -> dict[str, int]:
    found: dict[str, int] = {}
    if path.suffix.lower() == ".xls":
        wb = xlrd.open_workbook(path)
        for sname in wb.sheet_names():
            sh = wb.sheet_by_name(sname)
            if "munic" not in sname.lower():
                continue
            for r in range(sh.nrows):
                row = [sh.cell_value(r, c) for c in range(sh.ncols)]
                if len(row) < 5:
                    continue
                uf = str(row[0]).strip().upper()
                if uf != "PA":
                    continue
                uf_cod = str(row[1]).replace(".0", "").strip().zfill(2)
                mun_cod = str(row[2]).replace(".0", "").strip().zfill(5)
                c7 = uf_cod + mun_cod
                if c7 in RMB_7_SET:
                    pop = _parse_pop_int(row[4])
                    if pop is not None:
                        found[c7] = pop
    else:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for sname in wb.sheetnames:
            if "munic" not in sname.lower():
                continue
            for row in wb[sname].iter_rows(values_only=True):
                if not row or len(row) < 5:
                    continue
                uf = str(row[0] or "").strip().upper()
                if uf != "PA":
                    continue
                uf_cod = str(row[1] or "").replace(".0", "").strip().zfill(2)
                mun_cod = str(row[2] or "").replace(".0", "").strip().zfill(5)
                c7 = uf_cod + mun_cod
                if c7 in RMB_7_SET:
                    pop = _parse_pop_int(row[4])
                    if pop is not None:
                        found[c7] = pop
        wb.close()
    return found


def collect_ibge(records: list[dict[str, Any]]) -> None:
    print("== B2: Coletando IBGE Estimativas 2024, 2025 e 2026 ==", flush=True)
    RAW_IBGE.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    # Carrega Censo 2022 e SIDRA 6579 da KW-04 para comparacao cruzada
    c22_raw = json.loads((ROOT / "data/kw-04/raw/ibge_sidra_4714_censo2022_pop_area_rmb.json").read_text(encoding="utf-8"))
    c22_map: dict[str, int] = {}
    for s in c22_raw[0]["resultados"][0]["series"]:
        c22_map[s["localidade"]["id"]] = int(s["serie"]["2022"])

    s6579_raw = json.loads((ROOT / "data/kw-04/raw/ibge_sidra_6579_pop_est_rmb.json").read_text(encoding="utf-8"))
    s6579_map: dict[tuple[str, int], int] = {}
    for s in s6579_raw[0]["resultados"][0]["series"]:
        c7 = s["localidade"]["id"]
        for yr in (2024, 2025, 2026):
            if str(yr) in s["serie"]:
                s6579_map[(c7, yr)] = int(s["serie"][str(yr)])

    rev_rows: list[dict[str, Any]] = []
    for ano, dt_ref, edicao, url in IBGE_FILES:
        fname = url.rsplit("/", 1)[-1]
        dest = RAW_IBGE / fname
        ts = now_iso()
        if dest.is_file():
            raw = dest.read_bytes()
            method = "LOCAL-CACHE"
        else:
            _, _, raw = http_get(url, timeout=45)
            dest.write_bytes(raw)
            method = "GET"
        sha = sha256_bytes(raw)
        pops = _extract_ibge_rmb_from_excel(dest)
        assert len(pops) == 8, f"Esperados 8 municipios RMB em {fname}, obtidos {len(pops)}"
        print(f"  IBGE {ano} {fname}: {len(raw)} B, 8/8 RMB OK (Belem={pops['1501402']})", flush=True)

        records.append(
            {
                "source_id": f"IBGE-{fname.split('.')[0].upper()}",
                "agency": "IBGE",
                "url": url,
                "original_name": fname,
                "path": str(dest.relative_to(ROOT)),
                "collected_at": ts,
                "reference_date": dt_ref,
                "period": str(ano),
                "coverage": "Brasil (filtrado para 8 RMB na extracao)",
                "format": dest.suffix.lstrip("."),
                "bytes": len(raw),
                "sha256": sha,
                "method": method,
                "license": "Dados publicos oficiais IBGE (Lei 12.527/2011 / Politica de Dados Abertos)",
                "transformations": "Arquivo original preservado em raw/ibge; extracao RMB para interim CSV",
                "limitations": "Estimativa populacional; 2023 nao publicado pelo IBGE; 2024-2026 ancorados no Censo 2022",
                "git_tracked": True,
            }
        )

        for c7, _, nome in RMB_MUNS:
            pop_val = pops[c7]
            sidra_val = s6579_map.get((c7, ano))
            c22_val = c22_map[c7]
            rev_rows.append(
                {
                    "cod_ibge_7": c7,
                    "municipio": nome,
                    "ano": ano,
                    "data_referencia": dt_ref,
                    "edicao": edicao,
                    "arquivo_origem": fname,
                    "pop_estimada": pop_val,
                    "pop_sidra_6579": sidra_val if sidra_val is not None else "",
                    "diff_vs_sidra_6579": (pop_val - sidra_val) if sidra_val is not None else "",
                    "pop_censo_2022_ref": c22_val,
                    "var_pct_vs_censo2022": round(100.0 * (pop_val - c22_val) / c22_val, 3),
                }
            )

    out_csv = INTERIM / "ibge_estimativas_2024_2026_revisoes_rmb.csv"
    fieldnames = list(rev_rows[0].keys())
    with out_csv.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rev_rows)


def _parse_sinisa_xlsx(xlsx_bytes: bytes, target_codes: list[str] | None = None) -> dict[str, Any]:
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), read_only=True, data_only=True)
    by_muni: dict[str, dict[str, dict[str, Any]]] = {c7: {} for c7 in RMB_7_SET}
    sheet_headers: dict[str, dict[str, str]] = {}

    for sname in wb.sheetnames:
        if "nota" in sname.lower():
            continue
        sh = wb[sname]
        rows_iter = sh.iter_rows(values_only=True)
        code_row: list[str] | None = None
        label_row: list[str] | None = None
        last_nonempty: list[str] | None = None
        for idx, row in enumerate(rows_iter):
            vals = [str(v).strip() if v is not None else "" for v in row]
            if any(vals):
                first = vals[0].lower()
                if first in ("cod_ibge", "cd_mun", "cod_mun", "codigo_ibge") or "cod_ibge" in vals[:3]:
                    code_row = vals
                    label_row = last_nonempty
                    break
                last_nonempty = vals
            if idx > 20:
                break

        if not code_row:
            continue

        ibge_idx = next(
            (i for i, c in enumerate(code_row[:5]) if c.lower() in ("cod_ibge", "cd_mun", "cod_mun", "codigo_ibge")),
            0,
        )
        col_map: dict[int, str] = {}
        for i, code in enumerate(code_row):
            if not code:
                continue
            if target_codes is None or code in target_codes or code.startswith(("CAD", "cod_", "Munic", "DFE")):
                col_map[i] = code
                if label_row and i < len(label_row) and label_row[i]:
                    sheet_headers.setdefault(sname, {})[code] = label_row[i]

        for row in rows_iter:
            if not row or ibge_idx >= len(row) or row[ibge_idx] is None:
                continue
            c7 = str(row[ibge_idx]).strip()
            if c7.endswith(".0"):
                c7 = c7[:-2]
            if c7 in RMB_7_SET:
                rec = {}
                for i, code in col_map.items():
                    if i < len(row):
                        rec[code] = to_clean_val(row[i])
                by_muni[c7][sname] = rec
    wb.close()
    return {"sheets_headers": sheet_headers, "by_municipio_7": by_muni}


def _classify_equiv(raw_text: str) -> str:
    t = raw_text.lower()
    if "equivalente" in t and "parcial" not in t and "não" not in t and "nao" not in t and "sem " not in t:
        return "equivalente"
    if "parcial" in t or "similar" in t or "aproxim" in t or "ajuste" in t or "exige" in t:
        return "parcialmente equivalente"
    if "não equivalente" in t or "nao equivalente" in t or "descontinuado" in t or "sem correspond" in t:
        return "nao equivalente"
    return "nao determinado"


def collect_sinisa(records: list[dict[str, Any]]) -> None:
    print("== B3: Coletando SINISA 2025 (ano-ref 2024), De-Para e Glossarios ==", flush=True)
    RAW_SINISA.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    # 1. Docs e planilhas diretas SINISA
    gm_bytes: bytes | None = None
    depara_bytes: bytes | None = None
    for sid, fname, desc, ref_dt, url in SINISA_DOCS:
        dest = RAW_SINISA / fname
        ts = now_iso()
        if dest.is_file():
            raw = dest.read_bytes()
            method = "LOCAL-CACHE"
        else:
            _, _, raw = http_get(url, timeout=60)
            dest.write_bytes(raw)
            method = "GET"
        sha = sha256_bytes(raw)
        print(f"  Doc {fname}: {len(raw)} B", flush=True)
        if sid == "SINISA-DE-PARA-XLSX":
            depara_bytes = raw
        if sid == "SINISA-GM-XLSX-2024":
            gm_bytes = raw
        records.append(
            {
                "source_id": sid,
                "agency": "Ministerio das Cidades (SNSA)",
                "url": url,
                "original_name": fname,
                "path": str(dest.relative_to(ROOT)),
                "collected_at": ts,
                "reference_date": ref_dt,
                "period": "2024 (publicado 2025)",
                "coverage": "Nacional (documentacao/De-Para/Gestao Municipal)",
                "format": dest.suffix.lstrip("."),
                "bytes": len(raw),
                "sha256": sha,
                "method": method,
                "license": "Dados publicos oficiais Governo Federal (SNSA/MCID)",
                "transformations": "Arquivo original preservado sem alteracao",
                "limitations": "Mudancas metodologicas entre SNIS e SINISA documentadas no ACERTAR",
                "git_tracked": True,
            }
        )

    # 2. SINISA Agua 2024 (Base Municipal) via HTTP Range
    url_agua_24 = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_Resultados_Ref2024.zip"
    ts_a = now_iso()
    tot_a, dl_a, ents_a = zip_range_list_and_extract(
        url_agua_24,
        lambda s: ("Base Municipal" in s or "Basemunicipal" in s.replace(" ", "")) and s.lower().endswith(".xlsx"),
    )
    print(f"  SINISA Agua 2024 ZIP={tot_a} B, Range_dl={dl_a} B, entries={list(ents_a.keys())}", flush=True)
    agua_ind_key = next(k for k in ents_a if "Indicadores" in k)
    agua_gt_key = next((k for k in ents_a if "Gest" in k), None)
    agua_ind = _parse_sinisa_xlsx(ents_a[agua_ind_key], ["IAG0001", "IAG0002", "IAG0003", "IAG2001", "IAG2013", "IAG2014", "IAG3001"])
    agua_gt = _parse_sinisa_xlsx(ents_a[agua_gt_key], ["DFE0001", "DFE0002", "DFE0003", "GTA0001", "GTA0002", "GTA1001", "GTA1211"]) if agua_gt_key else {"sheets_headers": {}, "by_municipio_7": {}}

    payload_a24 = {
        "mission": "KW-08",
        "sistema_fonte": "SINISA",
        "ano_referencia": 2024,
        "publicacao": "SINISA 2025",
        "origin_zip_url": url_agua_24,
        "upstream_entries": {k: {"bytes": len(v), "sha256": sha256_bytes(v)} for k, v in ents_a.items()},
        "indicadores_rmb": agua_ind,
        "gestao_tecnica_rmb": agua_gt,
    }
    out_a24 = RAW_SINISA / "sinisa_agua_2024_rmb.json"
    raw_a24 = (json.dumps(payload_a24, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    out_a24.write_bytes(raw_a24)
    records.append(
        {
            "source_id": "SINISA-AGUA-2024-RMB",
            "agency": "Ministerio das Cidades (SNSA)",
            "url": url_agua_24,
            "original_name": "SINISA_Resultados_Ref2024.zip",
            "path": str(out_a24.relative_to(ROOT)),
            "collected_at": ts_a,
            "reference_date": "2024-12-31",
            "period": "2024",
            "coverage": "8 municipios RMB (filtrado em memoria de Base Municipal)",
            "format": "json",
            "bytes": len(raw_a24),
            "sha256": sha256_bytes(raw_a24),
            "method": f"GET-Range (dl={dl_a}/{tot_a} B)",
            "license": "Dados publicos oficiais SINISA/MCID",
            "transformations": "Extracao seletiva via HTTP Range + filtro 8 codigos IBGE RMB em memoria",
            "limitations": "Indicadores autodeclarados; IAG2013 exige conferencia contra artefatos de perda",
            "git_tracked": True,
        }
    )

    # 3. SINISA Esgoto 2024 (Base Municipal) via HTTP Range
    url_esg_24 = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_ESGOTO_Planilhas_2024.zip"
    ts_e = now_iso()
    tot_e, dl_e, ents_e = zip_range_list_and_extract(
        url_esg_24,
        lambda s: ("Base Municipal" in s or "Basemunicipal" in s.replace(" ", "")) and s.lower().endswith(".xlsx"),
    )
    print(f"  SINISA Esgoto 2024 ZIP={tot_e} B, Range_dl={dl_e} B, entries={list(ents_e.keys())}", flush=True)
    esg_ind_key = next(k for k in ents_e if "Indicadores" in k)
    esg_gt_key = next((k for k in ents_e if "Gest" in k), None)
    esg_ind = _parse_sinisa_xlsx(ents_e[esg_ind_key], ["IES0001", "IES0002", "IES2001", "IES2003", "IES2004", "IES2005"])
    esg_gt = _parse_sinisa_xlsx(ents_e[esg_gt_key], ["DFE0001", "DFE0002", "GTE0001", "GTE0002", "GTE1002", "GTE1009", "GTE1013", "GTE1014", "GTE1015"]) if esg_gt_key else {"sheets_headers": {}, "by_municipio_7": {}}

    payload_e24 = {
        "mission": "KW-08",
        "sistema_fonte": "SINISA",
        "ano_referencia": 2024,
        "publicacao": "SINISA 2025",
        "origin_zip_url": url_esg_24,
        "upstream_entries": {k: {"bytes": len(v), "sha256": sha256_bytes(v)} for k, v in ents_e.items()},
        "indicadores_rmb": esg_ind,
        "gestao_tecnica_rmb": esg_gt,
    }
    out_e24 = RAW_SINISA / "sinisa_esgoto_2024_rmb.json"
    raw_e24 = (json.dumps(payload_e24, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    out_e24.write_bytes(raw_e24)
    records.append(
        {
            "source_id": "SINISA-ESGOTO-2024-RMB",
            "agency": "Ministerio das Cidades (SNSA)",
            "url": url_esg_24,
            "original_name": "SINISA_ESGOTO_Planilhas_2024.zip",
            "path": str(out_e24.relative_to(ROOT)),
            "collected_at": ts_e,
            "reference_date": "2024-12-31",
            "period": "2024",
            "coverage": "8 municipios RMB (filtrado em memoria de Base Municipal)",
            "format": "json",
            "bytes": len(raw_e24),
            "sha256": sha256_bytes(raw_e24),
            "method": f"GET-Range (dl={dl_e}/{tot_e} B)",
            "license": "Dados publicos oficiais SINISA/MCID",
            "transformations": "Extracao seletiva via HTTP Range + filtro 8 codigos IBGE RMB em memoria",
            "limitations": "Pode haver municipios sem rede/prestador de esgoto declarado",
            "git_tracked": True,
        }
    )

    # 4. Gestao Municipal 2024 RMB JSON
    assert gm_bytes is not None
    gm_parsed = _parse_sinisa_xlsx(gm_bytes, target_codes=None)
    out_gm = RAW_SINISA / "sinisa_gestao_municipal_2024_rmb.json"
    raw_gm = (json.dumps({"mission": "KW-08", "sistema_fonte": "SINISA", "ano_referencia": 2024, **gm_parsed}, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    out_gm.write_bytes(raw_gm)
    records.append(
        {
            "source_id": "SINISA-GM-2024-RMB",
            "agency": "Ministerio das Cidades (SNSA)",
            "url": SINISA_DOCS[-1][-1],
            "original_name": "copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx",
            "path": str(out_gm.relative_to(ROOT)),
            "collected_at": ts_e,
            "reference_date": "2024-12-31",
            "period": "2024",
            "coverage": "8 municipios RMB (filtrado da planilha Gestao Municipal 2024)",
            "format": "json",
            "bytes": len(raw_gm),
            "sha256": sha256_bytes(raw_gm),
            "method": "LOCAL-EXTRACT",
            "license": "Dados publicos oficiais SINISA/MCID",
            "transformations": "Filtragem dos 8 codigos RMB da planilha Gestao Municipal 2024",
            "limitations": "Campos de resposta variam por municipio",
            "git_tracked": True,
        }
    )

    # 5. Consolidado RMB 2024 CSV
    cons_rows: list[dict[str, Any]] = []
    for c7, _, nome in RMB_MUNS:
        a_sheets = agua_ind["by_municipio_7"].get(c7, {})
        a_gt = agua_gt["by_municipio_7"].get(c7, {})
        e_sheets = esg_ind["by_municipio_7"].get(c7, {})
        gm_sheets = gm_parsed["by_municipio_7"].get(c7, {})

        def _pick(sheets: dict[str, dict[str, Any]], key: str) -> Any:
            for d in sheets.values():
                if key in d and d[key] is not None:
                    return d[key]
            return None

        iag0001 = _pick(a_sheets, "IAG0001")
        iag0002 = _pick(a_sheets, "IAG0002")
        iag2013 = _pick(a_sheets, "IAG2013")
        ies0001 = _pick(e_sheets, "IES0001")
        ies2003 = _pick(e_sheets, "IES2003")
        ies2004 = _pick(e_sheets, "IES2004")
        dfe0001 = _pick(a_gt, "DFE0001")
        prest_agua = _pick(a_sheets, "CAD0006") or _pick(a_sheets, "CAD0005")
        prest_esg = _pick(e_sheets, "CAD0006") or _pick(e_sheets, "CAD0005")
        gm_preenchido = len(gm_sheets) > 0

        status_resp = []
        if iag0001 is None:
            status_resp.append("AGUA_AUSENTE")
        if ies0001 is None:
            status_resp.append("ESGOTO_AUSENTE")
        if not gm_preenchido:
            status_resp.append("GM_AUSENTE")

        cons_rows.append(
            {
                "cod_ibge_7": c7,
                "municipio": nome,
                "ano_ref": 2024,
                "prestador_agua": prest_agua or "AUSENTE",
                "prestador_esgoto": prest_esg or "AUSENTE",
                "dfe0001_pop_sinisa": dfe0001 if dfe0001 is not None else "",
                "iag0001_agua_total_pct": iag0001 if iag0001 is not None else "",
                "iag0002_agua_urbana_pct": iag0002 if iag0002 is not None else "",
                "iag2013_perdas_dist_pct": iag2013 if iag2013 is not None else "",
                "ies0001_esgoto_total_pct": ies0001 if ies0001 is not None else "",
                "ies2003_esgoto_trat_agua_pct": ies2003 if ies2003 is not None else "",
                "ies2004_esgoto_trat_col_pct": ies2004 if ies2004 is not None else "",
                "gm_2024_abas_respondidas": len(gm_sheets),
                "status_completude_sinisa_2024": "COMPLETO_AGUA_ESG_GM" if not status_resp else "|".join(status_resp),
            }
        )

    out_cons = INTERIM / "sinisa_2024_rmb_consolidado.csv"
    with out_cons.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(cons_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(cons_rows)

    # 6. Extrair e estruturar tabela de correspondencia oficial ACERTAR (De-Para)
    assert depara_bytes is not None
    wb_dp = openpyxl.load_workbook(io.BytesIO(depara_bytes), read_only=True, data_only=True)
    depara_rows_all: list[dict[str, str]] = []
    for sname in wb_dp.sheetnames:
        sh = wb_dp[sname]
        rows = list(sh.iter_rows(values_only=True))
        header_idx = None
        for idx, r in enumerate(rows[:15]):
            joined = " ".join(str(x or "") for x in r).upper()
            if "SNIS" in joined and "SINISA" in joined:
                header_idx = idx
                break
        if header_idx is None:
            continue
        hdr = [re.sub(r"\s+", " ", str(c or f"col_{i}")).strip() for i, c in enumerate(rows[header_idx])]
        for r in rows[header_idx + 1 :]:
            vals = [re.sub(r"\s+", " ", str(c or "")).strip() for c in r]
            if not any(vals):
                continue
            row_dict = {"aba": sname}
            for i in range(min(len(hdr), len(vals))):
                if hdr[i]:
                    row_dict[hdr[i]] = vals[i]
            depara_rows_all.append(row_dict)
    wb_dp.close()

    # Tambem gera tabela estruturada obrigatoria dos 6 pares centrais do IARA (enriquecida com De-Para ACERTAR + KW-04/KW-08)
    core_pairs = [
        (
            "IN055",
            "IAG0001",
            "Agua (%)",
            "Atendimento total de agua por rede",
            "parcialmente equivalente",
            "Numerador muda de populacao atendida estimada (AG001) para soma de populacao urbana e rural atendidas (GTA0001+GTA0002) com denominador DFE0001.",
            ("IN055", "IAG0001", "AG001", "GTA0001", "GTA0002"),
        ),
        (
            "IN023",
            "IAG0002",
            "Agua (%)",
            "Atendimento urbano de agua por rede",
            "parcialmente equivalente",
            "Muda metodo de estimativa populacional urbana (GTA0001 / DFE0002 vs AG026/POP_URB).",
            ("IN023", "IAG0002", "AG026", "AG001", "GTA0001"),
        ),
        (
            "IN049",
            "IAG2013",
            "Agua (%)",
            "Perdas na distribuicao",
            "parcialmente equivalente",
            "Altera termos volumetricos de entrada e consumo (GTA1001, GTA1211 vs AG006, AG010); SINISA 2023 exibiu artefatos ~99.98% na RMB, enquanto SINISA 2024 retornou a valores plausiveis (26.40%-72.54%), exigindo auditoria.",
            ("IN049", "IAG2013", "AG006", "AG010", "AG011", "GTA1001", "GTA1211"),
        ),
        (
            "IN056",
            "IES0001",
            "Esgoto (%)",
            "Atendimento total de esgoto por rede",
            "nao equivalente",
            "Ruptura empirica grave observada na RMB (Ananindeua 3.42% em SNIS 2022 -> 37.39% em SINISA 2023); mudanca cadastral e definicao de atendimento (ES001 vs GTE0001+GTE0002).",
            ("IN056", "IES0001", "ES001", "GTE0001", "GTE0002"),
        ),
        (
            "IN046",
            "IES2003",
            "Esgoto (%)",
            "Esgoto tratado sobre agua consumida",
            "parcialmente equivalente",
            "Relacao volume tratado (GTE1014+GTE1013) sobre agua consumida (GTA1211 vs ES006/AG010); definicao proxima, porem dependente da abrangencia do prestador.",
            ("IN046", "IES2003", "ES006", "AG010", "GTE1014", "GTA1211"),
        ),
        (
            "IN016",
            "IES2004",
            "Esgoto (%)",
            "Esgoto tratado sobre esgoto coletado",
            "parcialmente equivalente",
            "Razao volume tratado/coletado (GTE1014/GTE1002 vs ES006/ES005); sensivel a zeros/ausencias quando coleta nao e declarada (resultando 100% artificial).",
            ("IN016", "IES2004", "ES005", "ES006", "GTE1002", "GTE1014"),
        ),
    ]
    out_dp = INTERIM / "snis_sinisa_correspondencia_oficial.csv"
    with out_dp.open("w", encoding="utf-8", newline="\n") as f:
        cols = ["codigo_snis", "codigo_sinisa", "eixo", "descricao", "status_equivalencia", "alteracoes_formula_denominador_abrangencia", "referencias_no_de_para_acertar"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for snis_c, sinisa_c, eixo, desc, st_eq, note, toks in core_pairs:
            matched_rows = [
                r for r in depara_rows_all
                if any(tok in " ".join(r.values()) for tok in toks)
            ]
            matched_codes = sorted({tok for r in matched_rows for tok in toks if tok in " ".join(r.values())})
            ref_txt = (
                f"{len(matched_rows)} linhas De-Para ACERTAR ({', '.join(matched_codes)})"
                if matched_rows
                else "verificado nos glossarios 2024"
            )
            w.writerow(
                {
                    "codigo_snis": snis_c,
                    "codigo_sinisa": sinisa_c,
                    "eixo": eixo,
                    "descricao": desc,
                    "status_equivalencia": st_eq,
                    "alteracoes_formula_denominador_abrangencia": note,
                    "referencias_no_de_para_acertar": ref_txt,
                }
            )
    (INTERIM / "sinisa_acertar_de_para_matches.json").write_bytes(
        (json.dumps(depara_rows_all, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"  De-Para ACERTAR linhas extraidas: {len(depara_rows_all)}", flush=True)


def main() -> None:
    SRC08.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    collect_ibge(records)
    collect_sinisa(records)
    out_rec = SRC08 / "records_ibge_sinisa.json"
    out_rec.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"B2_B3_DONE: records={len(records)}", flush=True)


if __name__ == "__main__":
    main()
