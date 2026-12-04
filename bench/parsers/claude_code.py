"""Session-log parser for Claude Code (~/.claude/projects/<encoded-cwd>/*.jsonl)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import SessionMetrics, encode_claude_cwd


def parse_claude_session(path: Path) -> SessionMetrics:
    m = SessionMetrics(harness="claude", session_path=str(path), session_id=path.stem)
    seen_msg_usage: dict[str, dict] = {}
    timestamps: list[str] = []
    tool_names: set[str] = set()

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
        if not m.cwd and isinstance(obj.get("cwd"), str):
            m.cwd = obj["cwd"]

        if obj.get("type") == "assistant" and isinstance(obj.get("message"), dict):
            msg = obj["message"]
            if msg.get("model"):
                m.model = msg["model"]
            msg_id = msg.get("id") or f"anon_{len(seen_msg_usage)}"
            usage = msg.get("usage")
            if isinstance(usage, dict):
                # Keep the latest usage snapshot per message.id to avoid double-counting streaming chunks.
                seen_msg_usage[msg_id] = usage
            content = msg.get("content")
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        m.tool_calls += 1
                        if block.get("name"):
                            tool_names.add(str(block["name"]))

        if obj.get("type") == "cost-state" and isinstance(obj.get("totalCostUSD"), (int, float)):
            m.cost_usd = float(obj["totalCostUSD"])

    for usage in seen_msg_usage.values():
        m.input_tokens += int(usage.get("input_tokens") or 0)
        m.output_tokens += int(usage.get("output_tokens") or 0)
        m.cache_read_tokens += int(usage.get("cache_read_input_tokens") or 0)
        m.cache_write_tokens += int(usage.get("cache_creation_input_tokens") or 0)

    m.turns = len(seen_msg_usage)
    m.tool_names = sorted(tool_names)
    if timestamps:
        m.started_at = min(timestamps)
        m.finished_at = max(timestamps)
    return m.finalize()


def find_claude_sessions(cwd: Path, since_epoch: float | None = None) -> list[Path]:
    root = Path.home() / ".claude" / "projects"
    if not root.exists():
        return []
    target_prefix = encode_claude_cwd(str(cwd.resolve()))
    matches: list[Path] = []
    for proj_dir in root.iterdir():
        if not proj_dir.is_dir():
            continue
        if proj_dir.name == target_prefix or proj_dir.name.startswith(target_prefix + "-"):
            for f in proj_dir.glob("*.jsonl"):
                if since_epoch is None or f.stat().st_mtime >= since_epoch:
                    matches.append(f)
    return sorted(matches, key=lambda p: p.stat().st_mtime)
