"""Session-log parser for OpenCode (~/.local/share/opencode/opencode.db)."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .base import SessionMetrics, ms_to_iso


DEFAULT_DB = Path.home() / ".local" / "share" / "opencode" / "opencode.db"


def parse_opencode_session(
    session_id: str | None = None,
    db_path: Path | None = None,
    cwd: Path | None = None,
    since_epoch: float | None = None,
) -> list[SessionMetrics]:
    """Query OpenCode's SQLite DB for matching sessions."""
    db = db_path or DEFAULT_DB
    if not db.exists():
        return []

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows = []
        if session_id:
            rows = con.execute(
                "SELECT * FROM session_v2 WHERE id = ?",
                (session_id,),
            ).fetchall()
        elif cwd is not None:
            target = str(cwd.resolve())
            since_ms = int(since_epoch * 1000) if since_epoch else 0
            rows = con.execute(
                """
                SELECT * FROM session_v2
                WHERE (directory = ? OR directory LIKE ?)
                  AND time_updated >= ?
                ORDER BY time_created ASC
                """,
                (target, target + "/%", since_ms),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT * FROM session_v2 ORDER BY time_updated DESC LIMIT 1"
            ).fetchall()

        out: list[SessionMetrics] = []
        for r in rows:
            sid = r["id"]
            # Count assistant turns and tool calls from session_message / session_part
            turns = 0
            tool_calls = 0
            tool_names: set[str] = set()
            model = r["model"] or ""
            if isinstance(model, str) and model.strip().startswith("{"):
                try:
                    mj = json.loads(model)
                    model = mj.get("id") or mj.get("modelID") or model
                except Exception:
                    pass
            for mrow in con.execute(
                "SELECT type, data FROM session_message WHERE session_id = ?", (sid,)
            ):
                try:
                    md = json.loads(mrow["data"])
                except Exception:
                    continue
                if md.get("tokens") or mrow["type"] == "assistant":
                    turns += 1
                if not model and md.get("model"):
                    mv = md["model"]
                    model = mv.get("modelID", "") if isinstance(mv, dict) else str(mv)
            for prow in con.execute(
                "SELECT data FROM session_part WHERE session_id = ?", (sid,)
            ):
                try:
                    pd = json.loads(prow["data"])
                except Exception:
                    continue
                if pd.get("type") in ("tool", "tool-invocation", "tool_use"):
                    tool_calls += 1
                    tname = pd.get("tool") or pd.get("name")
                    if tname:
                        tool_names.add(str(tname))

            t_created = r["time_created"] or 0
            t_updated = r["time_updated"] or 0
            wall_sec = round(max(0.0, (t_updated - t_created) / 1000.0), 2) if (t_created and t_updated) else 0.0
            cost = float(r["cost"]) if (r["cost"] is not None and float(r["cost"]) > 0) else None

            m = SessionMetrics(
                harness="opencode",
                session_id=sid,
                session_path=f"{db}#{sid}",
                model=str(model),
                cwd=r["directory"] or "",
                input_tokens=int(r["tokens_input"] or 0),
                output_tokens=int(r["tokens_output"] or 0),
                cache_read_tokens=int(r["tokens_cache_read"] or 0),
                cache_write_tokens=int(r["tokens_cache_write"] or 0),
                reasoning_tokens=int(r["tokens_reasoning"] or 0),
                cost_usd=cost,
                wall_sec=wall_sec,
                turns=turns,
                tool_calls=tool_calls,
                started_at=ms_to_iso(t_created),
                finished_at=ms_to_iso(t_updated),
                tool_names=sorted(tool_names),
            )
            out.append(m.finalize())
        return out
    finally:
        con.close()
