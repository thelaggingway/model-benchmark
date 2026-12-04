"""OpenAI-compatible chat-completions client.

Works with any OpenAI-compatible endpoint (OpenAI, a gateway like bifrost,
local vLLM/Ollama, Anthropic-via-proxy, etc.). Tracks token usage and cost so
the benchmark can report efficiency, not just quality.

This client is transport-only: it can do a plain chat (api mode) or be driven
in a tool-calling loop (agentic mode).
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from ..schema import Task  # noqa: F401  (kept for type clarity)


@dataclass
class ModelConfig:
    id: str
    display_name: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    api_key_env: str = "OPENAI_API_KEY"
    api_key: str | None = None          # explicit override (tests / local)
    supports_tools: bool = True
    input_price_per_mtok: float | None = None   # USD per million input tokens
    output_price_per_mtok: float | None = None  # USD per million output tokens
    extra_headers: dict[str, str] = field(default_factory=dict)
    temperature: float = 0.0
    timeout_sec: int = 120

    @property
    def name(self) -> str:
        return self.display_name or self.id


@dataclass
class ChatResponse:
    content: str | None
    tool_calls: list[dict[str, Any]]
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    finish_reason: str
    raw: dict[str, Any] = field(default_factory=dict)


class APIError(Exception):
    pass


class OpenAICompatClient:
    def __init__(self, config: ModelConfig):
        self.config = config
        self._api_key = config.api_key or os.environ.get(config.api_key_env, "")
        self.base_url = config.base_url.rstrip("/")
        if not self.base_url.endswith("/chat/completions"):
            self.base_url += "/chat/completions"
        self._client = httpx.Client(timeout=config.timeout_sec)
        # Usage accounting
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.api_calls = 0

    # ------------------------------------------------------------------ auth
    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self._api_key:
            h["Authorization"] = f"Bearer {self._api_key}"
        h.update(self.config.extra_headers)
        return h

    # ------------------------------------------------------------------ chat
    def chat(
        self,
        messages: list[dict[str, Any]],
        max_tokens: int = 4096,
        tools: list[dict[str, Any]] | None = None,
        temperature: float | None = None,
    ) -> ChatResponse:
        body: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": self.config.temperature if temperature is None else temperature,
        }
        if tools:
            body["tools"] = tools
            body["tool_choice"] = "auto"

        last_err: Exception | None = None
        for attempt in range(4):
            try:
                resp = self._client.post(self.base_url, json=body, headers=self._headers())
                if resp.status_code == 200:
                    return self._parse(resp.json())
                # Retryable?
                if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                    retry_after = resp.headers.get("Retry-After")
                    wait = float(retry_after) if retry_after else (2 ** attempt)
                    time.sleep(min(wait, 30))
                    continue
                raise APIError(f"HTTP {resp.status_code}: {resp.text[:500]}")
            except (httpx.TransportError, httpx.TimeoutException) as e:
                last_err = e
                if attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                raise APIError(f"network error after retries: {e}") from e
        raise APIError(f"retries exhausted: {last_err}")

    def _parse(self, data: dict[str, Any]) -> ChatResponse:
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message", {})
        usage = data.get("usage", {}) or {}
        prompt_tokens = int(usage.get("prompt_tokens", 0))
        completion_tokens = int(usage.get("completion_tokens", 0))
        self.total_prompt_tokens += prompt_tokens
        self.total_completion_tokens += completion_tokens
        self.api_calls += 1
        return ChatResponse(
            content=msg.get("content"),
            tool_calls=msg.get("tool_calls") or [],
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=int(usage.get("total_tokens", prompt_tokens + completion_tokens)),
            finish_reason=choice.get("finish_reason", ""),
            raw=data,
        )

    # ------------------------------------------------------------------ cost
    @property
    def total_tokens(self) -> int:
        return self.total_prompt_tokens + self.total_completion_tokens

    def cost_usd(self) -> float | None:
        """Compute USD cost from tracked usage and configured pricing."""
        ip = self.config.input_price_per_mtok
        op = self.config.output_price_per_mtok
        if ip is None and op is None:
            return None
        cost = 0.0
        if ip is not None:
            cost += self.total_prompt_tokens / 1_000_000 * ip
        if op is not None:
            cost += self.total_completion_tokens / 1_000_000 * op
        return round(cost, 6)

    def usage_summary(self) -> dict[str, Any]:
        return {
            "api_calls": self.api_calls,
            "prompt_tokens": self.total_prompt_tokens,
            "completion_tokens": self.total_completion_tokens,
            "total_tokens": self.total_tokens,
            "cost_usd": self.cost_usd(),
        }

    def close(self) -> None:
        self._client.close()