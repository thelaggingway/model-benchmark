"""Config loading: model registry (models.yaml) + run settings (settings.yaml)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .clients.openai_compat import ModelConfig


@dataclass
class Settings:
    web_search: dict[str, Any] = field(default_factory=dict)
    judge_model_id: str | None = None       # references a model in models.yaml
    default_max_turns: int = 30
    results_dir: Path = Path("results")
    keep_workdirs: bool = False
    run_concurrency: int = 1                 # reserved for future parallel runs


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text())
    return data or {}


def load_models(path: Path) -> dict[str, ModelConfig]:
    """Load model registry. Returns {model_id: ModelConfig}."""
    data = _load_yaml(path)
    models: dict[str, ModelConfig] = {}
    entries = data.get("models", data if isinstance(data, list) else [])
    for entry in entries:
        if not isinstance(entry, dict) or "id" not in entry:
            continue
        pricing = entry.get("pricing", {}) or {}
        cfg = ModelConfig(
            id=entry["id"],
            display_name=entry.get("display_name", entry["id"]),
            base_url=entry.get("base_url", "https://api.openai.com/v1"),
            model=entry.get("model", entry["id"]),
            api_key_env=entry.get("api_key_env", "OPENAI_API_KEY"),
            api_key=entry.get("api_key"),
            supports_tools=bool(entry.get("supports_tools", True)),
            input_price_per_mtok=pricing.get("input_per_mtok"),
            output_price_per_mtok=pricing.get("output_per_mtok"),
            extra_headers=entry.get("extra_headers", {}) or {},
            temperature=float(entry.get("temperature", 0.0)),
            timeout_sec=int(entry.get("timeout_sec", 120)),
        )
        models[cfg.id] = cfg
    return models


def load_settings(path: Path) -> Settings:
    data = _load_yaml(path)
    return Settings(
        web_search=data.get("web_search", {}) or {},
        judge_model_id=data.get("judge_model"),
        default_max_turns=int(data.get("default_max_turns", 30)),
        results_dir=Path(data.get("results_dir", "results")),
        keep_workdirs=bool(data.get("keep_workdirs", False)),
        run_concurrency=int(data.get("run_concurrency", 1)),
    )


def resolve_judge(settings: Settings, models: dict[str, ModelConfig]) -> ModelConfig | None:
    if not settings.judge_model_id:
        return None
    return models.get(settings.judge_model_id)