"""Prices as the shopper reads them."""

from __future__ import annotations


def money(cents: int) -> str:
    """A price in dollars, such as $14.50."""
    return f"${cents / 100:.2f}"
