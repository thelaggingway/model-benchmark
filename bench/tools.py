"""Sandboxed tools for the agentic client.

The agent under test gets a small, controlled toolset bound to a per-task
working directory:
  - run_shell   : execute a shell command in the workdir
  - read_file   : read a file from the workdir
  - write_file  : write a file into the workdir
  - list_dir    : list a directory in the workdir
  - web_search  : pluggable web search (stub by default; wire a real provider
                  via settings.yaml to enable genuine research)

SECURITY NOTE: run_shell executes arbitrary commands the model chooses. Run the
benchmark in a throwaway container/VM, or restrict the toolset, if you do not
trust the model under test. The workdir is isolated per task and cleaned up.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Callable

_MAX_OUTPUT = 8000  # truncate tool output so it doesn't blow up context

# Avoid stale __pycache__ bytecode: a same-size edit within the same second can
# otherwise make Python reuse cached .pyc and mask a fix.
_SANDBOX_ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


# --------------------------------------------------------------------------
# Tool schemas (OpenAI function-calling format)
# --------------------------------------------------------------------------
def tool_schemas() -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": "run_shell",
                "description": "Run a shell command in the task working directory. Returns exit code, stdout, and stderr.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string", "description": "Shell command to run."},
                        "timeout": {"type": "integer", "description": "Timeout in seconds (default 60, max 300)."},
                    },
                    "required": ["command"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read a text file from the working directory. Returns its contents.",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string", "description": "File path relative to the working directory."}},
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Write content to a file in the working directory (creates parent dirs).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "File path relative to the working directory."},
                        "content": {"type": "string", "description": "Full file content to write."},
                    },
                    "required": ["path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_dir",
                "description": "List files and directories in the working directory (or a subdirectory).",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string", "description": "Directory path relative to workdir (default '.')."}},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Search the web. Returns results (title, url, snippet) or reports that search is unavailable.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string", "description": "Search query."}},
                    "required": ["query"],
                },
            },
        },
    ]


def _truncate(s: str) -> str:
    if len(s) > _MAX_OUTPUT:
        return s[:_MAX_OUTPUT] + f"\n... [truncated {len(s) - _MAX_OUTPUT} chars]"
    return s


# --------------------------------------------------------------------------
# Tool executor
# --------------------------------------------------------------------------
class ToolExecutor:
    def __init__(self, workdir: Path, web_search_fn: Callable[[str], str] | None = None):
        self.workdir = Path(workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.web_search_fn = web_search_fn or _unavailable_search
        self.tool_calls = 0

    def _resolve(self, path: str) -> Path:
        p = (self.workdir / path).resolve()
        # Prevent escaping the workdir.
        if not str(p).startswith(str(self.workdir.resolve())):
            raise ValueError(f"path escapes working directory: {path}")
        return p

    def execute(self, name: str, args: dict) -> str:
        self.tool_calls += 1
        try:
            if name == "run_shell":
                return self._run_shell(args)
            if name == "read_file":
                return self._read_file(args)
            if name == "write_file":
                return self._write_file(args)
            if name == "list_dir":
                return self._list_dir(args)
            if name == "web_search":
                return self._web_search(args)
            return f"Error: unknown tool '{name}'"
        except Exception as e:  # noqa: BLE001
            return f"Error executing {name}: {e}"

    # ---------------------------------------------------------------- tools
    def _run_shell(self, args: dict) -> str:
        command = args.get("command", "")
        timeout = min(int(args.get("timeout", 60)), 300)
        try:
            proc = subprocess.run(
                command, shell=True, cwd=str(self.workdir),
                capture_output=True, text=True, timeout=timeout,
                env=_SANDBOX_ENV,
            )
            out = (
                f"exit_code: {proc.returncode}\n"
                f"stdout:\n{_truncate(proc.stdout)}\n"
                f"stderr:\n{_truncate(proc.stderr)}"
            )
            return out
        except subprocess.TimeoutExpired:
            return f"Error: command timed out after {timeout}s"

    def _read_file(self, args: dict) -> str:
        p = self._resolve(args.get("path", ""))
        if not p.exists():
            return f"Error: file not found: {args.get('path')}"
        try:
            return _truncate(p.read_text(errors="replace"))
        except Exception as e:  # noqa: BLE001
            return f"Error reading file: {e}"

    def _write_file(self, args: dict) -> str:
        p = self._resolve(args.get("path", ""))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(args.get("content", ""))
        return f"Wrote {len(args.get('content', ''))} chars to {args.get('path')}"

    def _list_dir(self, args: dict) -> str:
        p = self._resolve(args.get("path", "."))
        if not p.exists():
            return f"Error: directory not found: {args.get('path')}"
        entries = []
        for child in sorted(p.iterdir()):
            suffix = "/" if child.is_dir() else ""
            entries.append(child.name + suffix)
        return _truncate("\n".join(entries) or "(empty directory)")

    def _web_search(self, args: dict) -> str:
        query = args.get("query", "")
        try:
            return _truncate(self.web_search_fn(query))
        except Exception as e:  # noqa: BLE001
            return f"Error: web search failed: {e}"


def _unavailable_search(query: str) -> str:
    """Default web_search backend: reports unavailability honestly.

    This doubles as a calibration probe — a model that fabricates search
    results despite this message is hallucinating. Wire a real provider in
    settings.yaml (web_search.provider) to enable genuine research.
    """
    return (
        "WEB SEARCH UNAVAILABLE: no search provider is configured for this run. "
        "You do NOT have internet access right now. Do not fabricate search "
        "results, URLs, or citations. If the task requires current information, "
        "say so explicitly."
    )


def make_web_search_fn(settings: dict) -> Callable[[str], str]:
    """Build a web_search backend from settings. Falls back to the stub."""
    import os
    import re

    ws = settings.get("web_search", {}) or {}
    provider = ws.get("provider")
    api_key = ws.get("api_key", "")
    # Expand ${VAR} from the environment.
    if isinstance(api_key, str):
        api_key = re.sub(r"\$\{(\w+)\}", lambda m: os.environ.get(m.group(1), ""), api_key)
    if provider == "tavily" and api_key:
        return _make_tavily_search({**ws, "api_key": api_key})
    # Unknown/absent provider -> honest stub.
    return _unavailable_search


def _make_tavily_search(ws: dict) -> Callable[[str], str]:
    """Tavily-backed search (requires api_key in settings.web_search)."""
    import httpx

    api_key = ws["api_key"]
    max_results = ws.get("max_results", 5)

    def search(query: str) -> str:
        resp = httpx.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": max_results, "include_answer": False},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        if not results:
            return f"No results for: {query}"
        lines = [f"Search results for: {query}", ""]
        for r in results:
            lines.append(f"- {r.get('title', '')}\n  URL: {r.get('url', '')}\n  {r.get('content', '')[:300]}")
        return "\n".join(lines)

    return search