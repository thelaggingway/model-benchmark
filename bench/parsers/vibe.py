"""Session-log parser for Mistral Vibe (~/.vibe/logs/session/unified/<id>/)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import SessionMetrics


def parse_vibe_session(path: Path) -> SessionMetrics:
    """Parse a Vibe session directory or meta.json file."""
    session_dir = path.parent if path.is_file() else path
    meta_file = session_dir / "meta.json"
    m = SessionMetrics(harness="vibe", session_path=str(session_dir), session_id=session_dir.name)

    if meta_file.exists():
        try:
            meta = json.loads(meta_file.read_text(errors="replace"))
        except Exception:
            meta = {}
        m.session_id = str(meta.get("session_id") or m.session_id)
        m.started_at = str(meta.get("start_time") or "")
        m.finished_at = str(meta.get("end_time") or "")
        env = meta.get("environment") if isinstance(meta.get("environment"), dict) else {}
        m.cwd = str(env.get("working_directory") or meta.get("origin_directory") or "")
        cfg = meta.get("config") if isinstance(meta.get("config"), dict) else {}
        m.model = str(cfg.get("active_model") or cfg.get("model_name") or "")
        if isinstance(meta.get("context_tokens"), int):
            m.input_tokens = meta["context_tokens"]
        stats = meta.get("stats") if isinstance(meta.get("stats"), dict) else {}
        if stats:
            m.input_tokens = int(stats.get("session_prompt_tokens") or stats.get("input_tokens") or m.input_tokens)
            m.output_tokens = int(stats.get("session_completion_tokens") or stats.get("output_tokens") or 0)
            m.turns = int(stats.get("steps") or stats.get("turns") or 0)
            if isinstance(stats.get("session_cost"), (int, float)) and stats["session_cost"] > 0:
                m.cost_usd = float(stats["session_cost"])

    # Scan chunks/ if present for more granular usage & tool calls.
    chunks_dir = session_dir / "chunks"
    if chunks_dir.is_dir():
        in_sum = out_sum = cache_r = cache_w = 0
        tool_names: set[str] = set()
        for cf in sorted(chunks_dir.glob("*.json*")):
            for line in cf.read_text(errors="replace").splitlines():
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if not isinstance(obj, dict):
                    continue
                usage = obj.get("usage")
                if isinstance(usage, dict):
                    in_sum += int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
                    out_sum += int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
                    cache_r += int(usage.get("cache_read_tokens") or usage.get("cached_tokens") or 0)
                    cache_w += int(usage.get("cache_write_tokens") or 0)
                    m.turns += 1
                if obj.get("type") in ("tool_call", "tool_use") or obj.get("tool_calls"):
                    tcs = obj.get("tool_calls") or [obj]
                    for tc in tcs:
                        if isinstance(tc, dict):
                            m.tool_calls += 1
                            fn = tc.get("function") if isinstance(tc.get("function"), dict) else {}
                            name = tc.get("name") or fn.get("name")
                            if name:
                                tool_names.add(str(name))
        if in_sum or out_sum:
            m.input_tokens = in_sum
            m.output_tokens = out_sum
            m.cache_read_tokens = cache_r
            m.cache_write_tokens = cache_w
        m.tool_names = sorted(tool_names)

    return m.finalize()


def find_vibe_sessions(cwd: Path, since_epoch: float | None = None) -> list[Path]:
    root = Path.home() / ".vibe" / "logs" / "session" / "unified"
    if not root.exists():
        return []
    target = str(cwd.resolve())
    matches: list[Path] = []
    for d in root.iterdir():
        meta_file = d / "meta.json"
        if not meta_file.is_file():
            continue
        if since_epoch is not None and meta_file.stat().st_mtime < since_epoch:
            continue
        try:
            meta = json.loads(meta_file.read_text(errors="replace"))
            env = meta.get("environment") or {}
            fcwd = str(env.get("working_directory") or meta.get("origin_directory") or "")
            if fcwd == target or fcwd.startswith(target + "/"):
                matches.append(d)
        except Exception:
            continue
    return sorted(matches, key=lambda p: (p / "meta.json").stat().st_mtime)
