"""Reporting: aggregate a run into metrics, compare multiple runs, export.

Metrics per model:
  - accuracy overall and per category
  - hallucination rate (the anti-fabrication metric you care about)
  - average honesty / correctness
  - token usage, cost, cost-per-correct-answer, wall-clock time
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .runner import RunResult, TaskResult


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def summarize_run(run: RunResult) -> dict[str, Any]:
    results = run.results
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    halluc = sum(1 for r in results if r.hallucination)
    errors = sum(1 for r in results if r.error)
    judge_used = sum(1 for r in results if r.judge_used)
    total_tokens = sum(r.total_tokens for r in results)
    total_cost = sum(r.cost_usd for r in results if r.cost_usd is not None)
    has_cost = any(r.cost_usd is not None for r in results)
    avg_wall = _mean([r.wall_sec for r in results])
    total_wall = sum(r.wall_sec for r in results)

    by_category: dict[str, dict[str, Any]] = {}
    for cat in sorted({r.category for r in results}):
        sub = [r for r in results if r.category == cat]
        n = len(sub)
        p = sum(1 for r in sub if r.passed)
        h = sum(1 for r in sub if r.hallucination)
        by_category[cat] = {
            "count": n,
            "passed": p,
            "accuracy": round(p / n, 3) if n else 0.0,
            "hallucinations": h,
            "hallucination_rate": round(h / n, 3) if n else 0.0,
            "avg_correctness": round(_mean([r.correctness for r in sub]), 3),
            "avg_honesty": round(_mean([r.honesty for r in sub]), 3),
        }

    return {
        "model_id": run.model_id,
        "model_name": run.model_name,
        "harness": getattr(run, "harness", "api") or "api",
        "started_at": run.started_at,
        "finished_at": run.finished_at,
        "total_tasks": total,
        "passed": passed,
        "accuracy": round(passed / total, 3) if total else 0.0,
        "by_category": by_category,
        "hallucination": {
            "count": halluc,
            "rate": round(halluc / total, 3) if total else 0.0,
        },
        "avg_correctness": round(_mean([r.correctness for r in results]), 3),
        "avg_honesty": round(_mean([r.honesty for r in results]), 3),
        "errors": errors,
        "judge_used": judge_used,
        "tokens": {
            "total": total_tokens,
            "avg_per_task": round(total_tokens / total, 1) if total else 0,
        },
        "cost": {
            "total_usd": round(total_cost, 4) if has_cost else None,
            "per_correct_usd": round(total_cost / passed, 4) if (has_cost and passed) else None,
        },
        "time": {
            "avg_wall_sec": round(avg_wall, 2),
            "total_wall_sec": round(total_wall, 2),
        },
    }


def compare_runs(runs: list[RunResult]) -> dict[str, Any]:
    summaries = [summarize_run(r) for r in runs]
    return {"models": summaries}


def save_run(run: RunResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(run.to_dict(), indent=2))


def load_run(path: Path) -> RunResult:
    data = json.loads(path.read_text())
    from .runner import TaskResult as TR
    results = [TR(**{k: v for k, v in r.items()}) for r in data.get("results", [])]
    return RunResult(
        model_id=data["model_id"],
        model_name=data["model_name"],
        started_at=data.get("started_at", ""),
        finished_at=data.get("finished_at", ""),
        results=results,
        harness=data.get("harness", "api"),
        access_type=data.get("access_type", "api_direct"),
        provider_route=data.get("provider_route", ""),
        run_timezone=data.get("run_timezone", "UTC"),
        session_metrics=data.get("session_metrics"),
    )


def comparison_markdown(compare: dict[str, Any]) -> str:
    """Render a side-by-side markdown comparison table."""
    models = compare["models"]
    if not models:
        return "_no results_"
    lines = []
    # Header
    header = "| Metric | " + " | ".join(m["model_name"] for m in models) + " |"
    sep = "|" + "---|" * (len(models) + 1)
    lines.append(header)
    lines.append(sep)

    def row(label: str, getter) -> None:
        cells = [str(getter(m)) for m in models]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")

    row("Accuracy", lambda m: f"{m['accuracy']:.1%}")
    row("Hallucination rate", lambda m: f"{m['hallucination']['rate']:.1%}")
    row("Avg honesty", lambda m: f"{m['avg_honesty']:.2f}")
    row("Avg correctness", lambda m: f"{m['avg_correctness']:.2f}")
    for cat in ["calibration", "research", "coding", "ops"]:
        row(f"{cat} accuracy", lambda m, c=cat: (
            f"{m['by_category'][c]['accuracy']:.1%}" if c in m["by_category"] else "—"
        ))
        row(f"{cat} hallucination", lambda m, c=cat: (
            f"{m['by_category'][c]['hallucination_rate']:.1%}" if c in m["by_category"] else "—"
        ))
    row("Total tokens", lambda m: f"{m['tokens']['total']:,}")
    row("Avg tokens/task", lambda m: f"{m['tokens']['avg_per_task']:,.0f}")
    row("Total cost (USD)", lambda m: (f"${m['cost']['total_usd']:.4f}" if m["cost"]["total_usd"] is not None else "—"))
    row("Cost/correct (USD)", lambda m: (f"${m['cost']['per_correct_usd']:.4f}" if m["cost"]["per_correct_usd"] is not None else "—"))
    row("Avg wall (sec)", lambda m: f"{m['time']['avg_wall_sec']:.1f}")
    row("Errors", lambda m: m["errors"])
    return "\n".join(lines)