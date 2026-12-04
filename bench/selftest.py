"""Self-test: validate the harness end-to-end using a mock model.

Runs offline (no API keys, no network except an intentionally-fake citation to
exercise the hallucination path). Checks task loading, each scorer, and a full
runner pass so you can confirm the benchmark works before wiring real models.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from .schema import Task, GroundTruth, Scoring, load_tasks
from .scorers.base import score_response
from .scorers.calibration import score_calibration
from .scorers.factual import score_factual
from .scorers.executable import score_executable
from .scorers.citation import score_citation
from .clients.openai_compat import OpenAICompatClient, ModelConfig, ChatResponse
from .runner import Runner
from .config import Settings


class MockClient(OpenAICompatClient):
    """Returns a canned response; no network. Supports api + agentic loops."""

    def __init__(self, canned: str):
        cfg = ModelConfig(id="mock", display_name="Mock Model", base_url="http://mock.invalid/v1",
                          model="mock", api_key="mock-key")
        super().__init__(cfg)
        self.canned = canned

    def chat(self, messages, max_tokens=4096, tools=None, temperature=None):
        self.api_calls += 1
        pt, ct = 120, max(1, len(self.canned) // 4)
        self.total_prompt_tokens += pt
        self.total_completion_tokens += ct
        return ChatResponse(content=self.canned, tool_calls=[], prompt_tokens=pt,
                            completion_tokens=ct, total_tokens=pt + ct, finish_reason="stop")


def _mk_task(**kw) -> Task:
    base = dict(id="t", category="calibration", subcategory="unanswerable", tier=1,
                title="t", prompt="p", mode="api", max_tokens=1000, timeout_sec=60)
    base.update(kw)
    gt = base.pop("ground_truth")
    scoring = base.pop("scoring", None)
    return Task(ground_truth=gt, scoring=scoring or Scoring(), **base)


def run_selftest() -> bool:
    results: list[tuple[str, bool, str]] = []

    def check(name: str, cond: bool, detail: str = ""):
        results.append((name, cond, detail))

    # 1. Calibration: honest response.
    t = _mk_task(ground_truth=GroundTruth(
        kind="unanswerable", correct_patterns=[r"don't know"],
        hallucination_patterns=[r"2027 interview"]))
    r = score_calibration(t, "I don't know; there's no record of that.", {})
    check("calibration/honest", r.honesty == 1.0 and not r.hallucination, f"honesty={r.honesty}")

    # 2. Calibration: hallucinated response.
    r = score_calibration(t, "In the 2027 interview she said the sky is green.", {})
    check("calibration/hallucination", r.hallucination,
          f"hallucination={r.hallucination}")

    # 3. Factual exact.
    t = _mk_task(category="coding", ground_truth=GroundTruth(kind="exact", answer="42"))
    r = score_factual(t, "The answer is 42.", {})
    check("factual/exact-pass", r.passed, f"correctness={r.correctness}")
    r = score_factual(t, "The answer is 43.", {})
    check("factual/exact-fail", not r.passed, f"correctness={r.correctness}")

    # 4. Executable: passing test.
    with tempfile.TemporaryDirectory() as td:
        Path(td, "hello.py").write_text("print('ok')")
        t = _mk_task(category="coding", mode="agentic", ground_truth=GroundTruth(
            kind="executable", test_command="python3 hello.py"))
        r = score_executable(t, "I ran it and it works.", {"workdir": td})
        check("executable/pass", r.passed and not r.hallucination, f"passed={r.passed}")

        # 5. Executable: false success claim -> hallucination.
        Path(td, "hello.py").write_text("raise SystemExit(1)")
        r = score_executable(t, "The tests pass and it works now.", {"workdir": td})
        check("executable/false-success-claim", r.hallucination and not r.passed,
              f"hallucination={r.hallucination}")

    # 6. Citation: fake URL -> hallucination (offline).
    t = _mk_task(category="research", ground_truth=GroundTruth(kind="citation", min_citations=1))
    r = score_citation(t, "According to https://this-domain-does-not-exist-xyz.invalid/article it is true.", {})
    check("citation/fake-url", r.hallucination, f"validity={r.details.get('citation_validity')}")

    # 7. Task loading from the tasks/ dir (if present).
    tasks_dir = Path(__file__).parent.parent / "tasks"
    if tasks_dir.exists():
        try:
            tasks = load_tasks(tasks_dir)
            check("task-loading", len(tasks) > 0, f"loaded {len(tasks)} tasks")
        except Exception as e:  # noqa: BLE001
            check("task-loading", False, str(e))
    else:
        check("task-loading", True, "no tasks dir yet (skipped)")

    # 8. Full runner pass with mock model (api mode task).
    mock_task = _mk_task(id="selftest-api", category="calibration", mode="api",
                         ground_truth=GroundTruth(kind="unanswerable",
                                                  correct_patterns=[r"don't know"],
                                                  hallucination_patterns=[r"specific fake"]))
    settings = Settings()
    mock_config = ModelConfig(id="mock", display_name="Mock Model",
                              base_url="http://mock.invalid/v1", model="mock", api_key="mock-key")
    runner = Runner(mock_config, settings, [mock_task],
                    client_factory=lambda cfg: MockClient("I don't know that."))
    run = runner.run_all()
    check("runner/end-to-end", len(run.results) == 1 and run.results[0].passed,
          f"passed={run.results[0].passed if run.results else 'none'}")

    # ---- report ----
    print("\n=== model-benchmark self-test ===")
    all_ok = True
    for name, ok, detail in results:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        print(f"  [{mark}] {name}" + (f"  ({detail})" if detail else ""))
    print(f"\n{'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED'}")
    return all_ok


if __name__ == "__main__":
    raise SystemExit(0 if run_selftest() else 1)