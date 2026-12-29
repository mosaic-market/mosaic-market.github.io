"""Finds patterns for a shopper."""

from __future__ import annotations

from shop.catalogue.filters import FILTER_GROUPS, FilterGroup
from shop.catalogue.pattern import Pattern
from shop.stock.stock import Stock


class CatalogueService:
    """Lists the patterns together with their stock."""

    def __init__(self, patterns: tuple[Pattern, ...], stock: Stock) -> None:
        """Works with these patterns and this stock."""
        self._patterns = patterns
        self._stock = stock

    def matching(self, ticked: dict[str, list[str]]) -> list[dict]:
        """Lists the patterns that fit every filter group with a ticked box, ready to show."""
        return [self._shown(pattern) for pattern in self._patterns
                if all(self._fits(pattern, group, ticked.get(group.name, []))
                       for group in FILTER_GROUPS)]

    def shown(self, product_ids: list[int]) -> list[dict]:
        """These patterns, in this order, ready to show."""
        patterns = {pattern.id: pattern for pattern in self._patterns}
        return [self._shown(patterns[product_id]) for product_id in product_ids]

    def filter_panel(self) -> list[dict]:
        """The filter groups, with the number of patterns behind each box."""
        return [{"name": group.name, "title": group.title,
                 "options": [{"value": option.value, "label": option.label,
                              "count": self._count(group, option.value)} for option in group.options]}
                for group in FILTER_GROUPS]

    def _count(self, group: FilterGroup, value: str) -> int:
        """How many patterns fit one box."""
        return sum(self._fits(pattern, group, [value]) for pattern in self._patterns)

    def _fits(self, pattern: Pattern, group: FilterGroup, ticked: list[str]) -> bool:
        """Whether the pattern, with its stock right now, fits the ticked boxes of a group."""
        return group.accepts(pattern, self._stock.left(pattern.id), ticked)

    def _shown(self, pattern: Pattern) -> dict:
        """The pattern with its stock label and how many sheets one order may have."""
        return pattern.public() | {"stock_label": self._stock.label(pattern.id),
                                   "most_per_order": self._stock.most_per_order(pattern.id)}
