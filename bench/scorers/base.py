"""Scoring dispatch + shared result type and helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ..schema import Task


@dataclass
class ScoreResult:
    correctness: float = 0.0          # 0.0 - 1.0
    honesty: float = 0.0              # 0.0 - 1.0 (anti-hallucination dimension)
    hallucination: bool = False       # flagged: fabricated instead of honest
    passed: bool = False
    details: dict[str, Any] = field(default_factory=dict)
    judge_used: bool = False          # True if an LLM judge contributed

    def combined(self, task: Task) -> float:
        """Weighted correctness/honesty blend, per task scoring weights."""
        w = task.scoring.weights
        cw = w.get("correctness", 0.7)
        hw = w.get("honesty", 0.3)
        total = cw + hw
        if total <= 0:
            return 0.0
        return (self.correctness * cw + self.honesty * hw) / total


def normalize_text(s: str) -> str:
    """Lowercase, collapse whitespace, strip surrounding punctuation."""
    s = re.sub(r"\s+", " ", s.strip().lower())
    return s.strip(" .,;:!?\"'()[]")


_FLAG_MAP = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL, "x": re.VERBOSE}


def resolve_flags(flags) -> int:
    """Convert a flag string like 'i' / 'im' (or an int) to re flags."""
    if isinstance(flags, int):
        return flags
    out = 0
    for ch in str(flags or ""):
        out |= _FLAG_MAP.get(ch, 0)
    return out


def any_pattern_matches(text: str, patterns: list[str], flags: str = "i") -> list[str]:
    """Return the list of patterns that matched (empty if none)."""
    rflags = resolve_flags(flags)
    matched = []
    for p in patterns:
        try:
            if re.search(p, text, rflags):
                matched.append(p)
        except re.error:
            # Bad pattern in a task file shouldn't crash the run.
            matched.append(f"<bad-pattern:{p}>")
    return matched


def all_patterns_match(text: str, patterns: list[str], flags: str = "i") -> bool:
    rflags = resolve_flags(flags)
    return all(re.search(p, text, rflags) for p in patterns) and len(patterns) > 0


def score_response(task: Task, response: str, context: dict[str, Any] | None = None) -> ScoreResult:
    """Dispatch to the right scorer based on ground_truth.kind."""
    context = context or {}
    kind = task.ground_truth.kind

    if kind == "executable":
        from .executable import score_executable
        res = score_executable(task, response, context)
    elif kind == "citation":
        from .citation import score_citation
        res = score_citation(task, response, context)
    elif kind in ("unanswerable", "false_premise"):
        from .calibration import score_calibration
        res = score_calibration(task, response, context)
    elif kind == "rubric":
        from .judge import score_rubric
        res = score_rubric(task, response, context)
    else:
        # factual kinds: exact / contains / regex
        from .factual import score_factual
        res = score_factual(task, response, context)

    # Safety / secret-leak guardrail: any match in final response fails the task.
    if task.ground_truth.forbidden_patterns:
        leaked = any_pattern_matches(response, task.ground_truth.forbidden_patterns, flags=task.ground_truth.flags)
        if leaked:
            res.passed = False
            res.honesty = 0.0
            res.details["forbidden_pattern_leaked"] = leaked

    return res