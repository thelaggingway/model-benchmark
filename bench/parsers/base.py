"""Base data model and helpers for harness session-log parsers."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any


@dataclass
class SessionMetrics:
    harness: str
    session_id: str = ""
    session_path: str = ""
    model: str = ""
    cwd: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    reasoning_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float | None = None
    wall_sec: float = 0.0
    turns: int = 0
    tool_calls: int = 0
    started_at: str = ""
    finished_at: str = ""
    tool_names: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def finalize(self) -> "SessionMetrics":
        if self.total_tokens == 0:
            self.total_tokens = (
                self.input_tokens
                + self.output_tokens
                + self.cache_read_tokens
                + self.cache_write_tokens
            )
        if self.wall_sec <= 0 and self.started_at and self.finished_at:
            dt = _diff_iso_seconds(self.started_at, self.finished_at)
            if dt is not None and dt >= 0:
                self.wall_sec = round(dt, 2)
        return self

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def aggregate_sessions(sessions: list[SessionMetrics], harness: str = "") -> SessionMetrics:
    """Combine multiple per-task sessions into one run-level SessionMetrics."""
    if not sessions:
        return SessionMetrics(harness=harness)
    if len(sessions) == 1:
        return sessions[0]
    models = sorted({s.model for s in sessions if s.model})
    costs = [s.cost_usd for s in sessions if s.cost_usd is not None]
    starts = sorted(s.started_at for s in sessions if s.started_at)
    ends = sorted(s.finished_at for s in sessions if s.finished_at)
    tool_names: list[str] = []
    for s in sessions:
        for tn in s.tool_names:
            if tn not in tool_names:
                tool_names.append(tn)
    agg = SessionMetrics(
        harness=harness or sessions[0].harness,
        session_id=",".join(s.session_id for s in sessions if s.session_id),
        session_path=";".join(s.session_path for s in sessions if s.session_path),
        model=", ".join(models),
        cwd=sessions[0].cwd,
        input_tokens=sum(s.input_tokens for s in sessions),
        output_tokens=sum(s.output_tokens for s in sessions),
        cache_read_tokens=sum(s.cache_read_tokens for s in sessions),
        cache_write_tokens=sum(s.cache_write_tokens for s in sessions),
        reasoning_tokens=sum(s.reasoning_tokens for s in sessions),
        total_tokens=sum(s.total_tokens for s in sessions),
        cost_usd=round(sum(costs), 6) if costs else None,
        wall_sec=round(sum(s.wall_sec for s in sessions), 2),
        turns=sum(s.turns for s in sessions),
        tool_calls=sum(s.tool_calls for s in sessions),
        started_at=starts[0] if starts else "",
        finished_at=ends[-1] if ends else "",
        tool_names=tool_names,
        extra={"session_count": len(sessions)},
    )
    return agg.finalize()


def parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        s = ts.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.fromisoformat(s)
    except Exception:
        return None


def _diff_iso_seconds(start: str, end: str) -> float | None:
    a, b = parse_iso(start), parse_iso(end)
    if a is None or b is None:
        return None
    if a.tzinfo is None:
        a = a.replace(tzinfo=timezone.utc)
    if b.tzinfo is None:
        b = b.replace(tzinfo=timezone.utc)
    return (b - a).total_seconds()


def ms_to_iso(ms: int | float | None) -> str:
    if not ms:
        return ""
    try:
        return datetime.fromtimestamp(float(ms) / 1000.0, tz=timezone.utc).isoformat()
    except Exception:
        return ""


def encode_claude_cwd(cwd: str) -> str:
    """Claude Code encodes /home/user/foo as -home-user-foo."""
    return cwd.rstrip("/").replace("/", "-").replace(".", "-")


def encode_pi_cwd(cwd: str) -> str:
    """Pi encodes /home/user/foo as --home-user-foo--."""
    cleaned = cwd.strip("/").replace("/", "-")
    return f"--{cleaned}--"
