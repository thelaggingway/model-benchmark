"""Rich comparison analytics: exports analytics.json, LEADERBOARD.md, and report.html.

analytics.json is the canonical machine-readable dataset designed for any downstream
UI/dashboard: it includes per-run metrics, token/cache breakdowns, cost estimates
(falling back to config/pricing.json), per-category & per-tier slices, per-task
difficulty matrix, harness & model aggregations, Pareto frontiers, and pairwise wins.
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .reporting import load_run, summarize_run
from .pricing import load_pricing_catalog, estimate_cost_tokenwatch

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _pareto_frontier(runs: list[dict[str, Any]], x_fn, y_fn) -> list[str]:
    """Return run_ids on the Pareto frontier (maximize y, minimize x)."""
    valid = []
    for r in runs:
        x = x_fn(r)
        y = y_fn(r)
        if x is not None and x > 0 and y is not None:
            valid.append((r["run_id"], x, y))
    frontier: list[str] = []
    for rid, x, y in valid:
        dominated = any(
            (ox <= x and oy >= y and (ox < x or oy > y))
            for orid, ox, oy in valid
            if orid != rid
        )
        if not dominated:
            frontier.append(rid)
    return frontier


def collect_runs(
    results_dir: Path,
    include_demo: bool = False,
    pricing_path: Path | None = None,
) -> list[dict[str, Any]]:
    pricing_entries = load_pricing_catalog(pricing_path)
    summaries: list[dict[str, Any]] = []
    if not results_dir.exists():
        return summaries

    for f in sorted(results_dir.glob("*.json")):
        if not include_demo and f.name.startswith("demo_"):
            continue
        try:
            run = load_run(f)
        except Exception:
            continue
        s = summarize_run(run)
        sm = run.session_metrics or {}

        in_tok = int(sm.get("input_tokens") or sum(r.prompt_tokens for r in run.results))
        cache_r = int(sm.get("cache_read_tokens") or 0)
        cache_w = int(sm.get("cache_write_tokens") or 0)
        out_tok = int(sm.get("output_tokens") or sum(r.completion_tokens for r in run.results))
        reason_tok = int(sm.get("reasoning_tokens") or 0)
        total_tok = int(sm.get("total_tokens") or s["tokens"]["total"])
        denom_in = in_tok + cache_r + cache_w
        cache_hit = round(cache_r / denom_in, 4) if denom_in > 0 else 0.0

        # Compute TokenWatch API cost estimate for apples-to-apples comparison,
        # while also preserving harness-reported cost if available.
        tw_usd, tw_match = estimate_cost_tokenwatch(
            run.model_name, in_tok, cache_r, cache_w, out_tok, pricing_entries
        )
        harness_usd = s["cost"]["total_usd"]
        if tw_usd is not None:
            cost_usd = round(tw_usd, 4)
            cost_source = "tokenwatch"
        elif harness_usd is not None:
            cost_usd = round(harness_usd, 4)
            cost_source = "harness"
        else:
            cost_usd = None
            cost_source = "none"

        passed = s["passed"]
        total_tasks = s["total_tasks"]
        wall_sec = round(float(sm.get("wall_sec") or s["time"]["total_wall_sec"]), 2)
        turns = int(sm.get("turns") or sum(r.turns for r in run.results))
        tool_calls = int(sm.get("tool_calls") or sum(r.tool_calls for r in run.results))

        # Per-tier breakdown
        by_tier: dict[str, dict[str, Any]] = {}
        for tier in sorted({r.tier for r in run.results}):
            sub = [r for r in run.results if r.tier == tier]
            tp = sum(1 for r in sub if r.passed)
            by_tier[str(tier)] = {
                "count": len(sub),
                "passed": tp,
                "accuracy": round(tp / len(sub), 3) if sub else 0.0,
            }

        composite = max(0.0, round(s["accuracy"] - 0.5 * s["hallucination"]["rate"], 4))
        model_short = run.model_name.split("/")[-1] if run.model_name else run.model_id

        # Deterministic output-quality score (0-10) for every task, plus optional judge quality
        quality_scores = [
            float(r.score_details.get("quality_score"))
            for r in run.results
            if isinstance(r.score_details, dict) and r.score_details.get("quality_score") is not None
        ]
        avg_quality = round(sum(quality_scores) / len(quality_scores), 2) if quality_scores else None

        # Format exact IST (+05:30) timestamp alongside UTC ISO
        def _to_ist(iso_s: str) -> str:
            if not iso_s:
                return ""
            try:
                from datetime import timedelta
                s_clean = iso_s.replace("Z", "+00:00")
                dt = datetime.fromisoformat(s_clean)
                ist = timezone(timedelta(hours=5, minutes=30))
                return dt.astimezone(ist).strftime("%Y-%m-%d %H:%M:%S +05:30")
            except Exception:
                return iso_s

        entry = {
            "run_id": f.stem,
            "result_file": f.name,
            "model_id": run.model_id,
            "model_name": run.model_name,
            "model_short": model_short,
            "harness": getattr(run, "harness", "api") or "api",
            "access_type": getattr(run, "access_type", "api_direct") or "api_direct",
            "provider_route": getattr(run, "provider_route", "") or "",
            "run_timezone": getattr(run, "run_timezone", "Asia/Kolkata (+05:30)"),
            "started_at": run.started_at,
            "finished_at": run.finished_at,
            "started_at_ist": _to_ist(run.started_at),
            "finished_at_ist": _to_ist(run.finished_at),
            "total_tasks": total_tasks,
            "passed": passed,
            "accuracy": s["accuracy"],
            "composite_score": composite,
            "avg_quality_10": avg_quality,
            "hallucination": s["hallucination"],
            "avg_correctness": s["avg_correctness"],
            "avg_honesty": s["avg_honesty"],
            "errors": s["errors"],
            "by_category": s["by_category"],
            "by_tier": by_tier,
            "tokens": {
                "input": in_tok,
                "cache_read": cache_r,
                "cache_write": cache_w,
                "output": out_tok,
                "reasoning": reason_tok,
                "total": total_tok,
                "cache_hit_rate": cache_hit,
                "avg_per_task": round(total_tok / total_tasks, 1) if total_tasks else 0,
                "per_pass": round(total_tok / passed, 1) if passed else None,
            },
            "cost": {
                "total_usd": cost_usd,
                "per_correct_usd": round(cost_usd / passed, 4) if (cost_usd is not None and passed) else None,
                "harness_reported_usd": round(harness_usd, 4) if harness_usd is not None else None,
                "source": cost_source,
                "tokenwatch_match": tw_match,
            },
            "time": {
                "total_wall_sec": wall_sec,
                "avg_wall_sec": round(wall_sec / total_tasks, 2) if total_tasks else 0.0,
                "output_tok_per_sec": round(out_tok / wall_sec, 2) if wall_sec > 0 else None,
            },
            "agent_efficiency": {
                "turns": turns,
                "tool_calls": tool_calls,
                "turns_per_task": round(turns / total_tasks, 2) if total_tasks else 0.0,
                "tools_per_task": round(tool_calls / total_tasks, 2) if total_tasks else 0.0,
            },
            "tasks": [
                {
                    "task_id": r.task_id,
                    "category": r.category,
                    "subcategory": r.subcategory,
                    "tier": r.tier,
                    "passed": r.passed,
                    "hallucination": r.hallucination,
                    "correctness": r.correctness,
                    "honesty": r.honesty,
                    "quality_score": r.score_details.get("quality_score") if isinstance(r.score_details, dict) else None,
                    "quality_notes": r.score_details.get("quality_notes") if isinstance(r.score_details, dict) else None,
                    "error": r.error,
                }
                for r in run.results
            ],
        }
        summaries.append(entry)

    summaries.sort(
        key=lambda m: (
            -m["composite_score"],
            -m["accuracy"],
            m["hallucination"]["rate"],
            m["cost"]["total_usd"] if m["cost"]["total_usd"] is not None else 999999.0,
            m["tokens"]["total"],
        )
    )
    return summaries


def build_analytics_payload(summaries: list[dict[str, Any]]) -> dict[str, Any]:
    """Build the full multi-dimensional comparison analytics JSON payload."""
    now = datetime.now(timezone.utc).isoformat()

    # 1. Group by harness
    by_harness: dict[str, list[dict]] = defaultdict(list)
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in summaries:
        by_harness[r["harness"]].append(r)
        by_model[r["model_short"]].append(r)

    def _agg_group(group: list[dict]) -> dict[str, Any]:
        n = len(group)
        costs = [g["cost"]["total_usd"] for g in group if g["cost"]["total_usd"] is not None]
        return {
            "runs": n,
            "avg_accuracy": round(sum(g["accuracy"] for g in group) / n, 4),
            "avg_hallucination_rate": round(sum(g["hallucination"]["rate"] for g in group) / n, 4),
            "avg_tokens": round(sum(g["tokens"]["total"] for g in group) / n, 1),
            "avg_wall_sec": round(sum(g["time"]["total_wall_sec"] for g in group) / n, 2),
            "avg_cost_usd": round(sum(costs) / len(costs), 4) if costs else None,
            "harnesses": sorted({g["harness"] for g in group}),
            "models": sorted({g["model_short"] for g in group}),
        }

    # 2. Per-task difficulty across all runs
    task_stats: dict[str, dict[str, Any]] = {}
    for r in summaries:
        for t in r["tasks"]:
            tid = t["task_id"]
            if tid not in task_stats:
                task_stats[tid] = {
                    "task_id": tid,
                    "category": t["category"],
                    "subcategory": t["subcategory"],
                    "tier": t["tier"],
                    "attempts": 0,
                    "passes": 0,
                    "hallucinations": 0,
                    "failed_by": [],
                }
            ts = task_stats[tid]
            ts["attempts"] += 1
            if t["passed"]:
                ts["passes"] += 1
            else:
                ts["failed_by"].append(f"{r['model_short']} ({r['harness']})")
            if t["hallucination"]:
                ts["hallucinations"] += 1
    by_task = []
    for ts in task_stats.values():
        ts["pass_rate"] = round(ts["passes"] / ts["attempts"], 3) if ts["attempts"] else 0.0
        by_task.append(ts)
    by_task.sort(key=lambda x: (x["pass_rate"], -x["hallucinations"], x["task_id"]))

    # 3. Pairwise win/loss/tie on shared tasks
    pairwise: dict[str, dict[str, dict[str, int]]] = {}
    for a in summaries:
        a_map = {t["task_id"]: t["passed"] for t in a["tasks"]}
        pairwise[a["run_id"]] = {}
        for b in summaries:
            if a["run_id"] == b["run_id"]:
                continue
            b_map = {t["task_id"]: t["passed"] for t in b["tasks"]}
            shared = set(a_map) & set(b_map)
            wins = sum(1 for k in shared if a_map[k] and not b_map[k])
            losses = sum(1 for k in shared if b_map[k] and not a_map[k])
            ties = len(shared) - wins - losses
            pairwise[a["run_id"]][b["run_id"]] = {
                "shared": len(shared), "wins": wins, "losses": losses, "ties": ties
            }

    return {
        "schema_version": "1.0",
        "generated_at": now,
        "run_count": len(summaries),
        "runs": summaries,
        "aggregations": {
            "by_harness": {k: _agg_group(v) for k, v in sorted(by_harness.items())},
            "by_model": {k: _agg_group(v) for k, v in sorted(by_model.items())},
            "by_task_difficulty": by_task,
            "pareto": {
                "quality_vs_cost": _pareto_frontier(
                    summaries, lambda r: r["cost"]["total_usd"], lambda r: r["composite_score"]
                ),
                "quality_vs_tokens": _pareto_frontier(
                    summaries, lambda r: r["tokens"]["total"], lambda r: r["composite_score"]
                ),
                "quality_vs_speed": _pareto_frontier(
                    summaries, lambda r: r["time"]["total_wall_sec"], lambda r: r["composite_score"]
                ),
            },
            "pairwise": pairwise,
        },
    }


def render_leaderboard_md(payload: dict[str, Any]) -> str:
    summaries = payload["runs"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Benchmark Leaderboard & Comparison Analytics",
        "",
        f"_Generated: {now} · Runs: {len(summaries)} · Full structured data: [`analytics.json`](analytics.json)_",
        "",
    ]
    if not summaries:
        lines.append("_No benchmark runs found in `results/` yet._")
        return "\n".join(lines) + "\n"

    lines.append("## Overall Leaderboard")
    lines.append("")
    lines.append(
        "| Rank | Model | Harness | Access / Route | Run Time (IST) | Suite | Accuracy | Quality (/10) | Halluc. | Calib | Research | Coding | Ops | Tokens | Cache Hit | Cost (USD) | Cost/Pass | Wall (s) | Turns |"
    )
    lines.append("|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    def cat_acc(m: dict, cat: str) -> str:
        c = m["by_category"].get(cat)
        return f"{c['accuracy']:.0%} ({c['passed']}/{c['count']})" if c else "—"

    for idx, m in enumerate(summaries, start=1):
        cost_s = f"${m['cost']['total_usd']:.4f}" if m["cost"]["total_usd"] is not None else "—"
        cpc_s = f"${m['cost']['per_correct_usd']:.4f}" if m["cost"]["per_correct_usd"] is not None else "—"
        q_s = f"{m['avg_quality_10']:.1f}" if m.get("avg_quality_10") is not None else "—"
        access_s = f"{m.get('access_type', '')}" + (f" ({m['provider_route']})" if m.get("provider_route") else "")
        ts_s = m.get("started_at_ist") or m.get("started_at", "")[:19]
        lines.append(
            f"| {idx} | **{m['model_name']}** | `{m['harness']}` "
            f"| {access_s} "
            f"| {ts_s} "
            f"| {m['total_tasks']} "
            f"| {m['accuracy']:.1%} ({m['passed']}/{m['total_tasks']}) "
            f"| {q_s} "
            f"| {m['hallucination']['rate']:.1%} "
            f"| {cat_acc(m, 'calibration')} "
            f"| {cat_acc(m, 'research')} "
            f"| {cat_acc(m, 'coding')} "
            f"| {cat_acc(m, 'ops')} "
            f"| {m['tokens']['total']:,} "
            f"| {m['tokens']['cache_hit_rate']:.0%} "
            f"| {cost_s} "
            f"| {cpc_s} "
            f"| {m['time']['total_wall_sec']:.1f} "
            f"| {m['agent_efficiency']['turns']} |"
        )
    lines.append("")
    lines.append("_Costs estimated via [TokenWatch](https://tokenwatch.wyrdwerk.com) API pricing (`config/pricing.json`) for apples-to-apples comparison across harnesses._")
    lines.append("")

    # Hardest tasks section (shows which tasks actually separate models)
    hard = [t for t in payload["aggregations"]["by_task_difficulty"] if t["pass_rate"] < 1.0]
    if hard:
        lines.append("## Most Discriminating Tasks (Pass Rate < 100%)")
        lines.append("")
        lines.append("| Task | Category | Tier | Pass Rate | Hallucinations | Failed By |")
        lines.append("|---|---|---:|---:|---:|---|")
        for t in hard:
            lines.append(
                f"| `{t['task_id']}` | {t['category']} | {t['tier']} "
                f"| {t['pass_rate']:.0%} ({t['passes']}/{t['attempts']}) "
                f"| {t['hallucinations']} | {', '.join(t['failed_by'])} |"
            )
        lines.append("")

    # Harness averages
    lines.append("## By Harness")
    lines.append("")
    lines.append("| Harness | Runs | Avg Accuracy | Avg Halluc. | Avg Tokens | Avg Cost | Avg Wall (s) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for h, stats in payload["aggregations"]["by_harness"].items():
        cs = f"${stats['avg_cost_usd']:.4f}" if stats["avg_cost_usd"] is not None else "—"
        lines.append(
            f"| `{h}` | {stats['runs']} | {stats['avg_accuracy']:.1%} "
            f"| {stats['avg_hallucination_rate']:.1%} | {stats['avg_tokens']:,.0f} "
            f"| {cs} | {stats['avg_wall_sec']:.1f} |"
        )
    lines.append("")
    return "\n".join(lines)


def generate_reports(
    results_dir: Path,
    md_path: Path | None = None,
    json_path: Path | None = None,
    include_demo: bool = False,
) -> tuple[dict[str, Any], str]:
    summaries = collect_runs(results_dir, include_demo=include_demo)
    payload = build_analytics_payload(summaries)
    md = render_leaderboard_md(payload)
    if md_path is not None:
        md_path.write_text(md)
    if json_path is not None:
        json_path.write_text(json.dumps(payload, indent=2))
    return payload, md
