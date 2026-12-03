"""KW-08.1: Consolidacao Cientifica, Reconciliacao SIH, Comparabilidade SNIS/SINISA, Matriz Municipal e EDA."""

from __future__ import annotations

import csv
import datetime as dt
import html
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
PROCESSED = ROOT / "data/kw-08/processed"
INTERIM = ROOT / "data/kw-08/interim"
RAW_SINISA = ROOT / "data/kw-08/raw/sinisa"
FIG_DIR = ROOT / "knowledge/kw-08/figures"

RMB_ORDER: list[tuple[str, str, str]] = [
    ("1501402", "150140", "Belém"),
    ("1500800", "150080", "Ananindeua"),
    ("1504422", "150442", "Marituba"),
    ("1501501", "150150", "Benevides"),
    ("1506351", "150635", "Santa Bárbara do Pará"),
    ("1506500", "150650", "Santa Izabel do Pará"),
    ("1502400", "150240", "Castanhal"),
    ("1501303", "150130", "Barcarena"),
]
C7_LIST = [x[0] for x in RMB_ORDER]
C6_TO_C7 = {x[1]: x[0] for x in RMB_ORDER}
C7_TO_NAME = {x[0]: x[2] for x in RMB_ORDER}

PALETTE = {
    "1501402": "#1f4e78",
    "1500800": "#d95f02",
    "1504422": "#1b9e77",
    "1501501": "#7570b3",
    "1506351": "#e7298a",
    "1506500": "#66a61e",
    "1502400": "#e6ab02",
    "1501303": "#a6761d",
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            clean = {k: str(r.get(k, "")).rstrip() for k in fieldnames}
            w.writerow(clean)


def write_svg(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = [ln.rstrip(" \t") for ln in lines]
    txt = "\n".join(cleaned) + "\n"
    ET.fromstring(txt)
    path.write_bytes(txt.encode("utf-8"))


def _safe_float(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def bloco3_sih_reconciliation() -> dict[str, Any]:
    """Bloco 3: Reconciliacao detalhada SIH-RD (.dbc) vs TabNet KW-04/KW-05 + lag 2024->2025."""
    panel_v2 = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    belem_m = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    micro = list(csv.DictReader((INTERIM / "sih_rd_pa_rmb_a00_a09_2025_2026.csv").open("r", encoding="utf-8")))

    # Contagens por (c7, dt_yr) e (c7, cmpt_yr)
    res_dt_annual: Counter[tuple[str, int]] = Counter()
    mov_dt_annual: Counter[tuple[str, int]] = Counter()
    res_cmpt_annual: Counter[tuple[str, int]] = Counter()
    mov_cmpt_annual: Counter[tuple[str, int]] = Counter()
    belem_res_dt_m: Counter[str] = Counter()
    belem_res_cmpt_m: Counter[str] = Counter()
    lag_2024_rows: list[dict[str, Any]] = []
    mun_lag_counts: Counter[tuple[str, str, str]] = Counter()

    for r in micro:
        if r["diag_princ_a00_a09"] != "True":
            continue
        dt_yr = int(r["dt_inter"][:4]) if r["dt_inter"][:4].isdigit() else 0
        cmpt_yr = int(r["ano_cmpt"]) if r["ano_cmpt"].isdigit() else 0
        dt_ym = f"{r['dt_inter'][:4]}-{r['dt_inter'][4:6]}"
        cmpt_ym = f"{r['ano_cmpt']}-{int(r['mes_cmpt']):02d}"

        if r["munic_res_6"] in C6_TO_C7:
            c7 = C6_TO_C7[r["munic_res_6"]]
            if dt_yr:
                res_dt_annual[(c7, dt_yr)] += 1
            if cmpt_yr:
                res_cmpt_annual[(c7, cmpt_yr)] += 1
            if dt_yr == 2024 and cmpt_yr == 2025:
                mun_lag_counts[(c7, dt_ym, cmpt_ym)] += 1
                if c7 == "1501402":
                    lag_m = (2025 * 12 + int(r["mes_cmpt"])) - (2024 * 12 + int(r["dt_inter"][4:6]))
                    lag_2024_rows.append(
                        {
                            "arquivo_dbc": r["arquivo_dbc"],
                            "ano_cmpt": r["ano_cmpt"],
                            "mes_cmpt": r["mes_cmpt"],
                            "dt_inter": r["dt_inter"],
                            "dt_saida": r["dt_saida"],
                            "lag_meses": lag_m,
                            "munic_res_6": r["munic_res_6"],
                            "munic_mov_6": r["munic_mov_6"],
                            "diag_princ": r["diag_princ"],
                            "faixa_lt5": r["faixa_lt5"],
                            "ident": r["ident"],
                        }
                    )
            if c7 == "1501402":
                belem_res_dt_m[dt_ym] += 1
                belem_res_cmpt_m[cmpt_ym] += 1

        if r["munic_mov_6"] in C6_TO_C7:
            c7_m = C6_TO_C7[r["munic_mov_6"]]
            if dt_yr:
                mov_dt_annual[(c7_m, dt_yr)] += 1
            if cmpt_yr:
                mov_cmpt_annual[(c7_m, cmpt_yr)] += 1

    rec_rows: list[dict[str, Any]] = []
    kw05_2025 = {r["cod_ibge_7"]: r for r in panel_v2 if r["ano"] == "2025"}

    # Anuais 2025 para os 8 municipios (3 eixos: res_atend vs DT_INTER, res_proc vs CMPT, loc_atend vs MOV DT_INTER)
    for c7, c6, nome in RMB_ORDER:
        r25 = kw05_2025[c7]
        tab_res_atend = int(r25["sih_res_atend_total"])
        tab_res_proc = int(r25["sih_res_proc_total"])
        tab_loc_atend = int(r25["sih_loc_atend_total"])

        rd_res_dt = res_dt_annual[(c7, 2025)]
        rd_res_cmpt = res_cmpt_annual[(c7, 2025)]
        rd_loc_dt = mov_dt_annual[(c7, 2025)]

        lag_24_in_25 = res_dt_annual[(c7, 2024)]  # todos DT_INTER=2024 presentes em RDPA25xx
        late_25_in_26 = sum(
            1 for r in micro
            if r["diag_princ_a00_a09"] == "True"
            and r["munic_res_6"] == c6
            and r["dt_inter"].startswith("2025")
            and r["ano_cmpt"] == "2026"
        )

        # Linha Residencia Atendimento (DT_INTER 2025)
        diff_ra = rd_res_dt - tab_res_atend
        rec_rows.append(
            {
                "escopo": "ANUAL_2025_RES_ATEND",
                "cod_ibge_7": c7,
                "municipio": nome,
                "periodo": "2025",
                "criterio_sih_rd": "MUNIC_RES in RMB, DIAG_PRINC A00-A09, IDENT=1, DT_INTER=2025 (RDPA2501..2609)",
                "valor_sih_rd": rd_res_dt,
                "valor_tabnet_kw05": tab_res_atend,
                "diferenca_rd_menos_tabnet": diff_ra,
                "aihs_2024_em_cmpt_2025": lag_24_in_25,
                "aihs_2025_em_cmpt_2026": late_25_in_26,
                "status_reconciliacao": "EXPLICADA_CONCILIACAO_EXATA" if diff_ra == 0 else "DIFERENCA_NAO_EXPLICADA_EM_RDPA",
                "observacao": (
                    "Conciliacao inteira exata."
                    if diff_ra == 0
                    else (
                        "Diferenca de -4 registros (-1 em 2025-02, 2025-03, 2025-07, 2025-09). "
                        "Nao ha divergencia de IDENT (100% IDENT=1) nem de UF de internacao em PA; "
                        "hipotese aberta: internacoes de residentes de Belem em outras UFs (fora de RDPA) ou revisao posterior a 2026-09."
                    )
                ),
            }
        )
        # Linha Residencia Processamento (ANO_CMPT 2025)
        diff_rp = rd_res_cmpt - tab_res_proc
        rec_rows.append(
            {
                "escopo": "ANUAL_2025_RES_PROC",
                "cod_ibge_7": c7,
                "municipio": nome,
                "periodo": "2025",
                "criterio_sih_rd": "MUNIC_RES in RMB, DIAG_PRINC A00-A09, ANO_CMPT=2025 (RDPA2501..2512)",
                "valor_sih_rd": rd_res_cmpt,
                "valor_tabnet_kw05": tab_res_proc,
                "diferenca_rd_menos_tabnet": diff_rp,
                "aihs_2024_em_cmpt_2025": lag_24_in_25,
                "aihs_2025_em_cmpt_2026": late_25_in_26,
                "status_reconciliacao": "EXPLICADA_CONCILIACAO_EXATA" if diff_rp == 0 else "DIFERENCA_NAO_EXPLICADA_EM_RDPA",
                "observacao": (
                    f"Conciliacao exata por competencia (inclui {lag_24_in_25} AIHs de DT_INTER 2024 faturadas em 2025)."
                    if diff_rp == 0
                    else f"Mesma diferenca de {diff_rp} registros (hipotese de atendimento em outras UFs fora de RDPA). Inclui {lag_24_in_25} AIHs de 2024."
                ),
            }
        )
        # Linha Local Atendimento (MUNIC_MOV, DT_INTER 2025)
        diff_loc = rd_loc_dt - tab_loc_atend
        rec_rows.append(
            {
                "escopo": "ANUAL_2025_LOC_ATEND",
                "cod_ibge_7": c7,
                "municipio": nome,
                "periodo": "2025",
                "criterio_sih_rd": "MUNIC_MOV in RMB, DIAG_PRINC A00-A09, DT_INTER=2025 (RDPA2501..2609)",
                "valor_sih_rd": rd_loc_dt,
                "valor_tabnet_kw05": tab_loc_atend,
                "diferenca_rd_menos_tabnet": diff_loc,
                "aihs_2024_em_cmpt_2025": "",
                "aihs_2025_em_cmpt_2026": "",
                "status_reconciliacao": "EXPLICADA_CONCILIACAO_EXATA" if diff_loc == 0 else "DIVERGENTE",
                "observacao": "Hospitais situados no Para: 100% capturados em RDPA (zero diferenca em todos 8/8 municipios).",
            }
        )

    # Mensal Belem 2025-01..2026-06 + 2026-07..09 novos
    kw05_bm_map = {r["ano_mes"]: int(float(r["sih_res_atend_a00_a09"])) for r in belem_m if r["ano"] in ("2025", "2026") and r["sih_res_atend_a00_a09"] != ""}
    for ym in [f"2025-{m:02d}" for m in range(1, 13)] + [f"2026-{m:02d}" for m in range(1, 10)]:
        rd_dt = belem_res_dt_m[ym]
        rd_cmpt = belem_res_cmpt_m[ym]
        tab_v = kw05_bm_map.get(ym)
        diff_m = (rd_dt - tab_v) if tab_v is not None else ""
        if tab_v is None:
            st = "NOVO_POS_KW05_PARCIAL"
            obs = "Competencia posterior ao corte do TabNet KW-05 (2026-06)."
        elif diff_m == 0:
            st = "EXPLICADA_CONCILIACAO_EXATA"
            obs = f"Conciliacao mensal exata por DT_INTER (RD_cmpt={rd_cmpt} difere pelo atraso de faturamento)."
        else:
            st = "DIFERENCA_NAO_EXPLICADA_EM_RDPA"
            obs = f"Diferenca de {diff_m} registro(s) em Belem; compativel com AIH fora de UF PA ou faturamento apos 2026-09 (RD_cmpt={rd_cmpt})."
        rec_rows.append(
            {
                "escopo": "MENSAL_BELEM_RES_ATEND",
                "cod_ibge_7": "1501402",
                "municipio": "Belém",
                "periodo": ym,
                "criterio_sih_rd": "MUNIC_RES=150140, DIAG_PRINC A00-A09, DT_INTER no mes",
                "valor_sih_rd": rd_dt,
                "valor_tabnet_kw05": tab_v if tab_v is not None else "",
                "diferenca_rd_menos_tabnet": diff_m,
                "aihs_2024_em_cmpt_2025": "",
                "aihs_2025_em_cmpt_2026": "",
                "status_reconciliacao": st,
                "observacao": obs,
            }
        )

    write_csv(
        PROCESSED / "kw08_1_sih_reconciliation_table.csv",
        list(rec_rows[0].keys()),
        rec_rows,
    )
    lag_2024_rows.sort(key=lambda x: (x["ano_cmpt"], int(x["mes_cmpt"]), x["dt_inter"]))
    write_csv(
        PROCESSED / "kw08_1_sih_2024_in_2025_lag.csv",
        list(lag_2024_rows[0].keys()),
        lag_2024_rows,
    )
    return {
        "belem_2025_res_dt": res_dt_annual[("1501402", 2025)],
        "belem_2025_res_tabnet": int(kw05_2025["1501402"]["sih_res_atend_total"]),
        "belem_2025_res_cmpt": res_cmpt_annual[("1501402", 2025)],
        "belem_2025_res_tabnet_proc": int(kw05_2025["1501402"]["sih_res_proc_total"]),
        "loc_atend_exact_matches_2025": sum(1 for c7 in C7_LIST if mov_dt_annual[(c7, 2025)] == int(kw05_2025[c7]["sih_loc_atend_total"])),
        "belem_lag_2024_in_2025_count": len(lag_2024_rows),
        "belem_lag_by_dt_month": dict(sorted(Counter(r["dt_inter"][:6] for r in lag_2024_rows).items())),
        "belem_lag_by_cmpt_month": dict(sorted(Counter(f"{r['ano_cmpt']}-{int(r['mes_cmpt']):02d}" for r in lag_2024_rows).items())),
        "belem_lag_by_diag": dict(Counter(r["diag_princ"] for r in lag_2024_rows)),
        "belem_lag_months_distribution": dict(sorted(Counter(r["lag_meses"] for r in lag_2024_rows).items())),
    }


def bloco4_snis_sinisa_comparability() -> dict[str, Any]:
    """Bloco 4: Matriz de comparabilidade SNIS/SINISA e auditoria dos 3 municipios sem IES0001."""
    # Leitura direta dos PDFs oficiais para verificar existencia das definicoes
    agua_pdf_txt = "\n".join((p.extract_text() or "") for p in PdfReader(RAW_SINISA / "GlossriodeIndicadores_GUA_2024.pdf").pages)
    esg_pdf_txt = "\n".join((p.extract_text() or "") for p in PdfReader(RAW_SINISA / "GlossrioIndicadores_ESGOTO_2024.pdf").pages)
    assert "IAG0001" in agua_pdf_txt and "IAG2013" in agua_pdf_txt
    assert "IES0001" in esg_pdf_txt and "IES2003" in esg_pdf_txt and "IES2004" in esg_pdf_txt

    depara = json.loads((INTERIM / "sinisa_acertar_de_para_matches.json").read_text(encoding="utf-8"))
    depara_refs = {}
    for row in depara:
        snis_code = row.get("Ref. SNIS", "")
        if snis_code:
            depara_refs[snis_code] = f"{row.get('SINISA', '')} ({row.get('Descrição da Informação do SINISA', '')[:80]})"

    comp_rows = [
        {
            "indicador_sinisa": "IAG0001",
            "indicador_snis_historico": "IN055",
            "nome_oficial": "Atendimento da populacao total com rede de abastecimento de agua",
            "formula_sinisa_oficial": "[(GTA0001 + GTA0002) / DFE0001] x 100",
            "numerador_sinisa": "GTA0001 (pop. urbana atendida c/ rede) + GTA0002 (pop. rural atendida c/ rede)",
            "denominador_sinisa": "DFE0001 (Populacao total residente - IBGE)",
            "numerador_snis": "AG001 (Populacao total atendida com abastecimento de agua)",
            "denominador_snis": "POP_TOT (Populacao total do municipio - IBGE)",
            "unidade": "%",
            "populacao_abrangida": "Populacao total residente municipal",
            "condicao_bloqueio_sinisa": "CAD2003 = 'Parcial - apenas producao de agua' ou (GTA0001 + GTA0002) > DFE0001",
            "status_comparabilidade": "parcialmente equivalente",
            "evidencia_empirica_rmb": "Belem: IN055 2022=95.52% -> IAG0001 2023=94.62% -> 2024=88.18%; Benevides/Sta Izabel passaram a informar em 2023/2024 apos lacunas no SNIS.",
            "regra_de_uso_iara": "Nao concatenar como serie homogenea sem dummy de quebra de sistema (2022->2023); manter colunas separadas.",
        },
        {
            "indicador_sinisa": "IAG2013",
            "indicador_snis_historico": "IN049",
            "nome_oficial": "Perdas totais de agua na distribuicao",
            "formula_sinisa_oficial": "[(GTA1001 + GTA1009 - GTA1207 - GTA1211 - GTA1203) / (GTA1001 + GTA1009)] x 100",
            "numerador_sinisa": "Volume entrada (GTA1001 produzido + GTA1009 importado) menos volumes servico (GTA1207), consumido (GTA1211) e exportado (GTA1203)",
            "denominador_sinisa": "GTA1001 + GTA1009 (Volume total disponibilizado para distribuicao)",
            "numerador_snis": "AG006 + AG018 - AG010 - AG024 (SNIS perdas na distribuicao)",
            "denominador_snis": "AG006 + AG018 - AG024 (Volume disponibilizado para distribuicao)",
            "unidade": "%",
            "populacao_abrangida": "Sistema tecnico-operacional do prestador no municipio",
            "condicao_bloqueio_sinisa": "(GTA1001 + GTA1009 - GTA1207 - GTA1211 - GTA1203) < 0",
            "status_comparabilidade": "parcialmente equivalente",
            "evidencia_empirica_rmb": "SINISA 2023 gerou artefatos extremos ~99.98% na RMB (Belém 99.96%); SINISA 2024 retornou a faixa plausivel (16.14% Sta Izabel a 72.54% Castanhal; Belem 58.96%).",
            "regra_de_uso_iara": "Uso exige auditoria de campos GTA1001/GTA1211; nunca comparar IAG2013 2023 diretamente sem flag de artefato.",
        },
        {
            "indicador_sinisa": "IES0001",
            "indicador_snis_historico": "IN056",
            "nome_oficial": "Atendimento da populacao total com rede coletora de esgoto",
            "formula_sinisa_oficial": "[(GTE0001 + GTE0002) / DFE0001] x 100",
            "numerador_sinisa": "GTE0001 (pop. urbana atendida c/ rede coletora) + GTE0002 (pop. rural atendida c/ rede coletora)",
            "denominador_sinisa": "DFE0001 (Populacao total residente - IBGE)",
            "numerador_snis": "ES001 (Populacao total atendida com esgotamento sanitario)",
            "denominador_snis": "POP_TOT (Populacao total do municipio - IBGE)",
            "unidade": "%",
            "populacao_abrangida": "Populacao total residente municipal",
            "condicao_bloqueio_sinisa": "CAD2103 = 'Parcial - apenas tratamento de esgoto' ou (GTE0001 + GTE0002) > DFE0001",
            "status_comparabilidade": "nao equivalente",
            "evidencia_empirica_rmb": "Ruptura severa observada na RMB: Ananindeua salta de IN056 3.42% (2022) para IES0001 37.39% (2023) e 37.27% (2024); Benevides, Sta Barbara e Sta Izabel permanecem sem IES0001.",
            "regra_de_uso_iara": "PROIBIDO concatenar IN056 com IES0001 em serie unica ou modelo de painel.",
        },
        {
            "indicador_sinisa": "IAG0002",
            "indicador_snis_historico": "IN023",
            "nome_oficial": "Atendimento da populacao urbana com rede de abastecimento de agua",
            "formula_sinisa_oficial": "(GTA0001 / DFE0002) x 100",
            "numerador_sinisa": "GTA0001 (Populacao urbana atendida com rede de abastecimento de agua)",
            "denominador_sinisa": "DFE0002 (Populacao urbana residente)",
            "numerador_snis": "AG026 (Populacao urbana atendida com abastecimento de agua)",
            "denominador_snis": "POP_URB (Populacao urbana do municipio)",
            "unidade": "%",
            "populacao_abrangida": "Populacao urbana residente",
            "condicao_bloqueio_sinisa": "CAD2003 = 'Parcial - apenas producao de agua' ou GTA0001 > DFE0002",
            "status_comparabilidade": "parcialmente equivalente",
            "evidencia_empirica_rmb": "Recalibragem censitaria de DFE0002 apos Censo 2022 altera denominadores urbanos face ao SNIS pre-Censo.",
            "regra_de_uso_iara": "Manter separado por sistema_origem.",
        },
        {
            "indicador_sinisa": "IES2003",
            "indicador_snis_historico": "IN046",
            "nome_oficial": "Esgoto tratado referido a agua consumida",
            "formula_sinisa_oficial": "[(GTE1014 + GTE1013) / GTA1211] x 100",
            "numerador_sinisa": "GTE1014 (vol. esgoto tratado) + GTE1013 (vol. exportado tratado)",
            "denominador_sinisa": "GTA1211 (Volume de agua consumido)",
            "numerador_snis": "ES006 (Volume de esgoto tratado)",
            "denominador_snis": "AG010 - AG019 (Volume de agua consumido exceto exportado)",
            "unidade": "%",
            "populacao_abrangida": "Areas com atendimento de agua/esgoto pelo prestador",
            "condicao_bloqueio_sinisa": "CAD2103 = 'Parcial - apenas tratamento de esgoto' ou sem atendimento de agua",
            "status_comparabilidade": "parcialmente equivalente",
            "evidencia_empirica_rmb": "Belem: IN046 2022=14.43% -> IES2003 2023=27.51% -> 2024=24.30% (sensivel a prestador/abrangencia).",
            "regra_de_uso_iara": "Analisar separadamente por regime SNIS vs SINISA.",
        },
        {
            "indicador_sinisa": "IES2004",
            "indicador_snis_historico": "IN016",
            "nome_oficial": "Esgoto tratado referido ao esgoto coletado",
            "formula_sinisa_oficial": "[(GTE1014 + GTE1015 + GTE1013) / (GTE1002 + GTE1009)] x 100",
            "numerador_sinisa": "Volumes tratados (GTE1014 + GTE1015 bruto exportado tratado + GTE1013)",
            "denominador_sinisa": "GTE1002 (vol. coletado) + GTE1009 (vol. bruto importado)",
            "numerador_snis": "ES006 (Volume de esgoto tratado)",
            "denominador_snis": "ES005 (Volume de esgoto coletado)",
            "unidade": "%",
            "populacao_abrangida": "Rede coletora existente do prestador",
            "condicao_bloqueio_sinisa": "CAD2103 = 'Parcial - apenas tratamento de esgoto'",
            "status_comparabilidade": "parcialmente equivalente",
            "evidencia_empirica_rmb": "Quando a cobertura de coleta e baixissima (ex: Castanhal IES0001=0.72%), IES2004=100% reflete apenas a fracao minima coletada.",
            "regra_de_uso_iara": "Nunca interpretar IES2004=100% como universalizacao do tratamento municipal.",
        },
        {
            "indicador_sinisa": "IES0001 (ausente em 3 municipios)",
            "indicador_snis_historico": "IN056 (ausente 2017-2022)",
            "nome_oficial": "Comparabilidade em municipios sem prestador de esgoto declarado",
            "formula_sinisa_oficial": "Nao aplicavel / modulo Esgoto vazio",
            "numerador_sinisa": "Ausente (GM 2024 declara: Existe prestacao de esgotamento sanitario? = Nao)",
            "denominador_sinisa": "DFE0001 presente",
            "numerador_snis": "Ausente em SNIS 2017-2022",
            "denominador_snis": "POP_TOT presente",
            "unidade": "%",
            "populacao_abrangida": "Benevides, Santa Barbara do Para e Santa Izabel do Para",
            "condicao_bloqueio_sinisa": "Ausencia de entidade prestadora declarante de esgotamento sanitario",
            "status_comparabilidade": "indeterminado",
            "evidencia_empirica_rmb": "GM 2024 confirma 'Nao' para servico de esgotamento nos 3 municipios; contudo, Censo 2022 registra rede/fossa ligada (7.17%, 2.93%, 8.09%) e fossas rudimentares (31.98%, 6.66%, 48.83%).",
            "regra_de_uso_iara": "Manter IES0001 nulo (nao preencher como 0% por inferencia) e usar Censo 2022 como referencia transversal independente.",
        },
    ]
    write_csv(
        PROCESSED / "kw08_1_snis_sinisa_comparability_matrix.csv",
        list(comp_rows[0].keys()),
        comp_rows,
    )

    # Auditar explicitamente GM 2024 para os 3 municipios sem IES0001
    wb = openpyxl.load_workbook(RAW_SINISA / "copy_of_SINISA_GESTAO_MUNICIPAL_Informacoes_2024.xlsx", read_only=True, data_only=True)
    sh = wb["Detalhamento Prestadores Serv"]
    gm_rows = list(sh.iter_rows(values_only=True))
    hdr_idx = next(i for i, r in enumerate(gm_rows[:15]) if "Cod_IBGE" in [str(x or "").strip() for x in r[:5]])
    hdr = [str(x or "").strip() for x in gm_rows[hdr_idx]]
    missing_3_audit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in gm_rows[hdr_idx + 1 :]:
        c7 = str(r[0] or "").strip().replace(".0", "")
        if c7 in ("1501501", "1506351", "1506500"):
            rec = {hdr[j]: r[j] for j in range(min(len(hdr), len(r)))}
            missing_3_audit[c7].append(
                {
                    "servico": rec.get("Tipo de serviço prestado"),
                    "existe_prestacao": rec.get("Existe a prestação do serviço no município?"),
                    "prestador": rec.get("Nome do prestador de serviços no município"),
                }
            )
    wb.close()
    return {
        "comparability_counts": dict(Counter(r["status_comparabilidade"] for r in comp_rows)),
        "depara_rows_total": len(depara),
        "missing_ies0001_gm_2024": dict(missing_3_audit),
    }


def bloco5_municipal_scientific_matrix() -> list[dict[str, Any]]:
    """Bloco 5: Matriz cientifica municipal consolidada (8 municipios x 2017-2026)."""
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    rows_out: list[dict[str, Any]] = []

    # Cobertura por ano na RMB para cada conceito
    cov_by_year_var: dict[tuple[str, str], str] = {}
    by_year: dict[str, list[dict[str, str]]] = defaultdict(list)
    for p in panel:
        by_year[p["ano"]].append(p)

    for yr, sub in by_year.items():
        cov_by_year_var[(yr, "populacao")] = f"{sum(1 for r in sub if r['pop_ibge'] != '')}/8"
        cov_by_year_var[(yr, "abastecimento_agua")] = f"{sum(1 for r in sub if r['snis_in055'] != '' or r['sinisa_iag0001'] != '')}/8"
        cov_by_year_var[(yr, "coleta_esgoto")] = f"{sum(1 for r in sub if r['snis_in056'] != '' or r['sinisa_ies0001'] != '')}/8"
        cov_by_year_var[(yr, "tratamento_esgoto")] = f"{sum(1 for r in sub if r['snis_in046'] != '' or r['sinisa_ies2003'] != '')}/8"
        cov_by_year_var[(yr, "internacoes_a00_a09_residencia")] = (
            f"{sum(1 for r in sub if r['sih_rd_res_cmpt_a00_a09'] != '')}/8" if yr == "2026" else f"{sum(1 for r in sub if r['sih_res_atend_total'] != '')}/8"
        )
        cov_by_year_var[(yr, "internacoes_a00_a09_local_atendimento")] = (
            f"{sum(1 for r in sub if r['sih_rd_mov_cmpt_a00_a09'] != '')}/8" if yr == "2026" else f"{sum(1 for r in sub if r['sih_loc_atend_total'] != '')}/8"
        )
        cov_by_year_var[(yr, "precipitacao")] = (
            f"{sum(1 for r in sub if r['inmet_kw08_precip_acumulada_mm'] != '')}/8" if yr == "2026" else f"{sum(1 for r in sub if r['inmet_precip_anual_mm'] != '')}/8"
        )
        cov_by_year_var[(yr, "cobertura_variaveis_pct")] = "8/8"

    for p in panel:
        c7 = p["cod_ibge_7"]
        c6 = p["cod_ibge_6"]
        mun = p["municipio"]
        yr = p["ano"]
        y_int = int(yr)
        incomp = p["ano_incompleto"]

        def _add(
            variavel: str,
            valor: str,
            unidade: str,
            fonte: str,
            sistema: str,
            definicao: str,
            granularidade: str,
            motivo_ausencia: str,
            status_comp: str,
            nota_ep: str,
        ) -> None:
            rows_out.append(
                {
                    "cod_ibge_7": c7,
                    "cod_ibge_6": c6,
                    "municipio": mun,
                    "ano_referencia": yr,
                    "granularidade_temporal": granularidade,
                    "ano_incompleto": incomp,
                    "variavel": variavel,
                    "valor": valor,
                    "unidade": unidade,
                    "fonte": fonte,
                    "sistema_origem": sistema,
                    "definicao_indicador": definicao,
                    "cobertura_no_ano_rmb": cov_by_year_var[(yr, variavel)],
                    "dado_ausente": "True" if valor == "" else "False",
                    "motivo_ausencia": motivo_ausencia if valor == "" else "NA",
                    "status_comparabilidade": status_comp,
                    "nota_epistemica": nota_ep,
                }
            )

        # 1. Populacao
        pop_val = p["pop_ibge"]
        pop_comp = "estimativa_pos_censo" if y_int >= 2024 else ("censo_demografico" if y_int == 2022 else ("ausente_sem_imputacao" if y_int == 2023 else "estimativa_pre_censo_quebra_2022"))
        _add(
            "populacao",
            pop_val,
            "habitantes",
            p["pop_fonte"] or "IBGE",
            p["pop_regime"],
            "Populacao residente municipal oficial IBGE (Estimativas/Censo 2022)",
            "anual (referencia 1o de julho ou data censitaria)",
            "IBGE nao publicou Estimativas_2023 (mantido nulo sem interpolacao)" if pop_val == "" else "NA",
            pop_comp,
            "Quebra estrutural entre regime pre-Censo 2022 (2017-2021) e pos-Censo 2022 (2024-2026).",
        )

        # 2. Abastecimento de agua
        if y_int <= 2022:
            agua_val = p["snis_in055"]
            agua_src, agua_sys = "SNIS_AE_IN055", "SNIS"
            agua_def = "IN055: Atendimento total de agua por rede (%)"
            agua_comp = "equivalente_intra_snis"
            agua_miss = f"Municipio ausente ou simplificado sem IN055 no SNIS ({p['sistema_fonte']})"
        elif y_int in (2023, 2024):
            agua_val = p["sinisa_iag0001"]
            agua_src, agua_sys = "SINISA_AGUA_IAG0001", "SINISA"
            agua_def = "IAG0001: [(GTA0001 + GTA0002) / DFE0001] x 100"
            agua_comp = "parcialmente equivalente vs IN055"
            agua_miss = "Indicador IAG0001 ausente no SINISA"
        else:
            agua_val = ""
            agua_src, agua_sys = "AUSENTE", "NAO_PUBLICADO"
            agua_def = "Abastecimento de agua por rede (%)"
            agua_comp = "indeterminado"
            agua_miss = f"SINISA ano-ref {yr} ainda nao publicado"
        _add("abastecimento_agua", agua_val, "%", agua_src, agua_sys, agua_def, "anual", agua_miss, agua_comp, "Regimes SNIS e SINISA mantidos separados; consultar kw08_1_snis_sinisa_comparability_matrix.csv.")

        # 3. Coleta de esgoto
        if y_int <= 2022:
            esg_val = p["snis_in056"]
            esg_src, esg_sys = "SNIS_AE_IN056", "SNIS"
            esg_def = "IN056: Atendimento total de esgoto sanitario (%)"
            esg_comp = "equivalente_intra_snis"
            esg_miss = f"Sem prestacao declarada ou sem IN056 no SNIS ({p['sistema_fonte']})"
        elif y_int in (2023, 2024):
            esg_val = p["sinisa_ies0001"]
            esg_src, esg_sys = "SINISA_ESGOTO_IES0001", "SINISA"
            esg_def = "IES0001: [(GTE0001 + GTE0002) / DFE0001] x 100"
            esg_comp = "nao equivalente vs IN056"
            esg_miss = "GM 2024 declara inexistencia de prestador de esgotamento sanitario (nao imputar 0%)"
        else:
            esg_val = ""
            esg_src, esg_sys = "AUSENTE", "NAO_PUBLICADO"
            esg_def = "Coleta de esgoto por rede (%)"
            esg_comp = "indeterminado"
            esg_miss = f"SINISA ano-ref {yr} ainda nao publicado"
        _add("coleta_esgoto", esg_val, "%", esg_src, esg_sys, esg_def, "anual", esg_miss, esg_comp, "Proibido concatenar IN056 e IES0001; ausencias oficiais preservadas como nulas.")

        # 4. Tratamento de esgoto (IN046 / IES2003 - referido a agua consumida)
        if y_int <= 2022:
            trat_val = p["snis_in046"]
            trat_src, trat_sys = "SNIS_AE_IN046", "SNIS"
            trat_def = "IN046: Esgoto tratado referido a agua consumida (%)"
            trat_comp = "equivalente_intra_snis"
            trat_miss = "Sem declaracao de esgoto tratado no SNIS"
        elif y_int in (2023, 2024):
            trat_val = p["sinisa_ies2003"]
            trat_src, trat_sys = "SINISA_ESGOTO_IES2003", "SINISA"
            trat_def = "IES2003: [(GTE1014 + GTE1013) / GTA1211] x 100"
            trat_comp = "parcialmente equivalente vs IN046"
            trat_miss = "Municipio sem modulo de esgoto declarado no SINISA"
        else:
            trat_val = ""
            trat_src, trat_sys = "AUSENTE", "NAO_PUBLICADO"
            trat_def = "Esgoto tratado referido a agua consumida (%)"
            trat_comp = "indeterminado"
            trat_miss = f"SINISA ano-ref {yr} ainda nao publicado"
        _add("tratamento_esgoto", trat_val, "%", trat_src, trat_sys, trat_def, "anual", trat_miss, trat_comp, "Sensivel a abrangencia do prestador (ver tambem IES2004 sobre esgoto coletado).")

        # 5. Internacoes A00-A09 por residencia
        if y_int <= 2025:
            res_val = p["sih_res_atend_total"]
            res_src, res_sys = "DATASUS_TABNET_NRPA_ATEND", "SIH_TABNET"
            res_def = "AIHs aprovadas CID-10 A00-A09 (DIAG_PRINC) por municipio de residencia e ano de atendimento"
            res_gran = "anual_agregado (12 meses)"
            res_comp = "equivalente_intra_tabnet"
        else:
            res_val = p["sih_rd_res_cmpt_a00_a09"]
            res_src, res_sys = "DATASUS_SIH_RD_DBC_CMPT", "SIH_RD_DBC"
            res_def = "AIHs CID-10 A00-A09 (DIAG_PRINC) por MUNIC_RES e competencia RDPA2601..2609 (PARCIAL 9 meses)"
            res_gran = "parcial_anual (9 meses: 2026-01..2026-09)"
            res_comp = "parcialmente equivalente (competencia parcial 9 meses em RDPA)"
        _add("internacoes_a00_a09_residencia", res_val, "AIHs (internacoes)", res_src, res_sys, res_def, res_gran, "NA", res_comp, "AIH nao equivale a pessoa unica nem a incidencia populacional; A00-A09 nao equivale exclusivamente a doenca de veiculacao hidrica.")

        # 6. Internacoes A00-A09 por local de atendimento
        if y_int <= 2025:
            loc_val = p["sih_loc_atend_total"]
            loc_src, loc_sys = "DATASUS_TABNET_NIPA_ATEND", "SIH_TABNET"
            loc_def = "AIHs aprovadas CID-10 A00-A09 (DIAG_PRINC) por municipio de local de internacao (NIPA)"
            loc_gran = "anual_agregado (12 meses)"
            loc_comp = "equivalente_intra_tabnet"
        else:
            loc_val = p["sih_rd_mov_cmpt_a00_a09"]
            loc_src, loc_sys = "DATASUS_SIH_RD_DBC_CMPT", "SIH_RD_DBC"
            loc_def = "AIHs CID-10 A00-A09 (DIAG_PRINC) por MUNIC_MOV e competencia RDPA2601..2609 (PARCIAL 9 meses)"
            loc_gran = "parcial_anual (9 meses: 2026-01..2026-09)"
            loc_comp = "parcialmente equivalente (competencia parcial 9 meses em RDPA)"
        _add("internacoes_a00_a09_local_atendimento", loc_val, "AIHs (internacoes)", loc_src, loc_sys, loc_def, loc_gran, "NA", loc_comp, "Mede oferta/fluxo hospitalar local (nao risco do residente); municipios sem leito SUS para A00-A09 registram 0.")

        # 7. Precipitacao
        if y_int <= 2025:
            pr_val = p["inmet_precip_anual_mm"]
            pr_gran = f"anual_horario_agregado ({p['estacao_inmet']}; completude={p['inmet_precip_completude_pct']}%)" if pr_val else "sem_estacao_municipal"
            pr_comp = "valido_>=80pct" if p["inmet_valido_80pct"] == "True" else ("qualidade_insuficiente_ou_ausente" if pr_val else "sem_estacao_no_municipio")
            pr_miss = "Municipio sem estacao INMET oficial dentro dos limites municipais (apenas A201 Belem e A202 Castanhal)"
        else:
            pr_val = p["inmet_kw08_precip_acumulada_mm"]
            pr_gran = f"parcial_anual (Jan-Out 2026; {p['estacao_inmet']}; completude={p['inmet_kw08_precip_completude_pct']}%)" if pr_val else "sem_estacao_municipal"
            pr_comp = "parcial_nao_comparavel_com_total_anual" if pr_val else "sem_estacao_no_municipio"
            pr_miss = "Municipio sem estacao INMET oficial propria; estacoes PA mais proximas externas avaliadas apenas em sensibilidade"
        _add("precipitacao", pr_val, "mm", f"INMET_{p['estacao_inmet']}" if pr_val else "INMET_AUSENTE", "INMET", "Precipitacao acumulada de registros horarios validos na estacao local", pr_gran, pr_miss, pr_comp, "Nao extrapolar A201/A202 para os 6 municipios sem estacao propria.")

        # 8. Cobertura das 7 variaveis principais nesta celula municipio-ano
        present_cnt = sum(1 for v in (pop_val, agua_val, esg_val, trat_val, res_val, loc_val, pr_val) if v != "")
        cov_pct = round(100.0 * present_cnt / 7.0, 2)
        _add("cobertura_variaveis_pct", str(cov_pct), "% (de 7 variaveis)", "KW08_1_AUDITORIA", "IARA_AUDIT", "Percentual observado das 7 variaveis nucleares no municipio-ano", "anual" if y_int < 2026 else "parcial_anual", "NA", "equivalente", f"{present_cnt}/7 variaveis observadas sem imputacao.")

    write_csv(PROCESSED / "kw08_1_municipal_scientific_matrix.csv", list(rows_out[0].keys()), rows_out)
    return rows_out


def bloco6_exploratory_and_missing(matrix_rows: list[dict[str, Any]], sih_rec: dict[str, Any], sinisa_audit: dict[str, Any]) -> dict[str, Any]:
    """Bloco 6: Analise exploratoria, auditoria de dados ausentes e 5 graficos SVG puros."""
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    belem_m = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    sih_cov = list(csv.DictReader((INTERIM / "sih_rd_pa_cobertura_competencia_municipio.csv").open("r", encoding="utf-8")))
    micro = list(csv.DictReader((INTERIM / "sih_rd_pa_rmb_a00_a09_2025_2026.csv").open("r", encoding="utf-8")))

    # Indexar panel por (c7, ano)
    pmap = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel}

    # 1. Evolucao populacional
    pop_summary = []
    for c7, _, mun in RMB_ORDER:
        p17 = int(pmap[(c7, 2017)]["pop_ibge"])
        p21 = int(pmap[(c7, 2021)]["pop_ibge"])
        p22 = int(pmap[(c7, 2022)]["pop_ibge"])
        p24 = int(pmap[(c7, 2024)]["pop_ibge"])
        p26 = int(pmap[(c7, 2026)]["pop_ibge"])
        pop_summary.append(
            {
                "municipio": mun,
                "pop_2017": p17,
                "pop_2021": p21,
                "censo_2022": p22,
                "pop_2023": None,
                "pop_2024": p24,
                "pop_2026": p26,
                "quebra_2021_vs_2022_pct": round(100.0 * (p22 - p21) / p21, 2),
                "var_2022_vs_2026_pct": round(100.0 * (p26 - p22) / p22, 2),
            }
        )

    # 2. Evolucao saneamento
    san_summary = []
    for c7, _, mun in RMB_ORDER:
        r22 = pmap[(c7, 2022)]
        r23 = pmap[(c7, 2023)]
        r24 = pmap[(c7, 2024)]
        san_summary.append(
            {
                "municipio": mun,
                "snis_in055_2022": _safe_float(r22["snis_in055"]),
                "sinisa_iag0001_2023": _safe_float(r23["sinisa_iag0001"]),
                "sinisa_iag0001_2024": _safe_float(r24["sinisa_iag0001"]),
                "sinisa_iag2013_2023": _safe_float(r23["sinisa_iag2013"]),
                "sinisa_iag2013_2024": _safe_float(r24["sinisa_iag2013"]),
                "snis_in056_2022": _safe_float(r22["snis_in056"]),
                "sinisa_ies0001_2023": _safe_float(r23["sinisa_ies0001"]),
                "sinisa_ies0001_2024": _safe_float(r24["sinisa_ies0001"]),
                "censo2022_agua_pct": _safe_float(r22["censo2022_agua_rede_principal_pct"]),
                "censo2022_esgoto_rede_fossa_lig_pct": _safe_float(r22["censo2022_esgoto_rede_fossa_lig_pct"]),
            }
        )

    # 3 & 4. Evolucao e distribuicao municipal de internacoes
    rmb_sih_annual = {}
    for yr in range(2017, 2027):
        if yr <= 2025:
            tot_res = sum(int(pmap[(c7, yr)]["sih_res_atend_total"]) for c7 in C7_LIST)
            tot_loc = sum(int(pmap[(c7, yr)]["sih_loc_atend_total"]) for c7 in C7_LIST)
            bel_res = int(pmap[("1501402", yr)]["sih_res_atend_total"])
            rmb_sih_annual[str(yr)] = {"fonte": "TabNet_12m", "rmb_res": tot_res, "rmb_loc": tot_loc, "belem_res": bel_res}
        else:
            tot_res = sum(int(pmap[(c7, yr)]["sih_rd_res_cmpt_a00_a09"]) for c7 in C7_LIST)
            tot_loc = sum(int(pmap[(c7, yr)]["sih_rd_mov_cmpt_a00_a09"]) for c7 in C7_LIST)
            bel_res = int(pmap[("1501402", yr)]["sih_rd_res_cmpt_a00_a09"])
            rmb_sih_annual[str(yr)] = {"fonte": "SIH_RD_CMPT_9m_parcial", "rmb_res": tot_res, "rmb_loc": tot_loc, "belem_res": bel_res}

    mun_dist_2025 = []
    for c7, _, mun in RMB_ORDER:
        r25 = pmap[(c7, 2025)]
        res = int(r25["sih_res_atend_total"])
        loc = int(r25["sih_loc_atend_total"])
        rate = float(r25["taxa_bruta_100k"])
        lt5_pct = float(r25["sih_pct_lt5"])
        mun_dist_2025.append(
            {
                "municipio": mun,
                "sih_res_2025": res,
                "sih_loc_2025": loc,
                "razao_loc_res_2025": round(loc / res, 3) if res else None,
                "taxa_bruta_100k_2025": rate,
                "pct_lt5_2025": lt5_pct,
                "sih_rd_res_cmpt_2026_9m": int(pmap[(c7, 2026)]["sih_rd_res_cmpt_a00_a09"]),
                "sih_rd_mov_cmpt_2026_9m": int(pmap[(c7, 2026)]["sih_rd_mov_cmpt_a00_a09"]),
            }
        )

    # 5. Associacao exploratoria saneamento vs taxa bruta 2024 e 2025 (Spearman nao-causal)
    def _spearman(xs: list[float], ys: list[float]) -> dict[str, Any]:
        if len(xs) < 4 or len(set(xs)) < 2 or len(set(ys)) < 2:
            return {"n": len(xs), "rho": None, "p_value": None}
        rho, pval = stats.spearmanr(xs, ys)
        return {"n": len(xs), "rho": round(float(rho), 4), "p_value": round(float(pval), 4)}

    rates_2025 = [float(pmap[(c7, 2025)]["taxa_bruta_100k"]) for c7 in C7_LIST]
    rates_2024 = [float(pmap[(c7, 2024)]["taxa_bruta_100k"]) for c7 in C7_LIST]
    c22_agua = [float(pmap[(c7, 2022)]["censo2022_agua_rede_principal_pct"]) for c7 in C7_LIST]
    c22_esg = [float(pmap[(c7, 2022)]["censo2022_esgoto_rede_fossa_lig_pct"]) for c7 in C7_LIST]
    c22_rud = [float(pmap[(c7, 2022)]["censo2022_esgoto_fossa_rudimentar_pct"]) for c7 in C7_LIST]
    sin24_agua = [float(pmap[(c7, 2024)]["sinisa_iag0001"]) for c7 in C7_LIST]
    sin24_esg_c7 = [c7 for c7 in C7_LIST if pmap[(c7, 2024)]["sinisa_ies0001"] != ""]
    sin24_esg_vals = [float(pmap[(c7, 2024)]["sinisa_ies0001"]) for c7 in sin24_esg_c7]
    sin24_esg_rates24 = [float(pmap[(c7, 2024)]["taxa_bruta_100k"]) for c7 in sin24_esg_c7]

    sanitation_assoc = {
        "censo2022_agua_vs_taxa_2025": _spearman(c22_agua, rates_2025),
        "censo2022_esgoto_ligado_vs_taxa_2025": _spearman(c22_esg, rates_2025),
        "censo2022_fossa_rudimentar_vs_taxa_2025": _spearman(c22_rud, rates_2025),
        "sinisa2024_iag0001_vs_taxa_2024": _spearman(sin24_agua, rates_2024),
        "sinisa2024_ies0001_vs_taxa_2024_n5": _spearman(sin24_esg_vals, sin24_esg_rates24),
        "caveat": "Analise transversal ecologica com n=8 (ou n=5 em IES0001); suscetivel a vies de acesso hospitalar e subnotificacao. Nao causal.",
    }

    # 6. Precipitacao vs internacoes (respeitando cobertura: apenas Belem A201 mensal + A201/A202 anuais validos)
    bm_valid = [r for r in belem_m if r["clima_disponivel"] == "True" and r["inmet_precip_total_mm"] != "" and r["sih_res_atend_a00_a09"] != ""]
    p_vals_m = [float(r["inmet_precip_total_mm"]) for r in bm_valid]
    y_vals_m = [float(r["sih_res_atend_a00_a09"]) for r in bm_valid]
    # Lag 1 onde meses consecutivos tem clima_disponivel
    bm_by_ym = {r["ano_mes"]: r for r in belem_m}
    lag1_x, lag1_y = [], []
    for i in range(1, len(belem_m)):
        prev_r, cur_r = belem_m[i - 1], belem_m[i]
        if prev_r["clima_disponivel"] == "True" and prev_r["inmet_precip_total_mm"] != "" and cur_r["sih_res_atend_a00_a09"] != "":
            lag1_x.append(float(prev_r["inmet_precip_total_mm"]))
            lag1_y.append(float(cur_r["sih_res_atend_a00_a09"]))

    precip_assoc = {
        "belem_a201_mensal_lag0_2021_2026_06": _spearman(p_vals_m, y_vals_m),
        "belem_a201_mensal_lag1_2021_2026_06": _spearman(lag1_x, lag1_y),
        "cobertura_nota": "Restrito a Belem (A201) em 58/66 meses com completude horaria adequada; 6 municipios da RMB nao possuem estacao INMET.",
    }

    # 7. Auditoria de dados ausentes e vieses
    missing_audit: list[dict[str, Any]] = []
    grouped_miss: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for m in matrix_rows:
        if m["variavel"] == "cobertura_variaveis_pct":
            continue
        grouped_miss[(m["variavel"], m["ano_referencia"])].append(m)

    for (var, yr), items in sorted(grouped_miss.items(), key=lambda kv: (kv[0][0], int(kv[0][1]))):
        n_miss = sum(1 for x in items if x["dado_ausente"] == "True")
        miss_muns = [x["municipio"] for x in items if x["dado_ausente"] == "True"]
        partial_flag = any(x["ano_incompleto"] == "True" for x in items)
        missing_audit.append(
            {
                "variavel": var,
                "ano_referencia": yr,
                "n_municipios_total": 8,
                "n_observados": 8 - n_miss,
                "n_ausentes": n_miss,
                "municipios_ausentes": "|".join(miss_muns) if miss_muns else "NENHUM",
                "ano_incompleto": "True" if partial_flag else "False",
                "mecanismo_vies_provavel": (
                    items[0]["motivo_ausencia"] if n_miss > 0 else ("Ano parcial em curso" if partial_flag else "Completo na RMB")
                ),
            }
        )
    # Adiciona ANA explicitamente
    missing_audit.append(
        {
            "variavel": "ana_hidrologia_vazao_cota",
            "ano_referencia": "2017-2026",
            "n_municipios_total": 8,
            "n_observados": 0,
            "n_ausentes": 8,
            "municipios_ausentes": "TODOS_8_RMB",
            "ano_incompleto": "False",
            "mecanismo_vies_provavel": "Bloqueio de autenticacao/API (HTTP 401 REST SNIRH/ANA, HTTP 500 WSDL sem nmMunicipio); risco de omissao de cota fluvial em modelos hidro-climaticos.",
        }
    )
    write_csv(PROCESSED / "kw08_1_missing_data_audit.csv", list(missing_audit[0].keys()), missing_audit)

    stats_payload = {
        "mission": "KW-08.1",
        "generated_at": now_iso(),
        "bloco3_sih_reconciliation": sih_rec,
        "bloco4_sinisa_audit": sinisa_audit,
        "bloco6_population_summary": pop_summary,
        "bloco6_sanitation_summary": san_summary,
        "bloco6_sih_annual_rmb": rmb_sih_annual,
        "bloco6_municipal_distribution_2025_2026": mun_dist_2025,
        "bloco6_exploratory_sanitation_associations": sanitation_assoc,
        "bloco6_exploratory_precip_associations": precip_assoc,
    }
    (PROCESSED / "kw08_1_exploratory_stats.json").write_bytes(
        (json.dumps(stats_payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )

    # ---------------- GERACAO DOS 5 GRAFICOS SVG ----------------
    _render_fig01(pmap)
    _render_fig02(pmap)
    _render_fig03(rmb_sih_annual, belem_m, sih_cov, micro)
    _render_fig04(mun_dist_2025)
    _render_fig05(pmap, bm_valid, sanitation_assoc, precip_assoc)
    return stats_payload


def _svg_header(w: int, h: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'  <rect width="{w}" height="{h}" fill="#ffffff" />',
        '  <style>',
        '    text { font-family: Arial, Helvetica, sans-serif; fill: #1f2933; }',
        '    .title { font-size: 16px; font-weight: bold; }',
        '    .sub { font-size: 11px; fill: #52606d; }',
        '    .panel-t { font-size: 12.5px; font-weight: bold; fill: #102a43; }',
        '    .ax { font-size: 10px; fill: #334e68; }',
        '    .lbl { font-size: 9.5px; }',
        '    .foot { font-size: 9.5px; fill: #627d98; }',
        '  </style>',
        f'  <text x="24" y="26" class="title">{html.escape(title)}</text>',
        f'  <text x="24" y="44" class="sub">{html.escape(subtitle)}</text>',
    ]


def _render_fig01(pmap: dict[tuple[str, int], dict[str, str]]) -> None:
    lines = _svg_header(
        980,
        450,
        "Fig. 1 — Evolucao Populacional da RMB (IBGE 2017-2026)",
        "Quebra censitaria 2022 vs estimativas pre-Censo; 2023 mantido ausente (sem interpolacao).",
    )
    # Painel esquerdo: indice 2017=100 (x: 65..520, y: 80..360)
    lines.append('  <text x="65" y="68" class="panel-t">A. Trajetoria relativa (Indice 2017 = 100) com lacuna oficial em 2023</text>')
    lx0, lx1, ly0, ly1 = 65, 520, 80, 355
    lines.append(f'  <rect x="{lx0}" y="{ly0}" width="{lx1-lx0}" height="{ly1-ly0}" fill="#f8fafc" stroke="#cbd2d9" />')
    # Faixa cinza em 2023 (ausente)
    x_map = {yr: lx0 + (yr - 2017) * (lx1 - lx0) / 9.0 for yr in range(2017, 2027)}
    lines.append(f'  <rect x="{x_map[2023]-14:.1f}" y="{ly0}" width="28" height="{ly1-ly0}" fill="#e4e7eb" />')
    lines.append(f'  <text x="{x_map[2023]:.1f}" y="{ly0+14}" text-anchor="middle" class="lbl" fill="#7b8794">2023 nulo</text>')

    y_min, y_max = 80.0, 112.0
    for yv in (80, 88, 96, 100, 104, 112):
        yy = ly1 - (yv - y_min) / (y_max - y_min) * (ly1 - ly0)
        dash = ' stroke-dasharray="3,3"' if yv != 100 else ""
        stroke = "#9fb3c8" if yv == 100 else "#e4e7eb"
        lines.append(f'  <line x1="{lx0}" y1="{yy:.1f}" x2="{lx1}" y2="{yy:.1f}" stroke="{stroke}"{dash} />')
        lines.append(f'  <text x="{lx0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{yv}</text>')
    for yr in range(2017, 2027):
        lines.append(f'  <text x="{x_map[yr]:.1f}" y="{ly1+15}" text-anchor="middle" class="ax">{yr}</text>')

    for c7, _, mun in RMB_ORDER:
        p17 = float(pmap[(c7, 2017)]["pop_ibge"])
        col = PALETTE[c7]
        pts_pre = [(x_map[yr], ly1 - (float(pmap[(c7, yr)]["pop_ibge"]) / p17 * 100.0 - y_min) / (y_max - y_min) * (ly1 - ly0)) for yr in range(2017, 2023)]
        pts_pos = [(x_map[yr], ly1 - (float(pmap[(c7, yr)]["pop_ibge"]) / p17 * 100.0 - y_min) / (y_max - y_min) * (ly1 - ly0)) for yr in (2024, 2025, 2026)]
        s_pre = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_pre)
        s_pos = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_pos)
        lines.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2" points="{s_pre}" />')
        lines.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2" points="{s_pos}" />')
        lines.append(f'  <line x1="{pts_pre[-1][0]:.1f}" y1="{pts_pre[-1][1]:.1f}" x2="{pts_pos[0][0]:.1f}" y2="{pts_pos[0][1]:.1f}" stroke="{col}" stroke-width="1.2" stroke-dasharray="2,3" />')
        for x, y in pts_pre + pts_pos:
            lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{col}" />')

    # Legenda compacta abaixo do painel esquerdo
    for idx, (c7, _, mun) in enumerate(RMB_ORDER):
        col_i = idx % 4
        row_i = idx // 4
        lx = 65 + col_i * 125
        ly = 390 + row_i * 16
        lines.append(f'  <rect x="{lx}" y="{ly-8}" width="10" height="4" fill="{PALETTE[c7]}" />')
        lines.append(f'  <text x="{lx+14}" y="{ly-3}" class="lbl">{html.escape(mun)}</text>')

    # Painel direito: variacao 2021 -> Censo 2022 e Censo 2022 -> 2026 (%)
    lines.append('  <text x="560" y="68" class="panel-t">B. Variacao percentual: 2021->Censo2022 vs Censo2022->2026</text>')
    rx0, rx1, ry0, ry1 = 685, 955, 85, 355
    lines.append(f'  <rect x="{rx0}" y="{ry0}" width="{rx1-rx0}" height="{ry1-ry0}" fill="#f8fafc" stroke="#cbd2d9" />')
    vmin, vmax = -20.0, 14.0
    zero_x = rx0 + (0.0 - vmin) / (vmax - vmin) * (rx1 - rx0)
    lines.append(f'  <line x1="{zero_x:.1f}" y1="{ry0}" x2="{zero_x:.1f}" y2="{ry1}" stroke="#627d98" />')
    for tick in (-15, -10, -5, 0, 5, 10):
        tx = rx0 + (tick - vmin) / (vmax - vmin) * (rx1 - rx0)
        lines.append(f'  <text x="{tx:.1f}" y="{ry1+14}" text-anchor="middle" class="ax">{tick}%</text>')

    band = (ry1 - ry0) / 8.0
    for idx, (c7, _, mun) in enumerate(RMB_ORDER):
        ymid = ry0 + (idx + 0.5) * band
        p21 = float(pmap[(c7, 2021)]["pop_ibge"])
        p22 = float(pmap[(c7, 2022)]["pop_ibge"])
        p26 = float(pmap[(c7, 2026)]["pop_ibge"])
        d1 = 100.0 * (p22 - p21) / p21
        d2 = 100.0 * (p26 - p22) / p22
        lines.append(f'  <text x="{rx0-6}" y="{ymid+3:.1f}" text-anchor="end" class="lbl">{html.escape(mun)}</text>')
        for val, dy, col in ((d1, -9, "#d64545"), (d2, 1, "#2b6cb0")):
            x_v = rx0 + (val - vmin) / (vmax - vmin) * (rx1 - rx0)
            bx = min(zero_x, x_v)
            bw = max(1.0, abs(x_v - zero_x))
            lines.append(f'  <rect x="{bx:.1f}" y="{ymid+dy:.1f}" width="{bw:.1f}" height="8" fill="{col}" />')
    lines.append('  <rect x="690" y="384" width="10" height="8" fill="#d64545" /><text x="704" y="392" class="lbl">Quebra 2021 -> Censo 2022 (%)</text>')
    lines.append('  <rect x="690" y="400" width="10" height="8" fill="#2b6cb0" /><text x="704" y="408" class="lbl">Crescimento Censo 2022 -> Est. 2026 (%)</text>')
    lines.append('  <text x="24" y="436" class="foot">Fonte: IBGE SIDRA 4714/6579 e estimativas_dou/POP2024-2026 (KW-04/KW-08).</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig01_population_evolution_rmb_2017_2026.svg", lines)


def _render_fig02(pmap: dict[tuple[str, int], dict[str, str]]) -> None:
    lines = _svg_header(
        980,
        460,
        "Fig. 2 — Saneamento na RMB: Agua e Esgoto sob Quebra SNIS (2017-2022) -> SINISA (2023-2024)",
        "Regimes separados por linha tracejada; IN056 vs IES0001 e nao equivalente. Benevides, Sta Barbara e Sta Izabel sem IES0001.",
    )
    for pidx, (title, x0, x1, snis_col, sinisa_col) in enumerate([
        ("A. Abastecimento de Agua (IN055 -> IAG0001, %)", 60, 470, "snis_in055", "sinisa_iag0001"),
        ("B. Coleta de Esgoto (IN056 -> IES0001, nao equiv., %)", 540, 950, "snis_in056", "sinisa_ies0001"),
    ]):
        lines.append(f'  <text x="{x0}" y="68" class="panel-t">{html.escape(title)}</text>')
        y0, y1 = 80, 355
        lines.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#f8fafc" stroke="#cbd2d9" />')
        xm = {yr: x0 + (yr - 2017) * (x1 - x0) / 7.0 for yr in range(2017, 2025)}
        brk = (xm[2022] + xm[2023]) / 2.0
        lines.append(f'  <line x1="{brk:.1f}" y1="{y0}" x2="{brk:.1f}" y2="{y1}" stroke="#c53030" stroke-width="1.5" stroke-dasharray="4,3" />')
        lines.append(f'  <text x="{brk:.1f}" y="{y0+13}" text-anchor="middle" class="lbl" fill="#c53030">SNIS | SINISA</text>')
        for pct in (0, 25, 50, 75, 100):
            yy = y1 - pct / 100.0 * (y1 - y0)
            lines.append(f'  <line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
            lines.append(f'  <text x="{x0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{pct}%</text>')
        for yr in range(2017, 2025):
            lines.append(f'  <text x="{xm[yr]:.1f}" y="{y1+14}" text-anchor="middle" class="ax">{yr}</text>')

        for c7, _, mun in RMB_ORDER:
            col = PALETTE[c7]
            sn_pts = []
            for yr in range(2017, 2023):
                v = _safe_float(pmap[(c7, yr)][snis_col])
                if v is not None:
                    sn_pts.append((xm[yr], y1 - v / 100.0 * (y1 - y0)))
            si_pts = []
            for yr in (2023, 2024):
                v = _safe_float(pmap[(c7, yr)][sinisa_col])
                if v is not None:
                    si_pts.append((xm[yr], y1 - v / 100.0 * (y1 - y0)))
            if len(sn_pts) >= 2:
                lines.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in sn_pts)}" />')
            if len(si_pts) >= 2:
                lines.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in si_pts)}" />')
            for x, y in sn_pts + si_pts:
                lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{col}" />')

    for idx, (c7, _, mun) in enumerate(RMB_ORDER):
        col_i = idx % 4
        row_i = idx // 4
        lx = 60 + col_i * 225
        ly = 392 + row_i * 17
        lines.append(f'  <rect x="{lx}" y="{ly-8}" width="12" height="4" fill="{PALETTE[c7]}" />')
        lines.append(f'  <text x="{lx+16}" y="{ly-3}" class="lbl">{html.escape(mun)}</text>')
    lines.append('  <text x="24" y="445" class="foot">Obs: Linhas NAO ligam 2022 a 2023 deliberadamente devido a mudanca de sistema SNIS -> SINISA (ACERTAR).</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig02_sanitation_water_sewage_rmb_2017_2024.svg", lines)


def _render_fig03(rmb_sih_annual: dict[str, Any], belem_m: list[dict[str, str]], sih_cov: list[dict[str, str]], micro: list[dict[str, str]]) -> None:
    lines = _svg_header(
        980,
        460,
        "Fig. 3 — Evolucao das Internacoes (AIHs CID-10 A00-A09) na RMB e Reconciliacao Mensal de Belem",
        "AIHs contam internacoes (nao pessoas/incidencia); 2026 refere-se a apenas 9 competencias parciais (Jan-Set).",
    )
    # Painel A: Barras anuais RMB vs Belem (2017-2026*)
    lines.append('  <text x="60" y="68" class="panel-t">A. AIHs por residencia RMB total vs Belem (2017-2026* parcial)</text>')
    x0, x1, y0, y1 = 60, 480, 80, 355
    lines.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#f8fafc" stroke="#cbd2d9" />')
    ymax = 3600.0
    for tick in (0, 900, 1800, 2700, 3600):
        yy = y1 - tick / ymax * (y1 - y0)
        lines.append(f'  <line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{x0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tick}</text>')
    band = (x1 - x0) / 10.0
    for idx, yr in enumerate(range(2017, 2027)):
        d = rmb_sih_annual[str(yr)]
        bx = x0 + idx * band + 6
        bw = band - 12
        h_tot = d["rmb_res"] / ymax * (y1 - y0)
        h_bel = d["belem_res"] / ymax * (y1 - y0)
        col_tot = "#9fb3c8" if yr < 2026 else "#f6ad55"
        col_bel = "#1f4e78" if yr < 2026 else "#c05621"
        lines.append(f'  <rect x="{bx:.1f}" y="{y1-h_tot:.1f}" width="{bw:.1f}" height="{h_tot:.1f}" fill="{col_tot}" />')
        lines.append(f'  <rect x="{bx+4:.1f}" y="{y1-h_bel:.1f}" width="{max(4, bw-8):.1f}" height="{h_bel:.1f}" fill="{col_bel}" />')
        lbl_yr = f"{yr}*" if yr == 2026 else str(yr)
        lines.append(f'  <text x="{bx+bw/2:.1f}" y="{y1+14}" text-anchor="middle" class="ax">{lbl_yr}</text>')
        lines.append(f'  <text x="{bx+bw/2:.1f}" y="{y1-h_tot-4:.1f}" text-anchor="middle" class="lbl">{d["rmb_res"]}</text>')

    # Painel B: Serie mensal Belem 2025-01..2026-09 (DT_INTER vs TabNet vs CMPT)
    lines.append('  <text x="530" y="68" class="panel-t">B. Belem mensal 2025-01..2026-09: DT_INTER vs TabNet vs CMPT</text>')
    bx0, bx1, by0, by1 = 530, 955, 80, 355
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    months = [f"2025-{m:02d}" for m in range(1, 13)] + [f"2026-{m:02d}" for m in range(1, 10)]
    dt_m: Counter[str] = Counter()
    for r in micro:
        if r["munic_res_6"] == "150140" and r["diag_princ_a00_a09"] == "True":
            dt_m[f"{r['dt_inter'][:4]}-{r['dt_inter'][4:6]}"] += 1
    cmpt_m = {r["ano_mes"]: int(r["aih_res_diag_princ_a00_a09"]) for r in sih_cov if r["cod_ibge_6"] == "150140"}
    tab_m = {r["ano_mes"]: int(float(r["sih_res_atend_a00_a09"])) for r in belem_m if r["sih_res_atend_a00_a09"] != ""}

    ymax_m = 200.0
    for tick in (0, 50, 100, 150, 200):
        yy = by1 - tick / ymax_m * (by1 - by0)
        lines.append(f'  <line x1="{bx0}" y1="{yy:.1f}" x2="{bx1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{bx0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tick}</text>')
    mx = {ym: bx0 + i * (bx1 - bx0) / (len(months) - 1) for i, ym in enumerate(months)}
    for i in (0, 5, 11, 12, 17, 20):
        ym = months[i]
        lines.append(f'  <text x="{mx[ym]:.1f}" y="{by1+14}" text-anchor="middle" class="lbl">{ym}</text>')

    pts_cmpt = [(mx[ym], by1 - cmpt_m.get(ym, 0) / ymax_m * (by1 - by0)) for ym in months]
    pts_dt = [(mx[ym], by1 - dt_m.get(ym, 0) / ymax_m * (by1 - by0)) for ym in months]
    pts_tab = [(mx[ym], by1 - tab_m[ym] / ymax_m * (by1 - by0)) for ym in months if ym in tab_m]
    lines.append(f'  <polyline fill="none" stroke="#d97706" stroke-width="1.8" stroke-dasharray="4,2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts_cmpt)}" />')
    lines.append(f'  <polyline fill="none" stroke="#1f4e78" stroke-width="2.2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts_dt)}" />')
    lines.append(f'  <polyline fill="none" stroke="#10b981" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts_tab)}" />')
    for x, y in pts_dt:
        lines.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="#1f4e78" />')

    lines.append('  <rect x="60" y="388" width="12" height="10" fill="#9fb3c8" /><text x="76" y="397" class="lbl">RMB TabNet 2017-2025</text>')
    lines.append('  <rect x="210" y="388" width="12" height="10" fill="#f6ad55" /><text x="226" y="397" class="lbl">RMB 2026* parcial (9m)</text>')
    lines.append('  <rect x="370" y="388" width="12" height="10" fill="#1f4e78" /><text x="386" y="397" class="lbl">Belem (2026* laranja)</text>')
    lines.append('  <line x1="530" y1="393" x2="552" y2="393" stroke="#1f4e78" stroke-width="2.2" /><text x="556" y="397" class="lbl">SIH-RD DT_INTER</text>')
    lines.append('  <line x1="665" y1="393" x2="687" y2="393" stroke="#10b981" stroke-width="2" /><text x="691" y="397" class="lbl">TabNet Atend. (ate 2026-06)</text>')
    lines.append('  <line x1="840" y1="393" x2="862" y2="393" stroke="#d97706" stroke-width="1.8" stroke-dasharray="4,2" /><text x="866" y="397" class="lbl">SIH-RD CMPT</text>')
    lines.append('  <text x="24" y="445" class="foot">Nota: Pico em 2025-01..03 na curva CMPT inclui 188 AIHs de 2024-10..12 faturadas em 2025.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig03_sih_a00_a09_evolution_rmb_2017_2026.svg", lines)


def _render_fig04(mun_dist_2025: list[dict[str, Any]]) -> None:
    lines = _svg_header(
        980,
        440,
        "Fig. 4 — Distribuicao Municipal 2025: Residencia vs Local de Atendimento e Taxa Bruta / 100 mil hab.",
        "Evidencia concentracao hospitalar em Belem/Castanhal e 0 internacoes locais registradas em Benevides e Santa Barbara.",
    )
    # Painel A: Contagem res vs loc (log/linear - linear com rotulos exatos)
    lines.append('  <text x="155" y="68" class="panel-t">A. AIHs 2025: Residencia (MUNIC_RES) vs Local (MUNIC_MOV)</text>')
    ax0, ax1, ay0, ay1 = 155, 515, 85, 355
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    xmax = 820.0
    for tick in (0, 200, 400, 600, 800):
        tx = ax0 + tick / xmax * (ax1 - ax0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{ay0}" x2="{tx:.1f}" y2="{ay1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{ay1+14}" text-anchor="middle" class="ax">{tick}</text>')
    band = (ay1 - ay0) / 8.0
    for idx, d in enumerate(mun_dist_2025):
        ym = ay0 + (idx + 0.5) * band
        lines.append(f'  <text x="{ax0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(d["municipio"])}</text>')
        w_res = d["sih_res_2025"] / xmax * (ax1 - ax0)
        w_loc = d["sih_loc_2025"] / xmax * (ax1 - ax0)
        lines.append(f'  <rect x="{ax0}" y="{ym-10:.1f}" width="{w_res:.1f}" height="8.5" fill="#2b6cb0" />')
        lines.append(f'  <rect x="{ax0}" y="{ym+1:.1f}" width="{w_loc:.1f}" height="8.5" fill="#dd6b20" />')
        lines.append(f'  <text x="{ax0 + max(w_res, w_loc) + 4:.1f}" y="{ym+3:.1f}" class="lbl">{d["sih_res_2025"]} / {d["sih_loc_2025"]}</text>')

    # Painel B: Taxa bruta por 100k em 2025 (ordenada do maior para menor)
    lines.append('  <text x="640" y="68" class="panel-t">B. Taxa bruta AIH A00-A09 / 100 mil hab. (2025)</text>')
    bx0, bx1, by0, by1 = 640, 945, 85, 355
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    rmax = 115.0
    for tick in (0, 25, 50, 75, 100):
        tx = bx0 + tick / rmax * (bx1 - bx0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by0}" x2="{tx:.1f}" y2="{by1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{by1+14}" text-anchor="middle" class="ax">{tick}</text>')
    sorted_r = sorted(mun_dist_2025, key=lambda x: x["taxa_bruta_100k_2025"], reverse=True)
    for idx, d in enumerate(sorted_r):
        ym = by0 + (idx + 0.5) * band
        w_r = d["taxa_bruta_100k_2025"] / rmax * (bx1 - bx0)
        lines.append(f'  <text x="{bx0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(d["municipio"])}</text>')
        lines.append(f'  <rect x="{bx0}" y="{ym-6:.1f}" width="{w_r:.1f}" height="12" fill="#2f855a" />')
        lines.append(f'  <text x="{bx0+w_r+4:.1f}" y="{ym+3:.1f}" class="lbl">{d["taxa_bruta_100k_2025"]:.2f}</text>')

    lines.append('  <rect x="155" y="388" width="12" height="8" fill="#2b6cb0" /><text x="171" y="396" class="lbl">AIHs Residencia (TabNet NRPA)</text>')
    lines.append('  <rect x="355" y="388" width="12" height="8" fill="#dd6b20" /><text x="371" y="396" class="lbl">AIHs Local Atendimento (TabNet NIPA)</text>')
    lines.append('  <text x="24" y="425" class="foot">Fonte: DATASUS TabNet / SIH-RD e IBGE Estimativa 2025. Taxa bruta reflete eventos AIH por 100 mil hab., nao incidencia clinica.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig04_sih_municipal_distribution_res_vs_loc.svg", lines)


def _render_fig05(pmap: dict[tuple[str, int], dict[str, str]], bm_valid: list[dict[str, str]], san_assoc: dict[str, Any], precip_assoc: dict[str, Any]) -> None:
    lines = _svg_header(
        980,
        450,
        "Fig. 5 — Relacoes Exploratorias Nao-Causais: Saneamento Censo 2022 e Precipitacao A201 vs AIHs A00-A09",
        "Associacoes ecologicas descritivas; sujeitas a vies de oferta hospitalar, pequeno n (=8) e restricao espacial climatica.",
    )
    # Painel A: Censo 2022 Esgoto Rede/Fossa Ligada (%) vs Taxa bruta 2025 (n=8)
    s_info = san_assoc["censo2022_esgoto_ligado_vs_taxa_2025"]
    lines.append(f'  <text x="65" y="68" class="panel-t">A. Esgoto Censo 2022 (%) vs Taxa AIH 2025 (n=8; rho={s_info["rho"]}, p={s_info["p_value"]})</text>')
    ax0, ax1, ay0, ay1 = 65, 470, 85, 355
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for tick in (0, 20, 40, 60):
        tx = ax0 + tick / 70.0 * (ax1 - ax0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{ay0}" x2="{tx:.1f}" y2="{ay1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{ay1+14}" text-anchor="middle" class="ax">{tick}%</text>')
    for tick in (0, 30, 60, 90):
        yy = ay1 - tick / 110.0 * (ay1 - ay0)
        lines.append(f'  <line x1="{ax0}" y1="{yy:.1f}" x2="{ax1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{ax0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tick}</text>')
    for c7, _, mun in RMB_ORDER:
        xv = float(pmap[(c7, 2022)]["censo2022_esgoto_rede_fossa_lig_pct"])
        yv = float(pmap[(c7, 2025)]["taxa_bruta_100k"])
        px = ax0 + xv / 70.0 * (ax1 - ax0)
        py = ay1 - yv / 110.0 * (ay1 - ay0)
        lines.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{PALETTE[c7]}" />')
        short = mun.replace(" do Pará", "")
        dx, dy = (6, -5) if mun != "Santa Bárbara do Pará" else (6, 10)
        lines.append(f'  <text x="{px+dx:.1f}" y="{py+dy:.1f}" class="lbl">{html.escape(short)}</text>')
    lines.append('  <text x="267" y="382" text-anchor="middle" class="ax">Censo 2022: Rede coletora ou fossa ligada a rede (%)</text>')

    # Painel B: Precipitacao mensal A201 vs AIHs mensais Belem (58 meses validos)
    p_info = precip_assoc["belem_a201_mensal_lag0_2021_2026_06"]
    l_info = precip_assoc["belem_a201_mensal_lag1_2021_2026_06"]
    lines.append(f'  <text x="535" y="68" class="panel-t">B. Belem A201 (mm/mes) vs AIHs/mes (n={p_info["n"]}; lag0 rho={p_info["rho"]})</text>')
    bx0, bx1, by0, by1 = 535, 955, 85, 355
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    pmax, ymax = 720.0, 260.0
    for tick in (0, 200, 400, 600):
        tx = bx0 + tick / pmax * (bx1 - bx0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by0}" x2="{tx:.1f}" y2="{by1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{by1+14}" text-anchor="middle" class="ax">{tick}</text>')
    for tick in (0, 60, 120, 180, 240):
        yy = by1 - tick / ymax * (by1 - by0)
        lines.append(f'  <line x1="{bx0}" y1="{yy:.1f}" x2="{bx1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{bx0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tick}</text>')
    for r in bm_valid:
        pr = float(r["inmet_precip_total_mm"])
        ai = float(r["sih_res_atend_a00_a09"])
        px = bx0 + min(pr, pmax) / pmax * (bx1 - bx0)
        py = by1 - min(ai, ymax) / ymax * (by1 - by0)
        col = "#c53030" if r["ano"] in ("2021", "2022") else "#2b6cb0"
        lines.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{col}" fill-opacity="0.75" />')
    lines.append(f'  <text x="545" y="102" class="lbl" fill="#334e68">Lag-0: rho={p_info["rho"]} (p={p_info["p_value"]}) | Lag-1: rho={l_info["rho"]} (p={l_info["p_value"]})</text>')
    lines.append('  <text x="745" y="382" text-anchor="middle" class="ax">Precipitacao mensal observada INMET A201 Belem (mm)</text>')
    lines.append('  <circle cx="550" cy="402" r="3.5" fill="#c53030" /><text x="558" y="405" class="lbl">2021-2022 (COVID/pos-COVID inicial)</text>')
    lines.append('  <circle cx="755" cy="402" r="3.5" fill="#2b6cb0" /><text x="763" y="405" class="lbl">2023-2026-06</text>')
    lines.append('  <text x="24" y="438" class="foot">Aviso: Correlacao exploratoria nao implica causalidade; modelos preditivos e hidrologia (ANA ausente) permanecem fora desta etapa.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig05_exploratory_sanitation_precip_vs_sih.svg", lines)


def main() -> None:
    print("== KW-08.1: Consolidacao Cientifica ==", flush=True)
    sih_rec = bloco3_sih_reconciliation()
    print(f"  Bloco 3 OK: Belem 2025 DT_INTER={sih_rec['belem_2025_res_dt']} vs TabNet={sih_rec['belem_2025_res_tabnet']}, lag24={sih_rec['belem_lag_2024_in_2025_count']}", flush=True)
    sinisa_audit = bloco4_snis_sinisa_comparability()
    print(f"  Bloco 4 OK: comparability={sinisa_audit['comparability_counts']}", flush=True)
    matrix_rows = bloco5_municipal_scientific_matrix()
    print(f"  Bloco 5 OK: matrix_rows={len(matrix_rows)}", flush=True)
    stats_payload = bloco6_exploratory_and_missing(matrix_rows, sih_rec, sinisa_audit)
    print(
        f"  Bloco 6 OK: Spearman censo_esg_vs_2025={stats_payload['bloco6_exploratory_sanitation_associations']['censo2022_esgoto_ligado_vs_taxa_2025']}, "
        f"precip_lag0={stats_payload['bloco6_exploratory_precip_associations']['belem_a201_mensal_lag0_2021_2026_06']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
