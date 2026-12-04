"""Unified entry point for parsing session logs across all supported harnesses."""

from __future__ import annotations

from pathlib import Path

from .base import SessionMetrics, aggregate_sessions
from .claude_code import parse_claude_session, find_claude_sessions
from .codex import parse_codex_session, find_codex_sessions
from .pi import parse_pi_session, find_pi_sessions
from .opencode import parse_opencode_session
from .vibe import parse_vibe_session, find_vibe_sessions
from .antigravity import parse_antigravity_session, find_antigravity_sessions

SUPPORTED_HARNESSES = ("claude", "codex", "pi", "opencode", "vibe", "antigravity")


def parse_session_file(harness: str, session_path: Path | str) -> SessionMetrics:
    h = harness.lower().strip()
    if h == "opencode":
        # session_path may be a session_id (ses_...) or db_path#session_id
        s = str(session_path)
        if "#" in s:
            db_s, sid = s.split("#", 1)
            res = parse_opencode_session(session_id=sid, db_path=Path(db_s))
        elif s.startswith("ses_"):
            res = parse_opencode_session(session_id=s)
        else:
            res = parse_opencode_session(db_path=Path(s))
        return res[0] if res else SessionMetrics(harness="opencode")

    p = Path(session_path)
    if h == "claude":
        return parse_claude_session(p)
    if h == "codex":
        return parse_codex_session(p)
    if h == "pi":
        return parse_pi_session(p)
    if h == "vibe":
        return parse_vibe_session(p)
    if h == "antigravity":
        return parse_antigravity_session(p)
    raise ValueError(f"unsupported harness: {harness!r}. Choose from: {', '.join(SUPPORTED_HARNESSES)}")


def auto_discover_metrics(
    harness: str,
    cwd: Path,
    since_epoch: float | None = None,
    explicit_sessions: list[str] | None = None,
) -> SessionMetrics:
    """Discover and aggregate session metrics for a harness run in `cwd`."""
    h = harness.lower().strip()
    if explicit_sessions:
        parsed = [parse_session_file(h, sp) for sp in explicit_sessions]
        return aggregate_sessions(parsed, harness=h)

    if h == "opencode":
        sessions = parse_opencode_session(cwd=cwd, since_epoch=since_epoch)
        return aggregate_sessions(sessions, harness=h)

    finder = {
        "claude": find_claude_sessions,
        "codex": find_codex_sessions,
        "pi": find_pi_sessions,
        "vibe": find_vibe_sessions,
        "antigravity": find_antigravity_sessions,
    }.get(h)
    if finder is None:
        return SessionMetrics(harness=h)

    paths = finder(cwd, since_epoch=since_epoch)
    parsed = [parse_session_file(h, p) for p in paths]
    return aggregate_sessions(parsed, harness=h)
