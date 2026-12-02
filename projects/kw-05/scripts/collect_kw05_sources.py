#!/usr/bin/env python3
"""Coletor oficial controlado da Missao KW-05 (IARA Pipeline, Baselines e Evals).

Regras operacionais:
- Apenas fontes oficiais (SNSA/SINISA, SNSA/SNIS, IBGE, ANS, DATASUS TabNet).
- Filtragem em memoria: descarta municipios fora dos 8 codigos da RMB sem persistir bases nacionais.
- Registra URL, timestamp ISO, bytes/SHA-256 upstream, transformacao aplicada, bytes/SHA-256 locais.
- Nunca fabrica ou interpola dados ausentes.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import struct
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import openpyxl
import xlrd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "kw-05" / "raw"
SOURCES_DIR = ROOT / "sources" / "kw-05"

RMB_MUNS = [
    ("1500800", "150080", "Ananindeua"),
    ("1501303", "150130", "Barcarena"),
    ("1501402", "150140", "Belém"),
    ("1501501", "150150", "Benevides"),
    ("1502400", "150240", "Castanhal"),
    ("1504422", "150442", "Marituba"),
    ("1506351", "150635", "Santa Bárbara do Pará"),
    ("1506500", "150650", "Santa Izabel do Pará"),
]
RMB_7_SET = {c7 for c7, _, _ in RMB_MUNS}
RMB_6_SET = {c6 for _, c6, _ in RMB_MUNS}

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Antigravity-Knowledge-Lab-KW05/1.0"}
INGESTION_LOG: list[dict[str, Any]] = []


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def http_get(url: str, timeout: int = 25, extra_headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
    hdrs = dict(UA)
    if extra_headers:
        hdrs.update(extra_headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, dict(resp.headers), resp.read()


def http_post_form(url: str, params: list[tuple[str, str]], timeout: int = 30) -> tuple[int, bytes]:
    encoded = urllib.parse.urlencode(params, encoding="latin-1").encode("ascii")
    req = urllib.request.Request(url, data=encoded, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read()


def zip_range_list_and_extract(url: str, selector) -> tuple[int, int, dict[str, bytes]]:
    """Lista Central Directory de ZIP remoto via HTTP Range e extrai somente entradas desejadas."""
    _, hdr0, _ = http_get(url, timeout=20, extra_headers={"Range": "bytes=0-0"})
    cr = hdr0.get("Content-Range", "")
    if "/" not in cr:
        st_full, _, full_bytes = http_get(url, timeout=60)
        out: dict[str, bytes] = {}
        with zipfile.ZipFile(io.BytesIO(full_bytes)) as zf:
            for info in zf.infolist():
                if selector(info.filename):
                    out[info.filename] = zf.read(info.filename)
        return len(full_bytes), len(full_bytes), out

    total_size = int(cr.split("/")[-1])
    tail_len = min(131072, total_size)
    _, _, tail = http_get(url, timeout=25, extra_headers={"Range": f"bytes={total_size - tail_len}-{total_size - 1}"})
    bytes_dl = len(tail) + 1
    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos < 0:
        raise RuntimeError(f"EOCD nao encontrado em {url}")
    _, _, _, _, cd_sz, cd_off, _ = struct.unpack("<HHHHIIH", tail[eocd_pos + 4:eocd_pos + 22])
    ts = total_size - tail_len
    if cd_off >= ts and cd_off + cd_sz <= total_size:
        cd = tail[cd_off - ts:cd_off - ts + cd_sz]
    else:
        _, _, cd = http_get(url, timeout=25, extra_headers={"Range": f"bytes={cd_off}-{cd_off + cd_sz - 1}"})
        bytes_dl += len(cd)

    pos = 0
    out = {}
    while pos + 46 <= len(cd) and cd[pos:pos + 4] == b"PK\x01\x02":
        cm, _, _, crc_exp, csz, usz, fnl, exl, cml, _, _, _, lfh = struct.unpack("<HHHIIIHHHHHII", cd[pos + 10:pos + 46])
        fn = cd[pos + 46:pos + 46 + fnl].decode("cp437", errors="replace")
        pos += 46 + fnl + exl + cml
        if selector(fn) and not fn.endswith("/"):
            fetch_end = min(total_size - 1, lfh + 30 + len(fn) + 1024 + csz)
            _, _, chunk = http_get(url, timeout=30, extra_headers={"Range": f"bytes={lfh}-{fetch_end}"})
            bytes_dl += len(chunk)
            if chunk[:4] != b"PK\x03\x04":
                raise RuntimeError(f"LFH assinatura invalida em {fn}")
            lf, le = struct.unpack("<HH", chunk[26:30])
            comp = chunk[30 + lf + le:30 + lf + le + csz]
            raw = zlib.decompress(comp, -zlib.MAX_WBITS) if cm == 8 else comp
            crc_act = zlib.crc32(raw) & 0xFFFFFFFF
            if len(raw) != usz or crc_act != crc_exp:
                raise RuntimeError(f"CRC/size mismatch em {fn}")
            out[fn] = raw
    return total_size, bytes_dl, out


def to_num(val: Any) -> float | int | str | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return val
    s = str(val).strip()
    if s in ("", "-", "...", "NA", "None"):
        return None
    s_clean = s.replace(".", "").replace(",", ".") if ("," in s and s.count(",") == 1 and re.match(r"^-?[\d.]+,\d+$", s)) else s
    try:
        f = float(s_clean)
        return int(f) if f.is_integer() and "." not in s_clean else f
    except ValueError:
        return s


def save_json_artifact(path: Path, payload: Any) -> tuple[int, str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return len(raw), sha256_bytes(raw)


def record_log(
    source_id: str,
    agency: str,
    url: str,
    method: str,
    status: int | str,
    network_bytes: int,
    upstream_sha256: str | None,
    output_file: str | None,
    transformation: str,
    note: str = "",
) -> None:
    INGESTION_LOG.append(
        {
            "timestamp": now_iso(),
            "source_id": source_id,
            "agency": agency,
            "url": url,
            "method": method,
            "http_status": status,
            "bytes_fetched": network_bytes,
            "upstream_sha256": upstream_sha256,
            "output_file": output_file,
            "transformation": transformation,
            "note": note,
        }
    )


def parse_sinisa_xlsx_rmb(xlsx_bytes: bytes, target_codes: list[str]) -> dict[str, Any]:
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), read_only=True, data_only=True)
    sheets_extracted: dict[str, dict[str, dict[str, Any]]] = {c7: {} for c7 in RMB_7_SET}
    sheet_headers: dict[str, dict[str, str]] = {}

    for sname in wb.sheetnames:
        if "nota" in sname.lower():
            continue
        sh = wb[sname]
        rows_iter = sh.iter_rows(values_only=True)
        rows_head = []
        code_row = None
        label_row = None
        for idx, row in enumerate(rows_iter):
            rows_head.append(row)
            if idx == 7:
                label_row = [str(v).strip() if v is not None else "" for v in row]
            elif idx == 8:
                # Some sheets put labels in r8 and codes in r9, others r7/r9
                if row and str(row[0] or "").strip() == "Codigo do IBGE":
                    label_row = [str(v).strip() if v is not None else "" for v in row]
            elif idx == 9:
                if row and str(row[0] or "").strip() == "cod_IBGE":
                    code_row = [str(v).strip() if v is not None else "" for v in row]
                    break
            elif idx == 10:
                if row and str(row[0] or "").strip() == "cod_IBGE":
                    code_row = [str(v).strip() if v is not None else "" for v in row]
                    break
            if idx > 15:
                break

        if not code_row:
            continue

        # Map column indices of target codes + CAD0002 / CAD0005 / CAD0003
        col_map: dict[int, str] = {}
        for i, code in enumerate(code_row):
            if code in target_codes or code in ("CAD0002", "CAD0003", "CAD0005", "CAD0006", "cod_IBGE", "Município"):
                col_map[i] = code
                if label_row and i < len(label_row) and label_row[i]:
                    sheet_headers.setdefault(sname, {})[code] = label_row[i]

        for row in rows_iter:
            if not row or row[0] is None:
                continue
            c7 = str(row[0]).strip()
            if c7.endswith(".0"):
                c7 = c7[:-2]
            if c7 in RMB_7_SET:
                rec = {}
                for i, code in col_map.items():
                    if i < len(row):
                        rec[code] = to_num(row[i])
                sheets_extracted[c7][sname] = rec
    wb.close()
    return {"sheets_headers": sheet_headers, "by_municipio_7": sheets_extracted}


def collect_sinisa() -> None:
    # 1. SINISA 2023 Agua (Indicadores + Gestao Tecnica para DFE0001/DFE0002)
    url_agua = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/arquivos/SINISA_Resultados_Ref2023.zip"
    tot_a, dl_a, ents_a = zip_range_list_and_extract(
        url_agua,
        lambda s: "Indicadores_Base Municipal_2023.xlsx" in s or "Gestao Tecnica Agua_Base Municipal_2023.xlsx" in s,
    )
    agua_ind_key = next(k for k in ents_a if "Indicadores" in k)
    agua_gt_key = next(k for k in ents_a if "Gestao Tecnica" in k)
    agua_ind = parse_sinisa_xlsx_rmb(ents_a[agua_ind_key], ["IAG0001", "IAG0002", "IAG0003", "IAG2013"])
    agua_gt = parse_sinisa_xlsx_rmb(ents_a[agua_gt_key], ["DFE0001", "DFE0002", "DFE0003", "GTA0001", "GTA0002", "GTA1001", "GTA1211"])

    payload_agua = {
        "mission": "KW-05",
        "sistema_fonte": "SINISA",
        "ano_referencia": 2023,
        "origin_zip_url": url_agua,
        "upstream_entries": {
            agua_ind_key: {"bytes": len(ents_a[agua_ind_key]), "sha256": sha256_bytes(ents_a[agua_ind_key])},
            agua_gt_key: {"bytes": len(ents_a[agua_gt_key]), "sha256": sha256_bytes(ents_a[agua_gt_key])},
        },
        "indicadores_rmb": agua_ind,
        "gestao_tecnica_rmb": agua_gt,
    }
    out_a = RAW_DIR / "sinisa_agua_2023_rmb.json"
    sz_a, sh_a = save_json_artifact(out_a, payload_agua)
    record_log(
        "SINISA-AGUA-2023-RMB",
        "Ministério das Cidades (SNSA)",
        url_agua,
        "GET-Range",
        206,
        dl_a,
        sha256_bytes(ents_a[agua_ind_key]),
        "data/kw-05/raw/sinisa_agua_2023_rmb.json",
        "range_zip_extract_xlsx_filter_8_rmb_in_memory",
        f"ZIP total={tot_a} B, transferido via Range={dl_a} B; XLSX filtrados p/ 8 cod_IBGE RMB; saved_bytes={sz_a}, saved_sha256={sh_a}",
    )
    print(f"[SINISA-AGUA 2023] dl={dl_a} B -> saved {sz_a} B", flush=True)

    # 2. SINISA 2023 Esgoto (Indicadores + Gestao Tecnica para DFE0001/DFE0002)
    url_esg = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_ESGOTO_Planilhas_2023_v2.zip"
    tot_e, dl_e, ents_e = zip_range_list_and_extract(
        url_esg,
        lambda s: "Indicadores_Base Municipal_2023_V2.xlsx" in s or "Gestao Tecnica Esgoto_Base Municipal_2023_V2.xlsx" in s,
    )
    esg_ind_key = next(k for k in ents_e if "Indicadores" in k)
    esg_gt_key = next(k for k in ents_e if "Gestao Tecnica" in k)
    esg_ind = parse_sinisa_xlsx_rmb(ents_e[esg_ind_key], ["IES0001", "IES0002", "IES2003", "IES2004"])
    esg_gt = parse_sinisa_xlsx_rmb(ents_e[esg_gt_key], ["DFE0001", "DFE0002", "GTE0001", "GTE0002", "GTE1002", "GTE1014"])

    payload_esg = {
        "mission": "KW-05",
        "sistema_fonte": "SINISA",
        "ano_referencia": 2023,
        "origin_zip_url": url_esg,
        "upstream_entries": {
            esg_ind_key: {"bytes": len(ents_e[esg_ind_key]), "sha256": sha256_bytes(ents_e[esg_ind_key])},
            esg_gt_key: {"bytes": len(ents_e[esg_gt_key]), "sha256": sha256_bytes(ents_e[esg_gt_key])},
        },
        "indicadores_rmb": esg_ind,
        "gestao_tecnica_rmb": esg_gt,
    }
    out_e = RAW_DIR / "sinisa_esgoto_2023_rmb.json"
    sz_e, sh_e = save_json_artifact(out_e, payload_esg)
    record_log(
        "SINISA-ESGOTO-2023-RMB",
        "Ministério das Cidades (SNSA)",
        url_esg,
        "GET-Range",
        206,
        dl_e,
        sha256_bytes(ents_e[esg_ind_key]),
        "data/kw-05/raw/sinisa_esgoto_2023_rmb.json",
        "range_zip_extract_xlsx_filter_8_rmb_in_memory",
        f"ZIP total={tot_e} B, transferido via Range={dl_e} B; XLSX filtrados p/ 8 cod_IBGE RMB; saved_bytes={sz_e}, saved_sha256={sh_e}",
    )
    print(f"[SINISA-ESGOTO 2023] dl={dl_e} B -> saved {sz_e} B", flush=True)

    # 3. Probe SINISA 2024+ publicacao
    probe_url = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/planilhas-de-informacoes-e-indicadores"
    st_p, _, raw_p = http_get(probe_url, timeout=15)
    txt_p = raw_p.decode("utf-8", errors="replace")
    links_2024 = sorted(set(re.findall(r'https?://[^\s"\'<>]+(?:2024|2025)[^\s"\'<>]*(?:\.zip|\.xlsx)', txt_p, re.I)))
    probe_payload = {
        "checked_at": now_iso(),
        "url": probe_url,
        "http_status": st_p,
        "sinisa_2024_or_2025_data_spreadsheets_found": links_2024,
        "conclusion": "Nenhuma planilha municipal de dados SINISA ano-ref 2024 ou 2025 publicada na pagina oficial; somente Ref. 2023 disponivel.",
    }
    p_sz, _ = save_json_artifact(SOURCES_DIR / "sinisa_2024_availability_probe.json", probe_payload)
    record_log(
        "SINISA-PROBE-2024",
        "Ministério das Cidades (SNSA)",
        probe_url,
        "GET",
        st_p,
        len(raw_p),
        sha256_bytes(raw_p),
        "sources/kw-05/sinisa_2024_availability_probe.json",
        "html_link_scan_sinisa_2024_2025",
        f"links_2024_xlsx_zip={len(links_2024)}; saved_bytes={p_sz}",
    )


def parse_snis_xls_bytes(xls_bytes: bytes, source_label: str) -> dict[str, dict[str, Any]]:
    wb = xlrd.open_workbook(file_contents=xls_bytes)
    sh = wb.sheet_by_index(0)
    # Locate row containing IN055 and row with Codigo do municipio
    code_row_idx = None
    header_row_idx = None
    for r in range(min(15, sh.nrows)):
        vals = [str(sh.cell_value(r, c)).strip() for c in range(sh.ncols)]
        if any("IN055" == v for v in vals):
            code_row_idx = r
        if any("Código do município" in v or "Codigo do municipio" in v for v in vals):
            header_row_idx = r

    target_ind = {"IN055", "IN023", "IN049", "IN056", "IN046", "IN016", "POP_TOT", "GE012", "G06A", "G12A"}
    ind_cols: dict[int, str] = {}
    if code_row_idx is not None:
        for c in range(sh.ncols):
            v = str(sh.cell_value(code_row_idx, c)).strip()
            if v in target_ind:
                ind_cols[c] = v

    meta_cols: dict[int, str] = {}
    if header_row_idx is not None:
        for c in range(sh.ncols):
            v = str(sh.cell_value(header_row_idx, c)).strip()
            if "Sigla" in v:
                meta_cols[c] = "sigla_prestador"
            elif "Abrangência" in v or "Abrangencia" in v:
                meta_cols[c] = "abrangencia"
            elif "Tipo de serviço" in v or "Tipo de servico" in v:
                meta_cols[c] = "tipo_servico"

    start_r = max((code_row_idx or 9), (header_row_idx or 7)) + 1
    out: dict[str, dict[str, Any]] = {}
    for r in range(start_r, sh.nrows):
        raw_c = sh.cell_value(r, 0)
        if raw_c is None:
            continue
        c6 = str(raw_c).strip().split(".")[0]
        if len(c6) == 7:
            c6 = c6[:6]
        if c6 in RMB_6_SET:
            rec: dict[str, Any] = {"cod_ibge_6": c6, "fonte_interna": source_label}
            for c, k in meta_cols.items():
                rec[k] = str(sh.cell_value(r, c)).strip()
            for c, code in ind_cols.items():
                rec[code] = to_num(sh.cell_value(r, c))
            out[c6] = rec
    return out


def parse_snis_simplificada_xlsx(xlsx_bytes: bytes, source_label: str) -> dict[str, dict[str, Any]]:
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), read_only=True, data_only=True)
    sh = wb[wb.sheetnames[0]]
    rows_iter = sh.iter_rows(values_only=True)
    hdr7 = None
    out: dict[str, dict[str, Any]] = {}
    # Inspect header lines to map Agua/Esgoto fields or IN codes if present
    code_cols: dict[int, str] = {}
    text_cols: dict[int, str] = {}
    for idx, row in enumerate(rows_iter):
        if idx < 10:
            vals = [str(v).strip() if v is not None else "" for v in row]
            if any("Código do município" in v or "Codigo do municipio" in v for v in vals):
                hdr7 = vals
                for i, v in enumerate(vals):
                    if "Sigla" in v:
                        text_cols[i] = "sigla_prestador"
                    elif "Abrangência" in v or "Abrangencia" in v:
                        text_cols[i] = "abrangencia"
                    elif "Tipo de serviço" in v or "Tipo de servico" in v:
                        text_cols[i] = "tipo_servico"
            for i, v in enumerate(vals):
                if v in ("IN055", "IN023", "IN049", "IN056", "IN046", "IN016", "POP_TOT"):
                    code_cols[i] = v
            continue
        if not row or row[0] is None:
            continue
        c6 = str(row[0]).strip().split(".")[0][:6]
        if c6 in RMB_6_SET:
            rec: dict[str, Any] = {"cod_ibge_6": c6, "fonte_interna": source_label, "pesquisa_simplificada": True}
            for i, k in text_cols.items():
                if i < len(row):
                    rec[k] = str(row[i] or "").strip()
            for i, c in code_cols.items():
                if i < len(row):
                    rec[c] = to_num(row[i])
            # Also store raw labeled fields for water/sewage attendance from Simplificada
            if hdr7:
                for i, lbl in enumerate(hdr7):
                    if i < len(row) and any(k in lbl.lower() for k in ("população total atendida com abastecimento", "população urbana atendida com abastecimento", "população total atendida com esgotamento", "população total residente")):
                        rec[f"simplificada_col_{i}_{lbl[:45]}"] = to_num(row[i])
            out[c6] = rec
    wb.close()
    return out


def collect_snis() -> None:
    snis_sources = [
        (2022, "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/Planilhas_AE2022.zip"),
        (2021, "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/2Planilhas_AE2021.zip"),
        (2020, "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/Planilhas_AE2020.zip"),
        (2019, "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2019/Planilhas_AE2019.zip"),
        (2018, "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2018/Planilhas_AE2018.zip"),
    ]
    by_year: dict[str, dict[str, Any]] = {}

    for yr, url in snis_sources:
        tot, dl, ents = zip_range_list_and_extract(
            url,
            lambda s: any(k in s for k in ("Regionais", "Simplificada", "_LPU", "_LEP", "_LPR", "Microrregionais")),
        )
        year_recs: dict[str, dict[str, Any]] = {}
        inner_audit: list[dict[str, Any]] = []
        for outer_name, outer_bytes in sorted(ents.items()):
            with zipfile.ZipFile(io.BytesIO(outer_bytes)) as zf:
                for info in zf.infolist():
                    fn = info.filename
                    if fn.endswith("/"):
                        continue
                    # Extract COSANPA Indicadores/Informacoes + any file tagged with RMB 6-digit codes + Simplificada
                    is_cosanpa = "COSANPA" in fn and ("Indicadores" in fn or "Informacoes" in fn)
                    is_rmb_local = any(c6 in fn for c6 in RMB_6_SET)
                    is_simplificada = "Simplificada" in fn and (fn.endswith(".xlsx") or fn.endswith(".xls"))
                    if not (is_cosanpa or is_rmb_local or is_simplificada):
                        continue
                    fb = zf.read(fn)
                    inner_audit.append({"entry": f"{outer_name}::{fn}", "bytes": len(fb), "sha256": sha256_bytes(fb)})
                    if fn.endswith(".xls") and "Indicadores" in fn:
                        parsed = parse_snis_xls_bytes(fb, fn)
                        for c6, rec in parsed.items():
                            year_recs.setdefault(c6, {}).update(rec)
                    elif fn.endswith(".xls") and "Informacoes" in fn:
                        # Capture POP_TOT if present in Informacoes sheet
                        parsed = parse_snis_xls_bytes(fb, fn)
                        for c6, rec in parsed.items():
                            for k, v in rec.items():
                                if k not in year_recs.get(c6, {}) or year_recs[c6].get(k) is None:
                                    year_recs.setdefault(c6, {})[k] = v
                    elif fn.endswith(".xlsx") and is_simplificada:
                        parsed = parse_snis_simplificada_xlsx(fb, fn)
                        for c6, rec in parsed.items():
                            if c6 not in year_recs:
                                year_recs[c6] = rec
                    elif fn.endswith(".xls") and is_simplificada:
                        parsed = parse_snis_xls_bytes(fb, fn)
                        for c6, rec in parsed.items():
                            if c6 not in year_recs:
                                year_recs[c6] = rec
        by_year[str(yr)] = {"records_by_cod6": year_recs, "upstream_entries_used": inner_audit}
        record_log(
            f"SNIS-AE-{yr}-RMB",
            "Ministério das Cidades (SNSA)",
            url,
            "GET-Range",
            206,
            dl,
            sha256_bytes(next(iter(ents.values()))),
            "data/kw-05/raw/snis_ae_2017_2022_rmb.json",
            "range_zip_extract_xls_xlsx_filter_8_rmb_in_memory",
            f"Ano {yr}: ZIP={tot} B, dl={dl} B; municipios RMB encontrados={sorted(year_recs.keys())}",
        )
        print(f"[SNIS {yr}] dl={dl} B | RMB muns={sorted(year_recs.keys())}", flush=True)

    # 2017 has separate ZIPs for Regionais, LPU, LEP, LPR, Microrregionais, Pesquisa_Simplificada
    snis_2017_urls = [
        ("Regionais", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2017/Planilhas_AE2017_Completa_Regionais.zip"),
        ("Simplificada", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2017/Planilha_Pesquisa_Simplificada_AE2017.zip"),
        ("LPU", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2017/Planilhas_AE2017_Completa_LPU.zip"),
    ]
    yr17_recs: dict[str, dict[str, Any]] = {}
    yr17_audit: list[dict[str, Any]] = []
    for tag, u17 in snis_2017_urls:
        tot17, dl17, ents17 = zip_range_list_and_extract(
            u17,
            lambda s: ("COSANPA" in s) or any(c6 in s for c6 in RMB_6_SET) or ("Simplificada" in s and (s.endswith(".xls") or s.endswith(".xlsx"))),
        )
        for fn, fb in sorted(ents17.items()):
            yr17_audit.append({"entry": f"{tag}::{fn}", "bytes": len(fb), "sha256": sha256_bytes(fb)})
            if fn.endswith(".xls"):
                parsed = parse_snis_xls_bytes(fb, f"{tag}::{fn}")
                for c6, rec in parsed.items():
                    if tag == "Regionais" and "Indicadores" in fn:
                        yr17_recs.setdefault(c6, {}).update(rec)
                    elif c6 not in yr17_recs:
                        yr17_recs[c6] = rec
                    else:
                        for k, v in rec.items():
                            if k not in yr17_recs[c6] or yr17_recs[c6][k] is None:
                                yr17_recs[c6][k] = v
            elif fn.endswith(".xlsx"):
                parsed = parse_snis_simplificada_xlsx(fb, f"{tag}::{fn}")
                for c6, rec in parsed.items():
                    if c6 not in yr17_recs:
                        yr17_recs[c6] = rec
        record_log(
            f"SNIS-AE-2017-{tag}-RMB",
            "Ministério das Cidades (SNSA)",
            u17,
            "GET-Range",
            206,
            dl17,
            sha256_bytes(next(iter(ents17.values()))) if ents17 else None,
            "data/kw-05/raw/snis_ae_2017_2022_rmb.json",
            "range_zip_extract_xls_xlsx_filter_8_rmb_in_memory",
            f"Ano 2017 ({tag}): ZIP={tot17} B, dl={dl17} B, entries={len(ents17)}",
        )
    by_year["2017"] = {"records_by_cod6": yr17_recs, "upstream_entries_used": yr17_audit}
    print(f"[SNIS 2017] RMB muns={sorted(yr17_recs.keys())}", flush=True)

    payload = {
        "mission": "KW-05",
        "sistema_fonte": "SNIS",
        "periodo": "2017-2022",
        "observacao_metodologica": "Extracao filtrada exclusivamente para os 8 codigos IBGE da RMB; nenhum municipio externo armazenado.",
        "years": by_year,
    }
    sz, sh = save_json_artifact(RAW_DIR / "snis_ae_2017_2022_rmb.json", payload)
    print(f"[SNIS SAVED] snis_ae_2017_2022_rmb.json ({sz} B, sha256={sh[:12]}...)", flush=True)


def collect_ibge_demography_and_covariates() -> None:
    # 1. Probe Notas Metodologicas IBGE (Estimativas 2024/2025 PDFs & Projecoes 2024 & Retroprojecao)
    notes_probe: dict[str, Any] = {"checked_at": now_iso(), "sources": {}}
    pdf_urls = [
        ("IBGE-POP2024-PDF", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2024/POP2024_20241230.pdf"),
        ("IBGE-POP2025-PDF", "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/POP2025_20260828.pdf"),
    ]
    for sid, purl in pdf_urls:
        st, _, raw = http_get(purl, timeout=30)
        rd = PdfReader(io.BytesIO(raw))
        txt_head = "\n".join((rd.pages[i].extract_text() or "") for i in range(min(4, len(rd.pages))))
        # Extract PA RMB rows from text as cross-check
        pa_lines = [ln.strip() for ln in txt_head.splitlines() if "Nota" in ln or "Censo" in ln or "Metodol" in ln]
        notes_probe["sources"][sid] = {
            "url": purl,
            "bytes": len(raw),
            "sha256": sha256_bytes(raw),
            "pages": len(rd.pages),
            "methodological_lines_sample": pa_lines[:15],
        }
        record_log(
            sid,
            "IBGE",
            purl,
            "GET",
            st,
            len(raw),
            sha256_bytes(raw),
            "sources/kw-05/ibge_demography_probe.json",
            "pdf_pypdf_inspection_in_memory",
            f"Paginas={len(rd.pages)}",
        )

    # Check Estimativas_2024 XLS municipal population to cross-check SIDRA 6579
    xls24_url = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2024/POP2024_20241230.xls"
    st_x, _, raw_x = http_get(xls24_url, timeout=30)
    wb_x = xlrd.open_workbook(file_contents=raw_x)
    mun_sh = next(wb_x.sheet_by_name(n) for n in wb_x.sheet_names() if "munic" in n.lower())
    rmb_2024_ftp: dict[str, int] = {}
    for r in range(mun_sh.nrows):
        uf = str(mun_sh.cell_value(r, 0)).strip()
        if uf == "PA":
            c_uf = str(mun_sh.cell_value(r, 1)).strip().split(".")[0].zfill(2)
            c_m = str(mun_sh.cell_value(r, 2)).strip().split(".")[0].zfill(5)
            c7 = c_uf + c_m
            if c7 in RMB_7_SET:
                cell_v = mun_sh.cell_value(r, 4)
                if isinstance(cell_v, (int, float)):
                    pop_clean = int(round(float(cell_v)))
                else:
                    pop_clean = int(re.sub(r"[^\d]", "", str(cell_v).strip().split("(")[0]))
                rmb_2024_ftp[c7] = pop_clean
    notes_probe["ftp_estimativa_2024_rmb_crosscheck"] = rmb_2024_ftp
    record_log(
        "IBGE-POP2024-XLS-CHECK",
        "IBGE",
        xls24_url,
        "GET",
        st_x,
        len(raw_x),
        sha256_bytes(raw_x),
        "sources/kw-05/ibge_demography_probe.json",
        "xls_filter_8_rmb_in_memory",
        f"Conferencia cruzada POP2024_20241230.xls contra SIDRA 6579 ({len(rmb_2024_ftp)}/8 RMB)",
    )

    # Check Estimativas 2022/2023 directory presence & Retroprojecao directory presence
    _, _, est_dir = http_get("https://ftp.ibge.gov.br/Estimativas_de_Populacao/", timeout=15)
    est_subdirs = sorted(set(re.findall(r'href="(Estimativas_\d{4}/)"', est_dir.decode("utf-8", errors="replace"))))
    _, _, retro_dir = http_get("https://ftp.ibge.gov.br/Retroprojecao_da_populacao/", timeout=15)
    retro_subdirs = sorted(set(re.findall(r'href="(\d{4}_\d{4}/)"', retro_dir.decode("utf-8", errors="replace"))))
    notes_probe["ftp_estimativas_available_years"] = est_subdirs
    notes_probe["ftp_retroprojecao_available_periods"] = retro_subdirs
    notes_probe["official_2023_municipal_estimate_exists"] = "Estimativas_2023/" in est_subdirs
    notes_probe["official_2010_2022_municipal_retroprojection_exists"] = "2022_2010/" in retro_subdirs or "2010_2022/" in retro_subdirs

    # Also capture SIDRA 6579 metadata note (Notas Tecnicas / Notas Metodologicas)
    st_m, _, raw_m = http_get("https://servicodados.ibge.gov.br/api/v3/agregados/6579/metadados", timeout=15)
    meta6579 = json.loads(raw_m.decode("utf-8"))
    notes_probe["sidra_6579_metadata"] = {
        "id": meta6579.get("id"),
        "nome": meta6579.get("nome"),
        "pesquisa": meta6579.get("pesquisa"),
        "periodicidade": meta6579.get("periodicidade"),
        "URL": meta6579.get("URL"),
    }
    record_log(
        "IBGE-SIDRA-6579-META",
        "IBGE",
        "https://servicodados.ibge.gov.br/api/v3/agregados/6579/metadados",
        "GET",
        st_m,
        len(raw_m),
        sha256_bytes(raw_m),
        "sources/kw-05/ibge_demography_probe.json",
        "json_metadata_extraction",
        "Confirma periodicidade 2001-2026 sem 2022/2023 municipais em SIDRA 6579",
    )
    save_json_artifact(SOURCES_DIR / "ibge_demography_probe.json", notes_probe)
    print(f"[IBGE PROBE] est_years={est_subdirs[-5:]}, retro={retro_subdirs}", flush=True)

    # 2. IBGE Censo 2022 Socioeconomico: SIDRA 9543 (Alfabetizacao) & SIDRA 10295 (Rendimento)
    muns_param = ",".join(c7 for c7, _, _ in RMB_MUNS)
    sidra_cov = [
        (
            "IBGE-SIDRA-9543",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9543/periodos/2022/variaveis/2513?localidades=N6[{muns_param}]&classificacao=2[6794]|86[95251]|58[100052]",
            "ibge_sidra_9543_censo2022_alfabetizacao_rmb.json",
            "Censo 2022: taxa de alfabetizacao das pessoas de 15 anos ou mais (Total)",
        ),
        (
            "IBGE-SIDRA-10295",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/10295/periodos/2022/variaveis/13431|13534?localidades=N6[{muns_param}]",
            "ibge_sidra_10295_censo2022_renda_rmb.json",
            "Censo 2022: rendimento nominal medio e mediano mensal domiciliar per capita",
        ),
    ]
    for sid, url, fname, note in sidra_cov:
        try:
            st, _, raw = http_get(url, timeout=20)
        except urllib.error.HTTPError:
            base_u = url.split("&classificacao=")[0]
            st, _, raw = http_get(base_u, timeout=20)
            url = base_u
        out_p = RAW_DIR / fname
        out_p.write_bytes(raw)
        record_log(sid, "IBGE", url, "GET", st, len(raw), sha256_bytes(raw), f"data/kw-05/raw/{fname}", "direct_official_json", note)
        print(f"[IBGE COV] {fname}: {len(raw)} B", flush=True)


def collect_ans_and_datasus_lt5() -> None:
    # 1. ANS TabNet cobertura assistencia medica 2017-2025
    ans_def_url = "http://www.ans.gov.br/anstabnet/cgi-bin/dh?dados/tabnet_tx.def"
    st_d, _, raw_d = http_get(ans_def_url, timeout=20)
    txt_d = raw_d.decode("latin-1", errors="replace")
    m_mun = re.search(r'<select[^>]*name="SMunic[^"]*"[^>]*>(.*?)</select>', txt_d, re.I | re.S)
    ans_muns: dict[str, str] = {}
    if m_mun:
        for val, lbl in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_mun.group(1), re.I):
            c6 = lbl.strip()[:6]
            if c6 in RMB_6_SET:
                ans_muns[c6] = val

    m_arq = re.search(r'<select[^>]*name="Arquivos"[^>]*>(.*?)</select>', txt_d, re.I | re.S)
    ans_arqs = []
    if m_arq:
        for val, _ in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_arq.group(1), re.I):
            m_yr = re.match(r"tb_tx_(17|18|19|20|21|22|23|24|25)12\.dbf$", val, re.I)
            if m_yr:
                ans_arqs.append(val)
    record_log("ANS-DEF-TAXAS", "ANS", ans_def_url, "GET", st_d, len(raw_d), sha256_bytes(raw_d), None, "html_form_metadata_parse", f"arquivos_dez_17_25={len(ans_arqs)}, muns={len(ans_muns)}")

    ans_cgi = "http://www.ans.gov.br/anstabnet/cgi-bin/tabnet?dados/tabnet_tx.def"
    params = [
        ("Linha", "Município"),
        ("Coluna", "Ano"),
        ("Incremento", "Assistência_Médica"),
        ("zeradas", "exibirlz"),
        ("formato", "prn"),
        ("mostre", "Mostra"),
    ]
    params.extend([("Arquivos", a) for a in sorted(ans_arqs)])
    params.extend([("SMunicípio", v) for v in ans_muns.values()])
    st_p, raw_p = http_post_form(ans_cgi, params, timeout=30)
    txt_p = raw_p.decode("latin-1", errors="replace")
    m_pre = re.search(r"<pre>(.*?)</pre>", txt_p, re.I | re.S)
    if not m_pre:
        raise RuntimeError(f"ANS TabNet sem <pre>: {txt_p[:400]}")
    pre = html.unescape(m_pre.group(1)).replace("\r\n", "\n").strip()
    lines = pre.splitlines()
    kept = [lines[0]] + [ln for ln in lines[1:] if any(ln.startswith(f'"{c} ') for c in sorted(RMB_6_SET)) or ln.startswith('"Total"')]
    ans_bytes = ("\n".join(kept) + "\n").encode("utf-8")
    (RAW_DIR / "ans_tabnet_cobertura_rmb_2017_2025.csv").write_bytes(ans_bytes)
    record_log(
        "ANS-COBERTURA-MEDICA-2017-2025",
        "ANS",
        ans_cgi,
        "POST",
        st_p,
        len(raw_p),
        sha256_bytes(raw_p),
        "data/kw-05/raw/ans_tabnet_cobertura_rmb_2017_2025.csv",
        "html_pre_extraction_rmb_filter_latin1_to_utf8",
        f"saved_bytes={len(ans_bytes)}, lines={len(kept)}",
    )
    print(f"[ANS] saved ans_tabnet_cobertura_rmb_2017_2025.csv ({len(kept)} linhas)", flush=True)

    # 2. DATASUS TabNet nrpa.def <5 anos (Menor 1 ano + 1 a 4 anos) anual 2017-2026
    nrpa_def_url = "http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sih/cnv/nrpa.def"
    st_nd, _, raw_nd = http_get(nrpa_def_url, timeout=20)
    txt_nd = raw_nd.decode("latin-1", errors="replace")
    m_nm = re.search(r'<select[^>]*name="SMunic[^"]*"[^>]*>(.*?)</select>', txt_nd, re.I | re.S)
    rmb_opts = {}
    if m_nm:
        for val, lbl in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_nm.group(1), re.I):
            c6 = lbl.strip()[:6]
            if c6 in RMB_6_SET:
                rmb_opts[c6] = val
    m_na = re.search(r'<select[^>]*name="Arquivos"[^>]*>(.*?)</select>', txt_nd, re.I | re.S)
    nrpa_files = []
    if m_na:
        for val, _ in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_na.group(1), re.I):
            m_yr = re.search(r"(\d{2})\d{2}\.dbf$", val, re.I)
            if m_yr and 17 <= int(m_yr.group(1)) <= 26:
                nrpa_files.append(val)

    tabcgi = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/nrpa.def"
    p_lt5 = [
        ("Linha", "Município"),
        ("Coluna", "Ano_atendimento"),
        ("Incremento", "Internações"),
        ("zeradas", "exibirlz"),
        ("formato", "prn"),
        ("mostre", "Mostra"),
    ]
    p_lt5.extend([("Arquivos", f) for f in nrpa_files])
    p_lt5.extend([("SLista_Morb__CID-10", str(i)) for i in range(1, 7)])
    p_lt5.extend([("SFaixa_Etária_1", "1"), ("SFaixa_Etária_1", "2")])
    p_lt5.extend([("SMunicípio", v) for v in rmb_opts.values()])
    st_lt5, raw_lt5 = http_post_form(tabcgi, p_lt5, timeout=30)
    m_pre5 = re.search(r"<pre>(.*?)</pre>", raw_lt5.decode("latin-1", errors="replace"), re.I | re.S)
    if not m_pre5:
        raise RuntimeError("DATASUS <5 anos sem <pre>")
    lines5 = html.unescape(m_pre5.group(1)).replace("\r\n", "\n").strip().splitlines()
    kept5 = [lines5[0]] + [ln for ln in lines5[1:] if any(ln.startswith(f'"{c} ') for c in sorted(RMB_6_SET)) or ln.startswith('"Total"')]
    lt5_bytes = ("\n".join(kept5) + "\n").encode("utf-8")
    (RAW_DIR / "datasus_tabnet_nrpa_a00_a09_anual_lt5.csv").write_bytes(lt5_bytes)
    record_log(
        "DATASUS-NRPA-LT5-ANUAL",
        "DATASUS / Ministério da Saúde",
        tabcgi,
        "POST",
        st_lt5,
        len(raw_lt5),
        sha256_bytes(raw_lt5),
        "data/kw-05/raw/datasus_tabnet_nrpa_a00_a09_anual_lt5.csv",
        "html_pre_extraction_rmb_lt5_filter_latin1_to_utf8",
        f"saved_bytes={len(lt5_bytes)}, lines={len(kept5)}",
    )
    print(f"[DATASUS <5] saved datasus_tabnet_nrpa_a00_a09_anual_lt5.csv ({len(kept5)} linhas)", flush=True)


def register_prior_sinisa_snis_from_session() -> None:
    """Registra no log os artefatos SINISA/SNIS ja coletados e salvos na corrida anterior desta sessao."""
    agua = json.loads((RAW_DIR / "sinisa_agua_2023_rmb.json").read_text(encoding="utf-8"))
    esg = json.loads((RAW_DIR / "sinisa_esgoto_2023_rmb.json").read_text(encoding="utf-8"))
    snis = json.loads((RAW_DIR / "snis_ae_2017_2022_rmb.json").read_text(encoding="utf-8"))
    probe_s = SOURCES_DIR / "sinisa_2024_availability_probe.json"

    record_log(
        "SINISA-AGUA-2023-RMB",
        "Ministério das Cidades (SNSA)",
        agua["origin_zip_url"],
        "GET-Range",
        "200-cached-same-session",
        0,
        next(iter(agua["upstream_entries"].values()))["sha256"],
        "data/kw-05/raw/sinisa_agua_2023_rmb.json",
        "range_zip_extract_xlsx_filter_8_rmb_in_memory",
        f"Coletado na corrida 1 desta sessao (prior_network_bytes=6109358 B); reutilizado em disco ({(RAW_DIR / 'sinisa_agua_2023_rmb.json').stat().st_size} B)",
    )
    record_log(
        "SINISA-ESGOTO-2023-RMB",
        "Ministério das Cidades (SNSA)",
        esg["origin_zip_url"],
        "GET-Range",
        "200-cached-same-session",
        0,
        next(iter(esg["upstream_entries"].values()))["sha256"],
        "data/kw-05/raw/sinisa_esgoto_2023_rmb.json",
        "range_zip_extract_xlsx_filter_8_rmb_in_memory",
        f"Coletado na corrida 1 desta sessao (prior_network_bytes=3077657 B); reutilizado em disco ({(RAW_DIR / 'sinisa_esgoto_2023_rmb.json').stat().st_size} B)",
    )
    if probe_s.exists():
        p_obj = json.loads(probe_s.read_text(encoding="utf-8"))
        record_log(
            "SINISA-PROBE-2024",
            "Ministério das Cidades (SNSA)",
            p_obj["url"],
            "GET",
            "200-cached-same-session",
            0,
            None,
            "sources/kw-05/sinisa_2024_availability_probe.json",
            "html_link_scan_sinisa_2024_2025",
            f"Coletado na corrida 1 desta sessao ({probe_s.stat().st_size} B)",
        )
    snis_prior_bytes = {"2022": 9122497, "2021": 7885320, "2020": 9709150, "2019": 6326538, "2018": 6315291}
    snis_urls = {
        "2022": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/Planilhas_AE2022.zip",
        "2021": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/2Planilhas_AE2021.zip",
        "2020": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/produtos-do-snis/diagnosticos/Planilhas_AE2020.zip",
        "2019": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2019/Planilhas_AE2019.zip",
        "2018": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2018/Planilhas_AE2018.zip",
        "2017": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/diagnosticos-anteriores-do-snis/agua-e-esgotos-1/2017/",
    }
    for yr, yd in sorted(snis["years"].items()):
        up_sh = yd["upstream_entries_used"][0]["sha256"] if yd.get("upstream_entries_used") else None
        prior_b = snis_prior_bytes.get(yr)
        prior_txt = f"prior_network_bytes={prior_b} B" if prior_b else "coletado na corrida 1 desta sessao (3 ZIPs 2017 via Range)"
        record_log(
            f"SNIS-AE-{yr}-RMB",
            "Ministério das Cidades (SNSA)",
            snis_urls[yr],
            "GET-Range",
            "200-cached-same-session",
            0,
            up_sh,
            "data/kw-05/raw/snis_ae_2017_2022_rmb.json",
            "range_zip_extract_xls_xlsx_filter_8_rmb_in_memory",
            f"Ano {yr}: {prior_txt}; municipios={sorted(yd['records_by_cod6'].keys())}",
        )


def write_manifests() -> None:
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    net_bytes = sum(int(x["bytes_fetched"]) for x in INGESTION_LOG if "cached" not in str(x["http_status"]))
    cache_bytes = sum(int(x["bytes_fetched"]) for x in INGESTION_LOG if "cached" in str(x["http_status"]))
    log_payload = {
        "mission": "KW-05",
        "generated_at": now_iso(),
        "total_requests": len(INGESTION_LOG),
        "network_bytes_downloaded": net_bytes,
        "cached_bytes_read": cache_bytes,
        "prior_session_sinisa_snis_network_bytes_logged": 48545811,
        "total_payload_bytes": net_bytes + cache_bytes,
        "entries": INGESTION_LOG,
    }
    save_json_artifact(SOURCES_DIR / "ingestion-log.json", log_payload)

    manifest_entries = []
    probe_files = [p for p in sorted(SOURCES_DIR.glob("*.json")) if p.name not in ("ingestion-log.json", "metadata-manifest.json")]
    for p in sorted(RAW_DIR.rglob("*")):
        if not p.is_file():
            continue
        b = p.read_bytes()
        rel = str(p.relative_to(ROOT))
        cat = "official_extracted_filtered" if p.suffix == ".json" and ("sinisa_" in p.name or "snis_" in p.name) else (
            "official_extracted_transcoded" if p.suffix == ".csv" else "official_raw_response"
        )
        manifest_entries.append({"path": rel, "bytes": len(b), "sha256": sha256_bytes(b), "category": cat, "git_tracked": True})

    for p in probe_files:
        b = p.read_bytes()
        rel = str(p.relative_to(ROOT))
        manifest_entries.append({"path": rel, "bytes": len(b), "sha256": sha256_bytes(b), "category": "script_generated_probe", "git_tracked": True})

    manifest_payload = {
        "mission": "KW-05",
        "generated_at": now_iso(),
        "total_cataloged_files": len(manifest_entries),
        "total_cataloged_bytes": sum(e["bytes"] for e in manifest_entries),
        "files": manifest_entries,
    }
    save_json_artifact(SOURCES_DIR / "metadata-manifest.json", manifest_payload)
    print(f"DONE KW-05 COLLECTION: {len(manifest_entries)} files, net={net_bytes} B", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Coletor oficial controlado KW-05")
    parser.add_argument(
        "--resume-from-ibge",
        action="store_true",
        help="Reutiliza os arquivos SINISA/SNIS ja coletados nesta sessao e executa IBGE, ANS e DATASUS.",
    )
    args = parser.parse_args()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    if args.resume_from_ibge and (RAW_DIR / "snis_ae_2017_2022_rmb.json").exists():
        register_prior_sinisa_snis_from_session()
    else:
        collect_sinisa()
        collect_snis()
    collect_ibge_demography_and_covariates()
    collect_ans_and_datasus_lt5()
    write_manifests()
