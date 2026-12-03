"""Blocos B5 e B6 (KW-08): Coleta INMET 2025/2026 (PA + Haversine) e sonda publica ANA HydroWeb."""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import re
import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
RAW_INMET = ROOT / "data/kw-08/raw/inmet"
RAW_EXTRA = ROOT / "data/kw-08/raw/inmet_pa_extra"
RAW_ANA = ROOT / "data/kw-08/raw/ana"
INTERIM = ROOT / "data/kw-08/interim"
SRC08 = ROOT / "sources/kw-08"

# Coordenadas referencia aproximadas das sedes municipais da RMB (IBGE/KW-04)
RMB_SEDES: list[tuple[str, str, float, float]] = [
    ("1501402", "Belém", -1.4558, -48.5044),
    ("1500800", "Ananindeua", -1.3656, -48.3722),
    ("1504422", "Marituba", -1.3600, -48.3419),
    ("1501501", "Benevides", -1.3614, -48.2447),
    ("1506351", "Santa Bárbara do Pará", -1.2244, -48.2944),
    ("1506500", "Santa Izabel do Pará", -1.2986, -48.1606),
    ("1502400", "Castanhal", -1.2969, -47.9219),
    ("1501303", "Barcarena", -1.5058, -48.6258),
]


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def curl_bytes(url: str, range_spec: str | None = None, timeout: int = 60) -> bytes:
    cmd = ["curl", "-4", "-fsSL", "--http1.1", "-A", "Mozilla/5.0", "--retry", "3", "--retry-delay", "2", "--max-time", str(timeout)]
    if range_spec:
        cmd.extend(["-r", range_spec])
    cmd.append(url)
    res = subprocess.run(cmd, check=True, capture_output=True)
    return res.stdout


def curl_content_length(url: str, timeout: int = 45) -> int:
    # HEAD retorna 403/bloq em alguns portais; Range 0-0 + -D - retorna Content-Range confiavel
    cmd = ["curl", "-4", "-sS", "--http1.1", "-A", "Mozilla/5.0", "--retry", "3", "--retry-delay", "2", "-r", "0-0", "-D", "-", "-o", "/dev/null", "--max-time", str(timeout), url]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    for line in res.stdout.splitlines():
        if line.lower().startswith("content-range:"):
            # Ex: content-range: bytes 0-0/89212345
            m = re.search(r"/(\d+)\s*$", line.strip())
            if m:
                return int(m.group(1))
    raise RuntimeError(f"Nao foi possivel obter Content-Range de {url}:\n{res.stdout}")


def parse_zip_central_dir(url: str) -> tuple[int, int, list[dict[str, Any]]]:
    total = curl_content_length(url)
    tail_len = min(65557, total)
    tail_start = total - tail_len
    tail = curl_bytes(url, f"{tail_start}-{total - 1}")
    eocd_idx = tail.rfind(b"PK\x05\x06")
    if eocd_idx == -1:
        raise RuntimeError(f"EOCD nao encontrado em {url}")
    _, _, _, _, _, cd_size, cd_offset, _ = struct.unpack("<IHHHHIIH", tail[eocd_idx : eocd_idx + 22])
    cd_bytes = curl_bytes(url, f"{cd_offset}-{cd_offset + cd_size - 1}")
    pos = 0
    entries: list[dict[str, Any]] = []
    while pos + 46 <= len(cd_bytes):
        sig = cd_bytes[pos : pos + 4]
        if sig != b"PK\x01\x02":
            break
        fields = struct.unpack("<IHHHHHHIIIHHHHHII", cd_bytes[pos : pos + 46])
        flags = fields[3]
        comp_method = fields[4]
        crc32 = fields[7]
        comp_size = fields[8]
        uncomp_size = fields[9]
        fn_len, ex_len, cm_len = fields[10], fields[11], fields[12]
        local_offset = fields[16]
        raw_name = cd_bytes[pos + 46 : pos + 46 + fn_len]
        enc = "utf-8" if (flags & 0x800) else "cp437"
        name = raw_name.decode(enc, errors="replace")
        entries.append(
            {
                "name": name,
                "comp_method": comp_method,
                "crc32": crc32,
                "comp_size": comp_size,
                "uncomp_size": uncomp_size,
                "local_offset": local_offset,
            }
        )
        pos += 46 + fn_len + ex_len + cm_len
    return total, cd_size, entries


def extract_zip_entry_via_range(url: str, entry: dict[str, Any]) -> tuple[bytes, int]:
    off = entry["local_offset"]
    # Pede header local (30 + margem generosa de nome/extra) + payload comprimido
    span = 30 + len(entry["name"].encode("utf-8")) + 256 + entry["comp_size"]
    blob = curl_bytes(url, f"{off}-{off + span - 1}")
    if blob[:4] != b"PK\x03\x04":
        raise RuntimeError(f"Local file header invalido para {entry['name']}")
    _, _, _, _, _, _, _, _, _, fn_len, ex_len = struct.unpack("<IHHHHHIIIHH", blob[:30])
    data_start = 30 + fn_len + ex_len
    comp_data = blob[data_start : data_start + entry["comp_size"]]
    if entry["comp_method"] == 0:
        raw = comp_data
    elif entry["comp_method"] == 8:
        raw = zlib.decompress(comp_data, -zlib.MAX_WBITS)
    else:
        raise RuntimeError(f"Metodo compressao ZIP nao suportado: {entry['comp_method']}")
    if zlib.crc32(raw) != entry["crc32"]:
        raise RuntimeError(f"CRC32 divergente para {entry['name']}")
    return raw, len(blob)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def parse_inmet_csv(raw: bytes) -> dict[str, Any]:
    text = raw.decode("latin-1", errors="replace")
    lines = text.splitlines()
    meta: dict[str, str] = {}
    hdr_idx = None
    for idx, line in enumerate(lines[:15]):
        if line.startswith("Data;Hora UTC"):
            hdr_idx = idx
            break
        if ";" in line:
            k, v = line.split(";", 1)
            meta[k.strip().rstrip(":")] = v.strip()

    def _pfloat(s: str) -> float | None:
        t = s.strip().replace(",", ".")
        if not t or t in ("-9999", "-9999.0"):
            return None
        try:
            return float(t)
        except ValueError:
            return None

    lat = _pfloat(meta.get("LATITUDE", ""))
    lon = _pfloat(meta.get("LONGITUDE", ""))

    total_rows = 0
    valid_precip = 0
    valid_temp = 0
    precip_sum = 0.0
    temps_clean: list[float] = []
    temp_anom_lt15 = 0
    dates: list[str] = []

    if hdr_idx is not None and hdr_idx + 1 < len(lines):
        header = [c.strip() for c in lines[hdr_idx].split(";")]
        p_idx = next((i for i, c in enumerate(header) if "PRECIPITA" in c.upper()), 2)
        t_idx = next((i for i, c in enumerate(header) if "TEMPERATURA DO AR" in c.upper() or "BULBO SECO" in c.upper()), 7)
        for line in lines[hdr_idx + 1 :]:
            if not line.strip():
                continue
            parts = line.split(";")
            total_rows += 1
            if parts and parts[0]:
                dates.append(parts[0].strip())
            if p_idx < len(parts):
                pv = _pfloat(parts[p_idx])
                if pv is not None and pv >= 0:
                    valid_precip += 1
                    precip_sum += pv
            if t_idx < len(parts):
                tv = _pfloat(parts[t_idx])
                if tv is not None:
                    valid_temp += 1
                    if tv < 15.0:
                        temp_anom_lt15 += 1
                    else:
                        temps_clean.append(tv)

    comp_p = round(100.0 * valid_precip / total_rows, 2) if total_rows else 0.0
    comp_t = round(100.0 * valid_temp / total_rows, 2) if total_rows else 0.0
    return {
        "estacao": meta.get("ESTACAO", ""),
        "codigo": meta.get("CODIGO (WMI)", meta.get("CODIGO", "")),
        "uf": meta.get("UF", ""),
        "latitude": lat,
        "longitude": lon,
        "data_fundacao": meta.get("DATA DE FUNDACAO", ""),
        "total_registros_horarios": total_rows,
        "data_inicio": min(dates) if dates else "",
        "data_fim": max(dates) if dates else "",
        "precip_validos": valid_precip,
        "precip_completude_pct": comp_p,
        "precip_total_mm": round(precip_sum, 1),
        "temp_validos": valid_temp,
        "temp_completude_pct": comp_t,
        "temp_anomalias_lt15c": temp_anom_lt15,
        "temp_media_c_limpa": round(sum(temps_clean) / len(temps_clean), 2) if temps_clean else None,
    }


def collect_inmet(records: list[dict[str, Any]]) -> None:
    print("== B5: Coletando INMET 2025 e 2026 (UF PA completo + distancias RMB) ==", flush=True)
    RAW_INMET.mkdir(parents=True, exist_ok=True)
    RAW_EXTRA.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    kw04_manifest = json.loads((ROOT / "sources/kw-04/metadata-manifest.json").read_text(encoding="utf-8"))
    kw04_by_path = {e["path"]: e for e in kw04_manifest["files"]}

    cov_rows: list[dict[str, Any]] = []
    pa_raw_cache: dict[tuple[int, str], tuple[dict[str, Any], bytes, str, int, dict[str, Any]]] = {}

    for year in (2025, 2026):
        url = f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{year}.zip"
        tot, cd_sz, entries = parse_zip_central_dir(url)
        pa_entries = [e for e in entries if "_PA_" in e["name"].upper() and e["name"].upper().endswith(".CSV")]
        print(f"  INMET {year}.zip ({tot} B, CD={cd_sz} B): {len(pa_entries)} estacoes PA", flush=True)

        for entry in sorted(pa_entries, key=lambda x: x["name"]):
            m_code = re.search(r"_(A\d{3})_", entry["name"].upper())
            st_code = m_code.group(1) if m_code else entry["name"]
            ts = now_iso()
            raw, dl_bytes = extract_zip_entry_via_range(url, entry)
            parsed = parse_inmet_csv(raw)
            lat, lon = parsed["latitude"], parsed["longitude"]

            dists: dict[str, float] = {}
            if lat is not None and lon is not None:
                for _, m_nome, m_lat, m_lon in RMB_SEDES:
                    dists[m_nome] = round(haversine_km(lat, lon, m_lat, m_lon), 2)
            dist_belem = dists.get("Belém", 9999.0)
            nearest_rmb = min(dists.items(), key=lambda kv: kv[1]) if dists else ("", 9999.0)

            pa_raw_cache[(year, st_code)] = (entry, raw, url, dl_bytes, parsed)

            status_vs_kw04 = "NA"
            if year == 2025 and st_code in ("A201", "A202"):
                kw04_p = ROOT / f"data/kw-04/raw/inmet_{st_code}_2025.csv"
                kw04_entry = kw04_by_path.get(f"data/kw-04/raw/inmet_{st_code}_2025.csv", {})
                kw04_crc = kw04_entry.get("crc32")
                if kw04_p.is_file():
                    raw_hash_eq = sha256_bytes(raw) == sha256_bytes(kw04_p.read_bytes())
                    utf8_hash_eq = sha256_bytes(raw.decode("latin-1").encode("utf-8")) == sha256_bytes(kw04_p.read_bytes())
                    status_vs_kw04 = (
                        f"IDENTICO_KW04_CRC={entry['crc32']==kw04_crc},raw_eq={raw_hash_eq},utf8_eq={utf8_hash_eq}"
                    )
                else:
                    status_vs_kw04 = f"KW04_LOCAL_AUSENTE_CRC_MATCH={entry['crc32']==kw04_crc}"
                print(f"    Conferencia {st_code}_2025 vs KW-04: {status_vs_kw04}", flush=True)

            # Salva A201 e A202 de 2026 em raw/inmet/ (UTF-8 transcoded igual KW-04, gitignored Opcao C)
            if year == 2026 and st_code in ("A201", "A202"):
                out_26 = RAW_INMET / f"inmet_{st_code}_2026.csv"
                transcoded = raw.decode("latin-1", errors="replace").encode("utf-8")
                out_26.write_bytes(transcoded)
                records.append(
                    {
                        "source_id": f"INMET-{st_code}-2026",
                        "agency": "INMET",
                        "url": url,
                        "original_name": entry["name"],
                        "path": str(out_26.relative_to(ROOT)),
                        "collected_at": ts,
                        "reference_date": "2026-12-31",
                        "period": f"{parsed['data_inicio']}..{parsed['data_fim']}",
                        "coverage": f"Estacao {st_code} ({parsed['estacao']})",
                        "format": "csv",
                        "bytes": len(transcoded),
                        "sha256": sha256_bytes(transcoded),
                        "raw_zip_entry_sha256": sha256_bytes(raw),
                        "raw_zip_entry_bytes": len(raw),
                        "zip_entry": entry["name"],
                        "crc32": entry["crc32"],
                        "method": f"GET-Range (dl={dl_bytes}/{tot} B)",
                        "license": "Dados publicos oficiais INMET",
                        "transformations": "Extracao seletiva HTTP Range + transcodificacao Latin-1 -> UTF-8",
                        "limitations": "Ano 2026 em curso (ano_incompleto); sujeito a falhas horarias",
                        "git_tracked": False,
                        "git_exclusion_policy": "Option C (Hybrid): CSV horario INMET reidratavel via HTTP Range",
                        "rehydration_command": f"python3 projects/kw-08/scripts/collect_inmet_ana.py",
                    }
                )

            cov_rows.append(
                {
                    "ano": year,
                    "codigo_estacao": st_code,
                    "estacao": parsed["estacao"],
                    "uf": parsed["uf"],
                    "latitude": lat if lat is not None else "",
                    "longitude": lon if lon is not None else "",
                    "distancia_belem_km": dist_belem if lat is not None else "",
                    "municipio_rmb_mais_proximo": nearest_rmb[0],
                    "distancia_rmb_min_km": nearest_rmb[1] if lat is not None else "",
                    "data_inicio": parsed["data_inicio"],
                    "data_fim": parsed["data_fim"],
                    "total_registros_horarios": parsed["total_registros_horarios"],
                    "precip_completude_pct": parsed["precip_completude_pct"],
                    "temp_completude_pct": parsed["temp_completude_pct"],
                    "precip_total_mm": parsed["precip_total_mm"],
                    "temp_media_c_limpa": parsed["temp_media_c_limpa"] if parsed["temp_media_c_limpa"] is not None else "",
                    "temp_anomalias_lt15c": parsed["temp_anomalias_lt15c"],
                    "kw04_reconciliacao": status_vs_kw04,
                    "zip_entry": entry["name"],
                    "zip_crc32": entry["crc32"],
                }
            )

    # Identifica ate 3 estacoes PA extras mais proximas de Belem ativas (excluindo A201/A202)
    candidates = [
        r for r in cov_rows
        if r["ano"] == 2026
        and r["codigo_estacao"] not in ("A201", "A202")
        and r["distancia_belem_km"] != ""
        and r["total_registros_horarios"] > 0
    ]
    candidates.sort(key=lambda r: float(r["distancia_belem_km"]))
    top3_extra = [c["codigo_estacao"] for c in candidates[:3]]
    print(f"  Top 3 estacoes PA extras proximas da RMB: {top3_extra}", flush=True)

    for st_code in top3_extra:
        for year in (2025, 2026):
            if (year, st_code) not in pa_raw_cache:
                continue
            entry, raw, url, dl_bytes, parsed = pa_raw_cache[(year, st_code)]
            gz_path = RAW_EXTRA / f"inmet_{st_code}_{year}.csv.gz"
            gz_bytes = gzip.compress(raw, mtime=0)
            gz_path.write_bytes(gz_bytes)
            records.append(
                {
                    "source_id": f"INMET-{st_code}-{year}-GZ",
                    "agency": "INMET",
                    "url": url,
                    "original_name": entry["name"],
                    "path": str(gz_path.relative_to(ROOT)),
                    "collected_at": now_iso(),
                    "reference_date": f"{year}-12-31",
                    "period": f"{parsed['data_inicio']}..{parsed['data_fim']}",
                    "coverage": f"Estacao PA vizinha {st_code} ({parsed['estacao']})",
                    "format": "csv.gz",
                    "bytes": len(gz_bytes),
                    "sha256": sha256_bytes(gz_bytes),
                    "raw_uncompressed_bytes": len(raw),
                    "raw_uncompressed_sha256": sha256_bytes(raw),
                    "zip_entry": entry["name"],
                    "crc32": entry["crc32"],
                    "method": f"GET-Range (dl={dl_bytes} B) + gzip",
                    "license": "Dados publicos oficiais INMET",
                    "transformations": "Extracao seletiva HTTP Range + compressao gzip deterministica (mtime=0) preservando bytes Latin-1 originais",
                    "limitations": "Estacao externa aos limites da RMB (uso apenas contextual/sensibilidade)",
                    "git_tracked": True,
                }
            )

    cov_rows.sort(key=lambda r: (r["ano"], float(r["distancia_belem_km"]) if r["distancia_belem_km"] != "" else 99999.0))
    out_cov = INTERIM / "inmet_pa_rmb_cobertura_distancias.csv"
    with out_cov.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(cov_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(cov_rows)
    print(f"  INMET cobertura PA salva: {len(cov_rows)} linhas", flush=True)


def probe_ana(records: list[dict[str, Any]]) -> None:
    print("== B6: Sondando endpoints publicos ANA HydroWeb ==", flush=True)
    SRC08.mkdir(parents=True, exist_ok=True)
    endpoints = [
        ("ANA-TELEMETRIA-WSDL", "https://telemetriaws1.ana.gov.br/ServiceANA.asmx?WSDL"),
        (
            "ANA-TELEMETRIA-INVENTARIO-PA",
            "https://telemetriaws1.ana.gov.br/ServiceANA.asmx/HidroInventario?codEstDE=&codEstATE=&tpEst=&nmEst=&nmRio=&codSubBacia=&codBacia=&tpMan=&codUF=15&nmUF=&codMun=&nmMun=&topoMapa=&dtInicio=&dtFim=",
        ),
        ("SNIRH-HIDROWEB-REST-CONV", "https://www.snirh.gov.br/hidroweb/rest/api/documento/convencionais"),
        ("ANA-HIDROWEBSERVICE-V1", "https://www.ana.gov.br/hidrowebservice/EstacoesTelemetricas/HidroInventarioEstacoes/v1"),
        ("ANA-DADOS-ABERTOS-CKAN", "https://dadosabertos.ana.gov.br/api/3/action/package_search?q=hidroweb"),
    ]
    probe_results: list[dict[str, Any]] = []
    usable_any = False

    for eid, url in endpoints:
        ts = now_iso()
        cmd = ["curl", "-4", "-sS", "--max-time", "15", "-w", "\n__HTTP_STATUS__:%{http_code}\n__CT__:%{content_type}\n", url]
        r = subprocess.run(cmd, capture_output=True)
        out = r.stdout.decode("utf-8", errors="replace")
        err = r.stderr.decode("utf-8", errors="replace").strip()
        m_st = re.search(r"__HTTP_STATUS__:(\d+)", out)
        m_ct = re.search(r"__CT__:([^\n]*)", out)
        http_code = int(m_st.group(1)) if m_st else None
        content_type = m_ct.group(1).strip() if m_ct else ""
        body = re.sub(r"\n__HTTP_STATUS__:.*", "", out, flags=re.DOTALL)
        excerpt = re.sub(r"\s+", " ", body[:400]).strip()
        is_usable = bool(http_code == 200 and eid != "ANA-TELEMETRIA-WSDL" and ("xml" in content_type.lower() or "json" in content_type.lower()) and len(body) > 500 and "erro" not in excerpt.lower())
        if is_usable:
            usable_any = True
            RAW_ANA.mkdir(parents=True, exist_ok=True)
            ext = "json" if "json" in content_type.lower() else "xml"
            dest = RAW_ANA / f"{eid.lower()}.{ext}"
            raw_b = body.encode("utf-8")
            dest.write_bytes(raw_b)
            records.append(
                {
                    "source_id": eid,
                    "agency": "ANA",
                    "url": url,
                    "original_name": dest.name,
                    "path": str(dest.relative_to(ROOT)),
                    "collected_at": ts,
                    "reference_date": "2026-12-03",
                    "period": "Inventario vigente",
                    "coverage": "Para (UF PA)",
                    "format": ext,
                    "bytes": len(raw_b),
                    "sha256": sha256_bytes(raw_b),
                    "method": "GET",
                    "license": "Dados publicos ANA",
                    "transformations": "Resposta bruta preservada",
                    "limitations": "Apenas inventario/metadados se aplicavel",
                    "git_tracked": True,
                }
            )
        probe_results.append(
            {
                "endpoint_id": eid,
                "url": url,
                "checked_at": ts,
                "curl_exit_code": r.returncode,
                "http_status": http_code,
                "content_type": content_type,
                "body_bytes": len(body.encode("utf-8")),
                "usable_data": is_usable,
                "stderr": err,
                "body_excerpt": excerpt,
            }
        )
        print(f"  ANA probe {eid}: http={http_code}, bytes={len(body)}, usable={is_usable}", flush=True)

    probe_summary = {
        "mission": "KW-08",
        "block": "B6",
        "checked_at": now_iso(),
        "usable_data_obtained": usable_any,
        "conclusion": (
            "Ao menos um endpoint publico ANA retornou dados utilizaveis."
            if usable_any
            else "Endpoints publicos ANA/SNIRH testados retornaram HTTP 401/403/404/500 ou apenas WSDL sem dados automatizaveis sem autenticacao; integracao hidrologica registrada como bloqueada/indisponivel nesta rodada sem fabricacao."
        ),
        "probes": probe_results,
    }
    (SRC08 / "ana_availability_probe.json").write_bytes(
        (json.dumps(probe_summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )


def main() -> None:
    SRC08.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    collect_inmet(records)
    probe_ana(records)
    (SRC08 / "records_inmet_ana.json").write_bytes(
        (json.dumps(records, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"B5_B6_DONE: records={len(records)}", flush=True)


if __name__ == "__main__":
    main()
