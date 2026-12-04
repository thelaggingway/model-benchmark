"""Session-log parser for Pi (~/.pi/agent/sessions/<encoded-cwd>/*.jsonl)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import SessionMetrics, encode_pi_cwd


def parse_pi_session(path: Path) -> SessionMetrics:
    m = SessionMetrics(harness="pi", session_path=str(path), session_id=path.stem)
    timestamps: list[str] = []
    tool_names: set[str] = set()
    cost_sum = 0.0
    has_cost = False

    for line in path.read_text(errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        ts = obj.get("timestamp")
        if isinstance(ts, str):
            timestamps.append(ts)

        typ = obj.get("type")
        if typ == "session":
            if obj.get("id"):
                m.session_id = str(obj["id"])
            if obj.get("cwd"):
                m.cwd = str(obj["cwd"])
        elif typ == "model_change" and obj.get("modelId"):
            m.model = str(obj["modelId"])
        elif typ == "message" and isinstance(obj.get("message"), dict):
            msg = obj["message"]
            if msg.get("role") == "assistant":
                m.turns += 1
                if msg.get("model"):
                    m.model = str(msg["model"])
                usage = msg.get("usage")
                if isinstance(usage, dict):
                    m.input_tokens += int(usage.get("input") or 0)
                    m.output_tokens += int(usage.get("output") or 0)
                    m.cache_read_tokens += int(usage.get("cacheRead") or 0)
                    m.cache_write_tokens += int(usage.get("cacheWrite") or 0)
                    m.reasoning_tokens += int(usage.get("reasoning") or 0)
                    m.total_tokens += int(usage.get("totalTokens") or 0)
                    cost = usage.get("cost")
                    if isinstance(cost, dict) and isinstance(cost.get("total"), (int, float)):
                        if cost["total"] > 0:
                            has_cost = True
                        cost_sum += float(cost["total"])
                content = msg.get("content")
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "toolCall":
                            m.tool_calls += 1
                            if block.get("name"):
                                tool_names.add(str(block["name"]))

    if has_cost:
        m.cost_usd = round(cost_sum, 6)
    m.tool_names = sorted(tool_names)
    if timestamps:
        m.started_at = min(timestamps)
        m.finished_at = max(timestamps)
    return m.finalize()


def find_pi_sessions(cwd: Path, since_epoch: float | None = None) -> list[Path]:
    root = Path.home() / ".pi" / "agent" / "sessions"
    if not root.exists():
        return []
    prefix = encode_pi_cwd(str(cwd.resolve())).rstrip("-")
    matches: list[Path] = []
    for d in root.iterdir():
        if not d.is_dir():
            continue
        if d.name.startswith(prefix):
            for f in d.glob("*.jsonl"):
                if since_epoch is None or f.stat().st_mtime >= since_epoch:
                    matches.append(f)
    return sorted(matches, key=lambda p: p.stat().st_mtime)
