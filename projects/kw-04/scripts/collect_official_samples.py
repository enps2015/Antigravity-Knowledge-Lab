#!/usr/bin/env python3
"""Coletor reproduzivel e leve de amostras oficiais para a Missao KW-04.

Regras operacionais:
- Apenas fontes oficiais (IBGE, DATASUS TabNet, SINISA/SNIS, INMET).
- Controle estrito de volume (sem baixar microdados .dbc completos ou ZIPs inteiros do INMET).
- Extracao seletiva do INMET via HTTP Range (EOCD + Diretorio Central + entradas A201/A202).
- Registra logs estruturados e manifesto SHA-256 em sources/kw-04/.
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
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
RAW_DIR = ROOT / "data" / "kw-04" / "raw"
SOURCES_DIR = ROOT / "sources" / "kw-04"

RMB_7_CODES = [
    "1500800",  # Ananindeua
    "1501303",  # Barcarena
    "1501402",  # Belem
    "1501501",  # Benevides
    "1502400",  # Castanhal
    "1504422",  # Marituba
    "1506351",  # Santa Barbara do Para
    "1506500",  # Santa Izabel do Para
]
RMB_6_CODES = [c[:6] for c in RMB_7_CODES]

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Antigravity-Knowledge-Lab-KW04/1.0"}

INGESTION_LOG: list[dict[str, Any]] = []


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def record_log(
    source_id: str,
    agency: str,
    url: str,
    method: str,
    status: int | str,
    bytes_fetched: int,
    output_rel: str | None = None,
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
            "bytes_fetched": bytes_fetched,
            "output_file": output_rel,
            "note": note,
        }
    )


def http_get(url: str, timeout: int = 15, extra_headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
    hdrs = dict(UA)
    if extra_headers:
        hdrs.update(extra_headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, dict(resp.headers), resp.read()


def http_post_form(url: str, params: list[tuple[str, str]], timeout: int = 25) -> tuple[int, bytes]:
    encoded = urllib.parse.urlencode(params, encoding="latin-1").encode("ascii")
    req = urllib.request.Request(url, data=encoded, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read()


def save_raw(rel_name: str, data: bytes) -> Path:
    path = RAW_DIR / rel_name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def save_source_artifact(rel_name: str, data: bytes) -> Path:
    path = SOURCES_DIR / rel_name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not data.endswith(b"\n"):
        data = data + b"\n"
    path.write_bytes(data)
    return path


def collect_ibge() -> None:
    # 1. RMB Localidades 00601
    url_rmb = "https://servicodados.ibge.gov.br/api/v1/localidades/regioes-metropolitanas/00601"
    st, _, data = http_get(url_rmb)
    save_raw("ibge_rmb_00601.json", data)
    record_log("IBGE-RMB-00601", "IBGE", url_rmb, "GET", st, len(data), "data/kw-04/raw/ibge_rmb_00601.json")

    muns = ",".join(RMB_7_CODES)
    sidra_specs = [
        (
            "IBGE-SIDRA-6579",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2017|2018|2019|2020|2021|2022|2023|2024|2025|2026/variaveis/9324?localidades=N6[{muns}]",
            "ibge_sidra_6579_pop_est_rmb.json",
            "Estimativas anuais de populacao 2017-2026 (nota: Censo 2022 ausente em 6579 se aplicavel)",
        ),
        (
            "IBGE-SIDRA-4714",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/all?localidades=N6[{muns}]",
            "ibge_sidra_4714_censo2022_pop_area_rmb.json",
            "Censo 2022: populacao residente, area territorial e densidade demografica",
        ),
        (
            "IBGE-SIDRA-6803",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/6803/periodos/2022/variaveis/all?localidades=N6[{muns}]&classificacao=1821[all]",
            "ibge_sidra_6803_censo2022_agua_rmb.json",
            "Censo 2022: domicilios por ligacao a rede geral e principal forma de abastecimento de agua",
        ),
        (
            "IBGE-SIDRA-6805",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/6805/periodos/2022/variaveis/all?localidades=N6[{muns}]&classificacao=11558[all]",
            "ibge_sidra_6805_censo2022_esgoto_rmb.json",
            "Censo 2022: domicilios por tipo de esgotamento sanitario",
        ),
        (
            "IBGE-SIDRA-9514",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9514/periodos/2022/variaveis/93?localidades=N6[{muns}]&classificacao=2[all]|287[93070,93084,93085,93086,93087,93088,93089,93090,93091,93092,93093,93094,93095,93096,93097,93098,49108,49109,60040,60041,6653]",
            "ibge_sidra_9514_censo2022_idade_sexo_rmb.json",
            "Censo 2022: populacao residente por grupo de idade e sexo",
        ),
    ]
    for sid, url, fname, note in sidra_specs:
        try:
            st, _, data = http_get(url, timeout=20)
            save_raw(fname, data)
            record_log(sid, "IBGE", url, "GET", st, len(data), f"data/kw-04/raw/{fname}", note)
        except urllib.error.HTTPError as e:
            # fallback without explicit classificacao IDs if needed
            if "classificacao=" in url:
                base_url = url.split("&classificacao=")[0]
                st2, _, data2 = http_get(base_url, timeout=20)
                save_raw(fname, data2)
                record_log(sid, "IBGE", base_url, "GET", st2, len(data2), f"data/kw-04/raw/{fname}", f"{note} (fallback sem classificacao apos HTTP {e.code})")
            else:
                record_log(sid, "IBGE", url, "GET", e.code, 0, None, f"Erro HTTP {e.code}")


def parse_tabnet_def_metadata(def_name: str) -> tuple[dict[str, str], list[str]]:
    url = f"http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sih/cnv/{def_name}"
    st, _, raw = http_get(url, timeout=15)
    txt = raw.decode("latin-1", errors="replace")

    m_mun = re.search(r'<select[^>]*name="SMunic[^"]*"[^>]*>(.*?)</select>', txt, re.I | re.S)
    mun_map: dict[str, str] = {}
    if m_mun:
        for val, lbl in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_mun.group(1), re.I):
            c6 = lbl.strip()[:6]
            if c6 in RMB_6_CODES:
                mun_map[c6] = val

    m_arq = re.search(r'<select[^>]*name="Arquivos"[^>]*>(.*?)</select>', txt, re.I | re.S)
    arquivos: list[str] = []
    if m_arq:
        for val, _ in re.findall(r'<option[^>]*value="([^"]+)"[^>]*>([^<]+)', m_arq.group(1), re.I):
            # pega 2017-2026: nrpa1701..nrpa2609 ou nipa1701..nipa2609
            m_yr = re.search(r'(\d{2})\d{2}\.dbf$', val, re.I)
            if m_yr and 17 <= int(m_yr.group(1)) <= 26:
                arquivos.append(val)

    record_log(f"DATASUS-DEF-{def_name}", "DATASUS", url, "GET", st, len(raw), None, f"Metadados formulario {def_name}: {len(arquivos)} arquivos 2017-2026")
    return mun_map, arquivos


def extract_tabnet_pre_csv(raw_html: bytes) -> str:
    txt = raw_html.decode("latin-1", errors="replace")
    m = re.search(r"<pre>(.*?)</pre>", txt, re.I | re.S)
    if not m:
        raise RuntimeError(f"TabNet response sem <pre>: {txt[:400]}")
    pre = html.unescape(m.group(1)).replace("\r\n", "\n").strip()
    return pre + "\n"


def collect_datasus() -> None:
    nrpa_muns, nrpa_files = parse_tabnet_def_metadata("nrpa.def")
    nipa_muns, nipa_files = parse_tabnet_def_metadata("nipa.def")

    nrpa_files_21_23 = [f for f in nrpa_files if re.search(r'(21|22|23)\d{2}\.dbf$', f, re.I)]
    nrpa_files_24_26 = [f for f in nrpa_files if re.search(r'(24|25|26)\d{2}\.dbf$', f, re.I)]
    nrpa_files_2024 = [f for f in nrpa_files if re.search(r'24\d{2}\.dbf$', f, re.I)]

    cid_a00_a09 = [("SLista_Morb__CID-10", str(i)) for i in range(1, 7)]

    queries = [
        ("DATASUS-NRPA-ANUAL-ATEND", "nrpa.def", "Município", "Ano_atendimento", nrpa_files, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_anual.csv", "Residencia RMB x Ano_atendimento (arquivos 2017-Set/2026)"),
        ("DATASUS-NRPA-ANUAL-PROC", "nrpa.def", "Município", "Ano_processamento", nrpa_files, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_anual_proc.csv", "Residencia RMB x Ano_processamento (arquivos 2017-Set/2026)"),
        ("DATASUS-NIPA-ANUAL-ATEND", "nipa.def", "Município", "Ano_atendimento", nipa_files, nipa_muns, "datasus_tabnet_nipa_a00_a09_anual.csv", "Local internacao RMB x Ano_atendimento (arquivos 2017-Set/2026)"),
        ("DATASUS-NRPA-MENSAL-21-23", "nrpa.def", "Município", "Ano/mês_atendimento", nrpa_files_21_23, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_mensal_2021_2023.csv", "Residencia RMB x Ano/mes_atendimento (arquivos proc. 2021-2023)"),
        ("DATASUS-NRPA-MENSAL-24-26", "nrpa.def", "Município", "Ano/mês_atendimento", nrpa_files_24_26, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_mensal_2024_2026.csv", "Residencia RMB x Ano/mes_atendimento (arquivos proc. 2024-Set/2026)"),
        ("DATASUS-NRPA-CID-SUBGRUPOS", "nrpa.def", "Lista_Morb__CID-10", "Ano_atendimento", nrpa_files, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_cid_subgrupos.csv", "Subgrupos Lista Morb A00-A09 na RMB x Ano_atendimento (2017-Set/2026)"),
        ("DATASUS-NRPA-FAIXA-ETARIA", "nrpa.def", "Município", "Faixa_Etária_1", nrpa_files, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_faixa_etaria.csv", "Residencia RMB x Faixa Etaria 1 acumulado 2017-Set/2026"),
        ("DATASUS-NRPA-FAIXA-ETARIA-2024", "nrpa.def", "Município", "Faixa_Etária_1", nrpa_files_2024, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_faixa_etaria_2024.csv", "Residencia RMB x Faixa Etaria 1 apenas arquivos proc. 2024 (diagnostico de celulas pequenas anuais)"),
        ("DATASUS-NRPA-SEXO", "nrpa.def", "Município", "Sexo", nrpa_files, nrpa_muns, "datasus_tabnet_nrpa_a00_a09_sexo.csv", "Residencia RMB x Sexo (2017-Set/2026)"),
    ]

    for sid, def_file, linha, coluna, files, muns, out_name, note in queries:
        url = f"http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/{def_file}"
        params: list[tuple[str, str]] = [
            ("Linha", linha),
            ("Coluna", coluna),
            ("Incremento", "Internações"),
            ("zeradas", "exibirlz"),
            ("formato", "prn"),
            ("mostre", "Mostra"),
        ]
        params.extend([("Arquivos", f) for f in files])
        params.extend(cid_a00_a09)
        params.extend([("SMunicípio", v) for v in muns.values()])

        st, raw_html = http_post_form(url, params, timeout=20)
        pre_text = extract_tabnet_pre_csv(raw_html)
        lines = pre_text.splitlines()
        kept = []
        for idx, line in enumerate(lines):
            if idx == 0 or line.startswith('"Total"'):
                kept.append(line)
            elif linha == "Município" and any(line.startswith(f'"{c} ') for c in RMB_6_CODES):
                kept.append(line)
            elif linha == "Lista_Morb__CID-10" and line.startswith('".. ') and not re.match(r'^"[^"]+";(?:-;)*-$', line):
                kept.append(line)
        out_bytes = ("\n".join(kept) + "\n").encode("utf-8")

        save_raw(out_name, out_bytes)
        record_log(sid, "DATASUS", url, "POST", st, len(raw_html), f"data/kw-04/raw/{out_name}", f"{note}; saved_bytes={len(out_bytes)}")
        print(f"[DATASUS] {out_name}: {len(kept)} linhas", flush=True)
        time.sleep(0.2)


def collect_sinisa_snis() -> None:
    pdfs = [
        ("SINISA-PDF-IND-AGUA", "Ministério das Cidades (SNSA)", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/INDICADORES_SINISA_ABASTECIMENTO_DE_AGUA_2024_v2.pdf", "sinisa_indicadores_agua_2024_v2.pdf"),
        ("SINISA-PDF-IND-ESGOTO", "Ministério das Cidades (SNSA)", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/arquivos/INDICADORES_SINISA_ESGOTAMENTOSANITRIO_2024_V2.pdf", "sinisa_indicadores_esgoto_2024_v2.pdf"),
        ("SINISA-PDF-GLOSS-AGUA", "Ministério das Cidades (SNSA)", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/GlossriodeIndicadores_GUA_2024.pdf", "sinisa_glossario_indicadores_agua_2024.pdf"),
        ("SINISA-PDF-GLOSS-ESGOTO", "Ministério das Cidades (SNSA)", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/GlossrioIndicadores_ESGOTO_2024.pdf", "sinisa_glossario_indicadores_esgoto_2024.pdf"),
        ("DATASUS-PDF-NOTA-SIH", "DATASUS / Ministério da Saúde", "http://tabnet.datasus.gov.br/cgi/sih/Morb_geral_loc_res_2008.pdf", "datasus_nota_tecnica_sih_2008.pdf"),
    ]
    extracted: dict[str, Any] = {}
    for sid, agency_name, url, fname in pdfs:
        try:
            cached = RAW_DIR / fname
            if cached.exists() and cached.stat().st_size > 10000:
                data = cached.read_bytes()
                st = "200-cached"
            else:
                st_r, hdr_r, _ = http_get(url, timeout=8, extra_headers={"Range": "bytes=0-15"})
                cr = hdr_r.get("Content-Range", "")
                total_bytes = int(cr.split("/")[-1]) if "/" in cr else None
                if total_bytes is not None and total_bytes > 2_000_000:
                    record_log(sid, agency_name, url, "GET-Range", st_r, 16, None, f"Pulou download: tamanho {total_bytes} > 2 MB")
                    continue
                st, _, data = http_get(url, timeout=12)
                save_raw(fname, data)
            reader = PdfReader(io.BytesIO(data))
            full_text = "\n".join((page.extract_text() or "") for page in reader.pages)
            codes_found = sorted(set(re.findall(r"\b(?:IAG|IES|IAS|IAD|IGM|IRS|DFE|GTA|GTE|IN|DT_INTER|MUNIC_RES|MUNIC_MOV|IDENT)\w*\b", full_text)))
            snippets: dict[str, str] = {}
            for code in ["IAG0001", "IAG0002", "IAG2013", "IES0001", "IES2001", "IES2002", "IES2003", "IES2004", "IES1008", "IES1009", "DFE0001", "IN055", "IN023", "IN049", "IN056", "IN046", "IN016", "DT_INTER", "MUNIC_RES", "Ano/mês"]:
                idx = full_text.find(code)
                if idx != -1:
                    snippets[code] = re.sub(r"\s+", " ", full_text[max(0, idx - 60):min(len(full_text), idx + 450)]).strip()
            extracted[fname] = {
                "url": url,
                "bytes": len(data),
                "pages": len(reader.pages),
                "codes_detected_sample": codes_found[:50],
                "codes_total": len(codes_found),
                "target_code_snippets": snippets,
            }
            record_log(sid, agency_name, url, "GET", st, len(data), f"data/kw-04/raw/{fname}", f"PDF oficial lido via pypdf ({len(reader.pages)} pags, {len(codes_found)} termos)")
            print(f"[PDF] {fname}: {len(reader.pages)} pags, {len(codes_found)} termos", flush=True)
        except Exception as e:
            record_log(sid, agency_name, url, "GET", "ERR", 0, None, str(e))
            print(f"[PDF ERR] {fname}: {e}", flush=True)

    probe_meta: dict[str, Any] = {"pdf_extracted": extracted, "portal_probes": {}, "archive_sizes": {}}
    for label, purl in [
        ("sinisa_planilhas", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/planilhas-de-informacoes-e-indicadores"),
        ("snis_dados_abertos", "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/snis/dados-abertos"),
    ]:
        try:
            st, _, raw = http_get(purl, timeout=8)
            t = raw.decode("utf-8", errors="replace")
            links = sorted(set(re.findall(r'https?://[^\s"\'<>]+(?:\.xlsx|\.xls|\.zip|\.csv|\.pdf|indicador|planilha|serie|sinisa|snis)[^\s"\'<>]*', t, re.I)))
            probe_meta["portal_probes"][label] = {"url": purl, "http_status": st, "links_found": links[:40]}
            record_log(f"SNSA-PROBE-{label}", "Min. Cidades (SNSA)", purl, "GET", st, len(raw), None, f"{len(links)} links detectados")
            print(f"[PORTAL] {label}: HTTP {st}, {len(links)} links", flush=True)
        except Exception as e:
            probe_meta["portal_probes"][label] = {"url": purl, "error": str(e)}
            record_log(f"SNSA-PROBE-{label}", "Min. Cidades (SNSA)", purl, "GET", "ERR", 0, None, str(e))
            print(f"[PORTAL ERR] {label}: {e}", flush=True)

    zip_url = "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/arquivos/SINISA_Resultados_Ref2023.zip"
    try:
        st, hdr, _ = http_get(zip_url, timeout=8, extra_headers={"Range": "bytes=0-15"})
        probe_meta["archive_sizes"]["SINISA_Resultados_Ref2023.zip"] = {"url": zip_url, "http_status": st, "content_range": hdr.get("Content-Range"), "content_length": hdr.get("Content-Length")}
        record_log("SINISA-ZIP-PROBE", "Min. Cidades (SNSA)", zip_url, "GET-Range", st, 16, None, f"Content-Range={hdr.get('Content-Range')}")
        print(f"[ZIP-SIZE] SINISA_Resultados_Ref2023.zip: {hdr.get('Content-Range')}", flush=True)
    except Exception as e:
        probe_meta["archive_sizes"]["SINISA_Resultados_Ref2023.zip"] = {"url": zip_url, "error": str(e)}
        record_log("SINISA-ZIP-PROBE", "Min. Cidades (SNSA)", zip_url, "GET-Range", "ERR", 0, None, str(e))
        print(f"[ZIP-SIZE ERR] SINISA_Resultados_Ref2023.zip: {e}", flush=True)

    out_bytes = json.dumps(probe_meta, ensure_ascii=False, indent=2).encode("utf-8")
    save_source_artifact("sinisa_snis_catalog_probe.json", out_bytes)


def extract_inmet_entries_via_range(year: int, target_codes: tuple[str, ...] = ("A201", "A202")) -> dict[str, Any]:
    url = f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{year}.zip"
    info: dict[str, Any] = {"year": year, "url": url, "entries": {}}
    st0, hdr0, _ = http_get(url, timeout=15, extra_headers={"Range": "bytes=0-0"})
    cr = hdr0.get("Content-Range", "")
    if "/" not in cr:
        info["error"] = f"Sem Content-Range: HTTP {st0}"
        return info
    total_size = int(cr.split("/")[-1])
    info["zip_total_bytes"] = total_size

    tail_len = min(131072, total_size)
    st1, _, tail = http_get(url, timeout=15, extra_headers={"Range": f"bytes={total_size - tail_len}-{total_size - 1}"})
    bytes_dl = len(tail) + 1
    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos < 0:
        info["error"] = "EOCD nao encontrado nos ultimos 128 KB"
        return info
    _, _, _, n_entries, cd_size, cd_offset, _ = struct.unpack("<HHHHIIH", tail[eocd_pos + 4:eocd_pos + 22])
    info["zip_entries_count"] = n_entries

    # If CD is completely inside tail:
    tail_start = total_size - tail_len
    if cd_offset >= tail_start and cd_offset + cd_size <= total_size:
        cd_data = tail[cd_offset - tail_start:cd_offset - tail_start + cd_size]
    else:
        st_cd, _, cd_data = http_get(url, timeout=20, extra_headers={"Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}"})
        bytes_dl += len(cd_data)

    # Parse Central Directory
    pos = 0
    matched: list[tuple[str, str, int, int, int, int, int]] = []
    while pos + 46 <= len(cd_data):
        if cd_data[pos:pos + 4] != b"PK\x01\x02":
            break
        comp_method, _, _, crc32_expected, comp_size, uncomp_size, fname_len, extra_len, cmt_len, _, _, _, lfh_offset = struct.unpack(
            "<HHHIIIHHHHHII", cd_data[pos + 10:pos + 46]
        )
        raw_name = cd_data[pos + 46:pos + 46 + fname_len]
        fname = raw_name.decode("cp437", errors="replace")
        pos += 46 + fname_len + extra_len + cmt_len
        for code in target_codes:
            if f"_{code}_" in fname.upper() or fname.upper().startswith(f"{code}_"):
                matched.append((code, fname, comp_method, crc32_expected, comp_size, uncomp_size, lfh_offset))

    for code, fname, comp_method, crc32_expected, comp_size, uncomp_size, lfh_offset in matched:
        # Fetch Local File Header + compressed payload
        fetch_end = lfh_offset + 30 + len(fname) + 512 + comp_size
        st_f, _, chunk = http_get(url, timeout=25, extra_headers={"Range": f"bytes={lfh_offset}-{fetch_end}"})
        bytes_dl += len(chunk)
        if chunk[:4] != b"PK\x03\x04":
            info["entries"][code] = {"zip_entry": fname, "error": "LFH assinatura invalida"}
            continue
        l_fname_len, l_extra_len = struct.unpack("<HH", chunk[26:30])
        data_start = 30 + l_fname_len + l_extra_len
        comp_payload = chunk[data_start:data_start + comp_size]
        if comp_method == 8:
            raw_csv = zlib.decompress(comp_payload, -zlib.MAX_WBITS)
        elif comp_method == 0:
            raw_csv = comp_payload
        else:
            info["entries"][code] = {"zip_entry": fname, "error": f"Metodo compressao nao suportado: {comp_method}"}
            continue
        crc_actual = zlib.crc32(raw_csv) & 0xFFFFFFFF
        if len(raw_csv) != uncomp_size or crc_actual != crc32_expected:
            info["entries"][code] = {
                "zip_entry": fname,
                "error": f"CRC/size mismatch: got len={len(raw_csv)}/{uncomp_size}, crc={crc_actual:#x}/{crc32_expected:#x}",
            }
            continue
        out_csv_name = f"inmet_{code}_{year}.csv"
        save_raw(out_csv_name, raw_csv)
        print(f"[INMET] {out_csv_name}: {len(raw_csv)} bytes (CRC OK)", flush=True)
        info["entries"][code] = {
            "zip_entry": fname,
            "saved_file": f"data/kw-04/raw/{out_csv_name}",
            "compressed_bytes": comp_size,
            "uncompressed_bytes": len(raw_csv),
            "crc32": f"{crc_actual:08x}",
            "sha256": sha256_bytes(raw_csv),
        }
    info["total_range_bytes_downloaded"] = bytes_dl
    extracted_paths = [
        info["entries"][code]["saved_file"]
        for code in sorted(info["entries"])
        if "saved_file" in info["entries"][code]
    ]
    INGESTION_LOG.append(
        {
            "timestamp": now_iso(),
            "source_id": f"INMET-RANGE-{year}",
            "agency": "INMET",
            "url": url,
            "method": "GET-Range",
            "http_status": 206,
            "bytes_fetched": bytes_dl,
            "output_file": None,
            "output_files": extracted_paths,
            "transformation": "selective_zip_range_extraction_with_crc32_verification",
            "note": f"ZIP BR={total_size} bytes ({n_entries} estacoes); baixados apenas {bytes_dl} bytes ({len(matched)} entradas RMB extraidas)",
        }
    )
    return info


def collect_inmet() -> None:
    # 1. Station catalogs T (automatic) and M (conventional)
    for kind, out_name in [("T", "inmet_estacoes_T_pa.json"), ("M", "inmet_estacoes_M_pa.json")]:
        url = f"https://apitempo.inmet.gov.br/estacoes/{kind}"
        st, _, raw = http_get(url, timeout=20)
        all_est = json.loads(raw.decode("utf-8"))
        pa_est = [e for e in all_est if e.get("SG_ESTADO") == "PA"]
        payload = {
            "source_url": url,
            "catalog_type": kind,
            "brazil_total_stations": len(all_est),
            "pa_total_stations": len(pa_est),
            "pa_stations": pa_est,
        }
        out_b = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        save_raw(out_name, out_b)
        record_log(f"INMET-CAT-{kind}", "INMET", url, "GET", st, len(raw), f"data/kw-04/raw/{out_name}", f"BR={len(all_est)}, PA={len(pa_est)}")

    # 2. Selective HTTP Range extraction of A201 and A202 across 2017..2025
    years_summary = []
    for yr in range(2017, 2026):
        try:
            years_summary.append(extract_inmet_entries_via_range(yr))
        except Exception as e:
            years_summary.append({"year": yr, "error": str(e)})
            record_log(f"INMET-RANGE-{yr}", "INMET", f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{yr}.zip", "GET-Range", "ERR", 0, None, str(e))
        time.sleep(0.2)

    save_source_artifact("inmet_rmb_range_summary.json", json.dumps(years_summary, ensure_ascii=False, indent=2).encode("utf-8"))


def classify_catalog_file(rel_path: str) -> tuple[str, bool]:
    name = Path(rel_path).name
    if rel_path.startswith("sources/kw-04/") and name in ("inmet_rmb_range_summary.json", "sinisa_snis_catalog_probe.json"):
        return "script_generated_probe", True
    if name.startswith("datasus_tabnet_") and name.endswith(".csv"):
        return "official_extracted_transcoded", True
    if name in ("inmet_estacoes_M_pa.json", "inmet_estacoes_T_pa.json"):
        return "filtered_repackaged_catalog", True
    if name.startswith(("inmet_A201_", "inmet_A202_")) and name.endswith(".csv"):
        return "official_raw_response", False
    return "official_raw_response", True


def write_manifests() -> None:
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    log_path = SOURCES_DIR / "ingestion-log.json"
    network_bytes = sum(int(x.get("bytes_fetched", 0)) for x in INGESTION_LOG if str(x.get("http_status")) != "200-cached")
    cached_bytes = sum(int(x.get("bytes_fetched", 0)) for x in INGESTION_LOG if str(x.get("http_status")) == "200-cached")
    log_payload = {
        "mission": "KW-04",
        "generated_at": now_iso(),
        "versioning_policy": "Option C (Hybrid)",
        "total_requests": len(INGESTION_LOG),
        "network_bytes_downloaded": network_bytes,
        "cached_bytes_read": cached_bytes,
        "total_payload_bytes": network_bytes + cached_bytes,
        "probe_artifacts": [
            "sources/kw-04/inmet_rmb_range_summary.json",
            "sources/kw-04/sinisa_snis_catalog_probe.json",
        ],
        "entries": INGESTION_LOG,
    }
    log_path.write_text(json.dumps(log_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    catalog_paths = sorted(
        list(p for p in RAW_DIR.rglob("*") if p.is_file())
        + [p for p in (SOURCES_DIR / "inmet_rmb_range_summary.json", SOURCES_DIR / "sinisa_snis_catalog_probe.json") if p.is_file()],
        key=lambda x: str(x.relative_to(ROOT)),
    )
    manifest_files = []
    for p in catalog_paths:
        rel = str(p.relative_to(ROOT))
        raw = p.read_bytes()
        category, git_tracked = classify_catalog_file(rel)
        entry: dict[str, Any] = {
            "path": rel,
            "bytes": len(raw),
            "sha256": sha256_bytes(raw),
            "category": category,
            "git_tracked": git_tracked,
        }
        if not git_tracked:
            parts = p.stem.split("_")
            entry["station"] = parts[1]
            entry["year"] = int(parts[2])
            entry["origin_url"] = f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{parts[2]}.zip"
            entry["acquisition_method"] = "HTTP Range (EOCD + Diretorio Central + LFH/DEFLATE + CRC-32)"
            entry["git_exclusion_policy"] = "Excluido do Git pela Politica Hibrida (Opcao C) via .gitignore; reidratavel com checksum obrigatorio"
            entry["rehydration_command"] = "uv run --project projects/kw-04 python projects/kw-04/scripts/collect_official_samples.py --rehydrate-inmet"
        manifest_files.append(entry)

    versioned = [f for f in manifest_files if f["git_tracked"]]
    excluded = [f for f in manifest_files if not f["git_tracked"]]
    manifest_payload = {
        "mission": "KW-04",
        "generated_at": now_iso(),
        "versioning_policy": "Option C (Hybrid)",
        "total_cataloged_files": len(manifest_files),
        "versioned_files_count": len(versioned),
        "gitignored_rehydratable_files_count": len(excluded),
        "raw_files_count": len([f for f in manifest_files if f["path"].startswith("data/kw-04/raw/")]),
        "raw_total_bytes": sum(f["bytes"] for f in manifest_files if f["path"].startswith("data/kw-04/raw/")),
        "total_cataloged_bytes": sum(f["bytes"] for f in manifest_files),
        "versioned_bytes": sum(f["bytes"] for f in versioned),
        "gitignored_rehydratable_bytes": sum(f["bytes"] for f in excluded),
        "files": manifest_files,
    }
    (SOURCES_DIR / "metadata-manifest.json").write_text(
        json.dumps(manifest_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"DONE: {len(manifest_files)} cataloged files ({len(versioned)} git-tracked, {len(excluded)} rehydratable INMET).")


def rehydrate_inmet() -> None:
    """Reidrata exclusivamente os 18 CSVs horarios do INMET fora do Git, conferindo bytes e SHA-256."""
    manifest_path = SOURCES_DIR / "metadata-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    targets = [f for f in manifest["files"] if not f.get("git_tracked", True)]
    if not targets:
        raise RuntimeError("Nenhum arquivo INMET reidratavel encontrado no manifesto.")

    by_year: dict[int, list[dict[str, Any]]] = {}
    for entry in targets:
        p = ROOT / entry["path"]
        if p.exists():
            raw = p.read_bytes()
            if len(raw) == entry["bytes"] and sha256_bytes(raw) == entry["sha256"]:
                print(f"[OK-CACHED] {entry['path']} ({len(raw)} B)")
                continue
        by_year.setdefault(int(entry["year"]), []).append(entry)

    for yr, entries in sorted(by_year.items()):
        codes = tuple(sorted({e["station"] for e in entries}))
        extract_inmet_entries_via_range(yr, target_codes=codes)
        for entry in entries:
            p = ROOT / entry["path"]
            if not p.exists():
                raise RuntimeError(f"Falha na reidratacao: arquivo ausente {entry['path']}")
            raw = p.read_bytes()
            actual_sha = sha256_bytes(raw)
            if len(raw) != entry["bytes"] or actual_sha != entry["sha256"]:
                raise RuntimeError(
                    f"Divergencia de integridade apos reidratacao em {entry['path']}: "
                    f"bytes {len(raw)}!={entry['bytes']} ou sha256 {actual_sha}!={entry['sha256']}"
                )
            print(f"[REHYDRATED-OK] {entry['path']} ({len(raw)} B, SHA-256 verificado)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Coletor oficial e reidratacao INMET (KW-04)")
    parser.add_argument(
        "--rehydrate-inmet",
        action="store_true",
        help="Reidrata apenas os 18 CSVs horarios INMET ignorados pelo Git conferindo bytes e SHA-256.",
    )
    args = parser.parse_args()
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if args.rehydrate_inmet:
        rehydrate_inmet()
    else:
        collect_ibge()
        collect_datasus()
        collect_sinisa_snis()
        collect_inmet()
        write_manifests()
