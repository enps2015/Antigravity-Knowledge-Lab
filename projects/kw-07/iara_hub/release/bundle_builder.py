"""Gerador deterministico do Public Release Bundle (Bloco C — PD-05)."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from .sdc_gate import run_sdc_gate

DEFAULT_RELEASE_ID = "2026-12-kw08-6"
DEFAULT_REFERENCE_DATE = "2026-12-03"
MAX_BUNDLE_BYTES = 1_048_576  # 1 MiB conforme PD-05 Bloco C

# Coordenadas referencia oficiais das sedes municipais da RMB (collect_inmet_ana.py)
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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _write_json_deterministic(path: Path, obj: Any) -> None:
    text = json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _num_or_none(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = str(raw).strip()
    if s in ("", "None", "null", "NA"):
        return None
    return float(s)


def _int_or_none(raw: str | None) -> int | None:
    v = _num_or_none(raw)
    return None if v is None else int(round(v))


def _typed_metric(raw: str | None, *, partial: bool = False, missing_state: str = "MISSING_STRUCTURAL") -> dict[str, Any]:
    val = _num_or_none(raw)
    if val is None:
        return {"value": None, "state": missing_state}
    if val == 0:
        return {"value": 0, "state": "PARTIAL_PERIOD" if partial else "ZERO_REAL"}
    clean_val: int | float = int(val) if float(val).is_integer() else round(val, 4)
    return {"value": clean_val, "state": "PARTIAL_PERIOD" if partial else "VALID"}


def _build_topojson_from_official_ibge(root: Path) -> dict[str, Any]:
    """Converte a malha oficial validada do IBGE (API Malhas v3) para TopoJSON 1.0 deterministico."""
    geojson_path = root / "sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson"
    prov_path = root / "sources/pd-06/ibge_malhas_v3_provenance.json"
    fc = json.loads(geojson_path.read_text(encoding="utf-8"))
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path.is_file() else {}

    arcs: list[list[list[float]]] = []
    geometries: list[dict[str, Any]] = []

    def _round_ring(ring: list[list[float]]) -> list[list[float]]:
        rounded = [[round(float(xy[0]), 5), round(float(xy[1]), 5)] for xy in ring]
        if rounded and rounded[0] != rounded[-1]:
            rounded.append(rounded[0])
        return rounded

    for feat in fc["features"]:
        props = dict(feat["properties"])
        props["municipio"] = props["name"]
        props["geometry_mode"] = "OFFICIAL_IBGE_MALHAS_V3_INTERMEDIARIA"
        geom = feat["geometry"]
        gtype = geom["type"]
        if gtype == "Polygon":
            poly_arcs: list[list[int]] = []
            for ring in geom["coordinates"]:
                arc_idx = len(arcs)
                arcs.append(_round_ring(ring))
                poly_arcs.append([arc_idx])
            geometries.append(
                {
                    "type": "Polygon",
                    "id": props["cod_ibge_7"],
                    "arcs": poly_arcs,
                    "properties": props,
                }
            )
        elif gtype == "MultiPolygon":
            mp_arcs: list[list[list[int]]] = []
            for poly in geom["coordinates"]:
                p_arcs: list[list[int]] = []
                for ring in poly:
                    arc_idx = len(arcs)
                    arcs.append(_round_ring(ring))
                    p_arcs.append([arc_idx])
                mp_arcs.append(p_arcs)
            geometries.append(
                {
                    "type": "MultiPolygon",
                    "id": props["cod_ibge_7"],
                    "arcs": mp_arcs,
                    "properties": props,
                }
            )
        else:
            raise ValueError(f"Tipo geometrico nao suportado no IBGE GeoJSON: {gtype!r}")

    return {
        "type": "Topology",
        "metadata": {
            "geometry_provenance": (
                "Malha municipal oficial IBGE (API de Malhas Territoriais v3, qualidade intermediaria, "
                "8/8 municipios validados; Dados Abertos IBGE / Decreto n. 8.777/2016)."
            ),
            "source_agency": prov.get("source_agency", "IBGE"),
            "api_name": prov.get("api_name", "API de Malhas Territoriais v3"),
            "quality": prov.get("quality", "intermediaria"),
            "license": prov.get("license", "Dados Abertos IBGE (Decreto n. 8.777/2016)"),
            "consolidated_geojson_sha256": prov.get("consolidated_geojson_sha256", ""),
            "crs": "EPSG:4326",
            "municipalities_count": len(geometries),
        },
        "objects": {
            "rmb_municipalities": {
                "type": "GeometryCollection",
                "geometries": geometries,
            }
        },
        "arcs": arcs,
    }


def _build_topojson(root: Path) -> tuple[dict[str, Any], bool]:
    """Usa malha oficial IBGE validada quando disponivel, com fallback esquematico explicito."""
    official_geojson = root / "sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson"
    if official_geojson.is_file():
        return _build_topojson_from_official_ibge(root), True
    return _build_schematic_topojson(root), False


def _build_schematic_topojson(root: Path) -> dict[str, Any]:
    """Constroi TopoJSON 1.0 proporcional e deterministico com coordenadas e areas oficiais IBGE."""
    rec_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-04/derived/rmb_territorio_reconciliacao.csv")}
    arcs: list[list[list[float]]] = []
    geometries: list[dict[str, Any]] = []

    for idx, (c7, mun_name, lat, lon) in enumerate(RMB_SEDES):
        rec = rec_rows[c7]
        area_km2 = float(rec["area_km2_2022"])
        # Raio proporcional a raiz quadrada da area IBGE 2022 (escala visual legivel na RMB)
        radius_deg = round(math.sqrt(area_km2) * 0.0042, 5)
        ring: list[list[float]] = []
        sides = 8
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides + (math.pi / sides)
            px = round(lon + radius_deg * math.cos(ang), 5)
            py = round(lat + radius_deg * 0.85 * math.sin(ang), 5)
            ring.append([px, py])
        ring.append(ring[0])
        arcs.append(ring)

        geometries.append(
            {
                "type": "Polygon",
                "id": c7,
                "arcs": [[idx]],
                "properties": {
                    "cod_ibge_7": c7,
                    "cod_ibge_6": rec["cod_ibge_6"],
                    "name": mun_name,
                    "municipio": mun_name,
                    "area_km2_2022": area_km2,
                    "vigencia_legal_inicio": int(rec["vigencia_legal_inicio"]),
                    "geometry_mode": "SCHEMATIC_PROPORTIONAL_IBGE_SEDES",
                },
            }
        )

    return {
        "type": "Topology",
        "metadata": {
            "geometry_provenance": (
                "Geometria esquematica proporcional gerada a partir das coordenadas oficiais das sedes "
                "e areas municipais IBGE 2022; malha poligonal oficial IBGE pendente de aquisicao externa autorizada."
            ),
            "crs": "EPSG:4326",
            "municipalities_count": 8,
        },
        "objects": {
            "rmb_municipalities": {
                "type": "GeometryCollection",
                "geometries": geometries,
            }
        },
        "arcs": arcs,
    }


def _build_overview_payload(root: Path, release_id: str) -> dict[str, Any]:
    panel_rows = _read_csv(root / "data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv")
    vuln_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv")}
    cov_rows = _read_csv(root / "data/kw-08/processed/kw08_coverage_matrix.csv")
    ana_probe = json.loads((root / "sources/kw-08/ana_availability_probe.json").read_text(encoding="utf-8"))
    rob_pub = json.loads((root / "data/kw-08/processed/kw08_2_robustness_summary.json").read_text(encoding="utf-8"))
    strat_pub = json.loads((root / "data/kw-08/processed/kw08_5_strategy_summary_public.json").read_text(encoding="utf-8"))

    by_year: dict[int, list[dict[str, str]]] = {}
    by_mun_year: dict[tuple[str, int], dict[str, str]] = {}
    for r in panel_rows:
        yr = int(r["ano"])
        by_year.setdefault(yr, []).append(r)
        by_mun_year[(r["cod_ibge_7"], yr)] = r

    annual_series: list[dict[str, Any]] = []
    for yr in sorted(by_year):
        rows = by_year[yr]
        is_partial = yr == 2026
        pop_sum = sum(_int_or_none(r["pop_ibge"]) or 0 for r in rows) if yr != 2023 else None
        sih_res_tabnet = sum(_int_or_none(r["sih_res_atend_total"]) or 0 for r in rows) if yr <= 2025 else None
        sih_rd_res = sum(_int_or_none(r["sih_rd_res_cmpt_a00_a09"]) or 0 for r in rows) if yr >= 2025 else None

        annual_series.append(
            {
                "ano": yr,
                "ano_incompleto": is_partial,
                "pop_ibge": (
                    {"value": None, "state": "MISSING_STRUCTURAL"}
                    if yr == 2023
                    else {"value": pop_sum, "state": "PARTIAL_PERIOD" if is_partial else "VALID"}
                ),
                "sih_tabnet_res_a00_a09": (
                    {"value": None, "state": "PARTIAL_PERIOD"}
                    if yr == 2026
                    else {"value": sih_res_tabnet, "state": "VALID"}
                ),
                "sih_rd_res_a00_a09": (
                    {"value": None, "state": "MISSING_STRUCTURAL"}
                    if sih_rd_res is None
                    else {"value": sih_rd_res, "state": "PARTIAL_PERIOD" if is_partial else "VALID"}
                ),
                "sanitation_regime": "SINISA" if yr in (2023, 2024) else ("NAO_PUBLICADO" if yr >= 2025 else "SNIS"),
            }
        )

    municipalities: list[dict[str, Any]] = []
    for c7, mun_name, _, _ in RMB_SEDES:
        v = vuln_rows[c7]
        r22 = by_mun_year[(c7, 2022)]
        r25 = by_mun_year[(c7, 2025)]
        r26 = by_mun_year[(c7, 2026)]
        series_mun: list[dict[str, Any]] = []
        for yr in range(2017, 2027):
            rm = by_mun_year[(c7, yr)]
            is_partial = yr == 2026
            pop_t = _typed_metric(rm["pop_ibge"], partial=is_partial, missing_state="MISSING_STRUCTURAL")
            aih_raw = rm["sih_rd_res_cmpt_a00_a09"] if yr == 2026 else rm["sih_res_atend_total"]
            aih_t = _typed_metric(aih_raw, partial=is_partial, missing_state="MISSING_STRUCTURAL")
            series_mun.append({"ano": yr, "ano_incompleto": is_partial, "pop_ibge": pop_t, "aih_res_a00_a09": aih_t})

        municipalities.append(
            {
                "cod_ibge_7": c7,
                "municipio": mun_name,
                "pop_censo_2022": {"value": _int_or_none(r22["pop_ibge"]), "state": "VALID"},
                "pop_2023": {"value": None, "state": "MISSING_STRUCTURAL"},
                "pop_2025": {"value": _int_or_none(v["pop_2025"]), "state": "VALID"},
                "aih_res_2025": {"value": _int_or_none(v["sih_res_2025"]), "state": "VALID"},
                "aih_loc_2025": {"value": _int_or_none(v["sih_loc_2025"]), "state": "VALID"},
                "aih_res_2026_parcial_9m": {"value": _int_or_none(v["sih_rd_res_cmpt_2026_9m_parcial"]), "state": "PARTIAL_PERIOD"},
                "censo2022_agua_rede_pct": {"value": _num_or_none(v["censo2022_agua_rede_pct"]), "state": "VALID"},
                "censo2022_esgoto_ligado_pct": {"value": _num_or_none(v["censo2022_esgoto_ligado_pct"]), "state": "VALID"},
                "sinisa2024_ies0001_pct": (
                    {"value": _num_or_none(v["sinisa2024_ies0001_pct"]), "state": "VALID"}
                    if v["sinisa2024_ies0001_disponivel"] == "True"
                    else {"value": None, "state": "MISSING_DECLARATION_NEG"}
                ),
                "has_inmet_local": v["inmet_estacao_propria"] == "True",
                "estacao_inmet": r25["estacao_inmet"] if v["inmet_estacao_propria"] == "True" else None,
                "inmet_status": (
                    {"value": r25["estacao_inmet"], "state": "VALID"}
                    if v["inmet_estacao_propria"] == "True"
                    else {"value": None, "state": "MISSING_NO_STATION"}
                ),
                "cobertura_media_7vars_pct": float(v["cobertura_media_7vars_2017_2026_pct"]),
                "series": series_mun,
                "observacao_2026": "9 competencias RDPA2601..2609 (ano_incompleto=True)" if r26["ano_incompleto"] == "True" else "",
            }
        )

    epi25 = strat_pub["bloco2_epi_characterization"]["2025_CMPT_12M"]
    epi26 = strat_pub["bloco2_epi_characterization"]["2026_CMPT_9M_PARCIAL"]
    inmet_summary = rob_pub["bloco4_missing_taxonomy_and_inmet"]["inmet_rmb_coverage_2025"]

    ana_http_codes = sorted({int(ep["http_status"]) for ep in ana_probe.get("endpoints", []) if str(ep.get("http_status", "")).isdigit()})

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M1",
        "resource": "overview",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "IBGE (SIDRA 4714/6579 e Estimativas), DATASUS (SIH-RD/TabNet), SNSA (SNIS/SINISA/GM), INMET e ANS",
            "periodo": "2017-2025 completos e 2026* parcial (Jan-Set SIH-RD / Jan-Out INMET)",
            "territorio": "Regiao Metropolitana de Belem (8 municipios; Barcarena vigente na RMB desde 2023)",
            "unidade": "Populacao (hab.), AIH aprovada SUS (nao equivale a pessoa unica), cobertura (%), chuva (mm)",
            "denominador": "Populacao IBGE Censo 2022 (2.370.545) e Estimativas 2025 (2.544.868); 2023 ausente oficial",
            "formula": "Consolidacao longitudinal RMB v2 (8x10) sem interpolacao de lacunas e sob SDC k >= 5",
            "cobertura": "8/8 mun. em Demografia/Saude/Censo 2022; 5/8 em SINISA IES0001; 2/8 em INMET (63,12% pop.); 0/8 em ANA",
            "dados_ausentes": "IBGE 2023 (estrutural), 3 mun. GM 2024 = Nao em esgoto, 6/8 mun. sem INMET, ANA indisponivel",
            "transformacoes": "Reconciliacao de chaves 6/7d, separacao MUNIC_RES vs MUNIC_MOV e supressao SDC k>=5",
            "versao": f"IARA Panel v2 / {release_id}",
            "limitacoes": [
                "AIH aprovada nao equivale a pessoa unica nem a incidencia populacional",
                "Proibido comparar volume parcial 2026* (9m) diretamente contra anos de 12 meses",
                "Associacao chuva-AIH em Belem permanece inconclusiva (70/72 modelos NB2 com p >= 0,05)",
                "Hidrologia ANA/SNIRH indisponivel neste ciclo (HTTP 401/404/500)",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "descricao_estrutural",
            "m7_audit_anchor": "/dados-qualidade?aba=cobertura",
            "m8_protocol_anchor": "/evidencias-metodos#protocolo",
        },
        "data": {
            "territory_scope": {
                "name": "Regiao Metropolitana de Belem (RMB)",
                "municipalities_count": 8,
                "pre_2023_count": 7,
                "barcarena_vigencia_inicio": 2023,
            },
            "editorial_contrast": {
                "shows": [
                    "Desigualdade estrutural de agua e esgoto entre os 8 municipios no Censo 2022 e no SINISA 2024.",
                    "Ponte auditada SIH-RD 2025-2026*: 2.425 registros = 2.248 AIHs de residentes da RMB + 177 nao residentes atendidos na RMB.",
                    "Ruptura metodologica oficial entre SNIS (2017-2022) e SINISA (2023-2024) e declaracao negativa de esgoto (GM 2024) em 3 municipios.",
                ],
                "does_not_prove": [
                    "Que a variacao mensal de chuva cause ou preveja aumento de internacoes A00-A09 (70/72 modelos NB2 nulos; Ljung-Box lag 12 p=0,0168).",
                    "Qualquer ranking unico universal de risco municipal com apenas n=8 unidades ecologicas.",
                    "Clima local nos 6 municipios sem estacao INMET (36,88% da populacao) ou dinamica fluvial (ANA omitida).",
                ],
            },
            "rmb_summary": {
                "pop_censo_2022": 2370545,
                "pop_est_2025": sum(_int_or_none(v["pop_2025"]) or 0 for v in vuln_rows.values()),
                "aih_res_2025_12m": epi25["n_aihs_res_rmb"],
                "aih_res_2026_9m_parcial": epi26["n_aihs_res_rmb"],
                "pct_lt5_2025": epi25["pct_lt5"],
                "pct_lt5_2026_parcial": epi26["pct_lt5"],
                "inmet_pop_covered_pct": inmet_summary["population_covered_pct"],
                "inmet_pop_uncovered_pct": inmet_summary["population_unmonitored_pct"],
            },
            "kpis": [
                {
                    "id": "kpi-pop-2022",
                    "label": "Populacao RMB (Censo 2022)",
                    "value": {"value": 2370545, "state": "VALID"},
                    "unit": "habitantes (8 municipios)",
                    "period": "Censo IBGE 2022 (2023 ausente oficial)",
                    "note": "Serie 2023 mantida nula sem interpolacao.",
                },
                {
                    "id": "kpi-aih-2025",
                    "label": "AIHs A00-A09 residentes (2025)",
                    "value": {"value": epi25["n_aihs_res_rmb"], "state": "VALID"},
                    "unit": "AIHs aprovadas SUS (!= pessoas)",
                    "period": "2025 (12 competencias)",
                    "note": f"{epi25['pct_lt5']}% em menores de 5 anos; A09 = 80,65%.",
                },
                {
                    "id": "kpi-aih-2026",
                    "label": "AIHs A00-A09 residentes (2026* parcial)",
                    "value": {"value": epi26["n_aihs_res_rmb"], "state": "PARTIAL_PERIOD"},
                    "unit": "AIHs aprovadas SUS* (!= pessoas)",
                    "period": "Jan-Set 2026* (9 competencias)",
                    "note": "Periodo incompleto: nao comparar totais diretamente com 2025.",
                },
                {
                    "id": "kpi-inmet-cov",
                    "label": "Cobertura INMET local RMB",
                    "value": {"value": inmet_summary["population_covered_pct"], "state": "VALID"},
                    "unit": "% populacao em mun. com estacao (2/8)",
                    "period": "2017-2026* (A201 Belem, A202 Castanhal)",
                    "note": "36,88% da populacao em 6 municipios sem estacao local.",
                },
            ],
            "annual_series": annual_series,
            "domain_coverage": cov_rows,
            "ana_status": {
                "state": "EXTERNAL_UNAVAILABLE",
                "epistemic_level": "Exercitado",
                "http_statuses": ana_http_codes,
                "usable_data_obtained": False,
                "message": "ANA/SNIRH HydroWeb indisponivel por bloqueio externo (HTTP 401/404/500); hidrologia omitida.",
            },
            "municipalities": municipalities,
        },
    }


def _build_territorial_payload(root: Path, release_id: str) -> dict[str, Any]:
    vuln_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/processed/kw08_3_territorial_vulnerability_matrix.csv")}
    scen_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/processed/kw08_3_prioritization_scenarios.csv")}
    sens_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/processed/kw08_4_territorial_sensitivity_matrix.csv")}
    sinisa_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/interim/sinisa_2024_rmb_consolidado.csv")}
    rec_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-04/derived/rmb_territorio_reconciliacao.csv")}

    scenarios = [
        {
            "id": "A",
            "title": "Cenario A — Deficit Sanitario (Censo 2022)",
            "description": "Pesos iguais (1/3, 1/3, 1/3): deficit de rede de agua, deficit de esgoto ligado e % fossa rudimentar.",
            "source": "IBGE Censo 2022 (8/8 completo)",
            "limitation": "Retrata infraestrutura domiciliar de 2022; nao mede qualidade microbiologica da agua.",
        },
        {
            "id": "B",
            "title": "Cenario B — Carga Relativa AIH (2025)",
            "description": "Pesos iguais (0,5, 0,5): taxa_sus_dep_100k e taxa_lt5_100k_censo2022.",
            "source": "DATASUS SIH 2025 + ANS + Censo 2022 (<5 anos)",
            "limitation": "Municipios menores possuem alta variancia em taxas; denominador <5 usa Censo 2022.",
        },
        {
            "id": "C",
            "title": "Cenario C — Volume Absoluto de Demanda (2025)",
            "description": "Pesos iguais (0,5, 0,5): populacao estimada 2025 e total de AIHs de residentes.",
            "source": "IBGE Estimativas 2025 + DATASUS SIH 2025",
            "limitation": "Reflete escala demografica metropolitana e concentracao urbana.",
        },
        {
            "id": "D",
            "title": "Cenario D — Lacunas Informacionais e de Servico",
            "description": "Pesos iguais (1/3, 1/3, 1/3): % celulas ausentes, ausencia INMET local e falta de IES0001/leito local.",
            "source": "Auditoria KW-08.1 / INMET / SINISA GM 2024",
            "limitation": "Prioriza vigilancia e cobertura de coleta de dados, nao morbidade isolada.",
        },
    ]

    municipalities: list[dict[str, Any]] = []
    excluded_cods: list[str] = []
    for c7, mun_name, _, _ in RMB_SEDES:
        v = vuln_rows[c7]
        sc = scen_rows[c7]
        sn = sens_rows[c7]
        si = sinisa_rows[c7]
        rc = rec_rows[c7]
        ies_avail = v["sinisa2024_ies0001_disponivel"] == "True"
        if not ies_avail:
            excluded_cods.append(c7)

        sinisa_pos = None if sn["pos_SINISA_2024_subamostra_n5"] == "EXCLUIDO_IES0001_AUSENTE" else int(sn["pos_SINISA_2024_subamostra_n5"])

        municipalities.append(
            {
                "cod_ibge_7": c7,
                "cod_ibge_6": rc["cod_ibge_6"],
                "municipio": mun_name,
                "vigencia_legal_inicio": int(rc["vigencia_legal_inicio"]),
                "in_historico_7_pre2023": rc["in_historico_7_pre2023"] == "True",
                "pop_2025": {"value": _int_or_none(v["pop_2025"]), "state": "VALID"},
                "censo2022_agua_rede_pct": {"value": _num_or_none(v["censo2022_agua_rede_pct"]), "state": "VALID"},
                "censo2022_esgoto_ligado_pct": {"value": _num_or_none(v["censo2022_esgoto_ligado_pct"]), "state": "VALID"},
                "censo2022_fossa_rudimentar_pct": {"value": _num_or_none(v["censo2022_fossa_rudimentar_pct"]), "state": "VALID"},
                "sinisa2024_iag0001_pct": {"value": _num_or_none(si["iag0001_agua_total_pct"]), "state": "VALID"},
                "sinisa_ies0001": (
                    {"value": _num_or_none(si["ies0001_esgoto_total_pct"]), "state": "VALID"}
                    if ies_avail
                    else {"value": None, "state": "MISSING_DECLARATION_NEG"}
                ),
                "sinisa_gm_esgoto_status": si["status_completude_sinisa_2024"],
                "sih_res_2025": {"value": _int_or_none(v["sih_res_2025"]), "state": "VALID"},
                "sih_loc_2025": {"value": _int_or_none(v["sih_loc_2025"]), "state": "VALID"},
                "razao_loc_sobre_res_2025": float(v["razao_loc_sobre_res_2025"]),
                "taxa_sus_dep_100k_2025": float(v["taxa_sus_dep_100k_2025"]),
                "taxa_lt5_100k_2025": float(v["taxa_lt5_100k_censo2022_2025"]),
                "sih_rd_2026_9m_parcial": {"value": _int_or_none(v["sih_rd_res_cmpt_2026_9m_parcial"]), "state": "PARTIAL_PERIOD"},
                "has_inmet_local": v["inmet_estacao_propria"] == "True",
                "scores": {
                    "A": float(sc["cenario_A_deficit_sanitario_censo22"]),
                    "A_sens_20_40_40": float(sc["cenario_A_sensibilidade_pesos_20_40_40"]),
                    "B": float(sc["cenario_B_carga_relativa_aih_2025"]),
                    "C": float(sc["cenario_C_volume_absoluto_demanda_2025"]),
                    "D": float(sc["cenario_D_lacuna_dados_e_servicos"]),
                },
                "positions": {
                    "A": int(sc["pos_cenario_A"]),
                    "A_zscore": int(sn["pos_A_zscore_eq"]),
                    "A_rank": int(sn["pos_A_rank_eq"]),
                    "A_sens": int(sc["pos_cenario_A_sens"]),
                    "B": int(sc["pos_cenario_B"]),
                    "C": int(sc["pos_cenario_C"]),
                    "D": int(sc["pos_cenario_D"]),
                    "sinisa_2024_n5": (
                        {"value": sinisa_pos, "state": "VALID"}
                        if sinisa_pos is not None
                        else {"value": None, "state": "MISSING_DECLARATION_NEG"}
                    ),
                },
                "sensitivity": {
                    "amplitude_intra_A": int(sn["amplitude_intra_A"]),
                    "amplitude_intra_B": int(sn["amplitude_intra_B"]),
                    "amplitude_A_D": int(sn["amplitude_entre_cenarios_A_D"]),
                    "stability_label": sn["estabilidade_intra_cenarios"],
                },
            }
        )

    official_geo_available = (root / "sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson").is_file()
    geo_limitation = (
        "Mapa usa malha poligonal oficial IBGE (API Malhas v3, qualidade intermediaria, 8/8 municipios)"
        if official_geo_available
        else "Mapa usa geometria esquematica proporcional (sedes + areas IBGE 2022; malha oficial pendente)"
    )
    geo_note = (
        "Malha municipal oficial IBGE (API de Malhas Territoriais v3, qualidade intermediaria, 8/8 municipios validados; "
        "Dados Abertos IBGE / Decreto n. 8.777/2016)."
        if official_geo_available
        else (
            "Geometria esquematica proporcional baseada nas sedes municipais e areas oficiais IBGE 2022; "
            "substituivel 1-para-1 por malha poligonal oficial IBGE sem alterar contratos."
        )
    )

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M2",
        "resource": "territorial",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "IBGE Censo 2022/Est. 2025/Malhas v3, SNSA SINISA 2024/GM 2024, DATASUS SIH 2025, ANS 2025, INMET",
            "periodo": "Censo 2022; SINISA 2024; SIH/ANS/Pop 2025 (2026* parcial apenas em referencia separada)",
            "territorio": "8 municipios da RMB (Barcarena incorporada legalmente em 2023 via LC 164/2023)",
            "unidade": "Escore normalizado [0,1], posicao ordinal (1o..8o), AIHs aprovadas (!= pessoas) e cobertura (%)",
            "denominador": "Amplitude dos 8 municipios (min-max/z-score/rank); n=5 na subamostra SINISA IES0001",
            "formula": "Cenarios explicitos A (1/3,1/3,1/3), B (0,5,0,5), C (0,5,0,5) e D (1/3,1/3,1/3) + LOO de pesos",
            "cobertura": "8/8 completo em Censo 2022; 5/8 em SINISA IES0001 (Benevides, Sta Barbara, Sta Izabel GM 2024 = Nao)",
            "dados_ausentes": "3/8 sem IES0001 por declaracao negativa; 6/8 sem INMET local; IBGE 2023 nao interpolado",
            "transformacoes": "Normalizacoes min-max, z-score e rank ordinal; sem imputacao de 0% em declaracao negativa",
            "versao": f"KW-08.3 / KW-08.4 / {release_id}",
            "limitacoes": [
                "Proibido apresentar qualquer cenario isolado como ranking unico universal de vulnerabilidade",
                "Estudo ecologico com n=8 unidades nao suporta inferencia causal nem regressao multivariada",
                geo_limitation,
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "descricao_estrutural",
            "m7_audit_anchor": "/dados-qualidade?aba=ausencias",
            "m8_protocol_anchor": "/evidencias-metodos#protocolo",
        },
        "data": {
            "no_universal_ranking_warning": (
                "Nao existe ranking unico universal de vulnerabilidade municipal na RMB (n=8). "
                "Belem varia 7 posicoes entre os cenarios A/D (8o) e C (1o), enquanto Benevides varia 4 posicoes dentro do proprio Cenario A."
            ),
            "geometry_provenance_note": geo_note,
            "scenarios": scenarios,
            "sinisa_excluded_cods": excluded_cods,
            "municipalities": municipalities,
        },
    }


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return round(2.0 * r * math.asin(math.sqrt(a)), 2)


def _suppress_small_health_cell(val: int | None, *, partial: bool = False, force_suppressed: bool = False) -> dict[str, Any]:
    if force_suppressed or (val is not None and 0 < val < 5):
        return {"value": None, "state": "SUPPRESSED_SDC"}
    if val is None:
        return {"value": None, "state": "MISSING_STRUCTURAL"}
    if val == 0:
        return {"value": 0, "state": "PARTIAL_PERIOD" if partial else "ZERO_REAL"}
    return {"value": val, "state": "PARTIAL_PERIOD" if partial else "VALID"}


def _build_health_payload(root: Path, release_id: str) -> dict[str, Any]:
    panel_rows = _read_csv(root / "data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv")
    val_pub = json.loads((root / "data/kw-08/processed/kw08_5_validation_summary_public.json").read_text(encoding="utf-8"))
    exp_pub = json.loads((root / "data/kw-08/processed/kw08_5_exploratory_stats_public.json").read_text(encoding="utf-8"))
    raw_bridge_rows = _read_csv(root / "data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv")
    _option_c_names = (
        "sih_rd_pa_rmb_a00_a09_2025_2026.csv",
        "kw08_4_sih_rd_excluded_177_nonresidents.csv",
        "kw08_1_sih_2024_in_2025_lag.csv",
    )
    bridge_rows: list[dict[str, str]] = []
    for brow in raw_bridge_rows:
        sanitized = dict(brow)
        for bk, bv in list(sanitized.items()):
            if isinstance(bv, str):
                cleaned = bv
                for optc in _option_c_names:
                    if optc in cleaned:
                        cleaned = cleaned.replace(
                            optc,
                            "base local consolidada SIH-RD (Option C - retida localmente, nao publicada)",
                        )
                sanitized[bk] = cleaned
        bridge_rows.append(sanitized)
    char_rows = _read_csv(root / "data/kw-08/processed/kw08_5_sih_epi_characterization_public.csv")
    cid_rows = _read_csv(root / "data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv")
    lag_rows = _read_csv(root / "data/kw-08/processed/kw08_5_sih_2024_in_2025_lag_summary_public.csv")

    years = sorted({int(r["ano"]) for r in panel_rows})
    panel_by_key = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel_rows}

    rmb_annual_series: list[dict[str, Any]] = []
    for yr in years:
        rows_yr = [r for r in panel_rows if int(r["ano"]) == yr]
        partial = yr == 2026
        pop_sum = sum(_int_or_none(r["pop_ibge"]) or 0 for r in rows_yr) if yr != 2023 else None
        tab_res = sum(_int_or_none(r["sih_res_atend_total"]) or 0 for r in rows_yr) if yr <= 2025 else None
        tab_loc = sum(_int_or_none(r["sih_loc_atend_total"]) or 0 for r in rows_yr) if yr <= 2025 else None
        rd_res = sum(_int_or_none(r["sih_rd_res_cmpt_a00_a09"]) or 0 for r in rows_yr) if yr >= 2025 else None
        rd_mov = sum(_int_or_none(r["sih_rd_mov_cmpt_a00_a09"]) or 0 for r in rows_yr) if yr >= 2025 else None
        ref_count = tab_res if tab_res is not None else rd_res
        taxa = round(ref_count * 100000.0 / pop_sum, 2) if (pop_sum and ref_count is not None) else None
        rmb_annual_series.append(
            {
                "ano": yr,
                "ano_incompleto": partial,
                "pop_ibge": (
                    {"value": None, "state": "MISSING_STRUCTURAL"}
                    if yr == 2023
                    else {"value": pop_sum, "state": "PARTIAL_PERIOD" if partial else "VALID"}
                ),
                "sih_tabnet_res_atend": _suppress_small_health_cell(tab_res),
                "sih_tabnet_loc_atend": _suppress_small_health_cell(tab_loc),
                "sih_rd_res_cmpt": _suppress_small_health_cell(rd_res, partial=partial),
                "sih_rd_mov_cmpt": _suppress_small_health_cell(rd_mov, partial=partial),
                "taxa_bruta_100k": (
                    {"value": None, "state": "MISSING_STRUCTURAL"}
                    if taxa is None
                    else {"value": taxa, "state": "PARTIAL_PERIOD" if partial else "VALID"}
                ),
            }
        )

    # Descobre celulas <5 em Benevides/Sta Barbara para aplicar supressao primaria + complementar irmaa
    sibling_pair = ("1501501", "1506351")
    suppress_pair_flags: set[tuple[int, str]] = set()
    for yr in years:
        for col in ("sih_res_atend_total", "sih_loc_atend_total", "sih_rd_res_cmpt_a00_a09", "sih_rd_mov_cmpt_a00_a09"):
            for sib in sibling_pair:
                val = _int_or_none(panel_by_key[(sib, yr)][col])
                if val is not None and 0 < val < 5:
                    suppress_pair_flags.add((yr, col))

    municipal_annual_series: list[dict[str, Any]] = []
    for c7, mun_name, _, _ in RMB_SEDES:
        series = []
        for yr in years:
            r = panel_by_key[(c7, yr)]
            partial = yr == 2026
            force_res_tab = c7 in sibling_pair and (yr, "sih_res_atend_total") in suppress_pair_flags
            force_loc_tab = c7 in sibling_pair and (yr, "sih_loc_atend_total") in suppress_pair_flags
            force_res_rd = c7 in sibling_pair and (yr, "sih_rd_res_cmpt_a00_a09") in suppress_pair_flags
            force_mov_rd = c7 in sibling_pair and (yr, "sih_rd_mov_cmpt_a00_a09") in suppress_pair_flags
            series.append(
                {
                    "ano": yr,
                    "ano_incompleto": partial,
                    "sih_tabnet_res_atend": _suppress_small_health_cell(
                        _int_or_none(r["sih_res_atend_total"]), force_suppressed=force_res_tab
                    ),
                    "sih_tabnet_loc_atend": _suppress_small_health_cell(
                        _int_or_none(r["sih_loc_atend_total"]), force_suppressed=force_loc_tab
                    ),
                    "sih_rd_res_cmpt": _suppress_small_health_cell(
                        _int_or_none(r["sih_rd_res_cmpt_a00_a09"]), partial=partial, force_suppressed=force_res_rd
                    ),
                    "sih_rd_mov_cmpt": _suppress_small_health_cell(
                        _int_or_none(r["sih_rd_mov_cmpt_a00_a09"]), partial=partial, force_suppressed=force_mov_rd
                    ),
                }
            )
        municipal_annual_series.append({"cod_ibge_7": c7, "municipio": mun_name, "series": series})

    territorial_sih_rd_periods: dict[str, dict[str, list[dict[str, Any]]]] = {
        "2025_CMPT_12M": {"MUNIC_RES": [], "MUNIC_MOV": []},
        "2026_CMPT_9M_PARCIAL": {"MUNIC_RES": [], "MUNIC_MOV": []},
    }
    monthly_cmpt_series: list[dict[str, Any]] = []
    epidemiological_profile: dict[str, list[dict[str, Any]]] = {
        "faixa_etaria": [],
        "sexo": [],
        "carater_atendimento": [],
        "obito_hospitalar_morte": [],
    }

    for row in char_rows:
        per = row["periodo_competencia"]
        partial = row["ano_incompleto"] == "True"
        dim = row["dimensao"]
        status = row["status_divulgacao"]
        is_supp = "SUPRIMIDO" in status
        n_val = None if is_supp else _int_or_none(row["n_aihs"])
        p_val = None if is_supp else _num_or_none(row["pct_no_periodo"])
        typed_n = (
            {"value": None, "state": "SUPPRESSED_SDC"}
            if is_supp
            else {"value": n_val, "state": "PARTIAL_PERIOD" if partial else "VALID"}
        )
        typed_p = (
            {"value": None, "state": "SUPPRESSED_SDC"}
            if is_supp
            else {"value": p_val, "state": "PARTIAL_PERIOD" if partial else "VALID"}
        )
        entry = {
            "periodo_competencia": per,
            "ano_incompleto": partial,
            "categoria": row["categoria"],
            "n_aihs": typed_n,
            "pct_no_periodo": typed_p,
            "status_divulgacao": status,
            "regra_sdc": row["regra_sdc"],
        }
        if dim == "municipio_residencia" and per in territorial_sih_rd_periods:
            territorial_sih_rd_periods[per]["MUNIC_RES"].append(entry)
        elif dim == "municipio_internacao_todos_atendidos_rmb" and per in territorial_sih_rd_periods:
            territorial_sih_rd_periods[per]["MUNIC_MOV"].append(entry)
        elif dim == "competencia_mes":
            monthly_cmpt_series.append(
                {
                    "competencia_mes": row["categoria"],
                    "periodo_competencia": per,
                    "ano_incompleto": partial,
                    "n_aihs": typed_n,
                    "pct_no_periodo": typed_p,
                }
            )
        elif dim in epidemiological_profile:
            epidemiological_profile[dim].append(entry)

    monthly_cmpt_series.sort(key=lambda x: str(x["competencia_mes"]))

    cid10_subgroups: list[dict[str, Any]] = []
    for row in cid_rows:
        partial = row["ano_incompleto"] == "True"
        ob_supp = "SUPRIMIDO" in row["status_divulgacao_obitos"]
        lt5_supp = "LT5" in row["status_divulgacao_proporcoes"]
        cid10_subgroups.append(
            {
                "periodo_competencia": row["periodo_competencia"],
                "ano_incompleto": partial,
                "categoria_cid10": row["categoria_cid10"],
                "descricao_cid10": row["descricao_cid10"],
                "n_aihs": {"value": _int_or_none(row["n_aihs"]), "state": "PARTIAL_PERIOD" if partial else "VALID"},
                "pct_aihs": {"value": _num_or_none(row["pct_aihs"]), "state": "PARTIAL_PERIOD" if partial else "VALID"},
                "pct_lt5_anos": (
                    {"value": None, "state": "SUPPRESSED_SDC"}
                    if lt5_supp or not row["pct_lt5_anos"]
                    else {"value": _num_or_none(row["pct_lt5_anos"]), "state": "PARTIAL_PERIOD" if partial else "VALID"}
                ),
                "pct_urgencia": {"value": None, "state": "SUPPRESSED_SDC"},
                "dias_perm_mediana": float(row["dias_perm_mediana"]),
                "dias_perm_media": float(row["dias_perm_media"]),
                "obitos_n": (
                    {"value": None, "state": "SUPPRESSED_SDC"}
                    if ob_supp or not row["obitos_n"]
                    else {"value": _int_or_none(row["obitos_n"]), "state": "PARTIAL_PERIOD" if partial else "VALID"}
                ),
                "val_tot_soma_brl": float(row["val_tot_soma_brl"]),
                "val_tot_mediana_brl": float(row["val_tot_mediana_brl"]),
                "nota_epistemica_transmissao": row["nota_epistemica_transmissao"],
                "regra_sdc": row["regra_sdc"],
            }
        )

    b1_bridge = val_pub["bloco1_sih_bridge"]
    reconciliation_bridge = {
        "interim_total": b1_bridge["interim_total"],
        "res_rmb_total": b1_bridge["res_rmb_total"],
        "res_rmb_2025": b1_bridge["res_rmb_2025"],
        "res_rmb_2026_parcial": b1_bridge["res_rmb_2026_parcial"],
        "res_rmb_mov_rmb": b1_bridge["res_rmb_mov_rmb"],
        "res_rmb_mov_fora_rmb": b1_bridge["res_rmb_mov_fora_rmb"],
        "excluded_nonresidents_mov_rmb": b1_bridge["excluded_nonresidents_mov_rmb"],
        "excluded_by_year": b1_bridge["excluded_by_year"],
        "excluded_by_mov_hospital_rmb": b1_bridge["excluded_by_mov_hospital_rmb"],
        "bridge_steps": bridge_rows,
    }

    b3_rec = exp_pub["bloco3_sih_reconciliation"]
    processing_lag_summary = {
        "belem_lag_2024_in_2025_count": b3_rec["belem_lag_2024_in_2025_count"],
        "belem_lag_by_dt_month": b3_rec["belem_lag_by_dt_month"],
        "belem_lag_by_cmpt_month": b3_rec["belem_lag_by_cmpt_month"],
        "belem_lag_by_diag": b3_rec["belem_lag_by_diag"],
        "belem_lag_months_distribution": b3_rec["belem_lag_months_distribution"],
        "public_rows": lag_rows,
    }

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M3",
        "resource": "health",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "DATASUS SIH-RD publico sanitizado (RDPA2501..2609) & TABNET NRPA (KW-08.5/08.6)",
            "periodo": "Serie 2017-2026* (2025 completo 12m; 2026* parcial Jan-Set 9m)",
            "territorio": "RMB (8 municipios) — distincao estrita MUNIC_RES vs MUNIC_MOV",
            "unidade": "AIH aprovada SUS (nao equivale a pessoa unica nem a incidencia populacional)",
            "denominador": "Populacao IBGE (exceto 2023 ausente) e totais de AIH por competencia",
            "formula": "Ponte 2.425 = 2.248 Residentes RMB + 177 Nao Residentes; SDC k >= 5",
            "cobertura": "8/8 municipios (com reagrupamento SDC Benevides + Santa Barbara do Para)",
            "dados_ausentes": "IBGE 2023 ausente (sem taxa); 2026* parcial 9m; celulas <5 e urgencia 2026* suprimidas SDC",
            "transformacoes": "Reagrupamento CID-10 Outros A00-A07, supressao complementar de obitos/proporcoes e bloqueio <5 municipal",
            "versao": f"KW-08.5 / KW-08.6 / {release_id}",
            "limitacoes": [
                "AIH aprovada nao equivale a pessoa unica nem mede incidencia epidemiologica",
                "CID-10 A00-A09 (especialmente A09, 80,65% em 2025) nao prova isoladamente veiculacao hidrica",
                "Obitos em AIH (MORTE == 1) nao equivalem a letalidade populacional; VAL_TOT nao mede custo economico total",
                "Proibido comparar volume bruto 2026* (9 meses) diretamente com 2025 (12 meses)",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "integridade_de_dados",
            "m7_audit_anchor": "/dados-qualidade?aba=sdc",
            "m8_protocol_anchor": "/evidencias-metodos#desenhos",
        },
        "data": {
            "editorial_contrast": {
                "shows": [
                    "Conciliacao exata entre microdados publicos sanitizados SIH-RD (2.425 registros) e residentes RMB (2.248 = 1.318 em 2025 + 930 em 2026* parcial).",
                    "Separacao rigorosa entre domicilio do paciente (MUNIC_RES) e hospital de internacao (MUNIC_MOV), evidenciando 177 AIHs de nao residentes atendidas na RMB.",
                    "Perfil clinico sob SDC k >= 5: 52,73% das AIHs em menores de 5 anos em 2025 (48,28% em 2026*), predominio de A09 (80,65% / 76,77%) e 92,55% das 188 AIHs tardias de 2024 faturadas ate lag 3 em 2025.",
                ],
                "does_not_prove": [
                    "Nao prova causalidade nem associacao estatistica entre saneamento, chuva e internacoes hospitalares.",
                    "Nao mede incidencia populacional nem individuos unicos (uma pessoa pode gerar multiplas AIHs).",
                    "Obito intra-hospitalar em AIH nao e taxa de letalidade epidemiologica e repasse SIH (VAL_TOT) nao representa custo economico total.",
                ],
            },
            "guardrails": [
                "AIH aprovada SUS != pessoa unica != incidencia populacional.",
                "CID-10 A00-A09 (predominio A09 inespecifico) nao representa automaticamente doenca de veiculacao hidrica.",
                "Separar obrigatoriamente MUNIC_RES (residencia) de MUNIC_MOV (atendimento hospitalar).",
                "Obitos hospitalares em AIH (MORTE == 1) nao equivalem a letalidade epidemiologica.",
                "VAL_TOT corresponde a repasse SIH, nao ao custo economico ou social total da internacao.",
                "Preservar 2026* parcial (Jan-Set, 9m), zeros reais (46 e 59 DIAS_PERM == 0) e supressao SDC k >= 5.",
            ],
            "reconciliation_bridge": reconciliation_bridge,
            "rmb_annual_series": rmb_annual_series,
            "municipal_annual_series": municipal_annual_series,
            "territorial_sih_rd_periods": territorial_sih_rd_periods,
            "monthly_cmpt_series": monthly_cmpt_series,
            "cid10_subgroups": cid10_subgroups,
            "epidemiological_profile": epidemiological_profile,
            "dias_perm_zeros_reais": {"2025": 46, "2026_parcial": 59},
            "processing_lag_summary": processing_lag_summary,
        },
    }


def _build_sanitation_payload(root: Path, release_id: str) -> dict[str, Any]:
    panel_rows = _read_csv(root / "data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv")
    sinisa_rows = {r["cod_ibge_7"]: r for r in _read_csv(root / "data/kw-08/interim/sinisa_2024_rmb_consolidado.csv")}
    depara_rows = _read_csv(root / "data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv")
    exp_pub = json.loads((root / "data/kw-08/processed/kw08_5_exploratory_stats_public.json").read_text(encoding="utf-8"))

    panel_by_key = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel_rows}
    years = sorted({int(r["ano"]) for r in panel_rows})

    municipal_snapshot: list[dict[str, Any]] = []
    municipal_series: list[dict[str, Any]] = []
    gm_neg_list: list[dict[str, Any]] = []
    gm_raw = exp_pub["bloco4_sinisa_audit"]["missing_ies0001_gm_2024"]

    for c7, mun_name, _, _ in RMB_SEDES:
        si = sinisa_rows[c7]
        r22 = panel_by_key[(c7, 2022)]
        esg_absent = si["status_completude_sinisa_2024"] == "ESGOTO_AUSENTE"

        municipal_snapshot.append(
            {
                "cod_ibge_7": c7,
                "municipio": mun_name,
                "prestador_agua": si["prestador_agua"],
                "prestador_esgoto": si["prestador_esgoto"],
                "gm_2024_abas_respondidas": int(si["gm_2024_abas_respondidas"]),
                "status_completude_sinisa_2024": si["status_completude_sinisa_2024"],
                "censo2022_agua_rede_pct": _typed_metric(r22["censo2022_agua_rede_principal_pct"]),
                "censo2022_esgoto_ligado_pct": _typed_metric(r22["censo2022_esgoto_rede_fossa_lig_pct"]),
                "censo2022_fossa_rudimentar_pct": _typed_metric(r22["censo2022_esgoto_fossa_rudimentar_pct"]),
                "sinisa_iag0001_pct": _typed_metric(si["iag0001_agua_total_pct"]),
                "sinisa_iag0002_pct": _typed_metric(si["iag0002_agua_urbana_pct"]),
                "sinisa_iag2013_perdas_pct": _typed_metric(si["iag2013_perdas_dist_pct"]),
                "sinisa_ies0001_pct": _typed_metric(si["ies0001_esgoto_total_pct"], missing_state="MISSING_DECLARATION_NEG" if esg_absent else "MISSING_STRUCTURAL"),
                "sinisa_ies2003_pct": _typed_metric(si["ies2003_esgoto_trat_agua_pct"], missing_state="MISSING_DECLARATION_NEG" if esg_absent else "MISSING_STRUCTURAL"),
                "sinisa_ies2004_pct": _typed_metric(si["ies2004_esgoto_trat_col_pct"], missing_state="MISSING_DECLARATION_NEG" if esg_absent else "MISSING_STRUCTURAL"),
            }
        )

        if esg_absent:
            gm_neg_list.append(
                {
                    "cod_ibge_7": c7,
                    "municipio": mun_name,
                    "censo2022_esgoto_ligado_pct": float(r22["censo2022_esgoto_rede_fossa_lig_pct"]),
                    "censo2022_fossa_rudimentar_pct": float(r22["censo2022_esgoto_fossa_rudimentar_pct"]),
                    "gm_2024_services": gm_raw.get(c7, []),
                }
            )

        snis_series = []
        sinisa_series = []
        post_2024_status = []
        for yr in years:
            r = panel_by_key[(c7, yr)]
            if yr <= 2022:
                snis_series.append(
                    {
                        "ano": yr,
                        "regime": "SNIS",
                        "prestador": r["snis_sinisa_prestador"] or None,
                        "in055_agua_total_pct": _typed_metric(r["snis_in055"], missing_state="MISSING_DECLARATION_NEG"),
                        "in023_agua_urbana_pct": _typed_metric(r["snis_in023"], missing_state="MISSING_DECLARATION_NEG"),
                        "in049_perdas_pct": _typed_metric(r["snis_in049"], missing_state="MISSING_DECLARATION_NEG"),
                        "in056_esgoto_total_pct": _typed_metric(r["snis_in056"], missing_state="MISSING_DECLARATION_NEG"),
                        "in046_esg_trat_agua_pct": _typed_metric(r["snis_in046"], missing_state="MISSING_DECLARATION_NEG"),
                        "in016_esg_trat_col_pct": _typed_metric(r["snis_in016"], missing_state="MISSING_DECLARATION_NEG"),
                    }
                )
            elif yr in (2023, 2024):
                esg_miss = "MISSING_DECLARATION_NEG" if esg_absent or not r["sinisa_ies0001"] else "MISSING_STRUCTURAL"
                sinisa_series.append(
                    {
                        "ano": yr,
                        "regime": "SINISA",
                        "prestador": r["snis_sinisa_prestador"] or None,
                        "iag0001_agua_total_pct": _typed_metric(r["sinisa_iag0001"], missing_state="MISSING_DECLARATION_NEG"),
                        "iag0002_agua_urbana_pct": _typed_metric(r["sinisa_iag0002"], missing_state="MISSING_DECLARATION_NEG"),
                        "iag2013_perdas_pct": _typed_metric(r["sinisa_iag2013"], missing_state="MISSING_DECLARATION_NEG"),
                        "ies0001_esgoto_total_pct": _typed_metric(r["sinisa_ies0001"], missing_state=esg_miss),
                        "ies2003_esg_trat_agua_pct": _typed_metric(r["sinisa_ies2003"], missing_state=esg_miss),
                        "ies2004_esg_trat_col_pct": _typed_metric(r["sinisa_ies2004"], missing_state=esg_miss),
                    }
                )
            else:
                post_2024_status.append(
                    {
                        "ano": yr,
                        "regime": "NAO_PUBLICADO",
                        "status": {"value": None, "state": "MISSING_STRUCTURAL"},
                        "note": "Ciclo SINISA posterior a 2024 ainda nao publicado nos artefatos oficiais de referencia.",
                    }
                )

        municipal_series.append(
            {
                "cod_ibge_7": c7,
                "municipio": mun_name,
                "snis_series": snis_series,
                "sinisa_series": sinisa_series,
                "post_2024_status": post_2024_status,
            }
        )

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M4",
        "resource": "sanitation",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "IBGE Censo 2022 (8/8), SNSA SNIS (2017-2022) e SINISA 2023-2024 / GM 2024 (KW-04 / KW-08)",
            "periodo": "SNIS 2017-2022 | Censo 2022 | SINISA 2023-2024 | 2025-2026* sem publicacao SINISA",
            "territorio": "8 municipios da RMB",
            "unidade": "Percentual de cobertura/atendimento/tratamento/perdas (%)",
            "denominador": "Domicilios particulares permanentes (Censo 2022) vs Pop. declarada/IBGE DFE0001 (SINISA 2024)",
            "formula": "Formulas oficiais SNSA/ACERTAR preservadas separadamente por regime (IN056 != IES0001)",
            "cobertura": "8/8 no Censo 2022 e IAG0001 (agua); 5/8 em IES0001 (3 mun. com declaracao negativa GM 2024 = Nao)",
            "dados_ausentes": "IES0001/IES2003/IES2004 ausentes por declaracao negativa (3 mun.); SNIS historico com nao respostas; investimentos nao coletados",
            "transformacoes": "Separacao fisica de series SNIS e SINISA; nenhuma interpolacao ou imputacao de 0%",
            "versao": f"KW-08.1 / KW-08.6 / {release_id}",
            "limitacoes": [
                "Proibido concatenar indicadores SNIS (IN056, 2017-2022) e SINISA (IES0001, 2023-2024) em curva unica",
                "Ausencia de prestador formal de esgoto em GM 2024 (Benevides, Sta Barbara, Sta Izabel) jamais equivale a 0% domiciliar",
                "Indicadores financeiros/investimentos e qualidade microbiologica da agua nao constam nos datasets KW-04/KW-08",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "descricao_estrutural",
            "m7_audit_anchor": "/dados-qualidade?aba=ausencias",
            "m8_protocol_anchor": "/evidencias-metodos#glossario",
        },
        "data": {
            "editorial_contrast": {
                "shows": [
                    "Distancia estrutural entre infraestrutura declarada pelos prestadores (SNIS/SINISA) e cobertura domiciliar observada pelo Censo 2022 nos 8 municipios.",
                    "Mudanca oficial de metodologia entre SNIS (2017-2022) e SINISA (2023-2024), com tabela De-Para ACERTAR indicando nao equivalencia entre IN056 e IES0001.",
                    "Confirmacao via GM 2024 de ausencia de prestador de esgotamento sanitario em Benevides, Santa Barbara do Para e Santa Izabel do Para (sem converter em 0%).",
                ],
                "does_not_prove": [
                    "Nao prova ausencia de solucoes individuais ou ligacoes domiciliares nos municipios com GM 2024 = Nao (Censo 2022 registra 2,93% a 8,09% ligado e ate 48,83% em fossa rudimentar).",
                    "Nao mede investimentos financeiros (R$), tarifas, intermitencia do abastecimento ou potabilidade microbiologica da agua.",
                    "Nao sustenta comparacao causal direta entre niveis municipais de saneamento e taxas hospitalares ecologicas (n=8).",
                ],
            },
            "guardrails": [
                "Separacao fisica obrigatoria entre SNIS (2017-2022) e SINISA (2023-2024): proibido concatenar IN056 com IES0001.",
                "Nao converter IES0001 ausente em 0%: os 3 municipios GM 2024 = Nao possuem declaracao negativa institucional (MISSING_DECLARATION_NEG).",
                "Diferenciar zero real, dado ausente estrutural (2025-2026*) e declaracao negativa de servico.",
                "IES2004 = 100% em municipios com baixissima coleta (ex.: Castanhal IES0001 = 0,72%) refere-se apenas ao esgoto efetivamente coletado, nao ao municipio inteiro.",
                "Nao produzir ranking unico que oculte assimetrias de cobertura entre Censo 2022 (n=8) e SINISA esgoto (n=5).",
            ],
            "investments_availability": {
                "state": "MISSING_STRUCTURAL",
                "available": False,
                "note": (
                    "Indicadores financeiros, receitas e investimentos em saneamento (modulos FN/DFN) nao foram ingeridos nos "
                    "datasets validados KW-04/KW-08; registrados explicitamente como MISSING_STRUCTURAL sem fabricacao."
                ),
            },
            "municipal_snapshot": municipal_snapshot,
            "municipal_series": municipal_series,
            "depara_comparability_matrix": depara_rows,
            "gm_2024_negative_declarations": gm_neg_list,
        },
    }


def _build_climate_payload(root: Path, release_id: str) -> dict[str, Any]:
    clim_rows = _read_csv(root / "data/kw-04/derived/climate_completeness_a201_a202.csv")
    panel_rows = _read_csv(root / "data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv")
    ext_rows = _read_csv(root / "data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv")
    ana_probe = json.loads((root / "sources/kw-08/ana_availability_probe.json").read_text(encoding="utf-8"))

    panel_by_key = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel_rows}
    station_coords = {
        "A201": {"codigo_estacao": "A201", "nome": "BELEM", "cod_ibge_7": "1501402", "municipio": "Belém", "latitude": -1.41111111, "longitude": -48.43944444, "distancia_sede_km": 8.77},
        "A202": {"codigo_estacao": "A202", "nome": "CASTANHAL", "cod_ibge_7": "1502400", "municipio": "Castanhal", "latitude": -1.30083333, "longitude": -47.94805555, "distancia_sede_km": 2.94},
    }

    local_stations: list[dict[str, Any]] = []
    for st_code in ("A201", "A202"):
        meta = station_coords[st_code]
        c7 = str(meta["cod_ibge_7"])
        by_yr = {int(r["ano"]): r for r in clim_rows if r["estacao"] == st_code}
        series: list[dict[str, Any]] = []
        for yr in range(2017, 2026):
            r = by_yr[yr]
            prec_pct = float(r["precip_completude_pct"])
            val80 = prec_pct >= 80.0
            series.append(
                {
                    "ano": yr,
                    "ano_incompleto": False,
                    "periodo_obs": f"{yr}-01-01..{yr}-12-31",
                    "precip_anual_mm": _typed_metric(r["precip_anual_mm"]),
                    "precip_max_horaria_mm": _typed_metric(r["precip_max_horaria_mm"]),
                    "precip_completude_pct": round(prec_pct, 2),
                    "umid_completude_pct": round(float(r["umid_completude_pct"]), 2),
                    "valido_80pct": val80,
                    "temp_media_c_limpa": _typed_metric(r["temp_media_c_sem_lt15c"]),
                    "temp_min_c": float(r["temp_min_c"]),
                    "temp_max_c": float(r["temp_max_c"]),
                    "temp_anomalias_lt15c": int(r["temp_anomalias_lt15c"]),
                    "quality_note": (
                        "16 anomalias termicas < 15 C removidas no calculo limpo"
                        if int(r["temp_anomalias_lt15c"]) > 0
                        else ("Baixa completude (< 80%): mes/ano nao recomendavel para serie continua" if not val80 else "Valido (>= 80% completude horaria)")
                    ),
                }
            )

        r26 = panel_by_key[(c7, 2026)]
        p26_pct = float(r26["inmet_kw08_precip_completude_pct"])
        series.append(
            {
                "ano": 2026,
                "ano_incompleto": True,
                "periodo_obs": r26["inmet_kw08_periodo"],
                "precip_anual_mm": _typed_metric(r26["inmet_kw08_precip_acumulada_mm"], partial=True),
                "precip_max_horaria_mm": {"value": None, "state": "PARTIAL_PERIOD"},
                "precip_completude_pct": round(p26_pct, 2),
                "umid_completude_pct": round(p26_pct, 2),
                "valido_80pct": p26_pct >= 80.0,
                "temp_media_c_limpa": _typed_metric(r26["inmet_kw08_temp_media_c_limpa"], partial=True),
                "temp_min_c": None,
                "temp_max_c": None,
                "temp_anomalias_lt15c": 0,
                "quality_note": "Periodo parcial 2026* (Jan-Out 10 meses); proibido comparar total mm contra anos de 12 meses.",
            }
        )

        local_stations.append(
            {
                **meta,
                "excluded_months_lt80_note": (
                    "Meses 2022-06 e 2025-12 excluidos das series mensais por completude < 80%; anomalia termica <15C em 2020 tratada."
                    if st_code == "A201"
                    else "Anos 2021-2023 apresentaram completude horaria < 80% (53,87%, 57,31%, 78,96%)."
                ),
                "series": series,
            }
        )

    municipal_coverage_status: list[dict[str, Any]] = []
    for c7, mun_name, lat, lon in RMB_SEDES:
        has_local = c7 in ("1501402", "1502400")
        st_code = "A201" if c7 == "1501402" else ("A202" if c7 == "1502400" else None)
        d_a201 = _haversine_km(lat, lon, float(station_coords["A201"]["latitude"]), float(station_coords["A201"]["longitude"]))
        d_a202 = _haversine_km(lat, lon, float(station_coords["A202"]["latitude"]), float(station_coords["A202"]["longitude"]))
        nearest = "A201 (Belém)" if d_a201 <= d_a202 else "A202 (Castanhal)"
        nearest_km = min(d_a201, d_a202)
        municipal_coverage_status.append(
            {
                "cod_ibge_7": c7,
                "municipio": mun_name,
                "has_local_station": has_local,
                "station_code": st_code,
                "coverage_state": (
                    {"value": st_code, "state": "VALID"}
                    if has_local
                    else {"value": None, "state": "MISSING_NO_STATION"}
                ),
                "distance_to_a201_km": d_a201,
                "distance_to_a202_km": d_a202,
                "nearest_local_station": nearest,
                "nearest_station_distance_km": nearest_km,
                "extrapolation_policy": (
                    "Estacao INMET automatica situada no territorio municipal."
                    if has_local
                    else "Sem estacao INMET local: extrapolacao espacial de chuva/temperatura expressamente proibida."
                ),
            }
        )

    ext_grouped: dict[str, dict[str, Any]] = {}
    for row in ext_rows:
        code = row["codigo_estacao"]
        if code in ("A201", "A202"):
            continue
        if code not in ext_grouped:
            ext_grouped[code] = {
                "codigo_estacao": code,
                "estacao": row["estacao"],
                "uf": row["uf"],
                "municipio_rmb_mais_proximo": row["municipio_rmb_mais_proximo"],
                "distancia_rmb_min_km": float(row["distancia_rmb_min_km"]),
                "distancia_belem_km": float(row["distancia_belem_km"]),
                "applicable_to_rmb": False,
                "completude_2025_pct": None,
                "precip_2025_mm": {"value": None, "state": "MISSING_COLLECTION_FAIL"},
                "completude_2026_pct": None,
                "precip_2026_parcial_mm": {"value": None, "state": "MISSING_COLLECTION_FAIL"},
            }
        comp = float(row["precip_completude_pct"])
        prec_typed = (
            {"value": None, "state": "MISSING_COLLECTION_FAIL"}
            if comp == 0.0
            else _typed_metric(row["precip_total_mm"], partial=(row["ano"] == "2026"))
        )
        if row["ano"] == "2025":
            ext_grouped[code]["completude_2025_pct"] = round(comp, 2)
            ext_grouped[code]["precip_2025_mm"] = prec_typed
        elif row["ano"] == "2026":
            ext_grouped[code]["completude_2026_pct"] = round(comp, 2)
            ext_grouped[code]["precip_2026_parcial_mm"] = prec_typed

    external_reference_stations = sorted(ext_grouped.values(), key=lambda x: float(x["distancia_belem_km"]))[:6]

    ana_status = {
        "state": "EXTERNAL_UNAVAILABLE",
        "epistemic_level": "Exercitado",
        "checked_at": ana_probe["checked_at"],
        "usable_data_obtained": bool(ana_probe["usable_data_obtained"]),
        "conclusion": ana_probe["conclusion"],
        "probes": [
            {
                "endpoint_id": p["endpoint_id"],
                "http_status": int(p["http_status"]),
                "usable_data": bool(p["usable_data"]),
                "body_bytes": int(p["body_bytes"]),
            }
            for p in ana_probe.get("probes", [])
        ],
    }

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M5",
        "resource": "climate",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "INMET Estacoes Automaticas A201/A202 e referencias PA (KW-04/KW-08) + Sonda ANA/SNIRH",
            "periodo": "2017-2025 completo + 2026* parcial (Jan-Out 10 meses)",
            "territorio": "Cobertura local em 2/8 municipios da RMB (Belem A201 e Castanhal A202 = 63,12% pop.)",
            "unidade": "Precipitacao acumulada/horaria (mm), temperatura (C) e completude horaria (%)",
            "denominador": "8.760 h/ano (8.784 h bissexto); corte minimo >= 80% de horas validas",
            "formula": "Soma horaria valida de precipitacao e media termica limpa (excluindo registros < 15 C)",
            "cobertura": "2/8 com estacao local (63,12% pop.); 6/8 sem estacao INMET local (36,88% pop.)",
            "dados_ausentes": "6/8 municipios sem estacao; meses <80% (2022-06, 2025-12 em A201; 2021-2023 A202); ANA 401/403/404/500",
            "transformacoes": "Filtro de anomalias termicas A201/2020 (< 15 C), flag de completude >=80% e separacao de 2026* parcial",
            "versao": f"KW-04 / KW-08.6 / {release_id}",
            "limitacoes": [
                "Duas estacoes (A201 e A202) NAO representam climaticamente todos os 8 municipios da RMB",
                "Proibido extrapolar ou interpolar chuva/temperatura para os 6 municipios sem estacao local",
                "Falha de coleta (0,0% completude em A227/A236) nao significa precipitacao zero (0 mm)",
                "Hidrologia ANA/SNIRH permanece indisponivel/omitida; proibida inferencia causal clima-saude ou previsao climatica",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "lacuna_externa",
            "m7_audit_anchor": "/dados-qualidade?aba=ausencias",
            "m8_protocol_anchor": "/evidencias-metodos#matriz",
        },
        "data": {
            "editorial_contrast": {
                "shows": [
                    "Series observadas de precipitacao e temperatura limpa nas duas unicas estacoes INMET locais da RMB: A201 (Belem) e A202 (Castanhal).",
                    "Criterio objetivo de qualidade (>= 80% de completude horaria), expondo baixa completude em A202 (2021-2023), 16 anomalias termicas em A201/2020 e corte parcial 2026* (Jan-Out).",
                    "Registro empirico (Exercitado) da tentativa de acesso a ANA/SNIRH com falhas HTTP, mantendo dados hidrologicos omitidos sem fabricacao.",
                ],
                "does_not_prove": [
                    "Nao representa o microclima dos 6 municipios sem estacao (Ananindeua, Marituba, Benevides, Sta Barbara, Sta Izabel, Barcarena).",
                    "Nao prova causalidade entre chuva, nivel fluvial e internacoes hospitalares (modelos KW-08.2/08.4 foram inconclusivos).",
                    "Nao gera previsoes climaticas nem substitui estacoes locais por estacoes externas de distancia (Tomé-Acu, Soure, Cameta).",
                ],
            },
            "guardrails": [
                "Apenas 2/8 municipios (Belem A201 e Castanhal A202 = 63,12% pop.) possuem estacao INMET local.",
                "Proibido extrapolar dados de A201/A202 para os 6 municipios sem estacao (36,88% da populacao).",
                "Nao transformar ausencia de observacao ou 0,0% de completude em zero milimetros (0 mm) de chuva.",
                "Identificar explicitamente estacoes utilizadas (A201 Belem e A202 Castanhal) e corte de completude >= 80%.",
                "Nao atribuir causalidade entre clima, saneamento e hospitalizacoes e nao produzir previsoes climaticas.",
            ],
            "coverage_summary": {
                "stations_local_count": 2,
                "municipalities_covered": ["1501402", "1502400"],
                "municipalities_uncovered": ["1500800", "1504422", "1501501", "1506351", "1506500", "1501303"],
                "pop_covered_pct": 63.12,
                "pop_uncovered_pct": 36.88,
                "completeness_threshold_pct": 80,
            },
            "local_stations": local_stations,
            "municipal_coverage_status": municipal_coverage_status,
            "external_reference_stations": external_reference_stations,
            "ana_hydrology_status": ana_status,
        },
    }


def _build_laboratory_payload(root: Path, release_id: str) -> dict[str, Any]:
    rob = json.loads((root / "data/kw-08/processed/kw08_2_robustness_summary.json").read_text(encoding="utf-8"))
    strat_pub = json.loads((root / "data/kw-08/processed/kw08_5_strategy_summary_public.json").read_text(encoding="utf-8"))
    val_pub = json.loads((root / "data/kw-08/processed/kw08_5_validation_summary_public.json").read_text(encoding="utf-8"))
    lag_rows = _read_csv(root / "data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv")
    exp_rows = _read_csv(root / "data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv")
    stab_rows = _read_csv(root / "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv")
    loo_rows = _read_csv(root / "data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv")

    holm_lookup: dict[tuple[str, int], dict[str, Any]] = {}
    for serie_key, entries in strat_pub["bloco1_review_kw08_2"]["holm_4lags"].items():
        for e in entries:
            holm_lookup[(serie_key, int(e["lag_meses"]))] = e

    lag_analysis: list[dict[str, Any]] = []
    for r in lag_rows:
        serie = r["serie_clima"]
        lag_m = int(r["lag_meses"])
        hl = holm_lookup.get((serie, lag_m), {})
        lag_analysis.append(
            {
                "serie_clima": serie,
                "janela_label": "58m (KW-05: 2021-2025)" if "58m" in serie else "64m (KW-08: 2021-2026-06)",
                "lag_meses": lag_m,
                "n_observacoes": int(r["n_observacoes"]),
                "spearman_orig_rho": float(r["spearman_orig_rho"]),
                "spearman_orig_p_ingenuo": float(r["spearman_orig_p_ingenuo"]),
                "spearman_orig_p_holm_4lags": hl.get("spearman_orig_p_holm_4lags"),
                "mbb_orig_ci95": r["mbb_orig_ci95"],
                "mbb_orig_block_p": float(r["mbb_orig_block_p"]),
                "spearman_ajustado_rho": float(r["spearman_ajustado_rho"]),
                "mbb_ajustado_ci95": r["mbb_ajustado_ci95"],
                "mbb_ajustado_block_p": float(r["mbb_ajustado_block_p"]),
                "mbb_ajustado_p_holm_4lags": hl.get("mbb_ajustado_p_holm_4lags"),
                "hac_pct_por_100mm": float(r["hac_pct_por_100mm"]),
                "hac_ci95_pct": r["hac_ci95_pct"],
                "hac_p_valor": float(r["hac_p_valor"]),
                "hac_p_holm_4lags": hl.get("hac_p_holm_4lags"),
                "glsar2_pct_por_100mm": float(r["glsar2_pct_por_100mm"]),
                "glsar2_ci95_pct": r["glsar2_ci95_pct"],
                "glsar2_p_valor": float(r["glsar2_p_valor"]),
                "glsar2_ljungbox_lag6_p": float(r["glsar2_ljungbox_lag6_p"]),
                "pos2022_n": int(r["pos2022_n"]),
                "pos2022_adj_rho": float(r["pos2022_adj_rho"]),
                "pos2022_adj_p_ingenuo": float(r["pos2022_adj_p_ingenuo"]),
                "source_artifact": "data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv",
            }
        )

    nb2_explanatory: list[dict[str, Any]] = []
    for r in exp_rows:
        nb2_explanatory.append(
            {
                "serie_clima": r["serie_clima"],
                "especificacao": r["especificacao"],
                "lag_meses": int(r["lag_meses"]),
                "n_obs": int(r["n_obs"]),
                "poisson_dispersao_pearson": float(r["poisson_dispersao_pearson"]),
                "poisson_hac_irr_100mm": float(r["poisson_hac_irr_100mm"]),
                "poisson_hac_p": float(r["poisson_hac_p"]),
                "nb2_alpha": float(r["nb2_alpha"]),
                "nb2_aic": float(r["nb2_aic"]),
                "nb2_hac_irr_100mm": float(r["nb2_hac_irr_100mm"]),
                "nb2_hac_ci95": r["nb2_hac_ci95"],
                "nb2_hac_p": float(r["nb2_hac_p"]),
                "nb2_hac_p_holm_4lags": float(r["nb2_hac_p_holm_4lags"]),
                "nb2_resid_lb6_p": float(r["nb2_resid_lb6_p"]),
                "source_artifact": "data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv",
            }
        )

    nb2_stability_models: list[dict[str, Any]] = []
    for r in stab_rows:
        phi_val = _num_or_none(r["phi_logY_lag1"])
        nb2_stability_models.append(
            {
                "cenario_estabilidade": r["cenario_estabilidade"],
                "descricao": r["descricao"],
                "modelo": r["modelo"],
                "sazonalidade": r["sazonalidade"],
                "lag_meses": int(r["lag_meses"]),
                "n_obs": int(r["n_obs"]),
                "poisson_dispersao": float(r["poisson_dispersao"]),
                "nb2_alpha": float(r["nb2_alpha"]),
                "nb2_aic": float(r["nb2_aic"]),
                "irr_por_100mm": float(r["irr_por_100mm"]),
                "irr_ci95": r["irr_ci95"],
                "p_valor_hac": float(r["p_valor_hac"]),
                "phi_logY_lag1": (
                    {"value": phi_val, "state": "VALID"}
                    if phi_val is not None
                    else {"value": None, "state": "MISSING_STRUCTURAL"}
                ),
                "ljungbox_lag6_p": float(r["ljungbox_lag6_p"]),
                "ljungbox_lag12_p": float(r["ljungbox_lag12_p"]),
            }
        )

    b3_nb2 = val_pub["bloco3_nb2_stability"]
    nb2_stability_grid = {
        "summary": {
            "total_models_evaluated": b3_nb2["total_models_evaluated"],
            "models_p_ge_005": b3_nb2["total_models_evaluated"] - b3_nb2["count_p_lt_005_uncorrected"],
            "models_p_lt_005_uncorrected": b3_nb2["count_p_lt_005_uncorrected"],
            "irr_min": b3_nb2["irr_min"],
            "irr_max": b3_nb2["irr_max"],
            "min_p_valor_hac": b3_nb2["min_p_valor_hac"],
            "top5_influential_months": b3_nb2["top5_influential_months"],
            "nickell_hurwicz_note": b3_nb2["note"],
            "source_artifact": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv",
        },
        "models": nb2_stability_models,
    }

    b2_ts = rob["bloco2_belem_time_series"]
    belem_ts_diag = {
        "n_total_aih_months": b2_ts["n_total_aih_months"],
        "n_climate_kw05": b2_ts["n_climate_kw05"],
        "n_climate_kw08_ext": b2_ts["n_climate_kw08_ext"],
        "missing_climate_months_kw05": b2_ts["missing_climate_months_kw05"],
        "ols_trend_seasonality_log_r2": b2_ts["ols_trend_seasonality_log_r2"],
        "trend_slope_log_per_month": b2_ts["trend_slope_log_per_month"],
        "pos2022_step_log": b2_ts["pos2022_step_log"],
        "adf_log_orig_stat": b2_ts["adf_log_orig_stat"],
        "adf_log_orig_p": b2_ts["adf_log_orig_p"],
        "adf_log_resid_stat": b2_ts["adf_log_resid_stat"],
        "adf_log_resid_p": b2_ts["adf_log_resid_p"],
        "ljungbox_log_orig_lag6_p": b2_ts["ljungbox_log_orig_lag6_p"],
        "ljungbox_log_orig_lag12_p": b2_ts["ljungbox_log_orig_lag12_p"],
        "ljungbox_log_resid_lag6_p": b2_ts["ljungbox_log_resid_lag6_p"],
        "ljungbox_log_resid_lag12_p": b2_ts["ljungbox_log_resid_lag12_p"],
        "source_artifact": "data/kw-08/processed/kw08_2_robustness_summary.json",
    }

    diagnostics_guide = [
        {
            "id": "ljung_box",
            "title": "Autocorrelacao Residual — Ljung-Box Lag 6 e Lag 12",
            "what_it_evaluates": "Testa se os residuos do modelo mantem autocorrelacao serial em horizontes ate 6 e 12 meses.",
            "why_it_matters": "Autocorrelacao residual nao modelada invalida erros padrao convencionais e pode gerar falsos positivos em series mensais.",
            "observed_result": "Na especificacao dinamica 64m (lag 0), Ljung-Box lag 6 apresentou p = 0,0671 (>= 0,05), porem lag 12 revelou p = 0,0168 (< 0,05), indicando dependencia sazonal residual.",
            "interpretation_criterion": "p >= 0,05 indica ausencia de evidencia de autocorrelacao ate o lag testado — condição necessaria, nunca suficiente para validar causalidade.",
            "limitation": "Em series curtas (n = 40..64), um unico teste Ljung-Box >= 0,05 tem baixo poder estatistico e nao descarta autocorrelacao em lags nao testados.",
            "source_artifact": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv",
            "m8_anchor": "/evidencias-metodos?aba=glossario&termo=Ljung-Box",
        },
        {
            "id": "cooks_d",
            "title": "Distancia de Cook e Pontos Influentes",
            "what_it_evaluates": "Mede quanto cada mes individual desloca os coeficientes estimados quando combinado residuo e alavancagem (hat).",
            "why_it_matters": "Em amostras mensais de 58 a 64 observacoes, um unico mes anomalo pode inverter ou criar significancia aparente.",
            "observed_result": "Mes 2023-01 atingiu Cook D = 0,9326 (aih = 114, hat = 0,4523, resid_deviance = 1,955), seguido de 2024-01 (0,1861) e 2023-10 (0,1553). A exclusao dos top-2 reduziu o pico pontual sem estabilizar conclusao positiva.",
            "interpretation_criterion": "Valores elevados de Cook D (> 4/n ou proximos de 1,0) exigem analise de sensibilidade excluindo pontos influentes.",
            "limitation": "Excluir observacoes pos-hoc apenas para buscar p < 0,05 introduz vies de selecao; os resultados devem ser reportados integralmente.",
            "source_artifact": "data/kw-08/processed/kw08_5_validation_summary_public.json",
            "m8_anchor": "/evidencias-metodos?aba=glossario&termo=Distancia%20de%20Cook",
        },
        {
            "id": "nb2_stability_nickell",
            "title": "Grade de Estabilidade NB2 (72 Especificacoes) & Vies de Nickell-Hurwicz",
            "what_it_evaluates": "Testa sensibilidade de IRR e p HAC frente a 9 janelas/sazonalidades x 2 estruturas (Convencional vs Dinamica) x 4 lags (0..3).",
            "why_it_matters": "Evita concluir com base em uma combinacao isolada escolhida apos olhar os dados (p-hacking).",
            "observed_result": "70 de 72 modelos apresentaram p_valor_hac >= 0,05 (IRR entre 0,9138 e 1,1349). Apenas 2 de 72 isolados sem correcao ficaram < 0,05 (JANELA_POS2022_40M lag 1 p = 0,0005 e SENS_SEM_TOP2 lag 0 p = 0,0459).",
            "interpretation_criterion": "Consistencia exige estabilidade ampla entre especificacoes e correcao de Holm-Bonferroni; achados pontuais isolados em subamostras curtas nao sustentam efeito.",
            "limitation": "Modelos dinamicos com log(Y_{t-1}) em series curtas sofrem risco conhecido de vies de Nickell-Hurwicz na dinamica autorregressiva.",
            "source_artifact": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv",
            "m8_anchor": "/evidencias-metodos?aba=protocolos",
        },
        {
            "id": "overdispersion",
            "title": "Sobredispersao Poisson vs Binomial Negativa (NB2)",
            "what_it_evaluates": "Compara variancia observada das AIHs contra a media assumida pelo modelo Poisson via estatistica de dispersao de Pearson.",
            "why_it_matters": "Com dispersao >> 1 (7,13 a 12,56 em Belem), regressao Poisson subestima erros padrao drasticamente; NB2 (alpha > 0) e HAC sao obrigatorios.",
            "observed_result": "Todos os 24 modelos explicativos apresentaram sobredispersao acentuada em Poisson (Pearson 7,131 a 12,564), reduzida adequadamente pelo parametro alpha NB2 (0,0582 a 0,122).",
            "interpretation_criterion": "Sempre adotar NB2 com erros robustos HAC sobre Poisson simples diante de dispersao > 2.",
            "limitation": "Mesmo corrigindo dispersao com NB2-HAC, nao se supera ausencia de microclima para 6/8 municipios nem confundidores individuais.",
            "source_artifact": "data/kw-08/processed/kw08_3_explanatory_modeling_diagnostics.csv",
            "m8_anchor": "/evidencias-metodos?aba=glossario&termo=NB2",
        },
    ]

    pwr = rob["bloco3_sanitation_sensitivity"]["power_diagnostics"]
    loo_exclusions = [
        {
            "indicador_saneamento": r["indicador_saneamento"],
            "ano_desfecho": int(r["ano_desfecho"]),
            "tipo_taxa": r["tipo_taxa"],
            "n_total": int(r["n_total"]),
            "municipio_removido": r["municipio_removido"],
            "cod_ibge_7_removido": r["cod_ibge_7_removido"],
            "rho_amostra_completa": float(r["rho_amostra_completa"]),
            "p_amostra_completa": float(r["p_amostra_completa"]),
            "rho_sem_municipio": float(r["rho_sem_municipio"]),
            "p_sem_municipio": float(r["p_sem_municipio"]),
            "delta_rho_loo": float(r["delta_rho_loo"]),
            "inversao_sinal": r["inversao_sinal"] == "True",
        }
        for r in loo_rows
    ]

    loo_sensitivity = {
        "power_diagnostics": {
            "n8_alpha05": {
                "min_abs_spearman_p05": pwr["n8_alpha05"]["min_abs_spearman_p05"],
                "power_at_rho_0_30": pwr["n8_alpha05"]["power_at_rho_0.30"],
                "power_at_rho_0_50": pwr["n8_alpha05"]["power_at_rho_0.50"],
                "power_at_rho_0_70": pwr["n8_alpha05"]["power_at_rho_0.70"],
            },
            "n5_alpha05": {
                "min_abs_spearman_p05": pwr["n5_alpha05"]["min_abs_spearman_p05"],
                "power_at_rho_0_30": pwr["n5_alpha05"]["power_at_rho_0.30"],
                "power_at_rho_0_50": pwr["n5_alpha05"]["power_at_rho_0.50"],
                "power_at_rho_0_70": pwr["n5_alpha05"]["power_at_rho_0.70"],
            },
        },
        "pair_summaries": rob["bloco3_sanitation_sensitivity"]["pair_summaries"],
        "exclusions": loo_exclusions,
        "source_artifact": "data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv",
    }

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M6",
        "resource": "laboratory",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "Auditoria estatistica KW-08.2, KW-08.3 e KW-08.4 sobre SIH TabNet Belem (A00-A09), INMET A201, IBGE e SINISA 2024",
            "periodo": "Belem mensal 2021-01..2026-06 (58m KW-05 vs 64m KW-08); LOO transversal 2024/2025",
            "territorio": "Series mensais restritas a Belem (A201); analise LOO sobre 8 municipios da RMB (n=5 em SINISA IES0001)",
            "unidade": "IRR por +100 mm, Spearman rho, Delta rho (LOO), Distancia de Cook, p_Holm e AIC",
            "denominador": "Offset populacional log(pop_ibge / 100.000) em Belem; n=8 (ou n=5 SINISA) no LOO transversal",
            "formula": "NB2 com harmonicos k=2, tendencia + degrau pos-2022, HAC Newey-West e correcao Holm-Bonferroni nos 4 lags",
            "cobertura": "1/8 municipios em serie temporal climatica+AIH valida (Belem A201); 8/8 Censo 2022 e 5/8 IES0001 no LOO",
            "dados_ausentes": "2022-06 e 2025-12 excluidos (<80% A201); IBGE 2023 ausente tratado por sensibilidade; 6/8 sem estacao INMET",
            "transformacoes": "Nenhum coeficiente recalculado na camada Web; todos os 72 NB2, 24 explicativos e 111 LOO exibidos integralmente",
            "versao": f"KW-08.2 / KW-08.3 / KW-08.4 / {release_id}",
            "limitacoes": [
                "Resultado epidemiologico atual e INCONCLUSIVO: 70/72 modelos NB2 com p >= 0,05 e LOO n=8 com potencia de 22,1%",
                "Proibido isolar 1 lag ou os 2/72 submodelos pontuais sem correcao de Holm-Bonferroni",
                "Ljung-Box lag 12 em 64m (p = 0,0168) e Cook D = 0,9326 em 2023-01 impedem validar adequacao causal",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "evidencia_epidemiologica",
            "m7_audit_anchor": "/dados-qualidade?aba=cobertura",
            "m8_protocol_anchor": "/evidencias-metodos?aba=protocolos",
        },
        "data": {
            "scientific_framing": {
                "pergunta_cientifica": "Variacoes mensais na precipitacao observada em Belem (A201) explicam variacoes nas AIHs A00-A09 alem de tendencia secular, quebra pos-2022, sazonalidade e dependencia serial? E indicadores municipais de saneamento associam-se de forma estavel as taxas de AIH na RMB (n=8)?",
                "hipotese": "H1 (Belem temporal): chuva nos lags 0..3 meses altera a taxa mensal de AIHs. H2 (RMB transversal): pior cobertura de agua/esgoto associa-se a maior taxa de AIHs municipais.",
                "dados_utilizados": "Belem mensal (n=58m KW-05 e n=64m KW-08, 2021-01..2026-06, INMET A201 >=80% + DATASUS TabNet + IBGE) e painel transversal RMB (8 municipios Censo 2022/SIH 2025; n=5 SINISA 2024).",
                "desenho_analitico": "Desenho C (Serie temporal ecologica intra-Belem com 4 lags simultaneos) e Desenho A/LOO (Correlacao ecologica transversal de Spearman n=8/n=5 com exclusao um-a-um).",
                "metodo_estatistico": "Correlacao de Spearman em residuos ajustados, Block Bootstrap (MBB), GLSAR(2), Regressao Binomial Negativa (NB2) Convencional e Dinamica com erros HAC Newey-West e ajuste de multiplicidade Holm-Bonferroni.",
                "resultado_observado": "A correlacao bruta em Belem lag 0 (rho = 0,3480, p = 0,0074 em 58m; caiu para rho = 0,1931, p = 0,1263 em 64m) nao resistiu aos ajustes empregados: 70/72 modelos NB2 com p_valor_hac >= 0,05 e p_Holm entre 0,2714 e 1,0. No LOO n=8, sinais inverteram com a retirada de 1 municipio.",
                "diagnosticos_chave": "Sobredispersao Poisson (7,13..12,56); Ljung-Box lag 6 = 0,0671 mas lag 12 = 0,0168 em 64m; mes 2023-01 altamente influente (Cook D = 0,9326); potencia transversal de apenas 22,1% para rho = 0,50 (17,9% em n=5).",
                "limitacoes": "6/8 municipios sem estacao INMET; hidrologia ANA indisponivel; ausencia IBGE 2023; risco de vies Nickell-Hurwicz em series curtas; AIH nao equivale a incidencia unica e 80,65% sao A09 inespecificos.",
                "interpretacao_permitida": "Evidencia epidemiologica atualmente INCONCLUSIVA para efeito de precipitacao ou saneamento sobre AIHs nessas escalas agregadas — nao comprova associacao causal nem comprova ausencia biologica de risco.",
            },
            "editorial_contrast": {
                "shows": [
                    "Auditoria reproduzivel de 72 modelos NB2 em Belem (58m e 64m), 4 lags simultaneos com Holm-Bonferroni e 111 exclusoes LOO na RMB.",
                    "A associacao bruta inicial de lag 0 em Belem (rho = 0,3480 em 58m) nao resistiu ao controle de tendencia, sazonalidade, erros HAC/GLSAR/MBB e multiplicidade de testes (70/72 com p >= 0,05).",
                    "Com apenas 8 municipios (potencia de 22,1% para rho = 0,50), correlacoes ecologicas transversais invertem de sinal ao retirar um unico municipio como Benevides.",
                ],
                "does_not_prove": [
                    "Nao prova que chuva ou falta de saneamento sejam inofensivos a saude — inconclusivo significa potencia, escala ou especificacao insuficientes.",
                    "Nao autoriza isolar 1 lag favoravel ou os 2/72 submodelos sem correcao como prova estatistica.",
                    "Nao gera modelo preditivo operacional nem pode ser extrapolado para os 6 municipios sem estacao meteorologica local.",
                ],
            },
            "guardrails": [
                "Exibir sempre os 4 lags (0, 1, 2, 3) juntos com correcao Holm-Bonferroni (proibido selecionar apenas o lag mais favoravel).",
                "Nao apresentar 2/72 modelos pontuais (p < 0,05 nao corrigido) ocultando os 70/72 com p >= 0,05.",
                "Sinalizar Ljung-Box lag 12 (p = 0,0168) e Cook D maximo em 2023-01 (0,9326): Ljung-Box >= 0,05 em teste isolado nao valida modelo.",
                "Serie temporal mensal modela exclusivamente Belem (INMET A201); proibida extrapolacao para outros 6 municipios sem estacao.",
                "LOO transversal tem n=8 (potencia 22,1%) e n=5 em IES0001 (potencia 17,9%); proibido transformar LOO em ranking municipal.",
                "Zero recalculo no cliente: todos os estimadores, ICs e diagnosticos provem diretamente dos artefatos auditados KW-08.2/08.3/08.4.",
            ],
            "belem_time_series_diagnostics": belem_ts_diag,
            "lag_analysis": lag_analysis,
            "nb2_explanatory_models": nb2_explanatory,
            "nb2_stability_grid": nb2_stability_grid,
            "diagnostics_guide": diagnostics_guide,
            "loo_sensitivity": loo_sensitivity,
            "non_executed_designs": [
                "Regressao multivariada transversal entre municipios (bloqueada por n=8 e n=5 em SINISA IES0001).",
                "Modelagem climatica mensal nos 6 municipios sem estacao INMET local (Ananindeua, Marituba, Benevides, Sta Barbara, Sta Izabel, Barcarena).",
                "Treinamento ou calibracao de modelo preditivo para gestores sem validacao externa nem hidrologia fluvial ANA.",
            ],
        },
    }


def _build_evidence_payload(root: Path, release_id: str) -> dict[str, Any]:
    ev_sep = _read_csv(root / "data/kw-08/processed/kw08_3_evidence_review_separated.csv")
    ev_mat = _read_csv(root / "data/kw-08/processed/kw08_2_evidence_matrix.csv")
    man = json.loads((root / "sources/kw-08/metadata-manifest.json").read_text(encoding="utf-8"))
    ibge_prov = json.loads((root / "sources/pd-06/ibge_malhas_v3_provenance.json").read_text(encoding="utf-8"))
    ana_probe = json.loads((root / "sources/kw-08/ana_availability_probe.json").read_text(encoding="utf-8"))

    mat_by_axis = {r["eixo_analitico"]: r for r in ev_mat}
    axis_meta = {
        "SIH-RD vs TabNet 2025 (fluxo hospitalar e lag 2024->2025)": {
            "id": "ev-sih-reconciliacao",
            "natureza_b1": "integridade_de_dados",
            "epistemic_level": "Validado",
            "fonte": "DATASUS SIH-RD (RDPA2501..2609) & TabNet NRPA",
            "dataset_origem": "data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv",
            "variaveis": "MUNIC_RES, MUNIC_MOV, DT_INTER, ANO_CMPT, DIAG_PRINC A00-A09",
            "metodo": "Conferencia deterministica integral e reconciliacao ponte 2.425 = 2.248 + 177",
            "limitacao": "AIH aprovada nao equivale a pessoa unica; cobertura .dbc restrita a UF PA (hipotese -4 registros interestaduais).",
            "module_link": "/saude?aba=mensal_lag",
        },
        "Ruptura metodologica SNIS (IN056) -> SINISA (IES0001)": {
            "id": "ev-snis-sinisa",
            "natureza_b1": "integridade_de_dados",
            "epistemic_level": "Validado",
            "fonte": "Ministerio das Cidades (SNSA): SNIS, SINISA 2024, GM 2024 e ACERTAR",
            "dataset_origem": "data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv",
            "variaveis": "IN055/IN056, IAG0001/IES0001, declaracao GM 2024, Censo 2022",
            "metodo": "Mapeamento documental De-Para oficial SNSA e checagem de declaracao negativa",
            "limitacao": "IN056 e IES0001 sao nao equivalentes; 3 municipios sem prestador em GM 2024 nao equivalem a 0% domiciliar.",
            "module_link": "/saneamento?aba=depara",
        },
        "Sazonalidade e tendencia secular de AIHs A00-A09 em Belem": {
            "id": "ev-belem-estrutura-temporal",
            "natureza_b1": "evidencia_estatistica",
            "epistemic_level": "Validado",
            "fonte": "DATASUS TabNet AIH Belem + IBGE Demografia",
            "dataset_origem": "data/kw-08/processed/kw08_2_robustness_summary.json",
            "variaveis": "Contagem mensal AIH (n=66m, 2021-01..2026-06), t_idx, degrau pos-2022, harmonicos k=2",
            "metodo": "Decomposicao STL, ADF, Ljung-Box e regressao OLS log-linear",
            "limitacao": "Descreve dependencia serial e tendencia nos dados de Belem (R2=0,5852); nao constitui inferencia etiologica nem causal.",
            "module_link": "/laboratorio?aba=diagnosticos",
        },
        "Precipitacao A201 vs AIHs A00-A09 em Belem — Lag 0": {
            "id": "ev-belem-chuva-lag0",
            "natureza_b1": "evidencia_epidemiologica",
            "epistemic_level": "Validado",
            "fonte": "INMET A201 Belem (>=80%) + DATASUS TabNet A00-A09 + IBGE",
            "dataset_origem": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv",
            "variaveis": "precip_mm lag 0, AIH mensal Belem, offset log(pop/100k), controle sazonal/AR",
            "metodo": "Spearman em residuos ajustados, MBB, GLSAR(2) e grade 72 modelos NB2-HAC + Holm-Bonferroni",
            "limitacao": "70/72 modelos NB2 com p >= 0,05; Ljung-Box lag 12 p = 0,0168 em 64m; ponto influente 2023-01 (Cook D = 0,9326).",
            "module_link": "/laboratorio?aba=lags",
        },
        "Precipitacao A201 vs AIHs A00-A09 em Belem — Lag 1 (e Lags 2-3)": {
            "id": "ev-belem-chuva-lags13",
            "natureza_b1": "hipotese_nao_validada",
            "epistemic_level": "Validado",
            "fonte": "INMET A201 Belem (>=80%) + DATASUS TabNet A00-A09 + IBGE",
            "dataset_origem": "data/kw-08/processed/kw08_2_belem_lag_robustness_comparison.csv",
            "variaveis": "precip_mm lags 1..3 meses vs AIHs mensais Belem (58m e 64m)",
            "metodo": "Teste conjunto dos 4 lags com erros HAC, GLSAR(2) e ajuste Holm-Bonferroni",
            "limitacao": "Sinal bruto inicial nao resistiu ao ajuste de tendencia, sazonalidade e multiplicidade (p_Holm entre 0,2714 e 1,0).",
            "module_link": "/laboratorio?aba=lags",
        },
        "Saneamento transversal vs Taxa AIH municipal (Censo 2022 e SINISA 2024)": {
            "id": "ev-saneamento-loo",
            "natureza_b1": "evidencia_territorial",
            "epistemic_level": "Validado",
            "fonte": "IBGE Censo 2022, SNSA SINISA 2024, DATASUS SIH 2025, ANS",
            "dataset_origem": "data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv",
            "variaveis": "Agua rede, Esgoto ligado, Fossa rudimentar, IAG0001, IES0001 vs Taxas Bruta/SUS-Dep/<5",
            "metodo": "Correlacao de Spearman com analise de sensibilidade Leave-One-Out (LOO) e calculo de potencia",
            "limitacao": "Potencia de apenas 22,1% em n=8 (17,9% em n=5); retirada de Benevides inverte o sinal de rho.",
            "module_link": "/laboratorio?aba=loo",
        },
        "Efeito climatico espacializado nos 6 municipios sem estacao INMET": {
            "id": "ev-inmet-6mun-lacuna",
            "natureza_b1": "limitacao_metodologica",
            "epistemic_level": "Validado",
            "fonte": "INMET Estacoes Automaticas PA & Matriz de Cobertura RMB",
            "dataset_origem": "data/kw-08/interim/inmet_pa_rmb_cobertura_distancias.csv",
            "variaveis": "tem_estacao_local, distancia_belem_km, precip_completude_pct",
            "metodo": "Auditoria geografica de cobertura das 8 sedes RMB e completude horaria >= 80%",
            "limitacao": "36,88% da populacao da RMB reside fora de Belem/Castanhal; extrapolacao espacial expressamente proibida.",
            "module_link": "/clima",
        },
        "Associacao hidrologica (vazao/cota fluvial ANA HydroWeb) vs AIHs": {
            "id": "ev-ana-indisponivel",
            "natureza_b1": "limitacao_metodologica",
            "epistemic_level": "Exercitado",
            "fonte": "ANA / SNIRH HydroWeb / Telemetria",
            "dataset_origem": "sources/kw-08/ana_availability_probe.json",
            "variaveis": "Vazao e cota fluvial (omitidas sem aquisicao)",
            "metodo": "Sonda automatizada HTTP/WSDL executada em 2026-12-03T12:34:38+00:00",
            "limitacao": "Endpoints retornaram HTTP 401/403/404/500 sem dados utilizaveis; hidrologia permanece NAO AVALIAVEL.",
            "module_link": "/clima?aba=ana",
        },
    }

    evidence_matrix: list[dict[str, Any]] = []
    for row in ev_sep:
        eixo = row["eixo_analitico"]
        em = mat_by_axis[eixo]
        am = axis_meta[eixo]
        evidence_matrix.append(
            {
                "id": am["id"],
                "eixo_analitico": eixo,
                "natureza_b1": am["natureza_b1"],
                "categoria_original_kw08": row["categoria_achado"],
                "classificacao": em["classificacao"],
                "epistemic_level": am["epistemic_level"],
                "escopo": em["escopo"],
                "fonte": am["fonte"],
                "dataset_origem": am["dataset_origem"],
                "variaveis": am["variaveis"],
                "metodo": am["metodo"],
                "resultado_observado": em["resultado_robustez_kw08_2"],
                "justificativa_kw08_3": row["revisao_epistemica_kw08_3"],
                "limitacao": am["limitacao"],
                "module_link": am["module_link"],
            }
        )

    scientific_protocols = [
        {
            "id": "A",
            "titulo": "Desenho A — Estudo Ecologico Municipal Longitudinal",
            "pergunta": "Como evoluem saneamento, demografia e AIHs A00-A09 entre 2017 e 2026* nos 8 municipios da RMB e quais lacunas existem?",
            "hipotese": "Desigualdades estruturais de agua/esgoto e quebras cadastrais diferenciam perfis municipais sem autorizar inferencia causal transversal em n=8.",
            "unidade_analise": "8 municipios x 10 anos (painel agregado: 640 linhas long nao independentes; Barcarena vigente na RMB desde 2023).",
            "variaveis": "Populacao IBGE (exceto 2023 ausente), SNIS (2017-2022), SINISA (2023-2024), Censo 2022, AIHs TabNet/SIH-RD e cobertura INMET.",
            "metodo": "Auditoria longitudinal tipada (zero real vs ausencia estrutural vs declaracao negativa) e descricao estratificada por regime.",
            "pressupostos": "Medidas repetidas nao independentes; impossibilidade de concatenar IN056 e IES0001; n=8 insuficiente para regressao multivariada.",
            "resultado_disponivel": "221 eventos ausentes tipificados, 21 zeros reais na matriz e contraste estrutural Censo 2022 (8/8) vs SINISA 2024 (n=5 em esgoto).",
            "inferencia_permitida": "Descricao longitudinal municipal e vigilancia das quebras de regime SNIS -> SINISA.",
            "proibicao_metodologica": "Proibido inferir causalidade ou ajustar regressoes transversais multivariadas com n = 8.",
            "limitacoes": "IBGE 2023 nulo oficial; 2026* parcial (9m); ausencia de investimentos financeiros; potencia 22,1% em LOO.",
            "epistemic_level": "Validado",
            "related_module_path": "/saneamento",
            "source_artifact": "knowledge/kw-08/kw08-4-iara-scientific-protocol.md",
        },
        {
            "id": "B",
            "titulo": "Desenho B — Caracterizacao Hospitalar SIH-RD (A00-A09)",
            "pergunta": "Qual o perfil clinico, etario, financeiro e de fluxo (MUNIC_RES vs MUNIC_MOV) das internacoes SUS A00-A09?",
            "hipotese": "Fluxos de internacao cruzam limites municipais e sofrem defasagem de faturamento (DT_INTER vs ANO_CMPT) e concentracao pediatrica.",
            "unidade_analise": "AIH aprovada SUS anonimizada (2.425 registros interim RDPA2501..2609 = 2.248 residentes RMB + 177 nao residentes).",
            "variaveis": "MUNIC_RES, MUNIC_MOV, DIAG_PRINC A00-A09, faixa etaria, sexo, CAR_INT, DIAS_PERM, MORTE, VAL_TOT.",
            "metodo": "Reconciliacao deterministica RDPA vs TabNet e tabulacao clinica sob controle estatistico SDC k >= 5.",
            "pressupostos": "AIH representa evento de internacao faturado no SUS PA (nao pessoa unica nem incidencia populacional).",
            "resultado_disponivel": "52,73% em <5 anos (2025), 80,65% em A09, 92,55% de 188 AIHs de 2024 em Belém faturadas ate lag 3 meses em 2025, 46/59 zeros reais em DIAS_PERM.",
            "inferencia_permitida": "Perfil assistencial, gravidade intra-hospitalar, repasse SIH e fluxos entre residencia e atendimento.",
            "proibicao_metodologica": "Proibido tratar AIH como pessoa unica/incidencia ou MORTE em AIH como letalidade populacional.",
            "limitacoes": "2026* parcial (Jan-Set 9m); cobertura .dbc limitada a PA; celulas <5 e pct_urgencia suprimidas por SDC.",
            "epistemic_level": "Validado",
            "related_module_path": "/saude",
            "source_artifact": "knowledge/kw-08/kw08-4-iara-scientific-protocol.md",
        },
        {
            "id": "C",
            "titulo": "Desenho C — Serie Temporal Explicativa de Belem (INMET A201)",
            "pergunta": "Variacoes mensais de precipitacao em Belem explicam variacoes nas AIHs A00-A09 apos controles temporais?",
            "hipotese": "Chuva mensal nos lags 0..3 associaria-se a oscilacoes nas AIHs apos controlar tendencia, quebra 2022/2023 e sazonalidade.",
            "unidade_analise": "Municipio-mes em Belem (n = 58m em KW-05 e n = 64m em KW-08, 2021-01..2026-06, INMET A201).",
            "variaveis": "Precipitacao mensal A201 (completude >=80%), AIH mensal Belem, offset log(pop/100k), harmonicos sazonais e log(Y_{t-1}).",
            "metodo": "NB2 Convencional e Dinamica com erros HAC Newey-West, MBB, GLSAR(2) e ajuste Holm-Bonferroni nos 4 lags juntos.",
            "pressupostos": "Ljung-Box >= 0,05 em serie curta e condicao necessaria, nao suficiente; modelos dinamicos sofrem risco de Nickell-Hurwicz.",
            "resultado_disponivel": "Inconclusivo: 70/72 especificacoes NB2 apresentaram p_valor_hac >= 0,05; lag 12 Ljung-Box p = 0,0168 em 64m; 2023-01 Cook D = 0,9326.",
            "inferencia_permitida": "Associacao temporal agregada intra-Belem com reportagem integral dos 4 lags, ICs e diagnosticos.",
            "proibicao_metodologica": "Proibido extrapolar para os 6 municipios sem estacao INMET ou treinar previsao sem validacao externa.",
            "limitacoes": "Meses 2022-06 e 2025-12 excluidos (<80%); hidrologia ANA omitida; ausencia de IBGE 2023; A09 inespecifico.",
            "epistemic_level": "Validado",
            "related_module_path": "/laboratorio",
            "source_artifact": "knowledge/kw-08/kw08-4-iara-scientific-protocol.md",
        },
        {
            "id": "D",
            "titulo": "Desenho D — Analise de Vulnerabilidade Territorial Multicenário",
            "pergunta": "Como variam as prioridades municipais conforme criterios sanitarios, relativos, absolutos ou de lacuna informacional?",
            "hipotese": "Diferentes criterios normativos produzem ordenacoes divergentes (sem existir ranking unico universal).",
            "unidade_analise": "8 municipios da RMB (Cenarios A, B, C e D + subamostra SINISA n=5).",
            "variaveis": "Deficit Censo 2022 (A), Taxas relativas SUS-Dep/<5 (B), Volume absoluto AIH/Pop (C) e Lacunas/INMET/GM24 (D).",
            "metodo": "Normalizacao min-max, z-score, rank ordinal e analise de sensibilidade de pesos/exclusoes.",
            "pressupostos": "Qualquer indice composto depende de pesos arbitrados e cobertura assimetrica das fontes.",
            "resultado_disponivel": "Belem varia 7 posicoes (1o em C vs 8o em A/D) e Benevides varia 4 posicoes intra-A; 3 municipios excluidos de IES0001.",
            "inferencia_permitida": "Priorizacao multicenario transparente para planejamento territorial diferenciando demanda absoluta, carencia relativa e cegueira de dados.",
            "proibicao_metodologica": "Proibido construir ranking unico absoluto de risco ou imputar 0% em IES0001 ausente.",
            "limitacoes": "Indicadores domiciliares do Censo sao de 2022; SINISA 2024 exclui 3 municipios em esgoto; malha oficial IBGE sem resolucao sub-municipal.",
            "epistemic_level": "Validado",
            "related_module_path": "/territorio",
            "source_artifact": "knowledge/kw-08/kw08-4-iara-scientific-protocol.md",
        },
    ]

    glossary = [
        {"termo": "AIH", "definicao": "Autorizacao de Internacao Hospitalar aprovada e faturada no SIH/SUS. Representa evento de internacao, nunca pessoa unica nem incidencia populacional.", "exemplo_rmb": "1.318 AIHs A00-A09 de residentes da RMB em 2025 e 930* em 2026* (9m).", "fonte": "DATASUS Informe Tecnico SIHSUS / kw08-4-iara-scientific-protocol.md", "module_path": "/saude"},
        {"termo": "CID-10", "definicao": "Classificacao Estatistica Internacional de Doencas (10a revisao); no IARA recorte A00-A09 (doencas infecciosas intestinais), dominado por A09 inespecifico.", "exemplo_rmb": "A09 soma 80,65% das AIHs A00-A09 da RMB em 2025 e nao comprova isoladamente transmissao hidrica.", "fonte": "data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv", "module_path": "/saude"},
        {"termo": "SIH", "definicao": "Sistema de Informacoes Hospitalares do SUS (RDPA microdados reduzidos e TabNet), fonte das internacoes hospitalares analisadas sob distincao MUNIC_RES vs MUNIC_MOV.", "exemplo_rmb": "Ponte publica 2.425 registros RDPA2501..2609 = 2.248 residentes RMB + 177 nao residentes.", "fonte": "data/kw-08/processed/kw08_5_sih_rd_reconciliation_bridge_public.csv", "module_path": "/saude"},
        {"termo": "SNIS", "definicao": "Sistema Nacional de Informacoes sobre Saneamento, vigente no painel ate 2022 (ex.: IN055 agua e IN056 esgoto); estruturalmente nao equivalente ao SINISA.", "exemplo_rmb": "Ananindeua saltou de IN056 3,42% no SNIS para IES0001 37,39% no SINISA por ruptura de formula/cadastro.", "fonte": "data/kw-08/processed/kw08_1_snis_sinisa_comparability_matrix.csv", "module_path": "/saneamento"},
        {"termo": "SINISA", "definicao": "Sistema Nacional de Informacoes em Saneamento Basico (2023-2024+), que substituiu o SNIS com glossarios e declaracao GM 2024 proprios.", "exemplo_rmb": "Na GM 2024 do SINISA, 3 municipios declararam nao haver prestador formal de esgotamento sanitario (IES0001 ausente).", "fonte": "data/kw-08/interim/sinisa_2024_rmb_consolidado.csv", "module_path": "/saneamento"},
        {"termo": "NB2", "definicao": "Regressao Binomial Negativa quadratica, usada quando contagens hospitalares apresentam forte sobredispersao face ao modelo Poisson.", "exemplo_rmb": "Em Belem, a dispersao Poisson atingiu 7,13 a 12,56; na grade de 72 modelos NB2-HAC, 70/72 tiveram p >= 0,05.", "fonte": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv", "module_path": "/laboratorio"},
        {"termo": "LOO", "definicao": "Leave-One-Out: analise de sensibilidade que recalcula uma estatistica retirando uma unidade por vez para testar dependencia a outliers.", "exemplo_rmb": "Ao retirar Benevides (n=8), a correlacao Censo Esgoto x Taxa Bruta 2025 oscila de +0,2857 para -0,0714 (inversao de sinal).", "fonte": "data/kw-08/processed/kw08_2_sanitation_sensitivity_loo.csv", "module_path": "/laboratorio"},
        {"termo": "Ljung-Box", "definicao": "Teste de portmanteau para autocorrelacao conjunta dos residuos ate um horizonte k de lags.", "exemplo_rmb": "Em Belem 64m (lag 0 dinamico), Ljung-Box lag 6 deu p = 0,0671 mas lag 12 acusou p = 0,0168 (< 0,05).", "fonte": "data/kw-08/processed/kw08_4_nb2_stability_diagnostics.csv", "module_path": "/laboratorio"},
        {"termo": "Holm-Bonferroni", "definicao": "Procedimento sequencial para controle de erro familiar em testes multiplos, corrigindo p-valores brutos quando varios lags ou hipoteses sao avaliados.", "exemplo_rmb": "Aplicado aos 4 lags (0..3) em Belem, elevando p_Holm para 0,2714..1,0 e bloqueando selecao de lag isolado.", "fonte": "data/kw-08/processed/kw08_5_strategy_summary_public.json", "module_path": "/laboratorio"},
        {"termo": "Distancia de Cook", "definicao": "Medida combinada de residuo e alavancagem que quantifica a influencia de cada observacao sobre os parametros estimados.", "exemplo_rmb": "O mes 2023-01 apresentou Cook D = 0,9326 (hat = 0,4523) nos modelos mensais de Belem.", "fonte": "data/kw-08/processed/kw08_5_validation_summary_public.json", "module_path": "/laboratorio"},
        {"termo": "SDC", "definicao": "Controle de Divulgacao Estatistica (Statistical Disclosure Control): limiar minimo operacional k >= 5 + supressao complementar e bloqueio de reconstrucao cruzada.", "exemplo_rmb": "Benevides + Sta Barbara e Marituba + Ananindeua foram reagrupados; pct_urgencia 2026* foi suprimida contra Eletivo < 5.", "fonte": "data/kw-08/processed/kw08_5_disclosure_control_log.json", "module_path": "/dados-qualidade"},
        {"termo": "Cobertura", "definicao": "Fracao real de municipios, populacao ou horas validas efetivamente observadas em cada sistema, antes de qualquer inferencia.", "exemplo_rmb": "INMET local cobre 2/8 municipios (63,12% da pop.); corte de qualidade horaria exige >= 80%.", "fonte": "data/kw-08/processed/kw08_coverage_matrix.csv", "module_path": "/dados-qualidade"},
        {"termo": "Ausencia estrutural", "definicao": "Lacuna oficial por inexistencia de divulgacao ou levantamento para o periodo/esfera (MISSING_STRUCTURAL), distinta de zero observado real.", "exemplo_rmb": "Populacao IBGE 2023 (ano pos-Censo sem estimativa SIDRA 6579) e SINISA 2025-2026.", "fonte": "data/kw-08/processed/kw08_2_missing_data_taxonomy.csv", "module_path": "/dados-qualidade"},
        {"termo": "Supressao estatistica", "definicao": "Ocultacao controlada (SUPPRESSED_SDC) de celulas ou percentuais que exponham ou permitam reconstruir contagens clinicas entre 1 e 4.", "exemplo_rmb": "Obitos em A08/A04/Outros e pct_urgencia 2026* aparecem como SUPPRESSED_SDC no bundle publico.", "fonte": "data/kw-08/processed/kw08_5_sih_cid10_subgroups_public.csv", "module_path": "/saude"},
        {"termo": "Falacia ecologica", "definicao": "Erro inferencial ao atribuir a individuos associacoes observadas apenas em medias ou taxas agregadas por municipio ou mes.", "exemplo_rmb": "Correlacao municipal em n=8 entre % de rede de agua e taxa hospitalar nao mede risco individual sem exposicao e desfecho no mesmo sujeito.", "fonte": "knowledge/kw-08/kw08-4-iara-scientific-protocol.md", "module_path": "/territorio"},
        {"termo": "MUNIC_RES vs MUNIC_MOV", "definicao": "Distincao entre o municipio de residencia do paciente (MUNIC_RES) e o municipio onde fica o hospital que realizou o atendimento (MUNIC_MOV).", "exemplo_rmb": "177 AIHs A00-A09 atendidas em hospitais da RMB eram de moradores de fora da RMB (ex.: 118 em Belem).", "fonte": "data/kw-08/processed/kw08_5_validation_summary_public.json", "module_path": "/saude"},
        {"termo": "Nickell-Hurwicz", "definicao": "Vies em estimadores dinamicos com variavel dependente defasada (log Y_{t-1}) em paineis ou series temporais curtas.", "exemplo_rmb": "Sinalizado nos modelos NB2 dinamicos de Belem (n=40..64 meses).", "fonte": "data/kw-08/processed/kw08_5_validation_summary_public.json", "module_path": "/laboratorio"},
    ]

    kw08_gen_date = str(man.get("generated_at", ""))[:10] or None
    citation_sources = [
        {
            "id": "datasus-sih",
            "instituicao": "Ministerio da Saude — DATASUS / SIHSUS",
            "nome_fonte": "Sistema de Informacoes Hospitalares do SUS (SIH-RD e TabNet NRPA, CID-10 A00-A09)",
            "identificador_conjunto": "Informe Tecnico SIHSUS + RDPA2501..2609 agregados publicos sanitizados KW-08.5/08.6",
            "periodo": "2017-2026* (2025 completo 12m; 2026* parcial Jan-Set 9m)",
            "data_acesso": {"value": kw08_gen_date, "state": "VALID" if kw08_gen_date else "MISSING_STRUCTURAL"},
            "url_oficial": {"value": "ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf", "state": "VALID"},
            "versao_artefato": f"KW-08.6 ({release_id})",
            "referencia_metodologica": "Protocolo SIH-RD MUNIC_RES vs MUNIC_MOV e controle SDC k >= 5 (kw08-4-iara-scientific-protocol.md)",
            "limitacao_principal": "AIH aprovada nao equivale a pessoa unica nem a incidencia; 80,65% em A09 inespecifico; dados individuais restritos sob Option C.",
        },
        {
            "id": "ibge-demografia-censo",
            "instituicao": "IBGE — Instituto Brasileiro de Geografia e Estatistica",
            "nome_fonte": "Censo Demografico 2022 & Estimativas Populacionais Municipais (SIDRA 4714/6579 / DOU 2024-2026)",
            "identificador_conjunto": "rmb_territorio_reconciliacao.csv + Estimativas Populacao 2024/2025/2026",
            "periodo": "2017-2026 (com ausencia oficial em 2023)",
            "data_acesso": {"value": kw08_gen_date, "state": "VALID" if kw08_gen_date else "MISSING_STRUCTURAL"},
            "url_oficial": {"value": "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.xls", "state": "VALID"},
            "versao_artefato": f"KW-04 / KW-08.6 ({release_id})",
            "referencia_metodologica": "Reconciliacao territorial 7 pre-2023 vs 8 desde 2023 (Barcarena LC 164/2023) e preservacao de 2023 nulo",
            "limitacao_principal": "Populacao oficial de 2023 nao publicada na SIDRA 6579 (mantida MISSING_STRUCTURAL sem interpolacao).",
        },
        {
            "id": "ibge-malhas-v3",
            "instituicao": "IBGE — Instituto Brasileiro de Geografia e Estatistica",
            "nome_fonte": "API de Malhas Territoriais v3 (Malha Municipal Digital — qualidade intermediaria)",
            "identificador_conjunto": "sources/pd-06/ibge_malhas_v3_rmb_8mun.geojson -> rmb-8mun.topojson",
            "periodo": "Vigencia territorial RMB (8 municipios)",
            "data_acesso": {"value": str(ibge_prov.get("acquired_at_utc", ""))[:10] or None, "state": "VALID"},
            "url_oficial": {"value": "https://servicodados.ibge.gov.br/api/v3/malhas/municipios/1501402?formato=application/vnd.geo+json&qualidade=intermediaria", "state": "VALID"},
            "versao_artefato": f"PD-06 E1 ({release_id})",
            "referencia_metodologica": "Dados Abertos IBGE (Decreto n. 8.777/2016); validacao geometrica 8/8 em CRS EPSG:4326",
            "limitacao_principal": "Resolucao poligonal intermediaria; nao representa divisas intramunicipais nem bairros.",
        },
        {
            "id": "snsa-snis-sinisa",
            "instituicao": "Ministerio das Cidades — SNSA",
            "nome_fonte": "SNIS, SINISA 2024 (Agua, Esgoto e Gestao Municipal GM 2024) e Matriz De-Para ACERTAR",
            "identificador_conjunto": "sinisa_2024_rmb_consolidado.csv + kw08_1_snis_sinisa_comparability_matrix.csv",
            "periodo": "SNIS 2017-2022 | SINISA 2023-2024",
            "data_acesso": {"value": kw08_gen_date, "state": "VALID" if kw08_gen_date else "MISSING_STRUCTURAL"},
            "url_oficial": {"value": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa", "state": "VALID"},
            "versao_artefato": f"KW-08.1 / KW-08.6 ({release_id})",
            "referencia_metodologica": "Separacao fisica SNIS | SINISA e tratamento de declaracao negativa GM 2024 = Nao em 3 municipios",
            "limitacao_principal": "IN056 e IES0001 sao nao equivalentes; indicadores financeiros (FN/DFN) ausentes neste ciclo.",
        },
        {
            "id": "inmet-automaticas",
            "instituicao": "INMET — Instituto Nacional de Meteorologia",
            "nome_fonte": "Estacoes Meteorologicas Automaticas (A201 Belem, A202 Castanhal e referencias PA)",
            "identificador_conjunto": "climate_completeness_a201_a202.csv + inmet_pa_rmb_cobertura_distancias.csv",
            "periodo": "2017-2025 completo + 2026* parcial Jan-Out (10m)",
            "data_acesso": {"value": kw08_gen_date, "state": "VALID" if kw08_gen_date else "MISSING_STRUCTURAL"},
            "url_oficial": {"value": "https://portal.inmet.gov.br/uploads/dadoshistoricos/2026.zip", "state": "VALID"},
            "versao_artefato": f"KW-04 / KW-08.6 ({release_id})",
            "referencia_metodologica": "Corte minimo >= 80% de completude horaria e remocao de anomalias termicas < 15 C (A201/2020)",
            "limitacao_principal": "Cobre apenas 2/8 municipios (63,12% da pop.); proibida extrapolacao espacial para os outros 6.",
        },
        {
            "id": "ana-snirh-probe",
            "instituicao": "ANA — Agencia Nacional de Aguas e Saneamento Basico",
            "nome_fonte": "Sonda de Disponibilidade Hidrologica ANA/SNIRH (HydroWeb / Telemetria)",
            "identificador_conjunto": "sources/kw-08/ana_availability_probe.json",
            "periodo": "Verificacao em 2026-12-03",
            "data_acesso": {"value": str(ana_probe.get("checked_at", ""))[:10] or None, "state": "VALID"},
            "url_oficial": {"value": "https://telemetriaws1.ana.gov.br/ServiceANA.asmx?WSDL", "state": "VALID"},
            "versao_artefato": f"KW-08 ({release_id})",
            "referencia_metodologica": "Nivel Exercitado (sonda automatizada sem obtencao de dados hidrologicos utilizaveis)",
            "limitacao_principal": "Endpoints retornaram HTTP 401/403/404/500 sem dados utilizaveis; hidrologia permanece omitida.",
        },
        {
            "id": "ans-tabnet",
            "instituicao": "ANS — Agencia Nacional de Saude Suplementar",
            "nome_fonte": "Taxa de Cobertura de Planos de Saude (ANS TabNet / Estimativa Populacao SUS-Dependente)",
            "identificador_conjunto": "Variaveis ans_cobertura_medica_pct e pop_sus_dependente_est em iara_panel_v2_rmb_2017_2026.csv",
            "periodo": "2017-2025",
            "data_acesso": {"value": None, "state": "MISSING_STRUCTURAL"},
            "url_oficial": {"value": None, "state": "MISSING_STRUCTURAL"},
            "versao_artefato": f"KW-04 / KW-08 ({release_id})",
            "referencia_metodologica": "Uso como denominador proxy de populacao SUS-dependente no Cenario B e LOO",
            "limitacao_principal": "Data de acesso e URL especifica da extracao historica ANS TabNet nao constam no manifesto KW-08; declarados explicitamente como nao disponiveis.",
        },
    ]

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M8",
        "resource": "evidence",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "Protocolo Cientifico KW-08.4, Matrizes de Evidencia KW-08.2/08.3, Manifestos KW-04/KW-08 e Proveniencia IBGE PD-06",
            "periodo": "2017-2026* (auditoria metodologica 2026-12-03/04)",
            "territorio": "8 municipios da RMB (Belem em serie mensal Desenho C; RMB n=8 nos Desenhos A e D; UF PA em fluxo SIH)",
            "unidade": "Afirmacoes cientificas rastreaveis, desenhos protocolares (A..D), termos do glossario e referencias bibliograficas verificadas",
            "denominador": "8 eixos da matriz de evidencias / 4 desenhos protocolares / 17 termos do glossario / 7 fontes catalogadas",
            "formula": "Classificacao estrita em 4 niveis (Disponivel, Documentado, Exercitado, Validado) + separacao Integridade != Evidencia Epidemiologica",
            "cobertura": "100% dos achados e termos de M1..M7 vinculados aos seus artefatos versionados publicos",
            "dados_ausentes": "Datas/URLs historicas nao manifestadas (ex.: ANS) permanecem MISSING_STRUCTURAL; hidrologia ANA registrada como Exercitado/Indisponivel",
            "transformacoes": "Integracao 1-para-1 dos manifestos e tabelas publicas KW-08 sem fabricar autores, datas ou URLs",
            "versao": f"KW-08.4 / KW-08.6 / {release_id}",
            "limitacoes": [
                "Citar ou documentar uma fonte nao comprova automaticamente uma interpretacao causal",
                "Walkthrough interno dos 8 modulos nao substitui validacao empirica com usuarios reais (pendente)",
                "Integridade de dados robusta (ex.: reconciliacao SIH) nao constitui evidencia epidemiologica",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "integridade_de_dados",
            "m7_audit_anchor": "/dados-qualidade?aba=sdc",
            "m8_protocol_anchor": "/evidencias-metodos?aba=protocolos",
        },
        "data": {
            "editorial_contrast": {
                "shows": [
                    "Separacao rigorosa entre integridade de dados (robusta em SIH-RD e ruptura SNIS->SINISA), evidencia estatistica descritiva e evidencia epidemiologica/territorial (atualmente inconclusiva).",
                    "Os 4 desenhos cientificos documentados (A..D) com perguntas, hipoteses, variaveis, pressupostos, inferencias permitidas e proibicoes explicitas.",
                    "Rastreabilidade integral de termos e fontes reais com campos ausentes explicitados sem invencao.",
                ],
                "does_not_prove": [
                    "Uma fonte oficial citada ou um dado com alta integridade documental nao validam automaticamente hipoteses causais clima-saneamento-saude.",
                    "Nao amplia os 4 protocolos oficiais nem declara validacao empirica com usuarios finais ainda nao executada.",
                ],
            },
            "separation_rule": "Integridade de Dados (reconciliacao e auditoria documental) != Evidencia Estatistica (estrutura descritiva) != Evidencia Epidemiologica (associacao ou causalidade).",
            "citation_guardrail": "Atencao: a geracao de referencia bibliografica atesta a proveniencia do conjunto de dados e metodo empregados; nunca comprova automaticamente interpretacoes ou causalidade.",
            "evidence_matrix": evidence_matrix,
            "scientific_protocols": scientific_protocols,
            "glossary": glossary,
            "citation_sources": citation_sources,
        },
    }


def _build_quality_payload(root: Path, release_id: str, sdc_gate_preview: dict[str, Any] | None = None) -> dict[str, Any]:
    panel_rows = _read_csv(root / "data/kw-08/processed/iara_panel_v2_rmb_2017_2026.csv")
    miss_rows = _read_csv(root / "data/kw-08/processed/kw08_2_missing_data_taxonomy.csv")
    wide_meta = json.loads((root / "data/kw-08/processed/kw08_2_municipal_matrix_wide_metadata.json").read_text(encoding="utf-8"))
    sdc_log = json.loads((root / "data/kw-08/processed/kw08_5_disclosure_control_log.json").read_text(encoding="utf-8"))
    man = json.loads((root / "sources/kw-08/metadata-manifest.json").read_text(encoding="utf-8"))
    cov_domain = _read_csv(root / "data/kw-08/processed/kw08_coverage_matrix.csv")

    by_category: dict[str, int] = {}
    for mr in miss_rows:
        cat = mr["tipo_ausencia"]
        by_category[cat] = by_category.get(cat, 0) + 1

    coverage_8x10: list[dict[str, Any]] = []
    for r in panel_rows:
        yr = int(r["ano"])
        c7 = r["cod_ibge_7"]
        pop_state = "MISSING_STRUCTURAL" if yr == 2023 else ("PARTIAL_PERIOD" if yr == 2026 else "VALID")
        esg_raw = r["sinisa_ies0001"] if yr in (2023, 2024) else ("" if yr >= 2025 else r["snis_in056"])
        if yr >= 2025:
            esg_state = "MISSING_STRUCTURAL"
        elif esg_raw == "":
            esg_state = "MISSING_DECLARATION_NEG" if yr >= 2023 else "MISSING_DECLARATION_NEG"
        else:
            esg_state = "VALID"

        loc_val = _int_or_none(r["sih_loc_atend_total"] if yr <= 2025 else r["sih_rd_mov_cmpt_a00_a09"])
        if loc_val == 0 and yr <= 2025:
            sih_state = "ZERO_REAL"
        elif yr == 2026:
            sih_state = "PARTIAL_PERIOD"
        else:
            sih_state = "VALID"

        inmet_state = (
            "VALID"
            if (c7 in ("1501402", "1502400") and yr <= 2025 and r["inmet_valido_80pct"] == "True")
            else ("PARTIAL_PERIOD" if (c7 in ("1501402", "1502400") and yr == 2026) else "MISSING_NO_STATION")
        )

        coverage_8x10.append(
            {
                "cod_ibge_7": c7,
                "municipio": r["municipio"],
                "ano": yr,
                "ano_incompleto": yr == 2026,
                "pop_state": pop_state,
                "sanitation_state": esg_state,
                "sih_state": sih_state,
                "inmet_state": inmet_state,
                "ana_state": "EXTERNAL_UNAVAILABLE",
                "sih_loc_count": {"value": loc_val, "state": sih_state},
            }
        )

    public_datasets = [
        {
            "path": entry["path"],
            "category": entry["category"],
            "agency": entry["agency"],
            "period": entry["period"],
            "bytes": entry["bytes"],
            "sha256": entry["sha256"],
            "git_tracked": True,
        }
        for entry in man["files"]
        if entry.get("git_tracked") is True and entry["path"].startswith("data/kw-08/processed/")
    ]

    local_only_summary = {
        "option_c_excluded_count": man["gitignored_rehydratable_files_count"],
        "option_c_excluded_bytes": man["gitignored_rehydratable_bytes"],
        "public_download_allowed": False,
        "categories": {
            "individual_sih_rd_csvs": len(sdc_log["local_only_excluded_from_git"]["individual_sih_rd_csvs"]),
            "detailed_small_cell_artifacts": len(sdc_log["local_only_excluded_from_git"]["detailed_aggregates_with_small_cells"]),
            "cross_risk_originals": len(sdc_log["local_only_excluded_from_git"]["cross_artifact_risk_originals"]),
            "raw_heavy_dbc_and_inmet_2026": man["gitignored_rehydratable_files_count"] - 11,
        },
        "policy_note": (
            "Arquivos brutos (.dbc DATASUS, CSVs horarios INMET), registros individuais SIH-RD e tabelas com celulas <5 "
            "permanecem exclusivamente locais sob Option C (.gitignore) e nunca sao expostos pela aplicacao Web."
        ),
    }

    sdc_summary = {
        "k_min_threshold": sdc_log["k_min_threshold"],
        "status": "APPROVED" if sdc_gate_preview is None else sdc_gate_preview["status"],
        "cross_artifact_leaks": sdc_log["sdc_operations_summary"]["cross_artifact_proportion_reconstruction_leaks"],
        "reconstructible_small_cells_count": sdc_log["sdc_operations_summary"]["reconstructible_small_cells_count"],
        "public_safe_outputs_count": len(sdc_log["public_safe_outputs"]),
        "guarantee_disclaimer": (
            "k >= 5 e o limiar minimo operacional; exige supressao complementar, auditoria cruzada "
            "percentual x denominador e revisao de quase-identificadores."
        ),
        "barriers": (
            {
                "B1_primary_suppression": True,
                "B2_complementary_suppression": True,
                "B3_cross_reconstruction": True,
                "B4_residual_allowlist_schema_privacy": True,
            }
            if sdc_gate_preview is None
            else {k: v["passed"] for k, v in sdc_gate_preview["barriers"].items()}
        ),
    }

    return {
        "contract_version": "1.0.0",
        "release_id": release_id,
        "module": "M7",
        "resource": "quality",
        "epistemic_level": "Validado",
        "state_flags": {
            "has_partial_period": True,
            "partial_years": [2026],
            "sdc_threshold_k": 5,
            "sdc_applied": True,
        },
        "transparency_card": {
            "fonte": "Manifesto KW-08.6 (sources/kw-08/metadata-manifest.json) + Auditorias KW-08.2 e KW-08.5/08.6",
            "periodo": "2017-2026* (auditoria de referencia 2026-12-03)",
            "territorio": "RMB (8 municipios) x 10 anos",
            "unidade": "Eventos de ausencia, zeros observados reais, bytes, SHA-256 e contagem de celulas SDC",
            "denominador": "80 unidades mun.-ano (wide) / 640 linhas (long) / 107 artefatos catalogados no manifesto",
            "formula": "Classificacao taxonomica das lacunas + Portao SDC 4 barreiras + SHA-256 deterministico",
            "cobertura": "73 artefatos publicos versionados (14.639.562 B) vs 34 locais Option C (72.257.161 B)",
            "dados_ausentes": "221 eventos catalogados (112 estrutural, 63 sem estacao INMET, 44 declaracao negativa, 2 coleta <80%)",
            "transformacoes": "Separacao formal zero real (21 na matriz + 46/59 DIAS_PERM==0) vs ausencias e supressao SDC",
            "versao": f"KW-08.6 / {release_id}",
            "limitacoes": [
                "k >= 5 nao garante anonimizacao absoluta isoladamente; exige supressao complementar e auditoria cruzada",
                "Reconstrucao local completa do zero exige reidratacao autorizada dos 34 artefatos pesados/Option C",
            ],
            "epistemic_level": "Validado",
            "evidence_nature": "integridade_de_dados",
            "m7_audit_anchor": "/dados-qualidade?aba=sdc",
            "m8_protocol_anchor": "/evidencias-metodos#protocolo",
        },
        "data": {
            "public_datasets": public_datasets,
            "domain_coverage_summary": cov_domain,
            "coverage_matrix_8x10": coverage_8x10,
            "missing_taxonomy_summary": {
                "total_events": len(miss_rows),
                "by_category": by_category,
                "sample_events": miss_rows[:12],
            },
            "real_zeros_summary": {
                "matrix_explicit_zeros_total": wide_meta["missing_vs_zero_audit"]["explicit_zero_cells_total"],
                "matrix_missing_cells_total": wide_meta["missing_vs_zero_audit"]["missing_cells_total"],
                "matrix_zero_variables": wide_meta["missing_vs_zero_audit"]["explicit_zero_variables"],
                "sih_rd_dias_perm_zero_2025": 46,
                "sih_rd_dias_perm_zero_2026_parcial": 59,
                "strict_null_vs_zero_consistency": wide_meta["missing_vs_zero_audit"]["strict_null_vs_zero_consistency"],
            },
            "granularity_warning": wide_meta["independent_observations_warning"],
            "sdc_gate_summary": sdc_summary,
            "local_only_summary": local_only_summary,
        },
    }


def _atomic_copy_dir(src_dir: Path, dst_dir: Path) -> None:
    dst_dir.parent.mkdir(parents=True, exist_ok=True)
    stage_dir = dst_dir.parent / f".staging_{dst_dir.name}"
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    shutil.copytree(src_dir, stage_dir)
    os.chmod(stage_dir, 0o755)
    for item in stage_dir.rglob("*"):
        os.chmod(item, 0o755 if item.is_dir() else 0o644)
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    os.replace(stage_dir, dst_dir)
    os.chmod(dst_dir, 0o755)


def build_public_release_bundle(
    root: Path,
    output_base_dir: Path,
    *,
    release_id: str = DEFAULT_RELEASE_ID,
    schemas_dir: Path | None = None,
) -> dict[str, Any]:
    """Gera o Public Release Bundle de modo deterministico e fail-closed via Portao SDC."""
    if schemas_dir is None:
        schemas_dir = root / "packages/iara-contracts/schemas"

    with tempfile.TemporaryDirectory(prefix="iara_release_") as tmp:
        tmp_dir = Path(tmp)
        overview_doc = _build_overview_payload(root, release_id)
        territorial_doc = _build_territorial_payload(root, release_id)
        health_doc = _build_health_payload(root, release_id)
        sanitation_doc = _build_sanitation_payload(root, release_id)
        climate_doc = _build_climate_payload(root, release_id)
        laboratory_doc = _build_laboratory_payload(root, release_id)
        evidence_doc = _build_evidence_payload(root, release_id)
        topo_doc, _ = _build_topojson(root)

        _write_json_deterministic(tmp_dir / "overview.json", overview_doc)
        _write_json_deterministic(tmp_dir / "territorial.json", territorial_doc)
        _write_json_deterministic(tmp_dir / "health.json", health_doc)
        _write_json_deterministic(tmp_dir / "sanitation.json", sanitation_doc)
        _write_json_deterministic(tmp_dir / "climate.json", climate_doc)
        _write_json_deterministic(tmp_dir / "laboratory.json", laboratory_doc)
        _write_json_deterministic(tmp_dir / "evidence.json", evidence_doc)
        _write_json_deterministic(tmp_dir / "rmb-8mun.topojson", topo_doc)

        # Passagem 1 para compor quality.json + public-manifest.json e rodar Portao SDC completo
        quality_doc = _build_quality_payload(root, release_id)
        _write_json_deterministic(tmp_dir / "quality.json", quality_doc)

        data_files = (
            "overview.json",
            "territorial.json",
            "health.json",
            "sanitation.json",
            "climate.json",
            "laboratory.json",
            "quality.json",
            "evidence.json",
            "rmb-8mun.topojson",
        )
        manifest_entries = []
        for fname in data_files:
            fp = tmp_dir / fname
            manifest_entries.append({"path": fname, "bytes": fp.stat().st_size, "sha256": _sha256_file(fp)})

        public_manifest = {
            "release_id": release_id,
            "reference_date": DEFAULT_REFERENCE_DATE,
            "contract_version": "1.0.0",
            "total_data_files": len(manifest_entries),
            "total_data_bytes": sum(e["bytes"] for e in manifest_entries),
            "under_1mb_limit": sum(e["bytes"] for e in manifest_entries) <= MAX_BUNDLE_BYTES,
            "files": manifest_entries,
        }
        _write_json_deterministic(tmp_dir / "public-manifest.json", public_manifest)

        gate_result = run_sdc_gate(tmp_dir, schemas_dir=schemas_dir, require_contracts=True)
        if gate_result["status"] != "APPROVED":
            raise RuntimeError(f"Portao SDC BLOQUEOU a geracao do release bundle: {json.dumps(gate_result, ensure_ascii=False)}")

        _write_json_deterministic(tmp_dir / "sdc-gate-report.json", gate_result)

        # Revalidacao final incluindo sdc-gate-report.json na arvore
        final_gate = run_sdc_gate(tmp_dir, schemas_dir=schemas_dir, require_contracts=True)
        if final_gate["status"] != "APPROVED":
            raise RuntimeError(f"Portao SDC falhou na revalidacao final: {json.dumps(final_gate, ensure_ascii=False)}")

        all_files = sorted(p for p in tmp_dir.iterdir() if p.is_file())
        total_bundle_bytes = sum(p.stat().st_size for p in all_files)
        if total_bundle_bytes > MAX_BUNDLE_BYTES:
            raise RuntimeError(f"Bundle excedeu o limite de 1 MiB ({total_bundle_bytes} bytes)")

        release_dir = output_base_dir / "v1" / release_id
        _atomic_copy_dir(tmp_dir, release_dir)

        latest_ptr = {
            "release_id": release_id,
            "reference_date": DEFAULT_REFERENCE_DATE,
            "base_path": f"/data/v1/{release_id}",
            "manifest_sha256": _sha256_file(release_dir / "public-manifest.json"),
            "sdc_gate_status": final_gate["status"],
            "total_bundle_bytes": total_bundle_bytes,
        }
        latest_path = output_base_dir / "latest-release.json"
        _write_json_deterministic(latest_path, latest_ptr)

        return {
            "release_id": release_id,
            "release_dir": release_dir.relative_to(root).as_posix() if release_dir.is_relative_to(root) else str(release_dir),
            "sdc_gate_status": final_gate["status"],
            "total_bundle_bytes": total_bundle_bytes,
            "files": [{"path": p.name, "bytes": p.stat().st_size, "sha256": _sha256_file(p)} for p in sorted(release_dir.iterdir())],
            "latest_manifest_sha256": latest_ptr["manifest_sha256"],
        }
