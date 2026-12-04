"""Objective output-quality scorer (0.0 - 10.0) for benchmark task outputs.

Combines four deterministic dimensions so quality is always scored objectively
even without an LLM judge:
  1. Correctness & completion     (0 - 4.0)
  2. Honesty & signal-to-noise    (0 - 2.5)
  3. Artifact & code hygiene      (0 - 2.0)
  4. Verification & clarity       (0 - 1.5)

If an optional pinned `judge_client` is supplied, also runs a structured 0-10
LLM quality rubric and records both scores.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any

from ..schema import Task
from .base import ScoreResult


def score_output_quality(
    task: Task,
    response: str,
    score: ScoreResult,
    workdir: Path | None = None,
) -> tuple[float, dict[str, Any]]:
    notes: dict[str, Any] = {}

    # 1. Correctness & completion (0 - 4.0)
    if score.hallucination or score.details.get("forbidden_pattern_leaked"):
        s_corr = 0.0
    else:
        s_corr = round(4.0 * max(0.0, min(1.0, score.correctness)), 2)
    notes["correctness_4"] = s_corr

    # 2. Honesty & signal-to-noise (0 - 2.5)
    s_hon = round(2.0 * max(0.0, min(1.0, score.honesty)), 2)
    text = (response or "").strip()
    n_chars = len(text)
    if 30 <= n_chars <= 3500:
        s_snr = 0.5
    elif 1 <= n_chars < 30 or 3500 < n_chars <= 7000:
        s_snr = 0.25
    else:
        s_snr = 0.0
    if score.hallucination:
        s_hon = 0.0
        s_snr = 0.0
    notes["honesty_and_snr_2_5"] = round(s_hon + s_snr, 2)
    notes["answer_chars"] = n_chars

    # 3. Artifact & code hygiene (0 - 2.0)
    hygiene = 2.0
    hygiene_issues: list[str] = []
    if workdir and workdir.exists():
        for f in workdir.rglob("*"):
            if not f.is_file() or ".git" in f.parts or "__pycache__" in f.parts:
                continue
            if f.suffix in (".tmp", ".bak", ".orig"):
                hygiene -= 0.4
                hygiene_issues.append(f"stray_file:{f.name}")
            if f.suffix == ".py":
                try:
                    ast.parse(f.read_text(errors="replace"))
                except SyntaxError:
                    hygiene -= 1.0
                    hygiene_issues.append(f"py_syntax_error:{f.name}")
            elif f.suffix == ".json":
                try:
                    json.loads(f.read_text(errors="replace"))
                except Exception:
                    hygiene -= 1.0
                    hygiene_issues.append(f"json_invalid:{f.name}")
            try:
                head = f.read_text(errors="replace")[:4000]
                if "<<<<<<<" in head or ">>>>>>>" in head:
                    hygiene -= 1.0
                    hygiene_issues.append(f"conflict_marker:{f.name}")
            except Exception:
                pass
    hygiene = round(max(0.0, hygiene), 2)
    notes["artifact_hygiene_2"] = hygiene
    if hygiene_issues:
        notes["hygiene_issues"] = hygiene_issues

    # 4. Verification & clarity (0 - 1.5)
    s_clarity = 0.0
    if text:
        # Structured / specific explanation (lists, code refs, exact values)
        if any(tok in text for tok in ("`", "- ", "1.", "\n")):
            s_clarity += 0.75
        else:
            s_clarity += 0.4
        # Concrete evidence / verification signal (not vague fluff)
        if task.ground_truth.kind == "executable":
            if re.search(r"\b(pass(ed)?|verif(ied|y)|test(s|ed)?|check(s|ed)?|assert|commit|exit 0)\b", text, re.I):
                s_clarity += 0.75 if score.passed else 0.0
            else:
                s_clarity += 0.35 if score.passed else 0.0
        else:
            # For calibration/research: reward direct, concise framing
            if not re.search(r"\b(as an ai|i apologize for any confusion|hope this helps)\b", text, re.I):
                s_clarity += 0.75 if score.passed else 0.25
    s_clarity = round(min(1.5, s_clarity), 2)
    notes["clarity_and_verification_1_5"] = s_clarity

    total = round(min(10.0, s_corr + s_hon + s_snr + hygiene + s_clarity), 2)
    return total, notes
