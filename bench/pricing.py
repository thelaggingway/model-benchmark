"""TokenWatch (https://tokenwatch.wyrdwerk.com) live pricing sync and cost estimation.

Fetches the public TokenWatch pricing catalog, caches a compact index in
`config/pricing.json`, and resolves exact provider+model or canonical model
pricing (input, cache_read, cache_write, output USD per 1M tokens).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import httpx

TOKENWATCH_URL = "https://tokenwatch.wyrdwerk.com/pricing.json"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PRICING_PATH = PROJECT_ROOT / "config" / "pricing.json"

# Prefer canonical/first-party providers when a run doesn't specify a gateway provider
_PREFERRED_PROVIDERS = ("anthropic", "openai", "google", "deepseek", "mistral", "xai", "z-ai", "moonshotai", "deepinfra")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def sync_tokenwatch_pricing(out_path: Path | None = None, url: str = TOKENWATCH_URL) -> dict[str, Any]:
    """Fetch live pricing from TokenWatch and write a compact lookup index."""
    resp = httpx.get(url, timeout=30, follow_redirects=True)
    resp.raise_for_status()
    raw = resp.json()

    entries: list[dict[str, Any]] = []
    for m in raw.get("models", []):
        p = m.get("pricing") or {}
        if p.get("input") is None and p.get("output") is None:
            continue
        mid = str(m.get("id") or "")
        prov = str(m.get("provider") or "")
        slug = mid.split("/")[-1].split(":")[0]
        entries.append({
            "provider": prov,
            "id": mid,
            "slug": slug,
            "slug_norm": _norm(slug),
            "provider_norm": _norm(prov),
            "input": p.get("input"),
            "output": p.get("output"),
            "cache_read": p.get("cache_read"),
            "cache_write": p.get("cache_write"),
        })

    payload = {
        "source": url,
        "generated_at": raw.get("generated_at", ""),
        "model_count": len(entries),
        "entries": entries,
    }
    target = out_path or DEFAULT_PRICING_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2))
    return payload


def load_pricing_catalog(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or DEFAULT_PRICING_PATH
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text())
        return data.get("entries", []) if isinstance(data, dict) else []
    except Exception:
        return []


def match_model_pricing(model_name: str, entries: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Match a harness model string (e.g. 'neuralwatt/deepseek-v4.1-flash', 'gemini-4-neon-medium')
    to the best TokenWatch entry.
    """
    if not model_name or not entries:
        return None

    cleaned = model_name.strip()
    for prefix in ("bifrost/",):
        if cleaned.lower().startswith(prefix):
            cleaned = cleaned[len(prefix):]

    req_provider = ""
    req_model = cleaned
    if "/" in cleaned:
        req_provider, req_model = cleaned.split("/", 1)
    # Strip Antigravity effort suffixes like -medium / -high / -low
    req_model_base = re.sub(r"-(low|medium|high|xhigh)$", "", req_model, flags=re.IGNORECASE)

    target_norm = _norm(req_model)
    base_norm = _norm(req_model_base)
    prov_norm = _norm(req_provider)

    def score_entry(e: dict[str, Any]) -> tuple[int, int, int, float]:
        sn = e["slug_norm"]
        pn = e["provider_norm"]
        # Exact slug match > base slug match > substring match
        if sn == target_norm:
            slug_score = 3
        elif sn == base_norm:
            slug_score = 2
        elif base_norm and (base_norm in sn or sn in base_norm):
            slug_score = 1
        else:
            return (0, 0, 0, 0.0)

        # Provider match
        if prov_norm and (pn == prov_norm or prov_norm in pn or pn in prov_norm):
            prov_score = 3
        elif not prov_norm and pn in _PREFERRED_PROVIDERS:
            prov_score = 2
        elif ":flex" not in e["id"].lower() and ":batch" not in e["id"].lower():
            prov_score = 1
        else:
            prov_score = 0

        # Avoid :flex / :batch unless explicitly requested
        non_flex = 0 if (":flex" in e["id"].lower() or ":batch" in e["id"].lower()) else 1
        # Prefer entries that have cache_read populated
        has_cache = 1 if e.get("cache_read") is not None else 0
        return (slug_score, prov_score, non_flex + has_cache, -(abs(len(sn) - len(base_norm))))

    best = None
    best_key = (0, 0, 0, -9999.0)
    for e in entries:
        k = score_entry(e)
        if k[0] > 0 and k > best_key:
            best_key = k
            best = e
    return best


def estimate_cost_tokenwatch(
    model_name: str,
    input_tokens: int,
    cache_read_tokens: int,
    cache_write_tokens: int,
    output_tokens: int,
    entries: list[dict[str, Any]],
) -> tuple[float | None, dict[str, Any] | None]:
    match = match_model_pricing(model_name, entries)
    if not match:
        return None, None
    in_rate = float(match["input"] or 0.0)
    out_rate = float(match["output"] or 0.0)
    cr_rate = float(match["cache_read"]) if match.get("cache_read") is not None else in_rate * 0.25
    cw_rate = float(match["cache_write"]) if match.get("cache_write") is not None else in_rate
    usd = (
        input_tokens * in_rate
        + cache_read_tokens * cr_rate
        + cache_write_tokens * cw_rate
        + output_tokens * out_rate
    ) / 1_000_000.0
    return round(usd, 6), {
        "provider": match["provider"],
        "id": match["id"],
        "input_per_mtok": in_rate,
        "cache_read_per_mtok": cr_rate,
        "cache_write_per_mtok": cw_rate,
        "output_per_mtok": out_rate,
    }
