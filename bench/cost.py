"""Token/cost accounting helpers."""

from __future__ import annotations


def compute_cost(
    prompt_tokens: int,
    completion_tokens: int,
    input_price_per_mtok: float | None,
    output_price_per_mtok: float | None,
) -> float | None:
    """USD cost from token counts and per-million-token pricing. None if unpriced."""
    if input_price_per_mtok is None and output_price_per_mtok is None:
        return None
    cost = 0.0
    if input_price_per_mtok is not None:
        cost += prompt_tokens / 1_000_000 * input_price_per_mtok
    if output_price_per_mtok is not None:
        cost += completion_tokens / 1_000_000 * output_price_per_mtok
    return round(cost, 6)