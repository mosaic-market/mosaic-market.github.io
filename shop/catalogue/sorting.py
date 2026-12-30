"""The orders a shopper can sort the patterns in."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from shop.catalogue.pattern import Pattern
from shop.money import money

DEFAULT_ORDER = "az"


@dataclass(frozen=True)
class SortOrder:
    """One choice in the Sort list."""

    label: str
    by_price: bool
    backwards: bool


SORT_ORDERS = {
    "az": SortOrder("Name (A to Z)", by_price=False, backwards=False),
    "za": SortOrder("Name (Z to A)", by_price=False, backwards=True),
    "lohi": SortOrder("Price (low to high)", by_price=True, backwards=False),
    "hilo": SortOrder("Price (high to low)", by_price=True, backwards=True),
}


def sorted_patterns(patterns: list[Pattern], order: str,
                    price_of: Callable[[Pattern], int]) -> list[Pattern]:
    """The patterns in the chosen order. An unknown order means A to Z."""
    chosen = SORT_ORDERS.get(order, SORT_ORDERS[DEFAULT_ORDER])
    if chosen.by_price:
        return sorted(patterns, key=lambda pattern: money(price_of(pattern)), reverse=chosen.backwards)
    return sorted(patterns, key=lambda pattern: pattern.name, reverse=chosen.backwards)
