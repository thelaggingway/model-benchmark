"""Session-log parser for Codex (~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl)."""

from __future__ import annotations

import json
from pathlib import Path

from .base import SessionMetrics


def parse_codex_session(path: Path) -> SessionMetrics:
    m = SessionMetrics(harness="codex", session_path=str(path), session_id=path.stem)
    timestamps: list[str] = []
    tool_names: set[str] = set()
    last_total_usage: dict | None = None
    record_in = record_out = record_cache_r = record_cache_w = record_reason = 0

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
        payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else {}

        if typ == "session_meta":
            if payload.get("session_id"):
                m.session_id = str(payload["session_id"])
            if payload.get("cwd"):
                m.cwd = str(payload["cwd"])
        elif typ == "turn_context":
            m.turns += 1
            if payload.get("cwd") and not m.cwd:
                m.cwd = str(payload["cwd"])
            if payload.get("model"):
                m.model = str(payload["model"])
        elif typ == "token_usage_record":
            usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
            record_in += int(usage.get("input_tokens") or 0)
            record_out += int(usage.get("output_tokens") or 0)
            record_cache_r += int(usage.get("cached_input_tokens") or 0)
            record_cache_w += int(usage.get("cache_write_input_tokens") or 0)
            record_reason += int(usage.get("reasoning_output_tokens") or 0)
            if payload.get("model") and not m.model:
                m.model = str(payload["model"])
        elif typ == "event_msg" and payload.get("type") == "token_count":
            info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
            tot = info.get("total_token_usage")
            if isinstance(tot, dict):
                last_total_usage = tot
        elif typ == "response_item":
            ptype = payload.get("type")
            if ptype in ("function_call", "custom_tool_call"):
                m.tool_calls += 1
                if payload.get("name"):
                    tool_names.add(str(payload["name"]))

    if last_total_usage:
        # Codex total_token_usage.input_tokens includes cached_input_tokens.
        raw_in = int(last_total_usage.get("input_tokens") or 0)
        cached = int(last_total_usage.get("cached_input_tokens") or 0)
        m.cache_read_tokens = cached
        m.cache_write_tokens = int(last_total_usage.get("cache_write_input_tokens") or 0)
        m.input_tokens = max(0, raw_in - cached)
        m.output_tokens = int(last_total_usage.get("output_tokens") or 0)
        m.reasoning_tokens = int(last_total_usage.get("reasoning_output_tokens") or 0)
        m.total_tokens = int(last_total_usage.get("total_tokens") or 0)
    elif record_in or record_out:
        m.cache_read_tokens = record_cache_r
        m.cache_write_tokens = record_cache_w
        m.input_tokens = max(0, record_in - record_cache_r)
        m.output_tokens = record_out
        m.reasoning_tokens = record_reason

    m.tool_names = sorted(tool_names)
    if timestamps:
        m.started_at = min(timestamps)
        m.finished_at = max(timestamps)
    return m.finalize()


def find_codex_sessions(cwd: Path, since_epoch: float | None = None) -> list[Path]:
    root = Path.home() / ".codex" / "sessions"
    if not root.exists():
        return []
    target = str(cwd.resolve())
    matches: list[Path] = []
    for f in root.rglob("*.jsonl"):
        if since_epoch is not None and f.stat().st_mtime < since_epoch:
            continue
        # Peek first few lines for session_meta.cwd
        try:
            with f.open(errors="replace") as fh:
                for _ in range(12):
                    line = fh.readline()
                    if not line:
                        break
                    obj = json.loads(line)
                    if obj.get("type") in ("session_meta", "turn_context"):
                        fcwd = (obj.get("payload") or {}).get("cwd", "")
                        if fcwd == target or fcwd.startswith(target + "/"):
                            matches.append(f)
                            break
        except Exception:
            continue
    return sorted(matches, key=lambda p: p.stat().st_mtime)
