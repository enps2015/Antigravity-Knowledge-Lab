"""Aquisicao e validacao da malha municipal oficial do IBGE (API Malhas v3 — Bloco E1 PD-06)."""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any

IBGE_ENDPOINT_TEMPLATE = (
    "https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{cod_ibge_7}"
    "?formato=application/vnd.geo+json&qualidade=intermediaria"
)

RMB_CODES = (
    "1501402",  # Belém
    "1500800",  # Ananindeua
    "1504422",  # Marituba
    "1501501",  # Benevides
    "1506351",  # Santa Bárbara do Pará
    "1506500",  # Santa Izabel do Pará
    "1502400",  # Castanhal
    "1501303",  # Barcarena
)

RMB_LON_MIN, RMB_LON_MAX = -49.5, -47.2
RMB_LAT_MIN, RMB_LAT_MAX = -2.2, -0.8


def _iter_coords_from_geometry(geom: dict[str, Any]) -> list[tuple[float, float]]:
    gtype = geom.get("type")
    coords = geom.get("coordinates") or []
    pts: list[tuple[float, float]] = []
    if gtype == "Polygon":
        if not coords:
            raise ValueError("Polygon sem aneis")
        for ring in coords:
            if len(ring) < 4 or ring[0] != ring[-1]:
                raise ValueError("Anel de Polygon nao fechado ou insuficiente")
            for xy in ring:
                pts.append((float(xy[0]), float(xy[1])))
    elif gtype == "MultiPolygon":
        if not coords:
            raise ValueError("MultiPolygon sem poligonos")
        for poly in coords:
            if not poly:
                raise ValueError("Subpoligono vazio em MultiPolygon")
            for ring in poly:
                if len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError("Anel de MultiPolygon nao fechado ou insuficiente")
                for xy in ring:
                    pts.append((float(xy[0]), float(xy[1])))
    else:
        raise ValueError(f"Tipo geometrico inesperado: {gtype!r}")
    return pts


def fetch_and_validate_ibge_rmb(root: Path, timeout_sec: int = 20) -> dict[str, Any]:
    """Baixa, valida e registra proveniencia oficial dos 8 municipios da RMB (IBGE Malhas v3)."""
    rec_path = root / "data/kw-04/derived/rmb_territorio_reconciliacao.csv"
    with rec_path.open("r", encoding="utf-8") as f:
        rec_rows = {r["cod_ibge_7"]: r for r in csv.DictReader(f)}

    features: list[dict[str, Any]] = []
    per_mun_provenance: list[dict[str, Any]] = []
    seen_codes: set[str] = set()

    for cod in RMB_CODES:
        if cod in seen_codes:
            raise ValueError(f"Codigo IBGE duplicado: {cod}")
        seen_codes.add(cod)

        url = IBGE_ENDPOINT_TEMPLATE.format(cod_ibge_7=cod)
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.geo+json", "User-Agent": "IARA-Data-Hub/PD-06"})
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            status_code = getattr(resp, "status", 200)
            raw = resp.read()

        if status_code != 200:
            raise RuntimeError(f"IBGE retornou HTTP {status_code} para {cod}")

        payload = json.loads(raw.decode("utf-8"))
        raw_features = payload.get("features") or []
        if len(raw_features) != 1:
            raise ValueError(f"Esperada exatamente 1 Feature para {cod}, obtidas {len(raw_features)}")

        geom = raw_features[0].get("geometry")
        if not isinstance(geom, dict):
            raise ValueError(f"Feature sem geometria valida para {cod}")

        pts = _iter_coords_from_geometry(geom)
        lons = [p[0] for p in pts]
        lats = [p[1] for p in pts]
        bbox = [round(min(lons), 6), round(min(lats), 6), round(max(lons), 6), round(max(lats), 6)]
        if not (RMB_LON_MIN <= bbox[0] <= bbox[2] <= RMB_LON_MAX and RMB_LAT_MIN <= bbox[1] <= bbox[3] <= RMB_LAT_MAX):
            raise ValueError(f"Bounding box fora da regiao RMB esperada para {cod}: {bbox}")

        rec = rec_rows[cod]
        features.append(
            {
                "type": "Feature",
                "id": cod,
                "properties": {
                    "cod_ibge_7": cod,
                    "cod_ibge_6": rec["cod_ibge_6"],
                    "name": rec["municipio"],
                    "area_km2_2022": float(rec["area_km2_2022"]),
                    "vigencia_legal_inicio": int(rec["vigencia_legal_inicio"]),
                    "geometry_source": "IBGE_MALHAS_V3_INTERMEDIARIA",
                },
                "geometry": geom,
            }
        )
        per_mun_provenance.append(
            {
                "cod_ibge_7": cod,
                "municipio": rec["municipio"],
                "url": url,
                "http_status": status_code,
                "response_bytes": len(raw),
                "response_sha256": hashlib.sha256(raw).hexdigest(),
                "geometry_type": geom["type"],
                "vertices_count": len(pts),
                "bbox_wgs84": bbox,
                "rings_closed_valid": True,
                "within_rmb_bbox": True,
            }
        )

    if len(features) != 8 or len(seen_codes) != 8:
        raise ValueError(f"Esperados 8 municipios, obtidos {len(features)}")

    consolidated = {
        "type": "FeatureCollection",
        "name": "rmb_8mun_ibge_malhas_v3_intermediaria",
        "features": features,
    }

    out_dir = root / "sources/pd-06"
    out_dir.mkdir(parents=True, exist_ok=True)
    geojson_path = out_dir / "ibge_malhas_v3_rmb_8mun.geojson"
    geojson_text = json.dumps(consolidated, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    geojson_path.write_text(geojson_text, encoding="utf-8")
    geojson_sha256 = hashlib.sha256(geojson_path.read_bytes()).hexdigest()

    provenance = {
        "mission": "PD-06",
        "block": "E1",
        "source_agency": "IBGE — Instituto Brasileiro de Geografia e Estatistica",
        "api_name": "API de Malhas Territoriais v3",
        "endpoint_template": IBGE_ENDPOINT_TEMPLATE,
        "quality": "intermediaria",
        "crs": "EPSG:4326 (WGS84 / SIRGAS 2000 equivalente na escala)",
        "scale_reference": "Malha Municipal Digital IBGE (resolucao intermediaria API v3)",
        "license": "Dados Abertos IBGE — Dominio Publico / Politica de Dados Abertos (Decreto n. 8.777/2016)",
        "acquired_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "municipalities_count": len(features),
        "all_8_validated": True,
        "consolidated_geojson_path": "sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson",
        "consolidated_geojson_bytes": geojson_path.stat().st_size,
        "consolidated_geojson_sha256": geojson_sha256,
        "municipalities": per_mun_provenance,
    }
    prov_path = out_dir / "ibge_malhas_v3_provenance.json"
    prov_path.write_text(json.dumps(provenance, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return provenance


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[4]
    result = fetch_and_validate_ibge_rmb(project_root)
    print(
        json.dumps(
            {
                "municipalities_count": result["municipalities_count"],
                "all_8_validated": result["all_8_validated"],
                "consolidated_geojson_bytes": result["consolidated_geojson_bytes"],
                "consolidated_geojson_sha256": result["consolidated_geojson_sha256"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
