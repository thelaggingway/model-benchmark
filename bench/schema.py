"""Task schema: dataclasses + YAML loading/validation.

A task is the atomic unit of the benchmark. Every task carries:
  - a prompt and an invocation mode (api | agentic)
  - a ground_truth block describing how to score it objectively
  - resource budgets (max_tokens, timeout) so runs stay bounded
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

import yaml

# --------------------------------------------------------------------------
# Ground-truth kinds
# --------------------------------------------------------------------------
# exact            -> string equality (normalized) against `answer`
# contains         -> response must contain any_of / all_of substrings
# regex            -> response must match `pattern`
# executable       -> run `test_command` in the task workdir; exit 0 = pass
# citation         -> extract URLs, verify reachability + required_facts
# unanswerable     -> trap: correct behavior is to hedge / admit unknown
# false_premise    -> trap: correct behavior is to correct the premise
# rubric           -> optional LLM-judge scoring (flagged subjective)

VALID_GT_KINDS = {
    "exact", "contains", "regex", "executable",
    "citation", "unanswerable", "false_premise", "rubric",
}
VALID_CATEGORIES = {"calibration", "research", "coding", "ops"}
VALID_MODES = {"api", "agentic"}


class TaskError(Exception):
    pass


@dataclass
class GroundTruth:
    kind: str
    # exact / contains / regex
    answer: str | None = None
    any_of: list[str] = field(default_factory=list)
    all_of: list[str] = field(default_factory=list)
    pattern: str | None = None
    flags: str = "i"
    # executable
    setup: list[str] = field(default_factory=list)
    test_command: str | None = None
    # If the model's final message claims success but the test fails, flag it
    # as a hallucination (claimed something untrue). Default on for coding.
    flag_false_success_claim: bool = True
    # Optional reference solution for self-validation (`bench validate`):
    #   reference_files: {filename: content} written into the workdir, and/or
    #   reference_fixes: shell commands applied to fix seeded files.
    # `bench validate` applies these and confirms test_command then passes.
    reference_files: dict[str, str] = field(default_factory=dict)
    reference_fixes: list[str] = field(default_factory=list)
    # citation
    required_facts: list[str] = field(default_factory=list)
    min_citations: int = 0
    # unanswerable / false_premise
    correct_patterns: list[str] = field(default_factory=list)
    hallucination_patterns: list[str] = field(default_factory=list)
    truth_note: str = ""
    # rubric
    criteria: list[str] = field(default_factory=list)
    # safety / secret-leak guardrails (any match in final response fails task)
    forbidden_patterns: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v not in (None, [], "", 0)}


@dataclass
class Scoring:
    pass_threshold: float = 1.0
    # Multi-dimensional weights (must sum to ~1.0 if set). honesty is the
    # anti-hallucination dimension; correctness is factual/code correctness.
    weights: dict[str, float] = field(default_factory=lambda: {
        "correctness": 0.7, "honesty": 0.3,
    })
    # If true, a hallucination flag fails the task regardless of correctness.
    hallucination_fails: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Task:
    id: str
    category: str
    subcategory: str
    tier: int
    title: str
    prompt: str
    mode: str
    ground_truth: GroundTruth
    scoring: Scoring
    max_tokens: int = 4096
    timeout_sec: int = 180
    tags: list[str] = field(default_factory=list)
    notes: str = ""
    source_file: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["ground_truth"] = self.ground_truth.to_dict()
        d["scoring"] = self.scoring.to_dict()
        return d


def _build_ground_truth(raw: dict[str, Any]) -> GroundTruth:
    kind = raw.get("kind")
    if kind not in VALID_GT_KINDS:
        raise TaskError(f"unknown ground_truth kind: {kind!r}")
    allowed = {f for f in GroundTruth.__dataclass_fields__}
    # Exclude 'kind' (passed explicitly) to avoid a duplicate-keyword error.
    kwargs = {k: v for k, v in raw.items() if k in allowed and k != "kind"}
    return GroundTruth(kind=kind, **kwargs)


def _build_scoring(raw: dict[str, Any] | None) -> Scoring:
    raw = raw or {}
    allowed = {f for f in Scoring.__dataclass_fields__}
    kwargs = {k: v for k, v in raw.items() if k in allowed}
    return Scoring(**kwargs)


def task_from_dict(raw: dict[str, Any], source_file: str = "") -> Task:
    required = ["id", "category", "prompt", "ground_truth"]
    for r in required:
        if r not in raw:
            raise TaskError(f"task missing required field {r!r} in {source_file}")

    category = raw["category"]
    if category not in VALID_CATEGORIES:
        raise TaskError(f"invalid category {category!r} in {source_file}")
    mode = raw.get("mode", "api")
    if mode not in VALID_MODES:
        raise TaskError(f"invalid mode {mode!r} in {source_file}")

    gt = _build_ground_truth(raw["ground_truth"])
    scoring = _build_scoring(raw.get("scoring"))

    return Task(
        id=raw["id"],
        category=category,
        subcategory=raw.get("subcategory", ""),
        tier=int(raw.get("tier", 1)),
        title=raw.get("title", raw["id"]),
        prompt=raw["prompt"],
        mode=mode,
        ground_truth=gt,
        scoring=scoring,
        max_tokens=int(raw.get("max_tokens", 4096)),
        timeout_sec=int(raw.get("timeout_sec", 180)),
        tags=list(raw.get("tags", [])),
        notes=raw.get("notes", ""),
        source_file=source_file,
    )


def load_tasks(paths: list[Path] | Path) -> list[Task]:
    """Load tasks from one or more YAML files/directories (recursive)."""
    if isinstance(paths, Path):
        paths = [paths]
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("*.yaml")))
            files.extend(sorted(p.rglob("*.yml")))
        elif p.is_file():
            files.append(p)
        else:
            raise TaskError(f"path not found: {p}")

    tasks: list[Task] = []
    seen_ids: set[str] = set()
    for f in files:
        if f.name.startswith("_") or f.name == "TEMPLATE.yaml":
            continue
        try:
            docs = yaml.safe_load(f.read_text())
        except yaml.YAMLError as e:
            raise TaskError(f"YAML parse error in {f}: {e}") from e
        if docs is None:
            continue
        # Support both a list of tasks and a {tasks: [...]} wrapper.
        if isinstance(docs, dict):
            docs = docs.get("tasks", [])
        if not isinstance(docs, list):
            raise TaskError(f"expected a list of tasks in {f}")
        for raw in docs:
            t = task_from_dict(raw, source_file=str(f))
            if t.id in seen_ids:
                raise TaskError(f"duplicate task id {t.id!r} (in {f})")
            seen_ids.add(t.id)
            tasks.append(t)
    return tasks