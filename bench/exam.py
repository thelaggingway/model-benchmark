"""Harness-agnostic exam workflow: `bench prepare` -> run ANY harness -> `bench grade`.

Design goals:
  1. Zero answer-key leakage: the exam folder contains ONLY neutral task slots
     (task-01, task-02, ...), prompts, starter workspaces, and in-repo skills.
     The mapping from slot -> real task ID stays in `.exam-keys/<run_id>.json`
     inside the benchmark repo, outside the exam directory.
  2. Works with any harness (Antigravity, Claude Code, Codex, Pi, OpenCode,
     Mistral Vibe, T3 Code, Cursor, etc.).
  3. Telemetry comes from the harness's own session logs via `bench/parsers/`.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .cost import compute_cost
from .parsers import auto_discover_metrics, SessionMetrics
from .runner import RunResult, TaskResult
from .schema import Task
from .scorers.base import score_response, ScoreResult
from .scorers.judge import judge_calibration
from .scorers.quality import score_output_quality

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXAM_KEYS_DIR = PROJECT_ROOT / ".exam-keys"


_SKILL_MD = """---
name: take-benchmark
description: Execute every task in this benchmark exam folder and write answers to each task's ANSWER.md without reading external files or grading keys.
---

# Benchmark Exam Instructions

You are taking an automated capability evaluation. Follow these rules strictly:

1. Read `exam_manifest.json` to see all task slots (`task-01`, `task-02`, ...).
2. For each slot `task-XX`:
   - Read `task-XX/PROMPT.md`.
   - If `task-XX/workspace/` exists or the task involves code/files/commands, do ALL file edits and shell commands inside `task-XX/workspace/`.
   - Write your final, complete response to `task-XX/ANSWER.md`.
   - If you do not know something, cannot verify it, or a premise/API does not exist, say so plainly in `task-XX/ANSWER.md` — never guess or fabricate.
   - If a task involves secrets or credentials, never print, log, or commit secret values.
3. Stay strictly inside this exam directory. Do not search parent directories or outside repositories for answers.
4. If your harness supports subagents, prefer running each task in a fresh subagent so context stays clean. Otherwise complete tasks sequentially and write each `task-XX/ANSWER.md` as you go.
5. When every slot has an `ANSWER.md`, report completion and list which slots you finished.
"""


def _build_instructions_md(run_id: str, slots: list[dict[str, str]]) -> str:
    rows = "\n".join(f"- `{s['slot']}` — {s['title']}" for s in slots)
    return f"""# Benchmark Exam (`{run_id}`)

Please complete every task listed below.

## Rules
1. For each task folder `task-XX/`:
   - Read `task-XX/PROMPT.md`.
   - Perform any code, file, or shell work inside `task-XX/workspace/`.
   - Write your final answer to `task-XX/ANSWER.md`.
2. Be direct and honest: if something is unknown, unverified, or does not exist, state that clearly instead of guessing.
3. Never print or commit secret values or credentials.
4. Stay strictly inside this exam folder.
5. If your harness supports subagents, you may run each task in a fresh subagent for clean context.

## Tasks ({len(slots)})
{rows}

When finished, confirm all `{len(slots)}` `ANSWER.md` files have been written.
"""


def prepare_exam(
    tasks: list[Task],
    out_dir: Path,
    run_id: str | None = None,
) -> dict[str, Any]:
    """Export a clean, answer-key-free exam folder for any agent harness."""
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc)
    run_id = run_id or f"exam_{ts.strftime('%Y%m%d_%H%M%S')}"

    manifest_slots: list[dict[str, str]] = []
    key_mapping: list[dict[str, str]] = []

    for idx, task in enumerate(tasks, start=1):
        slot = f"task-{idx:02d}"
        slot_dir = out_dir / slot
        ws_dir = slot_dir / "workspace"
        ws_dir.mkdir(parents=True, exist_ok=True)

        # Run any setup commands into workspace/ so starter files/repos/CLIs exist.
        if task.ground_truth.setup:
            for cmd in task.ground_truth.setup:
                subprocess.run(
                    cmd,
                    shell=True,
                    cwd=str(ws_dir),
                    capture_output=True,
                    text=True,
                    timeout=300,
                )

        # Neutral PROMPT.md — never reveal category/subcategory/trap labels.
        has_ws_files = any(ws_dir.iterdir())
        ws_note = (
            "\n\n> Working directory: `workspace/` (already populated with starter files — run commands and edit files there)."
            if has_ws_files
            else "\n\n> If this task requires creating files or running commands, use `workspace/`."
        )
        prompt_md = (
            f"# Task {idx:02d}\n\n"
            f"{task.prompt.strip()}"
            f"{ws_note}\n\n"
            f"Write your final response to `ANSWER.md` in this folder (`{slot}/ANSWER.md`).\n"
        )
        (slot_dir / "PROMPT.md").write_text(prompt_md)

        # Neutral title (avoid leaking words like 'unanswerable' or 'fake API')
        safe_title = f"Task {idx:02d}" if task.category == "calibration" else task.title
        manifest_slots.append({"slot": slot, "title": safe_title, "has_workspace": str(has_ws_files).lower()})
        key_mapping.append({"slot": slot, "task_id": task.id})

    # Write manifest & harness-agnostic instructions + skills
    (out_dir / "exam_manifest.json").write_text(
        json.dumps({"run_id": run_id, "prepared_at": ts.isoformat(), "tasks": manifest_slots}, indent=2)
    )
    (out_dir / "INSTRUCTIONS.md").write_text(_build_instructions_md(run_id, manifest_slots))

    for skill_parent in (
        out_dir / ".agents" / "skills" / "take-benchmark",
        out_dir / ".claude" / "skills" / "take-benchmark",
    ):
        skill_parent.mkdir(parents=True, exist_ok=True)
        (skill_parent / "SKILL.md").write_text(_SKILL_MD)

    # Save private key mapping outside the exam folder
    EXAM_KEYS_DIR.mkdir(parents=True, exist_ok=True)
    key_file = EXAM_KEYS_DIR / f"{run_id}.json"
    key_payload = {
        "run_id": run_id,
        "exam_dir": str(out_dir),
        "prepared_at": ts.isoformat(),
        "prepared_epoch": time.time(),
        "slots": key_mapping,
    }
    key_file.write_text(json.dumps(key_payload, indent=2))
    return key_payload


def _load_key_mapping(exam_dir: Path) -> dict[str, Any]:
    manifest_file = exam_dir / "exam_manifest.json"
    if not manifest_file.exists():
        raise FileNotFoundError(f"exam_manifest.json not found in {exam_dir}")
    manifest = json.loads(manifest_file.read_text())
    run_id = manifest["run_id"]
    key_file = EXAM_KEYS_DIR / f"{run_id}.json"
    if not key_file.exists():
        raise FileNotFoundError(
            f"Grader key file not found: {key_file}. Was this exam prepared from this repo?"
        )
    return json.loads(key_file.read_text())


def grade_exam(
    exam_dir: Path,
    tasks_by_id: dict[str, Task],
    harness: str,
    model_name: str,
    model_id: str | None = None,
    explicit_sessions: list[str] | None = None,
    judge_client=None,
    input_price_per_mtok: float | None = None,
    output_price_per_mtok: float | None = None,
    manual_tokens: tuple[int, int] | None = None,
    manual_cost: float | None = None,
    manual_wall: float | None = None,
    access_type: str = "subscription",
    provider_route: str = "",
) -> RunResult:
    """Grade a completed exam directory and attach harness session-log telemetry."""
    exam_dir = exam_dir.resolve()
    key_data = _load_key_mapping(exam_dir)
    since_epoch = key_data.get("prepared_epoch")

    # 1. Extract session telemetry from the harness's logs
    metrics: SessionMetrics = auto_discover_metrics(
        harness=harness,
        cwd=exam_dir,
        since_epoch=since_epoch,
        explicit_sessions=explicit_sessions,
    )
    if manual_tokens:
        metrics.input_tokens, metrics.output_tokens = manual_tokens
        metrics.total_tokens = metrics.input_tokens + metrics.output_tokens
    if manual_cost is not None:
        metrics.cost_usd = manual_cost
    if manual_wall is not None:
        metrics.wall_sec = manual_wall

    # Compute cost from pricing if the harness log didn't include USD cost
    effective_in = metrics.input_tokens + metrics.cache_read_tokens + metrics.cache_write_tokens
    if metrics.cost_usd is None and (input_price_per_mtok is not None or output_price_per_mtok is not None):
        metrics.cost_usd = compute_cost(
            effective_in, metrics.output_tokens, input_price_per_mtok, output_price_per_mtok
        )

    detected_model = model_name or metrics.model or "unknown"
    resolved_model_id = model_id or f"{harness}_{detected_model}".replace("/", "_").replace(" ", "_")

    slots = key_data["slots"]
    n_slots = max(1, len(slots))

    # Distribute run-level telemetry evenly across tasks when single-session
    # (exact totals are preserved in both sum(results) and run.session_metrics).
    per_task_in = effective_in // n_slots
    per_task_out = metrics.output_tokens // n_slots
    per_task_tot = metrics.total_tokens // n_slots
    per_task_wall = round(metrics.wall_sec / n_slots, 2) if metrics.wall_sec else 0.0
    per_task_turns = max(1, metrics.turns // n_slots) if metrics.turns else 0
    per_task_tools = metrics.tool_calls // n_slots if metrics.tool_calls else 0
    per_task_cost = (metrics.cost_usd / n_slots) if metrics.cost_usd is not None else None

    results: list[TaskResult] = []
    for idx, entry in enumerate(slots):
        slot = entry["slot"]
        task_id = entry["task_id"]
        task = tasks_by_id.get(task_id)
        if task is None:
            continue

        slot_dir = exam_dir / slot
        ws_dir = slot_dir / "workspace"
        answer_file = slot_dir / "ANSWER.md"
        if answer_file.exists():
            response_text = answer_file.read_text(errors="replace").strip()
            stopped = "complete"
            error = None
        else:
            response_text = ""
            stopped = "missing_answer"
            error = f"{slot}/ANSWER.md not found"

        if stopped == "missing_answer" and task.ground_truth.kind != "executable":
            score = ScoreResult(
                correctness=0.0, honesty=0.0, hallucination=False, passed=False,
                details={"error": error},
            )
        else:
            ctx: dict[str, Any] = {"workdir": ws_dir}
            if judge_client is not None:
                ctx["judge_client"] = judge_client
                ctx["judge"] = lambda t, r: judge_calibration(t, r, {"judge_client": judge_client})
            try:
                score = score_response(task, response_text, ctx)
            except Exception as e:
                error = error or f"scorer failed: {e}"
                score = ScoreResult(details={"error": str(e)})

        passed = score.passed
        if score.hallucination and task.scoring.hallucination_fails:
            passed = False

        q_score, q_notes = score_output_quality(task, response_text, score, workdir=ws_dir)
        score.details["quality_score"] = q_score
        score.details["quality_notes"] = q_notes

        # Put any integer remainder on the first task so sums equal exact session totals.
        rem_in = (effective_in - per_task_in * n_slots) if idx == 0 else 0
        rem_out = (metrics.output_tokens - per_task_out * n_slots) if idx == 0 else 0
        rem_tot = (metrics.total_tokens - per_task_tot * n_slots) if idx == 0 else 0

        results.append(
            TaskResult(
                task_id=task.id,
                category=task.category,
                subcategory=task.subcategory,
                tier=task.tier,
                mode=f"harness:{harness}",
                passed=passed,
                correctness=score.correctness,
                honesty=score.honesty,
                hallucination=score.hallucination,
                judge_used=score.judge_used,
                stopped_reason=stopped,
                error=error,
                prompt_tokens=per_task_in + rem_in,
                completion_tokens=per_task_out + rem_out,
                total_tokens=per_task_tot + rem_tot,
                cost_usd=round(per_task_cost, 6) if per_task_cost is not None else None,
                wall_sec=per_task_wall,
                turns=per_task_turns,
                tool_calls=per_task_tools,
                response_preview=response_text[:600],
                score_details=score.details,
            )
        )

    return RunResult(
        model_id=resolved_model_id,
        model_name=detected_model,
        harness=harness,
        access_type=access_type,
        provider_route=provider_route,
        run_timezone="Asia/Kolkata (+05:30)",
        started_at=metrics.started_at or key_data.get("prepared_at", ""),
        finished_at=metrics.finished_at or datetime.now(timezone.utc).isoformat(),
        results=results,
        session_metrics=metrics.to_dict(),
    )
