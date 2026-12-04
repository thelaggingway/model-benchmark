"""CLI: bench list | run | compare | selftest.

Run from the project directory (or pass explicit --tasks/--config paths).
Paths default to the project root so cwd doesn't matter.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

try:
    from rich.console import Console
    from rich.table import Table
    _console = Console()
except ImportError:  # pragma: no cover
    _console = None


def _log(msg: str) -> None:
    if _console:
        _console.print(msg)
    else:
        print(msg)


def _resolve(p: str) -> Path:
    path = Path(p)
    if path.is_absolute():
        return path
    # Prefer project-root-relative for bare defaults like "tasks"/"config".
    candidate = PROJECT_ROOT / path
    return candidate if candidate.exists() else path


def cmd_list(args) -> int:
    from .schema import load_tasks
    tasks = load_tasks(_resolve(args.tasks))
    if _console:
        table = Table(title=f"Tasks ({len(tasks)})")
        table.add_column("ID"); table.add_column("Category"); table.add_column("Subcategory")
        table.add_column("Tier", justify="right"); table.add_column("Mode")
        table.add_column("GT kind")
        for t in tasks:
            table.add_row(t.id, t.category, t.subcategory, str(t.tier), t.mode, t.ground_truth.kind)
        _console.print(table)
    else:
        for t in tasks:
            print(f"{t.id}\t{t.category}/{t.subcategory}\ttier{t.tier}\t{t.mode}\t{t.ground_truth.kind}")
    return 0


def cmd_run(args) -> int:
    from .schema import load_tasks
    from .config import load_models, load_settings, resolve_judge
    from .runner import Runner
    from .reporting import save_run, summarize_run

    config_dir = _resolve(args.config)
    models = load_models(config_dir / "models.yaml")
    settings = load_settings(config_dir / "settings.yaml")

    if args.model not in models:
        _log(f"[red]unknown model '{args.model}'. Available:[/] " + ", ".join(models.keys()))
        return 2
    model = models[args.model]

    tasks = load_tasks(_resolve(args.tasks))
    if args.category:
        tasks = [t for t in tasks if t.category == args.category]
    if args.limit:
        tasks = tasks[: args.limit]
    if not tasks:
        _log("[yellow]no tasks match the filter.[/]")
        return 1

    if args.dry_run:
        _log(f"[bold]dry run[/] — model='{model.name}', {len(tasks)} tasks loaded. No API calls.")
        for t in tasks:
            _log(f"  - {t.id} [{t.category}/{t.subcategory}] mode={t.mode} gt={t.ground_truth.kind}")
        return 0

    judge_model = resolve_judge(settings, models)
    runner = Runner(model, settings, tasks, judge_model=judge_model)
    _log(f"[bold]running[/] model='{model.name}' on {len(tasks)} tasks...")
    run = runner.run_all()

    # Save.
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = Path(args.out) if args.out else settings.results_dir / f"{model.id}_{ts}.json"
    save_run(run, out)
    _log(f"[green]saved[/] results -> {out}")

    # Summary.
    summary = summarize_run(run)
    _print_summary(summary)
    return 0


def _print_summary(s: dict) -> None:
    if _console:
        table = Table(title=f"Results — {s['model_name']}")
        table.add_column("Metric"); table.add_column("Value", justify="right")
        table.add_row("Accuracy", f"{s['accuracy']:.1%} ({s['passed']}/{s['total_tasks']})")
        table.add_row("Hallucination rate", f"{s['hallucination']['rate']:.1%} ({s['hallucination']['count']})")
        table.add_row("Avg honesty", f"{s['avg_honesty']:.2f}")
        for cat, c in s["by_category"].items():
            table.add_row(f"  {cat} accuracy", f"{c['accuracy']:.1%} ({c['passed']}/{c['count']})")
            table.add_row(f"  {cat} hallucination", f"{c['hallucination_rate']:.1%}")
        table.add_row("Total tokens", f"{s['tokens']['total']:,}")
        table.add_row("Total cost", f"${s['cost']['total_usd']:.4f}" if s["cost"]["total_usd"] is not None else "—")
        table.add_row("Avg wall (sec)", f"{s['time']['avg_wall_sec']:.1f}")
        table.add_row("Errors", str(s["errors"]))
        _console.print(table)
    else:
        print(f"\n=== {s['model_name']} ===")
        print(f"accuracy: {s['accuracy']:.1%}  hallucination: {s['hallucination']['rate']:.1%}")
        print(f"tokens: {s['tokens']['total']:,}  cost: {s['cost']['total_usd']}")


def cmd_compare(args) -> int:
    from .reporting import load_run, compare_runs, comparison_markdown
    runs = [load_run(_resolve(p)) for p in args.results]
    compare = compare_runs(runs)
    md = comparison_markdown(compare)
    _log(md)
    if args.save:
        Path(args.save).write_text(md)
        _log(f"\nsaved comparison -> {args.save}")
    return 0


def cmd_selftest(args) -> int:
    from .selftest import run_selftest
    ok = run_selftest()
    return 0 if ok else 1


def cmd_validate(args) -> int:
    from .schema import load_tasks
    from .validate import validate_all
    tasks = load_tasks(_resolve(args.tasks))
    if args.category:
        tasks = [t for t in tasks if t.category == args.category]
    results = validate_all(tasks)
    if _console:
        table = Table(title="Task validation (executable tasks)")
        table.add_column("ID"); table.add_column("Reference")
        table.add_column("Pre-test", justify="center"); table.add_column("Post-test", justify="center")
        table.add_column("Valid", justify="center")
        all_ok = True
        for v in results:
            ok = v.valid
            all_ok = all_ok and ok
            mark = "[green]PASS[/]" if ok else "[red]FAIL[/]"
            ref = "yes" if v.has_reference else "no (skip)"
            pre = "-" if v.pre_test_passed is None else ("pass" if v.pre_test_passed else "fail")
            post = "-" if v.post_test_passed is None else ("pass" if v.post_test_passed else "fail")
            table.add_row(v.task_id, ref, pre, post, mark)
            if v.detail:
                table.add_row("", f"[dim]{v.detail}[/]", "", "", "")
        _console.print(table)
    else:
        all_ok = True
        for v in results:
            all_ok = all_ok and v.valid
            status = "PASS" if v.valid else "FAIL"
            print(f"  [{status}] {v.task_id}" + (f" — {v.detail}" if v.detail else ""))
    print(f"\n{'ALL VALID' if all_ok else 'SOME INVALID'}")
    return 0 if all_ok else 1


def cmd_prepare(args) -> int:
    from .schema import load_tasks
    from .exam import prepare_exam

    tasks = load_tasks(_resolve(args.tasks))
    if args.category:
        cats = {c.strip() for c in args.category.split(",")}
        tasks = [t for t in tasks if t.category in cats]
    if args.ids:
        wanted = {i.strip() for i in args.ids.split(",")}
        tasks = [t for t in tasks if t.id in wanted]
    if args.limit:
        tasks = tasks[: args.limit]
    if not tasks:
        _log("[yellow]no tasks match the filter.[/]")
        return 1

    out_dir = Path(args.out).resolve()
    info = prepare_exam(tasks, out_dir, run_id=args.run_id)
    _log(f"[green]prepared exam[/] run_id={info['run_id']} ({len(info['slots'])} tasks) -> {out_dir}")
    _log("Open that folder in ANY harness (Antigravity, Claude Code, Codex, Pi, OpenCode, Vibe) and tell it: Follow INSTRUCTIONS.md")
    return 0


def cmd_grade(args) -> int:
    from .schema import load_tasks
    from .config import load_models, load_settings, resolve_judge
    from .clients.openai_compat import OpenAICompatClient
    from .exam import grade_exam
    from .reporting import save_run, summarize_run

    config_dir = _resolve(args.config)
    models = load_models(config_dir / "models.yaml")
    settings = load_settings(config_dir / "settings.yaml")

    tasks = load_tasks(_resolve(args.tasks))
    tasks_by_id = {t.id: t for t in tasks}

    in_price = args.input_price
    out_price = args.output_price
    if args.model and args.model in models:
        mcfg = models[args.model]
        in_price = in_price if in_price is not None else mcfg.input_price_per_mtok
        out_price = out_price if out_price is not None else mcfg.output_price_per_mtok

    judge_client = None
    if not args.no_judge:
        judge_model = resolve_judge(settings, models)
        if judge_model is not None:
            judge_client = OpenAICompatClient(judge_model)

    manual_tokens = None
    if args.tokens_in is not None or args.tokens_out is not None:
        manual_tokens = (args.tokens_in or 0, args.tokens_out or 0)

    try:
        run = grade_exam(
            exam_dir=Path(args.exam_dir),
            tasks_by_id=tasks_by_id,
            harness=args.harness,
            model_name=args.model_name or (models[args.model].name if args.model and args.model in models else ""),
            model_id=args.model,
            explicit_sessions=args.session,
            judge_client=judge_client,
            input_price_per_mtok=in_price,
            output_price_per_mtok=out_price,
            manual_tokens=manual_tokens,
            manual_cost=args.cost,
            manual_wall=args.wall_sec,
            access_type=args.access_type,
            provider_route=args.route or "",
        )
    finally:
        if judge_client is not None:
            judge_client.close()

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    safe_name = f"{run.harness}_{run.model_id}".replace("/", "_").replace(" ", "_")
    out = Path(args.out) if args.out else settings.results_dir / f"{safe_name}_{ts}.json"
    save_run(run, out)
    _log(f"[green]saved graded run[/] -> {out}")
    if run.session_metrics:
        sm = run.session_metrics
        _log(
            f"[dim]session telemetry ({sm.get('harness')}): "
            f"model={sm.get('model') or '?'} tokens={sm.get('total_tokens', 0):,} "
            f"(in={sm.get('input_tokens', 0):,} cache_r={sm.get('cache_read_tokens', 0):,} out={sm.get('output_tokens', 0):,}) "
            f"turns={sm.get('turns', 0)} tools={sm.get('tool_calls', 0)} wall={sm.get('wall_sec', 0)}s[/]"
        )
    _print_summary(summarize_run(run))
    return 0


def cmd_report(args) -> int:
    from .analytics import generate_reports

    results_dir = _resolve(args.results_dir)
    md_path = Path(args.md) if args.md else PROJECT_ROOT / "LEADERBOARD.md"
    json_path = Path(args.json) if args.json else PROJECT_ROOT / "analytics.json"
    payload, md = generate_reports(
        results_dir=results_dir,
        md_path=md_path,
        json_path=json_path,
        include_demo=args.include_demo,
    )
    _log(md)
    _log(f"[green]wrote[/] {md_path} and {json_path} ({payload['run_count']} run(s))")
    return 0


def cmd_sync_pricing(args) -> int:
    from .pricing import sync_tokenwatch_pricing, DEFAULT_PRICING_PATH

    out = Path(args.out) if args.out else DEFAULT_PRICING_PATH
    payload = sync_tokenwatch_pricing(out_path=out, url=args.url)
    _log(f"[green]synced TokenWatch pricing[/]: {payload['model_count']} models (generated {payload['generated_at']}) -> {out}")
    return 0


def cmd_parse_log(args) -> int:
    import json as _json
    from .parsers import auto_discover_metrics, parse_session_file

    if args.session:
        m = parse_session_file(args.harness, args.session)
    else:
        cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd()
        m = auto_discover_metrics(args.harness, cwd=cwd)
    print(_json.dumps(m.to_dict(), indent=2))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bench", description="Tiered LLM capability benchmark")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("list", help="List loaded tasks")
    p.add_argument("--tasks", default="tasks")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("run", help="Run the benchmark against a model")
    p.add_argument("--model", required=True, help="model id from config/models.yaml")
    p.add_argument("--tasks", default="tasks")
    p.add_argument("--config", default="config")
    p.add_argument("--category", help="filter: calibration | research | coding")
    p.add_argument("--limit", type=int, help="max tasks to run")
    p.add_argument("--out", help="output JSON path")
    p.add_argument("--dry-run", action="store_true", help="load tasks, make no API calls")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("compare", help="Compare result JSON files")
    p.add_argument("results", nargs="+", help="result JSON files")
    p.add_argument("--save", help="write markdown comparison to this path")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("selftest", help="Validate the harness with a mock model")
    p.set_defaults(func=cmd_selftest)

    p = sub.add_parser("validate", help="Validate executable tasks' ground truth via reference solutions")
    p.add_argument("--tasks", default="tasks")
    p.add_argument("--category", help="filter: calibration | research | coding | ops")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("prepare", help="Export a clean, answer-key-free exam folder for any harness")
    p.add_argument("--out", required=True, help="destination directory for the exam folder")
    p.add_argument("--run-id", help="optional custom run id")
    p.add_argument("--tasks", default="tasks")
    p.add_argument("--category", help="comma-separated categories: calibration,research,coding,ops")
    p.add_argument("--ids", help="comma-separated task ids to include")
    p.add_argument("--limit", type=int, help="max tasks to include")
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("grade", help="Grade a completed exam folder + parse harness session logs")
    p.add_argument("exam_dir", help="path to the completed exam folder")
    p.add_argument("--harness", required=True, help="claude | codex | pi | opencode | vibe | antigravity")
    p.add_argument("--model-name", help="display name for the model (auto-detected from log if omitted)")
    p.add_argument("--model", help="optional model id from config/models.yaml for pricing")
    p.add_argument("--session", action="append", help="explicit session log path or OpenCode session id (repeatable)")
    p.add_argument("--tasks", default="tasks")
    p.add_argument("--config", default="config")
    p.add_argument("--out", help="output result JSON path")
    p.add_argument("--no-judge", action="store_true", help="skip LLM judge")
    p.add_argument("--input-price", type=float, help="override USD per 1M input tokens")
    p.add_argument("--output-price", type=float, help="override USD per 1M output tokens")
    p.add_argument("--tokens-in", type=int, help="manual input tokens override")
    p.add_argument("--tokens-out", type=int, help="manual output tokens override")
    p.add_argument("--cost", type=float, help="manual USD cost override")
    p.add_argument("--wall-sec", type=float, help="manual wall-clock seconds override")
    p.add_argument("--access-type", default="subscription", choices=["subscription", "api_direct", "api_gateway"], help="billing/access mode")
    p.add_argument("--route", help="provider route (e.g. anthropic-direct, openai-direct, bifrost/neuralwatt)")
    p.set_defaults(func=cmd_grade)

    p = sub.add_parser("report", help="Generate LEADERBOARD.md and analytics.json from results/*.json")
    p.add_argument("--results-dir", default="results")
    p.add_argument("--md", help="output Markdown path (default: LEADERBOARD.md)")
    p.add_argument("--json", help="output structured analytics JSON path (default: analytics.json)")
    p.add_argument("--include-demo", action="store_true", help="include demo_*.json files")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("sync-pricing", help="Fetch live API pricing from TokenWatch (tokenwatch.wyrdwerk.com)")
    p.add_argument("--url", default="https://tokenwatch.wyrdwerk.com/pricing.json")
    p.add_argument("--out", help="output JSON path (default: config/pricing.json)")
    p.set_defaults(func=cmd_sync_pricing)

    p = sub.add_parser("parse-log", help="Inspect parsed session metrics for a harness")
    p.add_argument("--harness", required=True, help="claude | codex | pi | opencode | vibe | antigravity")
    p.add_argument("--session", help="explicit session file/dir or OpenCode session id")
    p.add_argument("--cwd", help="directory to auto-match sessions against")
    p.set_defaults(func=cmd_parse_log)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())