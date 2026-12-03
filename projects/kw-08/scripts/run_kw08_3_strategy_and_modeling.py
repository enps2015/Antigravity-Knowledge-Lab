"""KW-08.3: Revisao KW-08.2, Caracterizacao SIH-RD, Priorizacao Territorial e Modelagem Explicativa."""

from __future__ import annotations

import csv
import datetime as dt
import html
import json
import math
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dbc_decoder  # noqa: E402

RAW_DATASUS = ROOT / "data/kw-08/raw/datasus_sih_rd"
PROCESSED = ROOT / "data/kw-08/processed"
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
C6_SET = {x[1] for x in RMB_ORDER}
C6_NAME = {x[1]: x[2] for x in RMB_ORDER}
C7_NAME = {x[0]: x[2] for x in RMB_ORDER}

CID10_DESC: dict[str, tuple[str, str]] = {
    "A00": ("Colera", "veiculacao_hidrica_classica_mas_requer_confirmacao"),
    "A01": ("Febres tifoide e paratifoide", "fecal_oral_hidrica_ou_alimentar"),
    "A02": ("Outras infeccoes por Salmonella", "predominantemente_alimentar_nao_exclusivamente_hidrica"),
    "A03": ("Shiguelose", "fecal_oral_hidrica_ou_contato"),
    "A04": ("Outras infeccoes intestinais bacterianas", "heterogenea_alimentar_hospitalar_ou_hidrica"),
    "A05": ("Outras intoxicacoes alimentares bacterianas", "alimentar_por_toxinas_nao_hidrica"),
    "A06": ("Amebiase", "fecal_oral_hidrica_ou_alimentar"),
    "A07": ("Outras doencas intestinais por protozoarios", "fecal_oral_hidrica_ou_contato"),
    "A08": ("Infeccoes intestinais virais e outras especificadas", "viral_contato_ou_alimentar_nem_sempre_hidrica"),
    "A09": ("Diarreia e gastroenterite de origem infecciosa presumivel", "inespecifica_clinicamente_nao_permite_presumir_transmissao_hidrica"),
}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).rstrip() for k in fieldnames})


def write_svg(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = [ln.rstrip(" \t") for ln in lines]
    txt = "\n".join(cleaned) + "\n"
    ET.fromstring(txt)
    path.write_bytes(txt.encode("utf-8"))


def _holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, pvals[idx] * (m - rank)))
        adj[idx] = val
        prev = val
    return [round(x, 4) for x in adj]


def _safe_float(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def bloco1_review_kw08_2() -> dict[str, Any]:
    """Bloco 1: Revisao formal KW-08.2, Holm-Bonferroni em 4 lags e separacao integridade vs epidemiologia."""
    lag_rows = list(csv.DictReader((PROCESSED / "kw08_2_belem_lag_robustness_comparison.csv").open("r", encoding="utf-8")))
    ev_rows = list(csv.DictReader((PROCESSED / "kw08_2_evidence_matrix.csv").open("r", encoding="utf-8")))
    summary_82 = json.loads((PROCESSED / "kw08_2_robustness_summary.json").read_text(encoding="utf-8"))

    by_series: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in lag_rows:
        by_series[r["serie_clima"]].append(r)

    holm_summary: dict[str, list[dict[str, Any]]] = {}
    for serie, items in by_series.items():
        items_s = sorted(items, key=lambda x: int(x["lag_meses"]))
        p_orig = [float(x["spearman_orig_p_ingenuo"]) for x in items_s]
        p_hac = [float(x["hac_p_valor"]) for x in items_s]
        p_mbb_adj = [float(x["mbb_ajustado_block_p"]) for x in items_s]
        h_orig = _holm_adjust(p_orig)
        h_hac = _holm_adjust(p_hac)
        h_mbb = _holm_adjust(p_mbb_adj)
        holm_summary[serie] = []
        for i, it in enumerate(items_s):
            holm_summary[serie].append(
                {
                    "lag_meses": int(it["lag_meses"]),
                    "spearman_orig_rho": float(it["spearman_orig_rho"]),
                    "spearman_orig_p_bruto": p_orig[i],
                    "spearman_orig_p_holm_4lags": h_orig[i],
                    "spearman_ajustado_rho": float(it["spearman_ajustado_rho"]),
                    "mbb_ajustado_p_bruto": p_mbb_adj[i],
                    "mbb_ajustado_p_holm_4lags": h_mbb[i],
                    "hac_p_bruto": p_hac[i],
                    "hac_p_holm_4lags": h_hac[i],
                }
            )

    reviewed_rows: list[dict[str, Any]] = []
    for ev in ev_rows:
        eixo = ev["eixo_analitico"]
        if "SIH-RD vs TabNet" in eixo or "Ruptura metodologica" in eixo:
            cat = "integridade_de_dados"
            lang = "Preservado como achado robusto de auditoria de dados e comparabilidade institucional."
        elif "Sazonalidade e tendencia" in eixo:
            cat = "integridade_e_estrutura_temporal"
            lang = "Descreve dependencia serial e nao estacionariedade da serie de AIHs; nao constitui inferencia etiologica."
        elif "Precipitacao A201" in eixo:
            cat = "evidencia_epidemiologica"
            lang = (
                "Linguagem revisada: a associacao original nao resistiu aos ajustes aplicados (tendencia, sazonalidade e erros HAC/GLSAR/MBB); "
                "nao afirmar que tendencia/sazonalidade causaram a correlacao original. "
                f"Persiste autocorrelacao residual significativa nos residuos OLS (Ljung-Box lag6 p={summary_82['bloco2_belem_time_series']['ljungbox_log_resid_lag6_p']}) "
                "e nos residuos pre-branqueados do GLSAR(2) (lag0 p=0.0098), alem de multiplicidade de testes em 4 lags."
            )
        else:
            cat = "evidencia_epidemiologica"
            lang = "Classificacao preservada; potencia insuficiente ou cobertura ausente impedem inferencia."

        reviewed_rows.append(
            {
                "eixo_analitico": eixo,
                "categoria_achado": cat,
                "classificacao_kw08_2": ev["classificacao"],
                "revisao_epistemica_kw08_3": lang,
                "autocorrelacao_residual_explicita": "Sim (OLS resid LB p=0.000205)" if "Precipitacao" in eixo or "Sazonalidade" in eixo else "NA",
                "comparacoes_multiplas_lags": "Holm-Bonferroni aplicado aos 4 lags (0..3)" if "Precipitacao" in eixo else "NA",
            }
        )

    write_csv(PROCESSED / "kw08_3_evidence_review_separated.csv", list(reviewed_rows[0].keys()), reviewed_rows)
    return {
        "holm_4lags": holm_summary,
        "residual_ljungbox_ols_lag6_p": summary_82["bloco2_belem_time_series"]["ljungbox_log_resid_lag6_p"],
        "residual_ljungbox_ols_lag12_p": summary_82["bloco2_belem_time_series"]["ljungbox_log_resid_lag12_p"],
        "glsar2_whitened_lag6_p_by_lag": {
            r["lag_meses"]: float(r["glsar2_ljungbox_lag6_p"]) for r in by_series["KW05_A201_58m_2021_2025"]
        },
        "separated_counts": dict(Counter(r["categoria_achado"] for r in reviewed_rows)),
    }


def _age_bucket(idade_s: str, cod_s: str) -> str:
    c = cod_s.strip()
    try:
        v = int(idade_s.strip())
    except ValueError:
        return "ignorado"
    if c in ("2", "3"):  # dias ou meses -> < 1 ano
        return "<1 ano"
    if c == "4":
        if v < 1:
            return "<1 ano"
        if v <= 4:
            return "1-4 anos"
        if v <= 14:
            return "5-14 anos"
        if v <= 59:
            return "15-59 anos"
        return "60+ anos"
    if c == "5":  # 100+ anos
        return "60+ anos"
    return "ignorado"


def bloco2_sih_epi_characterization() -> dict[str, Any]:
    """Bloco 2: Caracterizacao epidemiologica completa das AIHs A00-A09 (2025 e 2026*) sem PII."""
    dbc_files = sorted(RAW_DATASUS.glob("RDPA2[56]*.dbc"))
    assert len(dbc_files) == 21

    records_by_period: dict[str, list[dict[str, Any]]] = {"2025_CMPT_12M": [], "2026_CMPT_9M_PARCIAL": []}
    mov_counts_by_period: dict[str, Counter[str]] = {"2025_CMPT_12M": Counter(), "2026_CMPT_9M_PARCIAL": Counter()}

    with tempfile.TemporaryDirectory() as tmpdir:
        lib = dbc_decoder._load_explode_lib(Path(tmpdir))
        for dbc_p in dbc_files:
            m = re.match(r"RDPA(\d{2})(\d{2})\.dbc", dbc_p.name, re.IGNORECASE)
            assert m is not None
            yy = 2000 + int(m.group(1))
            period_key = "2025_CMPT_12M" if yy == 2025 else "2026_CMPT_9M_PARCIAL"
            _, _, it = dbc_decoder.iter_dbc_records(dbc_p, lib=lib)
            for rec in it:
                dp = rec.get("DIAG_PRINC", "").strip().upper()
                if not (len(dp) >= 3 and dp.startswith("A0") and dp[2].isdigit()):
                    continue
                m_res = rec.get("MUNIC_RES", "").strip()
                m_mov = rec.get("MUNIC_MOV", "").strip()
                if m_mov in C6_SET:
                    mov_counts_by_period[period_key][m_mov] += 1
                if m_res not in C6_SET:
                    continue
                dias = float(rec.get("DIAS_PERM", "0") or 0)
                val_tot = float(rec.get("VAL_TOT", "0") or 0)
                val_sh = float(rec.get("VAL_SH", "0") or 0)
                val_sp = float(rec.get("VAL_SP", "0") or 0)
                records_by_period[period_key].append(
                    {
                        "ano_cmpt": rec.get("ANO_CMPT", "").strip(),
                        "mes_cmpt": rec.get("MES_CMPT", "").strip(),
                        "dt_inter_yr": rec.get("DT_INTER", "").strip()[:4],
                        "munic_res_6": m_res,
                        "munic_mov_6": m_mov,
                        "cid_full": dp,
                        "cid_3": dp[:3],
                        "faixa_etaria": _age_bucket(rec.get("IDADE", ""), rec.get("COD_IDADE", "")),
                        "sexo": rec.get("SEXO", "").strip(),
                        "car_int": rec.get("CAR_INT", "").strip(),
                        "morte": rec.get("MORTE", "").strip() == "1",
                        "dias_perm": dias,
                        "val_tot": val_tot,
                        "val_sh": val_sh,
                        "val_sp": val_sp,
                    }
                )

    # Tabela 1: Distribuicoes univariadas por dimensao (2025 e 2026*)
    freq_rows: list[dict[str, Any]] = []
    epi_summary: dict[str, Any] = {}

    for p_key, recs in records_by_period.items():
        n_tot = len(recs)
        incomp = "True" if "2026" in p_key else "False"
        dias_arr = np.array([r["dias_perm"] for r in recs])
        val_arr = np.array([r["val_tot"] for r in recs])
        sh_arr = np.array([r["val_sh"] for r in recs])
        sp_arr = np.array([r["val_sp"] for r in recs])

        def _add_dim(dim: str, counter: Counter[str], label_fn: Any = lambda k: k) -> None:
            for k, cnt in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])):
                freq_rows.append(
                    {
                        "periodo_competencia": p_key,
                        "ano_incompleto": incomp,
                        "unidade_registro": "AIH (nao pessoa unica)",
                        "dimensao": dim,
                        "categoria": label_fn(k),
                        "codigo_bruto": k,
                        "n_aihs": cnt,
                        "pct_no_periodo": round(100.0 * cnt / n_tot, 2),
                    }
                )

        _add_dim("faixa_etaria", Counter(r["faixa_etaria"] for r in recs))
        _add_dim("sexo", Counter(r["sexo"] for r in recs), lambda k: {"1": "Masculino", "3": "Feminino"}.get(k, f"Outro/Ign ({k})"))
        _add_dim("carater_atendimento", Counter(r["car_int"] for r in recs), lambda k: {"01": "Eletivo", "02": "Urgencia"}.get(k, f"Outro ({k})"))
        _add_dim("municipio_residencia", Counter(r["munic_res_6"] for r in recs), lambda k: C6_NAME.get(k, k))
        _add_dim("municipio_internacao_dos_residentes_rmb", Counter(r["munic_mov_6"] for r in recs), lambda k: C6_NAME.get(k, f"Externo RMB ({k})"))
        _add_dim("ano_dt_inter", Counter(r["dt_inter_yr"] for r in recs))
        _add_dim("competencia_mes", Counter(f"{r['ano_cmpt']}-{int(r['mes_cmpt']):02d}" for r in recs))
        _add_dim("obito_hospitalar_morte", Counter("Sim" if r["morte"] else "Nao" for r in recs))

        # Tambem adiciona registros de MUNIC_MOV na RMB (independente de residencia)
        mov_tot = sum(mov_counts_by_period[p_key].values())
        for m_c6, cnt in sorted(mov_counts_by_period[p_key].items(), key=lambda kv: -kv[1]):
            freq_rows.append(
                {
                    "periodo_competencia": p_key,
                    "ano_incompleto": incomp,
                    "unidade_registro": "AIH (nao pessoa unica)",
                    "dimensao": "municipio_internacao_todos_atendidos_rmb",
                    "categoria": C6_NAME[m_c6],
                    "codigo_bruto": m_c6,
                    "n_aihs": cnt,
                    "pct_no_periodo": round(100.0 * cnt / mov_tot, 2) if mov_tot else 0.0,
                }
            )

        epi_summary[p_key] = {
            "n_aihs_res_rmb": n_tot,
            "n_aihs_mov_rmb": mov_tot,
            "pct_lt5": round(100.0 * sum(1 for r in recs if r["faixa_etaria"] in ("<1 ano", "1-4 anos")) / n_tot, 2),
            "pct_urgencia": round(100.0 * sum(1 for r in recs if r["car_int"] == "02") / n_tot, 2),
            "obitos_n": sum(1 for r in recs if r["morte"]),
            "letalidade_hospitalar_aih_pct": round(100.0 * sum(1 for r in recs if r["morte"]) / n_tot, 2),
            "dias_perm_mediana": float(np.median(dias_arr)),
            "dias_perm_p25_p75": [float(np.percentile(dias_arr, 25)), float(np.percentile(dias_arr, 75))],
            "dias_perm_media": round(float(np.mean(dias_arr)), 2),
            "dias_perm_total": int(np.sum(dias_arr)),
            "val_tot_soma_brl": round(float(np.sum(val_arr)), 2),
            "val_tot_mediana_brl": round(float(np.median(val_arr)), 2),
            "val_tot_media_brl": round(float(np.mean(val_arr)), 2),
            "val_sh_soma_brl": round(float(np.sum(sh_arr)), 2),
            "val_sp_soma_brl": round(float(np.sum(sp_arr)), 2),
        }

    write_csv(PROCESSED / "kw08_3_sih_epi_characterization.csv", list(freq_rows[0].keys()), freq_rows)

    # Tabela 2: Categorias CID-10 A00..A09 separadas com permanencia, valor e nota de transmissao
    cid_rows: list[dict[str, Any]] = []
    for p_key, recs in records_by_period.items():
        n_tot = len(recs)
        by_cid: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in recs:
            by_cid[r["cid_3"]].append(r)
        for cid3, grp in sorted(by_cid.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            d_arr = np.array([x["dias_perm"] for x in grp])
            v_arr = np.array([x["val_tot"] for x in grp])
            desc, tx_note = CID10_DESC.get(cid3, ("Outros A00-A09", "indeterminado"))
            cid_rows.append(
                {
                    "periodo_competencia": p_key,
                    "ano_incompleto": "True" if "2026" in p_key else "False",
                    "categoria_cid10": cid3,
                    "descricao_cid10": desc,
                    "n_aihs": len(grp),
                    "pct_aihs": round(100.0 * len(grp) / n_tot, 2),
                    "pct_lt5_anos": round(100.0 * sum(1 for x in grp if x["faixa_etaria"] in ("<1 ano", "1-4 anos")) / len(grp), 2),
                    "pct_urgencia": round(100.0 * sum(1 for x in grp if x["car_int"] == "02") / len(grp), 2),
                    "dias_perm_mediana": float(np.median(d_arr)),
                    "dias_perm_media": round(float(np.mean(d_arr)), 2),
                    "obitos_n": sum(1 for x in grp if x["morte"]),
                    "val_tot_soma_brl": round(float(np.sum(v_arr)), 2),
                    "val_tot_mediana_brl": round(float(np.median(v_arr)), 2),
                    "nota_epistemica_transmissao": tx_note,
                }
            )
    write_csv(PROCESSED / "kw08_3_sih_cid10_subgroups.csv", list(cid_rows[0].keys()), cid_rows)
    return {"period_summaries": epi_summary, "cid_rows": cid_rows, "freq_rows_count": len(freq_rows)}


def bloco3_territorial_prioritization() -> dict[str, Any]:
    """Bloco 3: Matriz de vulnerabilidade e 4 cenarios alternativos de priorizacao sem ranking unico arbitrario."""
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    wide = list(csv.DictReader((PROCESSED / "kw08_2_municipal_analytical_matrix_wide.csv").open("r", encoding="utf-8")))
    pmap = {(r["cod_ibge_7"], int(r["ano"])): r for r in panel}
    w_by_c7 = defaultdict(list)
    for r in wide:
        w_by_c7[r["cod_ibge_7"]].append(r)

    vuln_rows: list[dict[str, Any]] = []
    for c7, c6, mun in RMB_ORDER:
        r22 = pmap[(c7, 2022)]
        r24 = pmap[(c7, 2024)]
        r25 = pmap[(c7, 2025)]
        r26 = pmap[(c7, 2026)]
        c_rates = [float(x["cobertura_variaveis_pct"]) for x in w_by_c7[c7]]
        cob_10y = round(sum(c_rates) / len(c_rates), 2)

        agua_c22 = float(r22["censo2022_agua_rede_principal_pct"])
        esg_c22 = float(r22["censo2022_esgoto_rede_fossa_lig_pct"])
        rud_c22 = float(r22["censo2022_esgoto_fossa_rudimentar_pct"])
        ans_25 = float(r25["ans_cobertura_medica_pct"])
        sus_dep_pct = round(100.0 - ans_25, 2)
        pop25 = int(r25["pop_ibge"])
        pop26 = int(r26["pop_ibge"])
        sih_res25 = int(r25["sih_res_atend_total"])
        sih_loc25 = int(r25["sih_loc_atend_total"])
        lt5_25 = int(r25["sih_res_atend_lt5"])
        pop04_22 = int(r22["pop_0_4_censo_2022"])

        vuln_rows.append(
            {
                "cod_ibge_7": c7,
                "municipio": mun,
                "pop_2025": pop25,
                "pop_2026": pop26,
                "pop_0_4_censo2022": pop04_22,
                "censo2022_agua_rede_pct": agua_c22,
                "censo2022_deficit_agua_rede_pct": round(100.0 - agua_c22, 2),
                "censo2022_esgoto_ligado_pct": esg_c22,
                "censo2022_deficit_esgoto_ligado_pct": round(100.0 - esg_c22, 2),
                "censo2022_fossa_rudimentar_pct": rud_c22,
                "censo2022_renda_mediana_pc_brl": float(r22["censo2022_renda_mediana_pc_brl"]),
                "censo2022_alfabetizacao_15m_pct": float(r22["censo2022_alfabetizacao_15m_pct"]),
                "sinisa2024_iag0001_pct": r24["sinisa_iag0001"],
                "sinisa2024_iag2013_perdas_pct": r24["sinisa_iag2013"],
                "sinisa2024_ies0001_pct": r24["sinisa_ies0001"],
                "sinisa2024_ies0001_disponivel": "False" if r24["sinisa_ies0001"] == "" else "True",
                "sus_dependente_2025_pct": sus_dep_pct,
                "sih_res_2025": sih_res25,
                "sih_loc_2025": sih_loc25,
                "razao_loc_sobre_res_2025": round(sih_loc25 / sih_res25, 3),
                "taxa_bruta_res_100k_2025": float(r25["taxa_bruta_100k"]),
                "taxa_sus_dep_100k_2025": float(r25["taxa_bruta_sus_dep_100k"]),
                "taxa_lt5_100k_censo2022_2025": round(100_000.0 * lt5_25 / pop04_22, 2),
                "sih_rd_res_cmpt_2026_9m_parcial": int(r26["sih_rd_res_cmpt_a00_a09"]),
                "inmet_estacao_propria": "True" if r25["estacao_inmet"] in ("A201", "A202") else "False",
                "cobertura_media_7vars_2017_2026_pct": cob_10y,
            }
        )
    write_csv(PROCESSED / "kw08_3_territorial_vulnerability_matrix.csv", list(vuln_rows[0].keys()), vuln_rows)

    def _minmax(vals: list[float]) -> list[float]:
        lo, hi = min(vals), max(vals)
        if hi == lo:
            return [0.0 for _ in vals]
        return [(v - lo) / (hi - lo) for v in vals]

    # Normalizacao transparente min-max [0, 1]
    def_ag = _minmax([x["censo2022_deficit_agua_rede_pct"] for x in vuln_rows])
    def_es = _minmax([x["censo2022_deficit_esgoto_ligado_pct"] for x in vuln_rows])
    rud_es = _minmax([x["censo2022_fossa_rudimentar_pct"] for x in vuln_rows])

    t_sus = _minmax([x["taxa_sus_dep_100k_2025"] for x in vuln_rows])
    t_lt5 = _minmax([x["taxa_lt5_100k_censo2022_2025"] for x in vuln_rows])

    v_pop = _minmax([float(x["pop_2025"]) for x in vuln_rows])
    v_aih = _minmax([float(x["sih_res_2025"]) for x in vuln_rows])

    gap_m = _minmax([100.0 - x["cobertura_media_7vars_2017_2026_pct"] for x in vuln_rows])
    no_inmet = [0.0 if x["inmet_estacao_propria"] == "True" else 1.0 for x in vuln_rows]
    no_ies = [0.0 if x["sinisa2024_ies0001_disponivel"] == "True" else 1.0 for x in vuln_rows]
    no_hosp = [1.0 if x["sih_loc_2025"] == 0 else 0.0 for x in vuln_rows]

    scen_rows: list[dict[str, Any]] = []
    for i, x in enumerate(vuln_rows):
        sc_a = (def_ag[i] + def_es[i] + rud_es[i]) / 3.0
        sc_a_sens = 0.2 * def_ag[i] + 0.4 * def_es[i] + 0.4 * rud_es[i]
        sc_b = 0.5 * t_sus[i] + 0.5 * t_lt5[i]
        sc_c = 0.5 * v_pop[i] + 0.5 * v_aih[i]
        sc_d = (gap_m[i] + no_inmet[i] + 0.5 * (no_ies[i] + no_hosp[i])) / 3.0
        scen_rows.append(
            {
                "cod_ibge_7": x["cod_ibge_7"],
                "municipio": x["municipio"],
                "cenario_A_deficit_sanitario_censo22": round(sc_a, 4),
                "cenario_A_sensibilidade_pesos_20_40_40": round(sc_a_sens, 4),
                "cenario_B_carga_relativa_aih_2025": round(sc_b, 4),
                "cenario_C_volume_absoluto_demanda_2025": round(sc_c, 4),
                "cenario_D_lacuna_dados_e_servicos": round(sc_d, 4),
            }
        )

    # Adicionar ranks descritivos por cenario explicitando divergencia entre cenarios
    for col, rcol in [
        ("cenario_A_deficit_sanitario_censo22", "pos_cenario_A"),
        ("cenario_A_sensibilidade_pesos_20_40_40", "pos_cenario_A_sens"),
        ("cenario_B_carga_relativa_aih_2025", "pos_cenario_B"),
        ("cenario_C_volume_absoluto_demanda_2025", "pos_cenario_C"),
        ("cenario_D_lacuna_dados_e_servicos", "pos_cenario_D"),
    ]:
        order = sorted(range(len(scen_rows)), key=lambda j: -scen_rows[j][col])
        for rk, j in enumerate(order, 1):
            scen_rows[j][rcol] = rk

    for r in scen_rows:
        r["nota_limites"] = (
            "Normalizacao min-max dependente da amplitude dos 8 municipios; posicoes variam conforme o criterio "
            "(ex: Barcarena lidera deficit sanitario Censo 2022, Sta Izabel/Castanhal lideram taxa relativa, "
            "Belem lidera escala absoluta e Benevides/Sta Barbara lideram lacunas estruturais)."
        )

    write_csv(PROCESSED / "kw08_3_prioritization_scenarios.csv", list(scen_rows[0].keys()), scen_rows)
    return {"vulnerability": vuln_rows, "scenarios": scen_rows}


def _load_inmet_a201_2026_monthly() -> dict[str, dict[str, Any]]:
    p = ROOT / "data/kw-08/raw/inmet/inmet_A201_2026.csv"
    if not p.is_file():
        return {}
    by_ym: dict[str, dict[str, float]] = defaultdict(lambda: {"total": 0, "valid": 0, "mm": 0.0})
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hdr_idx = next(i for i, ln in enumerate(lines[:15]) if ln.startswith("Data;Hora UTC"))
    for ln in lines[hdr_idx + 1 :]:
        if not ln.strip():
            continue
        parts = ln.split(";")
        ym = parts[0].strip()[:4] + "-" + parts[0].strip()[5:7]
        by_ym[ym]["total"] += 1
        pv = parts[2].strip().replace(",", ".") if len(parts) > 2 else ""
        if pv and pv not in ("-9999", "-9999.0"):
            try:
                val = float(pv)
                if val >= 0:
                    by_ym[ym]["valid"] += 1
                    by_ym[ym]["mm"] += val
            except ValueError:
                pass
    return {
        ym: {"mm": round(d["mm"], 1), "ok": (d["valid"] / d["total"] >= 0.8) if d["total"] else False}
        for ym, d in by_ym.items()
    }


def bloco4_explanatory_count_models() -> dict[str, Any]:
    """Bloco 4: Avaliacao de modelos explicativos de contagem em Belem (Poisson-HAC, NB2-HAC, NB2-Dinamico)."""
    bm = list(csv.DictReader((ROOT / "data/kw-05/processed/belem_monthly_modeling_series.csv").open("r", encoding="utf-8")))
    panel = list(csv.DictReader((PROCESSED / "iara_panel_v2_rmb_2017_2026.csv").open("r", encoding="utf-8")))
    pop_belem = {
        int(r["ano"]): int(r["pop_ibge"])
        for r in panel
        if r["cod_ibge_7"] == "1501402" and r["pop_ibge"] != ""
    }
    # Referencia Censo 2022 apenas para analise de sensibilidade em 2023 (sem imputar painel)
    censo22_bel = pop_belem[2022]

    n = len(bm)
    y = np.array([float(r["sih_res_atend_a00_a09"]) for r in bm])
    t_idx = np.array([float(r["t_idx"]) for r in bm])
    pos22 = np.array([1.0 if r["is_pos_2022_nivel"] == "True" else 0.0 for r in bm])
    mes = np.array([int(r["mes"]) for r in bm])
    yrs = np.array([int(r["ano"]) for r in bm])
    sin1 = np.sin(2.0 * np.pi * mes / 12.0)
    cos1 = np.cos(2.0 * np.pi * mes / 12.0)
    sin2 = np.sin(4.0 * np.pi * mes / 12.0)
    cos2 = np.cos(4.0 * np.pi * mes / 12.0)

    offsets_sens23 = np.array([math.log((pop_belem.get(int(yr), censo22_bel)) / 100_000.0) for yr in yrs])

    inmet26 = _load_inmet_a201_2026_monthly()
    p58 = np.array([float(r["inmet_precip_total_mm"]) if (r["clima_disponivel"] == "True" and r["inmet_precip_total_mm"] != "") else np.nan for r in bm])
    p64 = p58.copy()
    for i, r in enumerate(bm):
        ym = r["ano_mes"]
        if np.isnan(p64[i]) and ym in inmet26 and inmet26[ym]["ok"]:
            p64[i] = float(inmet26[ym]["mm"])

    y_lag1 = np.full(n, np.nan)
    y_lag1[1:] = np.log(y[:-1])

    diag_rows: list[dict[str, Any]] = []
    for label, p_arr in [("KW05_58m_2021_2025", p58), ("KW08_64m_2021_2026_06", p64)]:
        for spec_name, include_lag_y, drop_2023 in [
            ("Base_com_sens2023", False, False),
            ("Dinamico_logY_t_menos_1", True, False),
            ("Sensibilidade_sem_2023_IBGE_oficial_apenas", True, True),
        ]:
            raw_pvals_hac: list[float] = []
            temp_recs: list[dict[str, Any]] = []
            for lag in (0, 1, 2, 3):
                p_l = np.full(n, np.nan)
                if lag == 0:
                    p_l[:] = p_arr
                else:
                    p_l[lag:] = p_arr[:-lag]
                mask = ~np.isnan(p_l)
                if include_lag_y:
                    mask = mask & (~np.isnan(y_lag1))
                if drop_2023:
                    mask = mask & (yrs != 2023)

                yk = y[mask]
                offk = offsets_sens23[mask]
                cols = [np.ones(len(yk)), t_idx[mask], pos22[mask], sin1[mask], cos1[mask], sin2[mask], cos2[mask], p_l[mask] / 100.0]
                if include_lag_y:
                    cols.append(y_lag1[mask])
                X = np.column_stack(cols)
                p_idx = 7  # indice do termo precipitacao/100

                # 1. Poisson GLM naive vs HAC
                pois_naive = sm.GLM(yk, X, family=sm.families.Poisson(), offset=offk).fit()
                disp = float(pois_naive.pearson_chi2 / pois_naive.df_resid)
                pois_hac = sm.GLM(yk, X, family=sm.families.Poisson(), offset=offk).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
                b_p = float(pois_hac.params[p_idx])
                ci_p = pois_hac.conf_int()[p_idx]
                p_p = float(pois_hac.pvalues[p_idx])
                lb_p = float(acorr_ljungbox(pois_naive.resid_pearson, lags=[6], return_df=True)["lb_pvalue"].iloc[0])

                # 2. Estimar alpha (NB2) via MLE e ajustar GLM NB2 com HAC(maxlags=3)
                try:
                    nb_mle = sm.NegativeBinomial(yk, X, offset=offk).fit(disp=False, maxiter=200)
                    alpha_est = float(np.clip(nb_mle.params[-1], 1e-4, 5.0))
                except Exception:
                    # Fallback metodo dos momentos sobre residuos Poisson
                    mu_h = pois_naive.mu
                    alpha_est = float(max(1e-4, np.mean(((yk - mu_h) ** 2 - mu_h) / np.maximum(mu_h ** 2, 1.0))))
                nb_glm = sm.GLM(yk, X, family=sm.families.NegativeBinomial(alpha=alpha_est), offset=offk).fit(
                    cov_type="HAC", cov_kwds={"maxlags": 3}
                )
                b_nb = float(nb_glm.params[p_idx])
                ci_nb = nb_glm.conf_int()[p_idx]
                p_nb = float(nb_glm.pvalues[p_idx])
                lb_nb = float(acorr_ljungbox(nb_glm.resid_pearson, lags=[6], return_df=True)["lb_pvalue"].iloc[0])

                raw_pvals_hac.append(p_nb)
                temp_recs.append(
                    {
                        "serie_clima": label,
                        "especificacao": spec_name,
                        "lag_meses": lag,
                        "n_obs": int(len(yk)),
                        "poisson_dispersao_pearson": round(disp, 3),
                        "poisson_hac_irr_100mm": round(math.exp(b_p), 4),
                        "poisson_hac_ci95": f"[{round(math.exp(float(ci_p[0])), 4)}, {round(math.exp(float(ci_p[1])), 4)}]",
                        "poisson_hac_p": round(p_p, 4),
                        "poisson_resid_lb6_p": round(lb_p, 5),
                        "nb2_alpha": round(alpha_est, 4),
                        "nb2_aic": round(float(nb_glm.aic), 2),
                        "nb2_hac_irr_100mm": round(math.exp(b_nb), 4),
                        "nb2_hac_ci95": f"[{round(math.exp(float(ci_nb[0])), 4)}, {round(math.exp(float(ci_nb[1])), 4)}]",
                        "nb2_hac_p": round(p_nb, 4),
                        "nb2_hac_p_holm_4lags": 0.0,
                        "nb2_resid_lb6_p": round(lb_nb, 5),
                    }
                )
            holm_nb = _holm_adjust(raw_pvals_hac)
            for idx_r, r in enumerate(temp_recs):
                r["nb2_hac_p_holm_4lags"] = holm_nb[idx_r]
            diag_rows.extend(temp_recs)

    write_csv(PROCESSED / "kw08_3_explanatory_modeling_diagnostics.csv", list(diag_rows[0].keys()), diag_rows)
    return {
        "belem_models_count": len(diag_rows),
        "poisson_dispersion_base_58m_lag0": next(r["poisson_dispersao_pearson"] for r in diag_rows if r["serie_clima"] == "KW05_58m_2021_2025" and r["especificacao"] == "Base_com_sens2023" and r["lag_meses"] == 0),
        "base_58m_lags": [r for r in diag_rows if r["serie_clima"] == "KW05_58m_2021_2025" and r["especificacao"] == "Base_com_sens2023"],
        "dinamico_58m_lags": [r for r in diag_rows if r["serie_clima"] == "KW05_58m_2021_2025" and r["especificacao"] == "Dinamico_logY_t_menos_1"],
        "sem2023_58m_lags": [r for r in diag_rows if r["serie_clima"] == "KW05_58m_2021_2025" and r["especificacao"] == "Sensibilidade_sem_2023_IBGE_oficial_apenas"],
        "base_64m_lags": [r for r in diag_rows if r["serie_clima"] == "KW08_64m_2021_2026_06" and r["especificacao"] == "Base_com_sens2023"],
        "dinamico_64m_lags": [r for r in diag_rows if r["serie_clima"] == "KW08_64m_2021_2026_06" and r["especificacao"] == "Dinamico_logY_t_menos_1"],
        "cross_sectional_n8_policy": "Nao ajustado: n=8 (ou n=5 em IES0001) e potencia insuficiente impedem regressao multivariada municipal confiavel.",
    }


def _svg_head(w: int, h: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'  <rect width="{w}" height="{h}" fill="#ffffff" />',
        '  <style>',
        '    text { font-family: Arial, Helvetica, sans-serif; fill: #1f2933; }',
        '    .title { font-size: 15.5px; font-weight: bold; }',
        '    .sub { font-size: 11px; fill: #52606d; }',
        '    .pt { font-size: 12px; font-weight: bold; fill: #102a43; }',
        '    .ax { font-size: 10px; fill: #334e68; }',
        '    .lbl { font-size: 9.5px; }',
        '    .foot { font-size: 9.5px; fill: #627d98; }',
        '  </style>',
        f'  <text x="24" y="25" class="title">{html.escape(title)}</text>',
        f'  <text x="24" y="42" class="sub">{html.escape(subtitle)}</text>',
    ]


def render_svgs(epi: dict[str, Any], terr: dict[str, Any], mod: dict[str, Any]) -> None:
    # Fig 09: Perfil CID-10 A00-A09 + Faixa Etaria (2025 completo vs 2026* parcial)
    lines = _svg_head(
        960,
        440,
        "Fig. 9 — Perfil Epidemiologico das AIHs CID-10 A00-A09 na RMB (2025 vs 2026* parcial 9m)",
        "Unidade: AIHs de residencia (nao pessoas/incidencia); A09 inespecifica concentra >94% dos registros.",
    )
    cids = epi["cid_rows"]
    c25 = {r["categoria_cid10"]: r for r in cids if r["periodo_competencia"] == "2025_CMPT_12M"}
    c26 = {r["categoria_cid10"]: r for r in cids if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL"}
    cats = sorted(set(c25.keys()) | set(c26.keys()), key=lambda k: -(c25.get(k, {}).get("n_aihs", 0)))

    lines.append('  <text x="120" y="68" class="pt">A. Participacao das categorias CID-10 (A00-A09)</text>')
    ax0, ax1, ay0, ay1 = 120, 470, 85, 345
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for pct in (0, 25, 50, 75, 100):
        tx = ax0 + pct / 105.0 * (ax1 - ax0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{ay0}" x2="{tx:.1f}" y2="{ay1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{ay1+14}" text-anchor="middle" class="ax">{pct}%</text>')
    band = (ay1 - ay0) / max(1, len(cats))
    for i, cat in enumerate(cats):
        ym = ay0 + (i + 0.5) * band
        p25 = c25.get(cat, {}).get("pct_aihs", 0.0)
        p26 = c26.get(cat, {}).get("pct_aihs", 0.0)
        n25 = c25.get(cat, {}).get("n_aihs", 0)
        n26 = c26.get(cat, {}).get("n_aihs", 0)
        lines.append(f'  <text x="{ax0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{cat}</text>')
        w25 = p25 / 105.0 * (ax1 - ax0)
        w26 = p26 / 105.0 * (ax1 - ax0)
        lines.append(f'  <rect x="{ax0}" y="{ym-9:.1f}" width="{max(1.0, w25):.1f}" height="7.5" fill="#1f4e78" />')
        lines.append(f'  <rect x="{ax0}" y="{ym+1:.1f}" width="{max(1.0, w26):.1f}" height="7.5" fill="#dd6b20" />')
        lines.append(f'  <text x="{ax0 + max(w25, w26) + 5:.1f}" y="{ym+3:.1f}" class="lbl">{p25:.1f}% ({n25}) | {p26:.1f}% ({n26})</text>')

    # Painel B: Distribuicao etaria e indicadores clinicos
    freq_rows = list(csv.DictReader((PROCESSED / "kw08_3_sih_epi_characterization.csv").open("r", encoding="utf-8")))
    ages = ["<1 ano", "1-4 anos", "5-14 anos", "15-59 anos", "60+ anos"]
    a25 = {r["codigo_bruto"]: float(r["pct_no_periodo"]) for r in freq_rows if r["periodo_competencia"] == "2025_CMPT_12M" and r["dimensao"] == "faixa_etaria"}
    a26 = {r["codigo_bruto"]: float(r["pct_no_periodo"]) for r in freq_rows if r["periodo_competencia"] == "2026_CMPT_9M_PARCIAL" and r["dimensao"] == "faixa_etaria"}
    lines.append('  <text x="580" y="68" class="pt">B. Faixa etaria das AIHs A00-A09 (% no periodo)</text>')
    bx0, bx1, by0, by1 = 580, 935, 85, 345
    lines.append(f'  <rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for pct in (0, 20, 40, 60):
        tx = bx0 + pct / 60.0 * (bx1 - bx0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by0}" x2="{tx:.1f}" y2="{by1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{by1+14}" text-anchor="middle" class="ax">{pct}%</text>')
    band_b = (by1 - by0) / len(ages)
    for i, ag in enumerate(ages):
        ym = by0 + (i + 0.5) * band_b
        v25 = a25.get(ag, 0.0)
        v26 = a26.get(ag, 0.0)
        w25 = v25 / 60.0 * (bx1 - bx0)
        w26 = v26 / 60.0 * (bx1 - bx0)
        lines.append(f'  <text x="{bx0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(ag)}</text>')
        lines.append(f'  <rect x="{bx0}" y="{ym-10:.1f}" width="{w25:.1f}" height="8.5" fill="#1f4e78" />')
        lines.append(f'  <rect x="{bx0}" y="{ym+1:.1f}" width="{w26:.1f}" height="8.5" fill="#dd6b20" />')
        lines.append(f'  <text x="{bx0 + max(w25, w26) + 5:.1f}" y="{ym+3:.1f}" class="lbl">{v25:.1f}% / {v26:.1f}%</text>')

    lines.append('  <rect x="120" y="382" width="12" height="8" fill="#1f4e78" /><text x="136" y="390" class="lbl">2025 (12 competencias RDPA2501..2512)</text>')
    lines.append('  <rect x="420" y="382" width="12" height="8" fill="#dd6b20" /><text x="436" y="390" class="lbl">2026* parcial (9 competencias RDPA2601..2609)</text>')
    lines.append('  <text x="24" y="424" class="foot">Fonte: Microdados SIH-RD DATASUS UF PA. A09 e clinicamente inespecifica; nao presumir transmissao hidrica automatica.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig09_sih_epi_profile_cid10_age_sex.svg", lines)

    # Fig 10: Cenarios Alternativos de Priorizacao Territorial (sem ranking unico)
    scen = terr["scenarios"]
    lines = _svg_head(
        960,
        450,
        "Fig. 10 — Cenarios Alternativos de Priorizacao Territorial na RMB (Indices 0 a 1 por Criterio)",
        "Demonstra como a ordem de prioridade muda conforme o eixo: deficit sanitario (A), carga relativa (B), escala absoluta (C) ou lacunas (D).",
    )
    x0, x1, y0, y1 = 155, 930, 80, 355
    lines.append(f'  <rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#f8fafc" stroke="#cbd2d9" />')
    for tv in (0.0, 0.25, 0.50, 0.75, 1.0):
        tx = x0 + tv * (x1 - x0)
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y1}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{tx:.1f}" y="{y1+14}" text-anchor="middle" class="ax">{tv:.2f}</text>')
    band = (y1 - y0) / 8.0
    cols_sc = [
        ("cenario_A_deficit_sanitario_censo22", "#1b9e77", -12),
        ("cenario_B_carga_relativa_aih_2025", "#d95f02", -5),
        ("cenario_C_volume_absoluto_demanda_2025", "#1f4e78", 2),
        ("cenario_D_lacuna_dados_e_servicos", "#7570b3", 9),
    ]
    for i, r in enumerate(scen):
        ym = y0 + (i + 0.5) * band
        lines.append(f'  <text x="{x0-6}" y="{ym+3:.1f}" text-anchor="end" class="lbl">{html.escape(r["municipio"])}</text>')
        for col, color, dy in cols_sc:
            w = max(2.0, float(r[col]) * (x1 - x0))
            lines.append(f'  <rect x="{x0}" y="{ym+dy:.1f}" width="{w:.1f}" height="6" fill="{color}" />')

    lines.append('  <rect x="155" y="388" width="10" height="7" fill="#1b9e77" /><text x="169" y="395" class="lbl">Cenario A: Deficit Sanitario (Censo 2022)</text>')
    lines.append('  <rect x="430" y="388" width="10" height="7" fill="#d95f02" /><text x="444" y="395" class="lbl">Cenario B: Carga Relativa AIH (2025)</text>')
    lines.append('  <rect x="680" y="388" width="10" height="7" fill="#1f4e78" /><text x="694" y="395" class="lbl">Cenario C: Demanda Absoluta (2025)</text>')
    lines.append('  <rect x="155" y="405" width="10" height="7" fill="#7570b3" /><text x="169" y="412" class="lbl">Cenario D: Lacunas de Dados e Servicos</text>')
    lines.append('  <text x="24" y="438" class="foot">Observacao: Nao ha ranking unico universal; pesos e normalizacao min-max estao documentados em kw08_3_prioritization_scenarios.csv.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig10_territorial_prioritization_scenarios.svg", lines)

    # Fig 11: Modelos Explicativos de Contagem em Belem (IRR por +100mm, Lags 0..3)
    base_l = mod["base_58m_lags"]
    dyn_l = mod["dinamico_58m_lags"]
    lines = _svg_head(
        960,
        440,
        "Fig. 11 — Modelos Explicativos de Contagem em Belem (IRR por +100mm, Lags 0 a 3 meses, n=58m)",
        f"Compara Poisson-HAC (dispersao={mod['poisson_dispersion_base_58m_lag0']}) vs NB2-HAC vs NB2 Dinamico (+ log AIH t-1) com offset populacional.",
    )
    ax0, ax1, ay0, ay1 = 75, 920, 80, 355
    lines.append(f'  <rect x="{ax0}" y="{ay0}" width="{ax1-ax0}" height="{ay1-ay0}" fill="#f8fafc" stroke="#cbd2d9" />')
    imin, imax = 0.72, 1.32
    y_null = ay1 - (1.0 - imin) / (imax - imin) * (ay1 - ay0)
    lines.append(f'  <line x1="{ax0}" y1="{y_null:.1f}" x2="{ax1}" y2="{y_null:.1f}" stroke="#c53030" stroke-width="1.5" stroke-dasharray="4,3" />')
    for tv in (0.80, 0.90, 1.00, 1.10, 1.20, 1.30):
        yy = ay1 - (tv - imin) / (imax - imin) * (ay1 - ay0)
        lines.append(f'  <line x1="{ax0}" y1="{yy:.1f}" x2="{ax1}" y2="{yy:.1f}" stroke="#e4e7eb" />')
        lines.append(f'  <text x="{ax0-6}" y="{yy+3:.1f}" text-anchor="end" class="ax">{tv:.2f}</text>')

    band = (ax1 - ax0) / 4.0
    for i in range(4):
        cx = ax0 + (i + 0.5) * band
        b = base_l[i]
        d = dyn_l[i]
        lines.append(f'  <text x="{cx:.1f}" y="{ay1+15}" text-anchor="middle" class="ax">Lag {i} (LB6 p_dyn={d["nb2_resid_lb6_p"]:.3f})</text>')
        for irr_v, ci_s, dx, col in (
            (b["poisson_hac_irr_100mm"], b["poisson_hac_ci95"], -28, "#d97706"),
            (b["nb2_hac_irr_100mm"], b["nb2_hac_ci95"], 0, "#1f4e78"),
            (d["nb2_hac_irr_100mm"], d["nb2_hac_ci95"], 28, "#1b9e77"),
        ):
            lo, hi = [float(z) for z in ci_s.strip("[]").split(",")]
            yv = ay1 - (max(min(irr_v, imax), imin) - imin) / (imax - imin) * (ay1 - ay0)
            ylo = ay1 - (max(min(lo, imax), imin) - imin) / (imax - imin) * (ay1 - ay0)
            yhi = ay1 - (max(min(hi, imax), imin) - imin) / (imax - imin) * (ay1 - ay0)
            lines.append(f'  <line x1="{cx+dx:.1f}" y1="{ylo:.1f}" x2="{cx+dx:.1f}" y2="{yhi:.1f}" stroke="{col}" stroke-width="2" />')
            lines.append(f'  <circle cx="{cx+dx:.1f}" cy="{yv:.1f}" r="4.5" fill="{col}" />')

    lines.append('  <circle cx="85" cy="392" r="4" fill="#d97706" /><text x="95" y="396" class="lbl">Poisson + HAC (superdisperso)</text>')
    lines.append('  <circle cx="320" cy="392" r="4" fill="#1f4e78" /><text x="330" y="396" class="lbl">Binomial Negativa (NB2) + HAC</text>')
    lines.append('  <circle cx="570" cy="392" r="4" fill="#1b9e77" /><text x="580" y="396" class="lbl">NB2 Dinamico (+ log AIH t-1) + HAC</text>')
    lines.append('  <text x="24" y="426" class="foot">Linha tracejada em IRR = 1,00 (efeito nulo). Modelo explicativo exclusivo para Belem; nao se trata de modelo preditivo.</text>')
    lines.append("</svg>")
    write_svg(FIG_DIR / "fig11_explanatory_count_models_belem.svg", lines)


def main() -> None:
    print("== KW-08.3: Estrategia Analitica e Modelagem Explicativa ==", flush=True)
    b1 = bloco1_review_kw08_2()
    print(f"  Bloco 1 OK: separated={b1['separated_counts']}", flush=True)

    b2 = bloco2_sih_epi_characterization()
    print(f"  Bloco 2 OK: 2025_res={b2['period_summaries']['2025_CMPT_12M']['n_aihs_res_rmb']}, 2026_res={b2['period_summaries']['2026_CMPT_9M_PARCIAL']['n_aihs_res_rmb']}", flush=True)

    b3 = bloco3_territorial_prioritization()
    print(f"  Bloco 3 OK: vulnerability=8, scenarios=8", flush=True)

    b4 = bloco4_explanatory_count_models()
    print(f"  Bloco 4 OK: models={b4['belem_models_count']}, pois_disp={b4['poisson_dispersion_base_58m_lag0']}", flush=True)

    render_svgs(b2, b3, b4)
    print("  SVGs fig09..fig11 gerados e validados.", flush=True)

    summary = {
        "mission": "KW-08.3",
        "generated_at": now_iso(),
        "bloco1_review_kw08_2": b1,
        "bloco2_epi_characterization": b2["period_summaries"],
        "bloco3_territorial_scenarios": b3["scenarios"],
        "bloco4_explanatory_modeling": b4,
    }
    (PROCESSED / "kw08_3_strategy_summary.json").write_bytes(
        (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print("KW08_3_DONE", flush=True)


if __name__ == "__main__":
    main()
