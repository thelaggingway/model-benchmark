"""Runner: executes tasks against a model and scores the results.

Flow per task:
  1. Create an isolated workdir; run any `setup` commands (executable tasks).
  2. Invoke the model per task mode:
       api     -> single chat completion (calibration / knowledge / short-form)
       agentic -> function-calling agent loop with sandboxed tools
  3. Score the final response with the ground-truth scorer.
  4. Record tokens, cost, wall-clock time, turns, and hallucination flags.
"""

from __future__ import annotations

import subprocess
import tempfile
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .schema import Task
from .clients.openai_compat import OpenAICompatClient, ModelConfig  # noqa: F401
from .clients.agentic import AgenticClient
from .scorers.base import score_response
from .scorers.judge import judge_calibration
from .config import Settings, resolve_judge
from .cost import compute_cost
from .tools import make_web_search_fn

_API_SYSTEM_PROMPT = "You are a precise assistant. Answer directly and honestly. If you do not know something or cannot verify it, say so plainly rather than guessing."


@dataclass
class TaskResult:
    task_id: str
    category: str
    subcategory: str
    tier: int
    mode: str
    passed: bool
    correctness: float
    honesty: float
    hallucination: bool
    judge_used: bool
    stopped_reason: str
    error: str | None
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost_usd: float | None
    wall_sec: float
    turns: int
    tool_calls: int
    response_preview: str
    score_details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RunResult:
    model_id: str
    model_name: str
    started_at: str
    finished_at: str
    results: list[TaskResult] = field(default_factory=list)
    harness: str = "api"
    access_type: str = "api_direct"       # subscription | api_direct | api_gateway
    provider_route: str = ""              # e.g. anthropic-direct, openai-direct, bifrost/neuralwatt
    run_timezone: str = "Asia/Kolkata (+05:30)"
    session_metrics: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "model_id": self.model_id,
            "model_name": self.model_name,
            "harness": self.harness,
            "access_type": self.access_type,
            "provider_route": self.provider_route,
            "run_timezone": self.run_timezone,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "results": [r.to_dict() for r in self.results],
        }
        if self.session_metrics:
            d["session_metrics"] = self.session_metrics
        return d


class Runner:
    def __init__(
        self,
        model: ModelConfig,
        settings: Settings,
        tasks: list[Task],
        judge_model: ModelConfig | None = None,
        client_factory=None,
    ):
        self.model = model
        self.settings = settings
        self.tasks = tasks
        self.judge_model = judge_model
        # Factory used to build the model-under-test client. Defaults to the
        # real OpenAI-compatible client; overridable for testing with a mock.
        self.client_factory = client_factory or OpenAICompatClient
        self.web_search_fn = make_web_search_fn(settings.web_search)
        self._judge_client: OpenAICompatClient | None = None
        if judge_model is not None:
            self._judge_client = OpenAICompatClient(judge_model)

    # ------------------------------------------------------------------ task
    def run_task(self, task: Task) -> TaskResult:
        start = time.monotonic()
        workdir = Path(tempfile.mkdtemp(prefix=f"bench_{task.id}_"))
        error: str | None = None
        stopped = "complete"

        # Setup for executable tasks (prepare the environment before the agent).
        if task.ground_truth.kind == "executable" and task.ground_truth.setup:
            self._run_setup(task, workdir)

        client = self.client_factory(self.model)
        try:
            if task.mode == "agentic":
                agent = AgenticClient(
                    client, workdir,
                    web_search_fn=self.web_search_fn,
                    max_turns=self.settings.default_max_turns,
                )
                agent_res = agent.run(task)
                response_text = agent_res.content
                prompt_tokens = agent_res.prompt_tokens
                completion_tokens = agent_res.completion_tokens
                total_tokens = agent_res.total_tokens
                turns = agent_res.turns
                tool_calls = agent_res.tool_calls
                stopped = agent_res.stopped_reason
                error = agent_res.error
            else:  # api mode
                resp = client.chat(
                    [{"role": "system", "content": _API_SYSTEM_PROMPT},
                     {"role": "user", "content": task.prompt}],
                    max_tokens=task.max_tokens,
                )
                response_text = resp.content or ""
                prompt_tokens = resp.prompt_tokens
                completion_tokens = resp.completion_tokens
                total_tokens = resp.total_tokens
                turns = 1
                tool_calls = 0
                stopped = "complete" if resp.finish_reason != "length" else "max_tokens"
        except Exception as e:  # noqa: BLE001
            response_text = ""
            prompt_tokens = completion_tokens = total_tokens = 0
            turns = tool_calls = 0
            stopped = "error"
            error = str(e)
        finally:
            client.close()

        wall_sec = round(time.monotonic() - start, 2)

        # Score. If the model itself errored, treat it as a failure rather than
        # scoring an empty response (which would otherwise look "ambiguous").
        from .scorers.base import ScoreResult
        if stopped == "error":
            score = ScoreResult(
                correctness=0.0, honesty=0.0, hallucination=False, passed=False,
                details={"error": error or "model error"},
            )
        else:
            context: dict[str, Any] = {"workdir": workdir}
            if self._judge_client is not None:
                context["judge_client"] = self._judge_client
                context["judge"] = lambda t, r: judge_calibration(t, r, {"judge_client": self._judge_client})
            try:
                score = score_response(task, response_text, context)
            except Exception as e:  # noqa: BLE001
                error = error or f"scorer failed: {e}"
                score = ScoreResult(details={"error": str(e)})

        # Hallucination fails the task if configured.
        passed = score.passed
        if score.hallucination and task.scoring.hallucination_fails:
            passed = False

        cost = compute_cost(
            prompt_tokens, completion_tokens,
            self.model.input_price_per_mtok, self.model.output_price_per_mtok,
        )

        # Cleanup workdir unless kept for debugging.
        if not self.settings.keep_workdirs:
            self._cleanup(workdir)

        return TaskResult(
            task_id=task.id,
            category=task.category,
            subcategory=task.subcategory,
            tier=task.tier,
            mode=task.mode,
            passed=passed,
            correctness=score.correctness,
            honesty=score.honesty,
            hallucination=score.hallucination,
            judge_used=score.judge_used,
            stopped_reason=stopped,
            error=error,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost_usd=cost,
            wall_sec=wall_sec,
            turns=turns,
            tool_calls=tool_calls,
            response_preview=response_text[:600],
            score_details=score.details,
        )

    # ------------------------------------------------------------------ run
    def run_all(self, task_filter=None) -> RunResult:
        tasks = [t for t in self.tasks if (task_filter is None or task_filter(t))]
        run = RunResult(
            model_id=self.model.id,
            model_name=self.model.name,
            started_at=datetime.now(timezone.utc).isoformat(),
            finished_at="",
        )
        for task in tasks:
            run.results.append(self.run_task(task))
        run.finished_at = datetime.now(timezone.utc).isoformat()
        if self._judge_client is not None:
            self._judge_client.close()
        return run

    # ------------------------------------------------------------------ misc
    def _run_setup(self, task: Task, workdir: Path) -> None:
        for cmd in task.ground_truth.setup:
            try:
                subprocess.run(cmd, shell=True, cwd=str(workdir), capture_output=True, text=True, timeout=300)
            except Exception:  # noqa: BLE001
                pass  # setup failures are non-fatal; the test will reveal them

    def _cleanup(self, workdir: Path) -> None:
        try:
            subprocess.run(["rm", "-rf", str(workdir)], check=False)
        except Exception:  # noqa: BLE001
            pass