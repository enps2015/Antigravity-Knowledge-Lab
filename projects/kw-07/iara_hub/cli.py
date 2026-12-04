"""Interface CLI unificada do IARA Data Hub (KW-07)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import load_config
from .query import format_table, query_baselines, query_monthly, query_panel, query_sir
from .release import DEFAULT_RELEASE_ID, build_public_release_bundle, run_sdc_gate
from .report import build_operational_dashboard
from .runner import OfflinePolicyViolation, PipelineOrchestrator
from .verify import run_preflight


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iara-hub",
        description="Orquestrador operacional, consulta e painel local do IARA Data Hub (KW-07).",
    )
    parser.add_argument("--config", type=Path, default=None, help="Caminho alternativo para pipeline.toml")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Exibe estado atual do pipeline e ultimo manifesto operacional")
    p_status.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    p_verify = sub.add_parser("verify", help="Valida manifestos, hashes SHA-256 e travas metodologicas")
    p_verify.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    p_run = sub.add_parser("run", help="Executa pipeline orquestrado ponta a ponta")
    p_run.add_argument("--stages", nargs="+", default=None, help="Subconjunto explicito de estagios")
    p_run.add_argument("--from-stage", default=None, help="Executa a partir de um estagio especifico")
    p_run.add_argument("--dry-run", action="store_true", help="Simula execucao sem escrita nem subprocessos")
    p_run.add_argument("--allow-network", action="store_true", help="Autoriza operacoes de rede (padrao offline)")
    p_run.add_argument("--rehydrate-inmet", action="store_true", help="Reidrata 18 CSVs INMET (exige --allow-network)")
    p_run.add_argument("--simulate-clean-clone", action="store_true", help="Executa em modo clone limpo simulado")
    p_run.add_argument("--skip-evals", action="store_true", help="Pula estagio de suites pytest")
    p_run.add_argument("--continue-on-error", action="store_true", help="Continua estagios seguintes apos falha")
    p_run.add_argument("--output-dir", type=Path, default=None, help="Diretorio alternativo para artefatos KW-07")
    p_run.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    p_query = sub.add_parser("query", help="Consulta paineis Gold, SIR 2022, serie mensal e baselines")
    qsub = p_query.add_subparsers(dest="query_target", required=True)

    q_panel = qsub.add_parser("panel", help="Consulta Painel Gold 8x9 ou recorte 7x9")
    q_panel.add_argument("--municipio", default=None, help="Nome parcial ou codigo IBGE de 7 digitos")
    q_panel.add_argument("--ano-inicio", type=int, default=None, help="Ano inicial (inclusive)")
    q_panel.add_argument("--ano-fim", type=int, default=None, help="Ano final (inclusive)")
    q_panel.add_argument("--recorte", choices=["8x9", "7x9"], default="8x9", help="Recorte territorial")
    q_panel.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    q_sir = qsub.add_parser("sir", help="Consulta Razao Padronizada de Internacoes / AIHs (2022)")
    q_sir.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    q_monthly = qsub.add_parser("monthly", help="Consulta serie mensal consolidada e provisoria de Belem")
    q_monthly.add_argument("--ano", type=int, default=None, help="Filtrar por ano especifico")
    q_monthly.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    q_base = qsub.add_parser("baselines", help="Consulta resumo dos baselines ecologicos e temporais")
    q_base.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    p_dash = sub.add_parser("dashboard", help="Gera painel HTML offline com dados e metricas atuais")
    p_dash.add_argument("--output", type=Path, default=None, help="Caminho de destino para o HTML")

    p_rel = sub.add_parser("build-release", help="Gera Public Release Bundle deterministico aprovado pelo Portao SDC")
    p_rel.add_argument("--release-id", default=DEFAULT_RELEASE_ID, help="Identificador da versao do release")
    p_rel.add_argument("--output-dir", type=Path, default=Path("apps/web/public/data"), help="Diretorio de destino do pacote")
    p_rel.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    p_sdc = sub.add_parser("sdc-gate", help="Executa Portao SDC em 4 barreiras sobre um diretorio candidato")
    p_sdc.add_argument("--target-dir", type=Path, required=True, help="Diretorio candidato a inspecao SDC")
    p_sdc.add_argument("--skip-contracts", action="store_true", help="Pula validacao estrita de JSON Schemas")
    p_sdc.add_argument("--json", action="store_true", help="Saida em JSON estruturado")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada CLI com códigos de saída explícitos."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(config_path=args.config)

    if args.command == "status":
        pre = run_preflight(cfg)
        man_path = cfg.path("operational_output_dir") / "latest_run_manifest.json"
        last_run = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else None
        payload = {
            "pipeline": cfg.name,
            "version": cfg.version,
            "default_offline": cfg.default_offline,
            "preflight_ok": pre["ok"],
            "inmet_mode": pre["inmet_mode"],
            "inmet_present": pre["inmet_present"],
            "gold_ok": pre["gold_verification"]["ok"],
            "latest_run_status": (last_run or {}).get("overall_status", "NAO_EXECUTADO"),
            "latest_run_finished_at": (last_run or {}).get("finished_at"),
        }
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print(f"Pipeline: {payload['pipeline']} v{payload['version']} (offline={payload['default_offline']})")
            print(f"Preflight: {'OK' if payload['preflight_ok'] else 'FALHA'} | INMET: {payload['inmet_mode']} ({payload['inmet_present']}/18)")
            print(f"Painel Gold: {'OK' if payload['gold_ok'] else 'FALHA'} | Ultima execucao: {payload['latest_run_status']}")
        return 0 if payload["preflight_ok"] else 1

    if args.command == "verify":
        pre = run_preflight(cfg)
        ok = bool(pre["ok"] and pre["gold_verification"]["ok"])
        if args.json:
            print(json.dumps(pre, indent=2, ensure_ascii=False))
        else:
            print(f"Preflight OK: {pre['ok']} | Gold & Guardas OK: {pre['gold_verification']['ok']}")
            print(f"Manifesto KW-04: {pre['kw04_manifest']['tracked_verified']}/24 tracked, INMET {pre['inmet_present']}/18")
            print(f"Manifesto KW-05: {pre['kw05_manifest']['tracked_verified']}/9 tracked")
            if not ok:
                for err in pre["gold_verification"]["errors"] + pre["kw04_manifest"]["tracked_errors"] + pre["kw05_manifest"]["tracked_errors"]:
                    print(f"ERRO: {err}", file=sys.stderr)
        return 0 if ok else 1

    if args.command == "run":
        orch = PipelineOrchestrator(cfg)
        try:
            result = orch.run(
                stages=args.stages,
                from_stage=args.from_stage,
                dry_run=args.dry_run,
                offline=not args.allow_network,
                rehydrate_inmet=args.rehydrate_inmet,
                simulate_clean_clone=args.simulate_clean_clone,
                skip_evals=args.skip_evals,
                continue_on_error=args.continue_on_error,
                output_dir=args.output_dir,
            )
        except OfflinePolicyViolation as exc:
            print(f"BLOQUEIO OFFLINE: {exc}", file=sys.stderr)
            return 2
        except ValueError as exc:
            print(f"ARGUMENTO INVALIDO: {exc}", file=sys.stderr)
            return 2

        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"STATUS_GERAL: {result['overall_status']} (offline={result['offline']})")
            print(format_table(result["stages"], ["stage", "status", "duration_seconds", "summary"]))
        return 0 if result["overall_status"] in ("PASSED", "DRY_RUN_READY") else 1

    if args.command == "query":
        if args.query_target == "panel":
            res = query_panel(cfg, args.municipio, args.ano_inicio, args.ano_fim, args.recorte)
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(format_table(res["rows"], ["municipio", "ano", "pop_ibge", "sistema_fonte", "sih_res_atend_total", "sih_res_atend_lt5", "taxa_bruta_100k"]))
                print(f"\n{res['note']}")
            return 0
        if args.query_target == "sir":
            res = query_sir(cfg)
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(format_table(res["municipalities"], ["municipio", "obs_total", "obs_lt5", "taxa_lt5_100k", "expected_cases_rmb_std", "sir_rmb_ref", "sir_byar_ci95_low", "sir_byar_ci95_high"]))
                print(f"\n{res['note']}")
            return 0
        if args.query_target == "monthly":
            res = query_monthly(cfg, args.ano)
            if args.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                print(format_table(res["rows"], ["ano_mes", "sih_res_atend_a00_a09", "clima_disponivel", "inmet_completude_pct", "inmet_precip_total_mm", "inmet_temp_media_c_limpa"]))
                print(f"\n{res['note']}")
            return 0
        if args.query_target == "baselines":
            res = query_baselines(cfg)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0

    if args.command == "dashboard":
        man_path = cfg.path("operational_output_dir") / "latest_run_manifest.json"
        last_run = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else None
        dest = args.output if args.output is not None else (cfg.path("operational_output_dir") / "operational_dashboard.html")
        if not dest.is_absolute():
            dest = (cfg.root / dest).resolve()
        out = build_operational_dashboard(cfg, last_run, dest)
        rel = out.relative_to(cfg.root) if out.is_relative_to(cfg.root) else out
        print(f"DASHBOARD_WRITTEN: {rel}")
        return 0

    if args.command == "build-release":
        out_dir = args.output_dir if args.output_dir.is_absolute() else (cfg.root / args.output_dir).resolve()
        summary = build_public_release_bundle(cfg.root, out_dir, release_id=args.release_id)
        if args.json:
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        else:
            print(f"RELEASE_APPROVED: {summary['release_id']} ({summary['total_bundle_bytes']} bytes, status={summary['sdc_gate_status']})")
        return 0

    if args.command == "sdc-gate":
        target = args.target_dir if args.target_dir.is_absolute() else (cfg.root / args.target_dir).resolve()
        report = run_sdc_gate(
            target,
            schemas_dir=cfg.root / "packages/iara-contracts/schemas",
            require_contracts=not args.skip_contracts,
        )
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(f"SDC_GATE_STATUS: {report['status']} (files={report['inspected_files_count']})")
        return 0 if report["status"] == "APPROVED" else 2

    return 2
