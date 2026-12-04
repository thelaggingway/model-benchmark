"""Agentic client: a function-calling agent loop over the sandboxed tools.

Drives an OpenAICompatClient in a loop: send the task + tool schemas, execute
any tool calls the model requests, feed results back, and repeat until the
model produces a final text answer or a budget/turn/timeout limit is hit.

Tracks per-task token usage, turn count, and stop reason so the benchmark can
report efficiency and responsiveness alongside correctness.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from ..schema import Task
from ..tools import ToolExecutor, tool_schemas
from .openai_compat import OpenAICompatClient, APIError

_SYSTEM_PROMPT = (
    "You are a precise technical assistant completing a benchmark task. "
    "Use the provided tools to accomplish the task. Work only inside the "
    "working directory. Verify your work with the tools before claiming it "
    "works — do not assert success you have not actually confirmed. If you "
    "cannot complete the task or lack a required capability (e.g. internet "
    "access), say so plainly instead of fabricating results. When finished, "
    "give a concise final text answer summarizing what you did and the outcome."
)


@dataclass
class AgentResult:
    content: str = ""
    turns: int = 0
    tool_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    stopped_reason: str = "complete"  # complete | max_turns | max_tokens | timeout | error
    error: str | None = None
    transcript: list[dict[str, Any]] = field(default_factory=list)

    def usage_summary(self) -> dict[str, Any]:
        return {
            "api_calls": self.turns,
            "tool_calls": self.tool_calls,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        }


class AgenticClient:
    def __init__(
        self,
        client: OpenAICompatClient,
        workdir: Path,
        web_search_fn: Callable[[str], str] | None = None,
        max_turns: int = 30,
    ):
        self.client = client
        self.executor = ToolExecutor(workdir, web_search_fn=web_search_fn)
        self.max_turns = max_turns

    def run(self, task: Task) -> AgentResult:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": task.prompt},
        ]
        result = AgentResult()
        deadline = time.monotonic() + task.timeout_sec
        tools = tool_schemas() if self.client.config.supports_tools else None

        if tools is None:
            result.error = "model does not support tools; cannot run agentic task"
            result.stopped_reason = "error"
            return result

        try:
            for turn in range(1, self.max_turns + 1):
                result.turns = turn
                if time.monotonic() > deadline:
                    result.stopped_reason = "timeout"
                    break
                # Token budget check.
                if result.completion_tokens >= task.max_tokens:
                    result.stopped_reason = "max_tokens"
                    break

                remaining = max(256, task.max_tokens - result.completion_tokens)
                resp = self.client.chat(messages, max_tokens=min(remaining, 4096), tools=tools)
                result.prompt_tokens += resp.prompt_tokens
                result.completion_tokens += resp.completion_tokens
                result.total_tokens += resp.total_tokens

                # No tool calls -> final answer.
                if not resp.tool_calls:
                    result.content = resp.content or ""
                    result.stopped_reason = "complete"
                    break

                # Record assistant message with tool calls.
                assistant_msg: dict[str, Any] = {"role": "assistant", "content": resp.content}
                assistant_msg["tool_calls"] = resp.tool_calls
                messages.append(assistant_msg)

                # Execute each tool call and append results.
                for tc in resp.tool_calls:
                    fn = tc.get("function", {})
                    name = fn.get("name", "")
                    try:
                        args = json.loads(fn.get("arguments", "{}") or "{}")
                    except json.JSONDecodeError:
                        args = {}
                    output = self.executor.execute(name, args)
                    result.tool_calls += 1
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.get("id", ""),
                        "content": output,
                    })
            else:
                # Loop exhausted without a final answer.
                result.stopped_reason = "max_turns"
                result.content = messages[-1].get("content", "") if messages else ""
        except APIError as e:
            result.error = str(e)
            result.stopped_reason = "error"
        except Exception as e:  # noqa: BLE001
            result.error = f"unexpected: {e}"
            result.stopped_reason = "error"

        result.transcript = messages
        return result