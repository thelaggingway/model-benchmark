"""Session-log parser for Antigravity (both T3 Code ACP and standalone agy)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import SessionMetrics


def parse_antigravity_session(path: Path) -> SessionMetrics:
    """Parse an Antigravity transcript.jsonl (or brain/<id> directory)."""
    if path.is_dir():
        candidate = path / ".system_generated" / "logs" / "transcript.jsonl"
        if candidate.exists():
            path = candidate
    # Conversation id is typically .../brain/<conv-id>/.system_generated/logs/transcript.jsonl
    conv_id = path.parent.parent.parent.name if path.name == "transcript.jsonl" else path.stem
    m = SessionMetrics(harness="antigravity", session_path=str(path), session_id=conv_id)
    timestamps: list[str] = []
    tool_names: set[str] = set()

    for line in path.read_text(errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        ts = obj.get("created_at") or obj.get("timestamp")
        if isinstance(ts, str):
            timestamps.append(ts)

        if obj.get("type") == "PLANNER_RESPONSE":
            m.turns += 1
            if obj.get("model"):
                m.model = str(obj["model"])
            m.input_tokens += int(obj.get("input_tokens") or 0)
            m.cache_read_tokens += int(obj.get("cache_read_tokens") or 0)
            m.cache_write_tokens += int(obj.get("cache_write_tokens") or 0)
            m.output_tokens += int(obj.get("output_tokens") or 0)
            m.reasoning_tokens += int(obj.get("reasoning_tokens") or 0)
            tcs = obj.get("tool_calls")
            if isinstance(tcs, list):
                for tc in tcs:
                    m.tool_calls += 1
                    if isinstance(tc, dict) and tc.get("name"):
                        tool_names.add(str(tc["name"]))

    m.tool_names = sorted(tool_names)
    if timestamps:
        m.started_at = min(timestamps)
        m.finished_at = max(timestamps)
    return m.finalize()


def find_antigravity_sessions(cwd: Path, since_epoch: float | None = None) -> list[Path]:
    """Find Antigravity transcripts mentioning the target cwd, modified since since_epoch."""
    home = Path.home()
    roots = [
        home / ".gemini" / "antigravity" / "brain",
        home / ".gemini" / "antigravity-cli" / "brain",
        *(home / ".t3" / "userdata" / "providers" / "antigravity").glob("*/antigravity-acp/brain"),
    ]
    target = str(cwd.resolve())
    matches: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        for tf in root.glob("*/.system_generated/logs/transcript.jsonl"):
            if since_epoch is not None and tf.stat().st_mtime < since_epoch:
                continue
            try:
                head = tf.read_text(errors="replace")[:32000]
                if target in head:
                    matches.append(tf)
            except Exception:
                continue
    return sorted(matches, key=lambda p: p.stat().st_mtime)
