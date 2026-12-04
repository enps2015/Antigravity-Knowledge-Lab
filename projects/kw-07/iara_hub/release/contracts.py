"""Validacao programatica dos contratos JSON e invariantes cientificas (PD-05)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

VALID_DATA_STATES = {
    "VALID",
    "ZERO_REAL",
    "MISSING_STRUCTURAL",
    "MISSING_DECLARATION_NEG",
    "MISSING_NO_STATION",
    "MISSING_COLLECTION_FAIL",
    "PARTIAL_PERIOD",
    "EXTERNAL_UNAVAILABLE",
    "SUPPRESSED_SDC",
}

VALID_EPISTEMIC_LEVELS = {"Validado", "Exercitado", "Documentado", "Disponível"}
VALID_EVIDENCE_NATURES = {
    "integridade_de_dados",
    "descricao_estrutural",
    "evidencia_epidemiologica",
    "lacuna_externa",
}
REQUIRED_TRANSPARENCY_FIELDS = (
    "fonte",
    "periodo",
    "territorio",
    "unidade",
    "denominador",
    "formula",
    "cobertura",
    "dados_ausentes",
    "transformacoes",
    "versao",
    "limitacoes",
    "epistemic_level",
    "evidence_nature",
    "m7_audit_anchor",
    "m8_protocol_anchor",
)

ENVELOPE_REQUIRED_KEYS = (
    "contract_version",
    "release_id",
    "module",
    "resource",
    "epistemic_level",
    "state_flags",
    "transparency_card",
    "data",
)


def _is_nonempty_str(val: Any) -> bool:
    return isinstance(val, str) and len(val.strip()) > 0


def validate_transparency_card(card: Any, context: str = "transparency_card") -> list[str]:
    """Valida estritamente os 11 campos obrigatorios e metadados epistêmicos."""
    errors: list[str] = []
    if not isinstance(card, dict):
        return [f"{context}: deve ser um objeto JSON"]

    allowed = set(REQUIRED_TRANSPARENCY_FIELDS)
    extra = sorted(set(card.keys()) - allowed)
    if extra:
        errors.append(f"{context}: campos nao previstos no contrato: {extra}")

    for field in REQUIRED_TRANSPARENCY_FIELDS:
        if field not in card:
            errors.append(f"{context}: campo obrigatorio ausente '{field}'")

    for str_field in (
        "fonte",
        "periodo",
        "territorio",
        "unidade",
        "formula",
        "cobertura",
        "dados_ausentes",
        "transformacoes",
        "versao",
        "m7_audit_anchor",
        "m8_protocol_anchor",
    ):
        if str_field in card and not _is_nonempty_str(card[str_field]):
            errors.append(f"{context}.{str_field}: deve ser string nao vazia")

    if "denominador" in card:
        den = card["denominador"]
        if den is not None and not _is_nonempty_str(den):
            errors.append(f"{context}.denominador: deve ser string nao vazia ou null")

    if "limitacoes" in card:
        lims = card["limitacoes"]
        if not isinstance(lims, list) or len(lims) == 0 or not all(_is_nonempty_str(x) for x in lims):
            errors.append(f"{context}.limitacoes: deve ser lista nao vazia de strings")

    if card.get("epistemic_level") not in VALID_EPISTEMIC_LEVELS:
        errors.append(f"{context}.epistemic_level invalido: {card.get('epistemic_level')!r}")
    if card.get("evidence_nature") not in VALID_EVIDENCE_NATURES:
        errors.append(f"{context}.evidence_nature invalido: {card.get('evidence_nature')!r}")

    return errors


def validate_typed_value(obj: Any, context: str) -> list[str]:
    """Valida celula tipada {value, state} impedindo ausencia convertida em zero."""
    if not isinstance(obj, dict):
        return [f"{context}: valor tipado deve ser objeto {{value, state}}"]
    state = obj.get("state")
    value = obj.get("value")
    if state not in VALID_DATA_STATES:
        return [f"{context}: state invalido {state!r}"]
    if state == "ZERO_REAL" and value != 0:
        return [f"{context}: state ZERO_REAL exige value == 0, recebido {value!r}"]
    if state in {
        "MISSING_STRUCTURAL",
        "MISSING_DECLARATION_NEG",
        "MISSING_NO_STATION",
        "MISSING_COLLECTION_FAIL",
        "EXTERNAL_UNAVAILABLE",
        "SUPPRESSED_SDC",
    } and value == 0:
        return [f"{context}: estado de ausencia/restricao '{state}' convertido indevidamente em zero (0)"]
    return []


def validate_envelope(doc: Any, expected_module: str, expected_resource: str) -> list[str]:
    """Valida envelope comum contra contrato JSON."""
    errors: list[str] = []
    if not isinstance(doc, dict):
        return [f"{expected_resource}: raiz deve ser objeto JSON"]
    for k in ENVELOPE_REQUIRED_KEYS:
        if k not in doc:
            errors.append(f"{expected_resource}: chave obrigatoria ausente '{k}'")
    if errors:
        return errors

    if not re.match(r"^1\.\d+\.\d+$", str(doc["contract_version"])):
        errors.append(f"{expected_resource}.contract_version invalida: {doc['contract_version']!r}")
    if not _is_nonempty_str(doc["release_id"]):
        errors.append(f"{expected_resource}.release_id invalido")
    if doc["module"] != expected_module:
        errors.append(f"{expected_resource}.module esperado {expected_module!r}, obtido {doc['module']!r}")
    if doc["resource"] != expected_resource:
        errors.append(f"{expected_resource}.resource esperado {expected_resource!r}, obtido {doc['resource']!r}")
    if doc["epistemic_level"] not in VALID_EPISTEMIC_LEVELS:
        errors.append(f"{expected_resource}.epistemic_level invalido: {doc['epistemic_level']!r}")

    sf = doc["state_flags"]
    if not isinstance(sf, dict):
        errors.append(f"{expected_resource}.state_flags deve ser objeto")
    else:
        for req_sf in ("has_partial_period", "partial_years", "sdc_threshold_k", "sdc_applied"):
            if req_sf not in sf:
                errors.append(f"{expected_resource}.state_flags.{req_sf} ausente")
        if not isinstance(sf.get("sdc_threshold_k"), int) or int(sf["sdc_threshold_k"]) < 5:
            errors.append(f"{expected_resource}.state_flags.sdc_threshold_k deve ser inteiro >= 5")

    errors.extend(validate_transparency_card(doc.get("transparency_card"), f"{expected_resource}.transparency_card"))
    if not isinstance(doc.get("data"), dict):
        errors.append(f"{expected_resource}.data deve ser objeto")
    return errors


def _validate_overview_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for k in (
        "territory_scope",
        "editorial_contrast",
        "municipalities",
        "rmb_summary",
        "annual_series",
        "domain_coverage",
        "ana_status",
        "kpis",
    ):
        if k not in data:
            errors.append(f"overview.data.{k} ausente")
    if errors:
        return errors

    ec = data["editorial_contrast"]
    if not isinstance(ec, dict) or not ec.get("shows") or not ec.get("does_not_prove"):
        errors.append("overview.data.editorial_contrast incompleto")
    if not isinstance(data["municipalities"], list) or len(data["municipalities"]) != 8:
        errors.append("overview.data.municipalities deve conter exatamente 8 municipios")
    if not isinstance(data["annual_series"], list) or len(data["annual_series"]) < 10:
        errors.append("overview.data.annual_series deve conter >= 10 anos")
    else:
        y2023 = next((r for r in data["annual_series"] if r.get("ano") == 2023), None)
        if y2023 is None:
            errors.append("overview.data.annual_series sem ano 2023")
        else:
            errors.extend(validate_typed_value(y2023.get("pop_ibge"), "overview.annual_series[2023].pop_ibge"))
            if y2023.get("pop_ibge", {}).get("state") != "MISSING_STRUCTURAL":
                errors.append("overview.annual_series[2023].pop_ibge deve ter state MISSING_STRUCTURAL")
    ana = data["ana_status"]
    if not isinstance(ana, dict) or ana.get("usable_data_obtained") is not False:
        errors.append("overview.data.ana_status.usable_data_obtained deve ser False")
    if not isinstance(data["kpis"], list) or len(data["kpis"]) < 4:
        errors.append("overview.data.kpis deve conter >= 4 indicadores")
    for idx, m in enumerate(data["municipalities"]):
        if "pop_2023" in m:
            errors.extend(validate_typed_value(m["pop_2023"], f"overview.municipalities[{idx}].pop_2023"))
            if m["pop_2023"].get("state") != "MISSING_STRUCTURAL":
                errors.append(f"overview.municipalities[{idx}].pop_2023 deve ser MISSING_STRUCTURAL")
    return errors


def _validate_territorial_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for k in ("no_universal_ranking_warning", "geometry_provenance_note", "scenarios", "municipalities", "sinisa_excluded_cods"):
        if k not in data:
            errors.append(f"territorial.data.{k} ausente")
    if errors:
        return errors

    if not _is_nonempty_str(data["no_universal_ranking_warning"]):
        errors.append("territorial.data.no_universal_ranking_warning obrigatorio")
    if not isinstance(data["scenarios"], list) or len(data["scenarios"]) != 4:
        errors.append("territorial.data.scenarios deve conter exatamente 4 cenarios A-D")
    if not isinstance(data["municipalities"], list) or len(data["municipalities"]) != 8:
        errors.append("territorial.data.municipalities deve conter exatamente 8 municipios")
    if not isinstance(data["sinisa_excluded_cods"], list) or len(data["sinisa_excluded_cods"]) != 3:
        errors.append("territorial.data.sinisa_excluded_cods deve conter os 3 municipios excluidos em 2024")

    excluded_set = set(data["sinisa_excluded_cods"])
    for idx, m in enumerate(data["municipalities"]):
        if "sinisa_ies0001" in m:
            errors.extend(validate_typed_value(m["sinisa_ies0001"], f"territorial.municipalities[{idx}].sinisa_ies0001"))
            if m.get("cod_ibge_7") in excluded_set:
                if m["sinisa_ies0001"].get("state") != "MISSING_DECLARATION_NEG" or m["sinisa_ies0001"].get("value") is not None:
                    errors.append(f"territorial.municipalities[{idx}] sem IES0001 deve ser null com state MISSING_DECLARATION_NEG (nunca 0)")
    return errors


def _validate_quality_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for k in (
        "public_datasets",
        "coverage_matrix_8x10",
        "missing_taxonomy_summary",
        "real_zeros_summary",
        "granularity_warning",
        "sdc_gate_summary",
        "local_only_summary",
    ):
        if k not in data:
            errors.append(f"quality.data.{k} ausente")
    if errors:
        return errors

    if not isinstance(data["coverage_matrix_8x10"], list) or len(data["coverage_matrix_8x10"]) != 80:
        errors.append("quality.data.coverage_matrix_8x10 deve ter exatamente 80 registros (8x10)")
    los = data["local_only_summary"]
    if los.get("public_download_allowed") is not False:
        errors.append("quality.data.local_only_summary.public_download_allowed deve ser False")
    for ds in data["public_datasets"]:
        if ds.get("git_tracked") is False:
            errors.append(f"quality.data.public_datasets inclui item Option C restrito: {ds.get('path')}")
    return errors


def _validate_health_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = (
        "editorial_contrast",
        "guardrails",
        "reconciliation_bridge",
        "rmb_annual_series",
        "municipal_annual_series",
        "territorial_sih_rd_periods",
        "monthly_cmpt_series",
        "cid10_subgroups",
        "epidemiological_profile",
        "processing_lag_summary",
    )
    for k in required:
        if k not in data:
            errors.append(f"health.data.{k} ausente")
    if errors:
        return errors

    bridge = data["reconciliation_bridge"]
    if bridge.get("interim_total") != 2425 or bridge.get("res_rmb_total") != 2248 or bridge.get("excluded_nonresidents_mov_rmb") != 177:
        errors.append("health.data.reconciliation_bridge divergente da ponte publica 2425 = 2248 + 177")

    for row in data["rmb_annual_series"]:
        if row.get("ano") == 2023:
            errors.extend(validate_typed_value(row.get("pop_ibge"), "health.rmb_annual_series[2023].pop_ibge"))
            if row.get("pop_ibge", {}).get("state") != "MISSING_STRUCTURAL":
                errors.append("health.rmb_annual_series[2023].pop_ibge deve ter state MISSING_STRUCTURAL")

    for mun in data["municipal_annual_series"]:
        c7 = mun.get("cod_ibge_7")
        for srow in mun.get("series", []):
            for metric_key in ("sih_tabnet_res_atend", "sih_tabnet_loc_atend", "sih_rd_res_cmpt", "sih_rd_mov_cmpt"):
                cell = srow.get(metric_key)
                if cell is not None:
                    errors.extend(validate_typed_value(cell, f"health.municipal[{c7}][{srow.get('ano')}].{metric_key}"))
                    val = cell.get("value")
                    if isinstance(val, (int, float)) and not isinstance(val, bool) and 0 < val < 5:
                        errors.append(f"health.municipal[{c7}][{srow.get('ano')}].{metric_key} expoe celula < 5 ({val})")

    if len(data["cid10_subgroups"]) != 8:
        errors.append("health.data.cid10_subgroups deve conter exatamente 8 registros publicos (2025 e 2026*)")
    for idx, sg in enumerate(data["cid10_subgroups"]):
        for tk in ("n_aihs", "obitos_n", "pct_urgencia", "pct_lt5_anos"):
            errors.extend(validate_typed_value(sg.get(tk), f"health.cid10_subgroups[{idx}].{tk}"))
        if sg.get("pct_urgencia", {}).get("state") != "SUPPRESSED_SDC":
            errors.append(f"health.cid10_subgroups[{idx}].pct_urgencia deve permanecer SUPPRESSED_SDC")

    return errors


def _validate_sanitation_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = (
        "editorial_contrast",
        "guardrails",
        "investments_availability",
        "municipal_snapshot",
        "municipal_series",
        "depara_comparability_matrix",
        "gm_2024_negative_declarations",
    )
    for k in required:
        if k not in data:
            errors.append(f"sanitation.data.{k} ausente")
    if errors:
        return errors

    inv = data["investments_availability"]
    if inv.get("available") is not False or inv.get("state") != "MISSING_STRUCTURAL":
        errors.append("sanitation.data.investments_availability deve declarar available=False e state=MISSING_STRUCTURAL")

    neg_cods = {"1501501", "1506351", "1506500"}
    if len(data["municipal_snapshot"]) != 8:
        errors.append("sanitation.data.municipal_snapshot deve conter exatamente 8 municipios")
    for idx, m in enumerate(data["municipal_snapshot"]):
        for tk in ("censo2022_agua_rede_pct", "censo2022_esgoto_ligado_pct", "sinisa_iag0001_pct", "sinisa_ies0001_pct"):
            errors.extend(validate_typed_value(m.get(tk), f"sanitation.snapshot[{idx}].{tk}"))
        if m.get("cod_ibge_7") in neg_cods:
            ies = m.get("sinisa_ies0001_pct", {})
            if ies.get("state") != "MISSING_DECLARATION_NEG" or ies.get("value") is not None:
                errors.append(f"sanitation.snapshot[{m.get('cod_ibge_7')}].sinisa_ies0001_pct deve ser null/MISSING_DECLARATION_NEG")

    if len(data["municipal_series"]) != 8:
        errors.append("sanitation.data.municipal_series deve conter exatamente 8 municipios")
    for mun in data["municipal_series"]:
        if "snis_series" not in mun or "sinisa_series" not in mun:
            errors.append(f"sanitation.municipal_series[{mun.get('cod_ibge_7')}] deve separar fisicamente snis_series e sinisa_series")

    if len(data["depara_comparability_matrix"]) != 7:
        errors.append("sanitation.data.depara_comparability_matrix deve conter 7 correspondencias oficiais")
    if len(data["gm_2024_negative_declarations"]) != 3:
        errors.append("sanitation.data.gm_2024_negative_declarations deve conter 3 municipios")
    return errors


def _validate_climate_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = (
        "editorial_contrast",
        "guardrails",
        "coverage_summary",
        "local_stations",
        "municipal_coverage_status",
        "external_reference_stations",
        "ana_hydrology_status",
    )
    for k in required:
        if k not in data:
            errors.append(f"climate.data.{k} ausente")
    if errors:
        return errors

    if len(data["local_stations"]) != 2:
        errors.append("climate.data.local_stations deve conter exatamente 2 estacoes locais (A201 e A202)")
    if len(data["municipal_coverage_status"]) != 8:
        errors.append("climate.data.municipal_coverage_status deve conter exatamente 8 municipios")
    no_station = [m for m in data["municipal_coverage_status"] if m.get("has_local_station") is False]
    if len(no_station) != 6:
        errors.append(f"climate.data.municipal_coverage_status deve ter exatamente 6 municipios sem estacao, encontrados {len(no_station)}")
    for m in no_station:
        st_val = m.get("coverage_state", {})
        errors.extend(validate_typed_value(st_val, f"climate.coverage[{m.get('cod_ibge_7')}]"))
        if st_val.get("state") != "MISSING_NO_STATION":
            errors.append(f"climate.coverage[{m.get('cod_ibge_7')}] sem estacao deve ter state MISSING_NO_STATION")

    for ext in data["external_reference_stations"]:
        if ext.get("applicable_to_rmb") is not False:
            errors.append(f"climate.external_reference_stations[{ext.get('codigo_estacao')}] deve ter applicable_to_rmb=False")
        errors.extend(validate_typed_value(ext.get("precip_2026_parcial_mm"), f"climate.ext[{ext.get('codigo_estacao')}].2026"))
        comp26 = ext.get("completude_2026_pct")
        if isinstance(comp26, (int, float)) and comp26 == 0.0:
            if ext.get("precip_2026_parcial_mm", {}).get("state") != "MISSING_COLLECTION_FAIL":
                errors.append(f"climate.ext[{ext.get('codigo_estacao')}] com 0% completude deve ser MISSING_COLLECTION_FAIL (nunca ZERO_REAL)")

    ana = data["ana_hydrology_status"]
    if ana.get("usable_data_obtained") is not False or ana.get("state") != "EXTERNAL_UNAVAILABLE":
        errors.append("climate.data.ana_hydrology_status deve declarar usable_data_obtained=False e state=EXTERNAL_UNAVAILABLE")
    return errors


def _validate_laboratory_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = (
        "scientific_framing",
        "editorial_contrast",
        "guardrails",
        "belem_time_series_diagnostics",
        "lag_analysis",
        "nb2_explanatory_models",
        "nb2_stability_grid",
        "diagnostics_guide",
        "loo_sensitivity",
        "non_executed_designs",
    )
    for k in required:
        if k not in data:
            errors.append(f"laboratory.data.{k} ausente")
    if errors:
        return errors

    sf = data["scientific_framing"]
    for fk in (
        "pergunta_cientifica",
        "hipotese",
        "dados_utilizados",
        "desenho_analitico",
        "metodo_estatistico",
        "resultado_observado",
        "diagnosticos_chave",
        "limitacoes",
        "interpretacao_permitida",
    ):
        if not sf.get(fk):
            errors.append(f"laboratory.data.scientific_framing.{fk} ausente ou vazio")

    if len(data["lag_analysis"]) != 8:
        errors.append(f"laboratory.data.lag_analysis deve conter 8 linhas (4 lags x 2 janelas), obtidas {len(data['lag_analysis'])}")
    if len(data["nb2_explanatory_models"]) != 24:
        errors.append(f"laboratory.data.nb2_explanatory_models deve conter 24 linhas, obtidas {len(data['nb2_explanatory_models'])}")

    grid = data["nb2_stability_grid"]
    summary = grid.get("summary", {})
    if summary.get("total_models_evaluated") != 72 or summary.get("models_p_ge_005") != 70:
        errors.append("laboratory.data.nb2_stability_grid.summary deve registrar 72 modelos avaliados e 70 com p >= 0.05")
    if len(grid.get("models", [])) != 72:
        errors.append(f"laboratory.data.nb2_stability_grid.models deve conter 72 linhas, obtidas {len(grid.get('models', []))}")
    for idx, m in enumerate(grid.get("models", [])):
        if "phi_logY_lag1" in m:
            errors.extend(validate_typed_value(m["phi_logY_lag1"], f"laboratory.nb2_stability_grid.models[{idx}].phi_logY_lag1"))

    top5 = summary.get("top5_influential_months", [])
    if not top5 or top5[0].get("ano_mes") != "2023-01" or top5[0].get("cooks_d") != 0.9326:
        errors.append("laboratory.data.nb2_stability_grid.summary.top5_influential_months deve preservar 2023-01 Cook D = 0.9326")

    loo = data["loo_sensitivity"]
    if loo.get("power_diagnostics", {}).get("n8_alpha05", {}).get("power_at_rho_0_50") != 0.221:
        errors.append("laboratory.data.loo_sensitivity.power_diagnostics.n8_alpha05.power_at_rho_0_50 deve ser 0.221")
    if len(loo.get("exclusions", [])) != 111:
        errors.append(f"laboratory.data.loo_sensitivity.exclusions deve conter 111 linhas, obtidas {len(loo.get('exclusions', []))}")
    return errors


def _validate_evidence_data(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = (
        "editorial_contrast",
        "separation_rule",
        "citation_guardrail",
        "evidence_matrix",
        "scientific_protocols",
        "glossary",
        "citation_sources",
    )
    for k in required:
        if k not in data:
            errors.append(f"evidence.data.{k} ausente")
    if errors:
        return errors

    matrix = data["evidence_matrix"]
    if len(matrix) < 8:
        errors.append(f"evidence.data.evidence_matrix deve conter >= 8 registros, obtidos {len(matrix)}")
    for idx, item in enumerate(matrix):
        if item.get("categoria_original_kw08") == "integridade_de_dados" and item.get("natureza_b1") == "evidencia_epidemiologica":
            errors.append(f"evidence.data.evidence_matrix[{idx}] classificou integridade_de_dados como evidencia_epidemiologica")
        for req_i in ("fonte", "dataset_origem", "variaveis", "metodo", "resultado_observado", "limitacao"):
            if not _is_nonempty_str(item.get(req_i)):
                errors.append(f"evidence.data.evidence_matrix[{idx}].{req_i} obrigatorio")

    protocols = data["scientific_protocols"]
    if len(protocols) != 4:
        errors.append(f"evidence.data.scientific_protocols deve conter exatamente 4 protocolos (A..D), obtidos {len(protocols)}")

    glossary_terms = {str(g.get("termo", "")).strip() for g in data["glossary"]}
    required_terms = {
        "AIH",
        "CID-10",
        "SIH",
        "SNIS",
        "SINISA",
        "NB2",
        "LOO",
        "Ljung-Box",
        "Holm-Bonferroni",
        "Distancia de Cook",
        "SDC",
        "Cobertura",
        "Ausencia estrutural",
        "Supressao estatistica",
        "Falacia ecologica",
    }
    missing_terms = sorted(required_terms - glossary_terms)
    if missing_terms:
        errors.append(f"evidence.data.glossary faltando termos obrigatorios: {missing_terms}")

    for idx, src in enumerate(data["citation_sources"]):
        for tf in ("data_acesso", "url_oficial"):
            errors.extend(validate_typed_value(src.get(tf), f"evidence.citation_sources[{idx}].{tf}"))
        url_val = str((src.get("url_oficial") or {}).get("value") or "")
        if ".dbc" in url_val.lower() or "sih_rd_pa_rmb" in url_val.lower():
            errors.append(f"evidence.citation_sources[{idx}].url_oficial aponta para artefato Option C restrito")
    return errors


def validate_bundle_contracts(bundle_dir: Path, schemas_dir: Path | None = None) -> list[str]:
    """Valida todos os artefatos contratuais de um diretorio de release bundle."""
    errors: list[str] = []
    if schemas_dir is not None:
        for req_schema in (
            "transparency-card.schema.json",
            "envelope.schema.json",
            "overview.schema.json",
            "territorial.schema.json",
            "health.schema.json",
            "sanitation.schema.json",
            "climate.schema.json",
            "laboratory.schema.json",
            "quality.schema.json",
            "evidence.schema.json",
        ):
            sp = schemas_dir / req_schema
            if not sp.is_file():
                errors.append(f"Schema ausente: {sp}")
            else:
                json.loads(sp.read_text(encoding="utf-8"))

    targets = (
        ("overview.json", "M1", "overview", _validate_overview_data),
        ("territorial.json", "M2", "territorial", _validate_territorial_data),
        ("health.json", "M3", "health", _validate_health_data),
        ("sanitation.json", "M4", "sanitation", _validate_sanitation_data),
        ("climate.json", "M5", "climate", _validate_climate_data),
        ("laboratory.json", "M6", "laboratory", _validate_laboratory_data),
        ("quality.json", "M7", "quality", _validate_quality_data),
        ("evidence.json", "M8", "evidence", _validate_evidence_data),
    )
    for fname, mod, res, validator in targets:
        fp = bundle_dir / fname
        if not fp.is_file():
            errors.append(f"Artefato contratual ausente no bundle: {fname}")
            continue
        try:
            doc = json.loads(fp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"JSON invalido em {fname}: {exc}")
            continue
        errors.extend(validate_envelope(doc, mod, res))
        if isinstance(doc.get("data"), dict):
            errors.extend(validator(doc["data"]))

    topo_path = bundle_dir / "rmb-8mun.topojson"
    if not topo_path.is_file():
        errors.append("Mapa TopoJSON ausente no bundle: rmb-8mun.topojson")
    else:
        try:
            topo = json.loads(topo_path.read_text(encoding="utf-8"))
            if topo.get("type") != "Topology" or "rmb_municipalities" not in topo.get("objects", {}):
                errors.append("rmb-8mun.topojson invalido: esperado type=Topology e object rmb_municipalities")
            geoms = topo.get("objects", {}).get("rmb_municipalities", {}).get("geometries", [])
            if len(geoms) != 8:
                errors.append(f"rmb-8mun.topojson deve conter 8 municipios, encontrados {len(geoms)}")
        except json.JSONDecodeError as exc:
            errors.append(f"TopoJSON invalido: {exc}")

    return errors
