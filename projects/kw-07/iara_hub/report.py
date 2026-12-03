"""Gerador de painel operacional HTML 100% offline para o IARA Data Hub (KW-07)."""

from __future__ import annotations

import html
import json
import os
from pathlib import Path
from typing import Any

from .config import PipelineConfig
from .verify import verify_gold_and_guards


def build_operational_dashboard(
    cfg: PipelineConfig,
    run_manifest: dict[str, Any] | None,
    output_html: Path,
) -> Path:
    """Gera painel estático autossuficiente (sem scripts externos ou dados pessoais)."""
    summary = json.loads(cfg.path("baseline_summary").read_text(encoding="utf-8"))
    gold = verify_gold_and_guards(cfg)
    desc = summary["descriptive_and_spatial"]
    sir = summary["censo_2022_standardization_sir"]
    monthly = summary["belem_monthly_temporal_validation"]
    exp36 = monthly["temporal_validation_windows"]["expanding_36m_2023_2025"]

    run_status = str((run_manifest or {}).get("overall_status", "VERIFICADO_LOCAL"))
    run_ts = str((run_manifest or {}).get("finished_at", summary.get("generated_at", "")))
    stages = (run_manifest or {}).get("stages", [])

    sir_rows_html = []
    max_sir = max(float(r["sir_rmb_ref"]) for r in sir["municipalities"])
    for r in sir["municipalities"]:
        pct = min(100.0, 100.0 * float(r["sir_rmb_ref"]) / max(max_sir, 1.0))
        sir_rows_html.append(
            "<tr>"
            f"<td>{html.escape(str(r['municipio']))}</td>"
            f"<td class=\"num\">{int(r['obs_total'])} ({int(r['obs_lt5'])} / {int(r['obs_ge5'])})</td>"
            f"<td class=\"num\">{float(r['taxa_lt5_100k']):.1f}</td>"
            f"<td class=\"num\">{float(r['expected_cases_rmb_std']):.2f}</td>"
            f"<td class=\"num\"><strong>{float(r['sir_rmb_ref']):.3f}</strong> "
            f"<span class=\"muted\">[{float(r['sir_byar_ci95_low']):.3f}; {float(r['sir_byar_ci95_high']):.3f}]</span></td>"
            f"<td><div class=\"bar-bg\"><div class=\"bar\" style=\"width:{pct:.1f}%\"></div></div></td>"
            "</tr>"
        )

    stage_rows_html = []
    for st in stages:
        stage_rows_html.append(
            "<tr>"
            f"<td><code>{html.escape(str(st.get('stage', '')))}</code></td>"
            f"<td><span class=\"badge\">{html.escape(str(st.get('status', '')))}</span></td>"
            f"<td class=\"num\">{float(st.get('duration_seconds', 0.0)):.2f} s</td>"
            f"<td>{html.escape(str(st.get('summary', '')))}</td>"
            "</tr>"
        )
    if not stage_rows_html:
        stage_rows_html.append(
            "<tr><td colspan=\"4\" class=\"muted\">Nenhuma execucao completa anexada; painel gerado sob demanda.</td></tr>"
        )

    hash_rows_html = [
        f"<tr><td><code>{html.escape(k)}</code></td>"
        f"<td class=\"num\">{int(gold['row_counts'].get(k, 0))}</td>"
        f"<td><code>{html.escape(v)}</code></td></tr>"
        for k, v in gold["hashes_observed"].items()
    ]

    all36 = exp36["metrics_all_test_months"]
    cl36 = exp36["metrics_clima_lag1_subset"]
    models_rows = [
        ("LastValueNaive (t-1)", all36["last_value_naive_t1"]),
        ("SeasonalNB_Time (s/ clima)", all36["seasonal_nb_time"]),
        ("SeasonalNB_Time (mesmo treino clima)", cl36["seasonal_nb_time_same_train"]),
        ("SeasonalNB_ClimaLag1 (A201)", cl36["seasonal_nb_clima_lag1"]),
        ("SeasonalNaive (t-12)", all36["seasonal_naive_t12"]),
    ]
    model_rows_html = "".join(
        "<tr>"
        f"<td>{html.escape(name)}</td>"
        f"<td class=\"num\">{float(m['mae']):.3f}</td>"
        f"<td class=\"num\">{float(m['rmse']):.3f}</td>"
        f"<td class=\"num\">{float(m['smape_pct']):.2f}%</td>"
        "</tr>"
        for name, m in models_rows
    )

    doc = "\n".join(
        [
            "<!DOCTYPE html>",
            "<html lang=\"pt-BR\">",
            "<head>",
            "<meta charset=\"utf-8\">",
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
            "<title>IARA Data Hub - Painel Operacional (KW-07)</title>",
            "<style>",
            "body{font-family:system-ui,-apple-system,sans-serif;background:#f4f6f8;color:#1b2631;margin:0;padding:24px;line-height:1.5;}",
            ".wrap{max-width:1120px;margin:0 auto;}",
            "header{background:#0f3d4c;color:#fff;padding:20px 24px;border-radius:10px;margin-bottom:20px;}",
            "header h1{margin:0 0 6px;font-size:1.45rem;}",
            "header p{margin:0;opacity:.9;font-size:.92rem;}",
            ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin-bottom:20px;}",
            ".card{background:#fff;border:1px solid #d9e1e7;border-radius:8px;padding:16px;}",
            ".kpi-label{font-size:.82rem;color:#526576;text-transform:uppercase;letter-spacing:.03em;}",
            ".kpi-val{font-size:1.5rem;font-weight:700;margin-top:4px;color:#0f3d4c;}",
            "section{background:#fff;border:1px solid #d9e1e7;border-radius:8px;padding:18px 20px;margin-bottom:18px;}",
            "h2{margin:0 0 12px;font-size:1.1rem;color:#0f3d4c;border-bottom:1px solid #edf1f4;padding-bottom:6px;}",
            "table{width:100%;border-collapse:collapse;font-size:.9rem;}",
            "th,td{padding:8px 10px;border-bottom:1px solid #edf1f4;text-align:left;}",
            "th{background:#f8fafb;color:#384958;font-weight:600;}",
            ".num{text-align:right;font-variant-numeric:tabular-nums;}",
            ".muted{color:#617485;font-size:.82rem;}",
            ".badge{display:inline-block;padding:2px 8px;border-radius:999px;background:#e1f3ec;color:#0b5d41;font-size:.78rem;font-weight:600;}",
            ".bar-bg{width:120px;height:10px;background:#e9eef2;border-radius:6px;overflow:hidden;}",
            ".bar{height:100%;background:#1e6f88;}",
            ".warn{background:#fff8e6;border-left:4px solid #c98300;padding:12px 14px;border-radius:4px;font-size:.88rem;}",
            "code{background:#f1f4f6;padding:1px 5px;border-radius:4px;font-size:.85em;}",
            "</style>",
            "</head>",
            "<body>",
            "<div class=\"wrap\">",
            "<header>",
            "<h1>IARA Data Hub - Painel Operacional Local (KW-07)</h1>",
            f"<p>Status do orquestrador: <strong>{html.escape(run_status)}</strong> | Referencia: {html.escape(run_ts)} | Modo estritamente offline</p>",
            "</header>",
            "<div class=\"grid\">",
            f"<div class=\"card\"><div class=\"kpi-label\">Painel Gold (8x9 / 7x9)</div><div class=\"kpi-val\">{int(desc['panel_8x9_rows'])} / {int(desc['panel_7x9_rows'])}</div></div>",
            f"<div class=\"card\"><div class=\"kpi-label\">AIHs A00-A09 (2017-2025)</div><div class=\"kpi-val\">{int(desc['panel_8x9_sih_total']):,}</div><div class=\"muted\">{int(desc['panel_8x9_sih_lt5']):,} em &lt; 5 anos</div></div>",
            f"<div class=\"card\"><div class=\"kpi-label\">Serie Mensal Belem</div><div class=\"kpi-val\">{int(monthly['series_rows'])} meses</div><div class=\"muted\">Clima A201 OK: {int(monthly['clima_disponivel_true_2021_2025'])}/{int(monthly['consolidated_months_2021_2025'])}</div></div>",
            f"<div class=\"card\"><div class=\"kpi-label\">Guardas &amp; Determinismo</div><div class=\"kpi-val\">{'OK' if gold['ok'] else 'FALHA'}</div><div class=\"muted\">IBGE 2023 nulo; SNIS!=SINISA</div></div>",
            "</div>",
            "<section>",
            "<h2>Estagios do Pipeline Orquestrado</h2>",
            "<table><thead><tr><th>Estagio</th><th>Status</th><th class=\"num\">Duracao</th><th>Resumo</th></tr></thead>",
            f"<tbody>{''.join(stage_rows_html)}</tbody></table>",
            "</section>",
            "<section>",
            "<h2>Razao Padronizada de Internacoes / AIHs (SIR, Censo 2022)</h2>",
            "<div class=\"warn\">AIHs representam eventos administrativos de internacao SUS, nao pessoas unicas ou incidencia populacional. CID-10 A00-A09 abrange multiplas vias de transmissao (hidrica, alimentar, fecal-oral e higiene). Padronizacao direta em 12 faixas etarias vetada; causalidade ecologica proibida.</div>",
            "<table><thead><tr><th>Municipio</th><th class=\"num\">Obs (&lt;5 / &gt;=5)</th><th class=\"num\">Taxa &lt;5 (/100k)</th><th class=\"num\">Esperados</th><th class=\"num\">SIR [IC 95% Byar]</th><th>Relativo</th></tr></thead>",
            f"<tbody>{''.join(sir_rows_html)}</tbody></table>",
            "</section>",
            "<section>",
            "<h2>Validacao Temporal Belem (Expanding 36m: 2023-01..2025-12, h=1)</h2>",
            "<table><thead><tr><th>Modelo</th><th class=\"num\">MAE</th><th class=\"num\">RMSE</th><th class=\"num\">sMAPE</th></tr></thead>",
            f"<tbody>{model_rows_html}</tbody></table>",
            "</section>",
            "<section>",
            "<h2>Artefatos Gold Verificados (SHA-256)</h2>",
            "<table><thead><tr><th>Arquivo</th><th class=\"num\">Linhas</th><th>SHA-256</th></tr></thead>",
            f"<tbody>{''.join(hash_rows_html)}</tbody></table>",
            "</section>",
            "</div>",
            "</body>",
            "</html>",
        ]
    )

    output_html.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = output_html.parent / f".{output_html.name}.{os.getpid()}.tmp"
    try:
        tmp_path.write_bytes((doc + "\n").encode("utf-8"))
        os.replace(tmp_path, output_html)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
    return output_html
