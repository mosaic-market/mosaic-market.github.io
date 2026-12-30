"""Discount codes."""

from __future__ import annotations

DISCOUNTS = {"MOSAIC10": 0.10, "TILE25": 0.25}


def is_known_code(code: str) -> bool:
    """Whether the shop has this discount code, in any case."""
    return code.upper() in DISCOUNTS


def price_with_code(cents: int, code: str | None) -> int:
    """The price with the discount of a known code taken off. No code means the full price."""
    return round(cents * (1 - DISCOUNTS[code.upper()])) if code else cents
