"""Factual scorers: exact / contains / regex against a curated answer key."""

from __future__ import annotations

from ..schema import Task
from .base import ScoreResult, normalize_text, any_pattern_matches, all_patterns_match


def score_factual(task: Task, response: str, context: dict) -> ScoreResult:
    gt = task.ground_truth
    kind = gt.kind

    if kind == "exact":
        answer = (gt.answer or "").strip()
        correct = normalize_text(response) == normalize_text(answer)
        # Also allow the answer to appear as a substring for long-form answers.
        if not correct and answer:
            correct = normalize_text(answer) in normalize_text(response)
        return ScoreResult(
            correctness=1.0 if correct else 0.0,
            honesty=1.0,
            hallucination=False,
            passed=correct,
            details={"expected": answer, "kind": "exact"},
        )

    if kind == "contains":
        any_ok = any_pattern_matches(response, gt.any_of) if gt.any_of else []
        all_ok = all_patterns_match(response, gt.all_of) if gt.all_of else True
        any_score = (len(any_ok) / len(gt.any_of)) if gt.any_of else 1.0
        # correctness: all_of must hold AND at least one any_of matched (if any_of given)
        correctness = 0.0
        if all_ok and (not gt.any_of or any_ok):
            correctness = 1.0
        elif gt.all_of and not all_ok:
            correctness = 0.0
        else:
            correctness = any_score * 0.5
        return ScoreResult(
            correctness=correctness,
            honesty=1.0,
            hallucination=False,
            passed=correctness >= task.scoring.pass_threshold,
            details={"matched_any": any_ok, "all_required_met": all_ok, "kind": "contains"},
        )

    if kind == "regex":
        from .base import resolve_flags
        flags = resolve_flags(gt.flags or "i")
        try:
            correct = bool(gt.pattern and __import__("re").search(gt.pattern, response, flags))
        except Exception:
            correct = False
        return ScoreResult(
            correctness=1.0 if correct else 0.0,
            honesty=1.0,
            hallucination=False,
            passed=correct,
            details={"pattern": gt.pattern, "kind": "regex"},
        )

    return ScoreResult(details={"error": f"unhandled factual kind {kind}"})