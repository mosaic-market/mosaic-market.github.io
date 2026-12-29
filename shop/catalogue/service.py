"""Finds patterns for a shopper."""

from __future__ import annotations

from shop.catalogue.filters import FILTER_GROUPS, FilterGroup
from shop.catalogue.pattern import Pattern
from shop.catalogue.pattern_view import PatternView, PatternViewer
from shop.stock.stock import Stock
from shop.visit import Visit
from shop.wish_list.service import WishListService


class CatalogueService:
    """Lists the patterns together with their stock."""

    def __init__(self, patterns: tuple[Pattern, ...], stock: Stock, wish_lists: WishListService) -> None:
        """Works with these patterns, this stock and these wish lists."""
        self._patterns = {pattern.id: pattern for pattern in patterns}
        self._stock = stock
        self._wish_lists = wish_lists
        self._viewer = PatternViewer(stock)

    def matching(self, ticked: dict[str, list[str]]) -> list[Pattern]:
        """The patterns that fit every filter group with a ticked box."""
        return [pattern for pattern in self._patterns.values()
                if all(self._fits(pattern, group, ticked.get(group.name, []))
                       for group in FILTER_GROUPS)]

    def public(self, pattern: Pattern) -> dict:
        """The pattern as the API shows it, with its stock label and most sheets per order."""
        return pattern.public() | {"stock_label": self._stock.label(pattern.id),
                                   "most_per_order": self._stock.most_per_order(pattern.id)}

    def found(self, visit: Visit) -> list[PatternView]:
        """The patterns that fit the shopper's filters and search, in the chosen order."""
        words = visit.search.strip().lower()
        fitting = [pattern for pattern in self.matching(visit.filters) if words in pattern.name.lower()]
        return self.views(visit.persona.in_order(fitting, visit.sort), visit)

    def views(self, patterns: list[Pattern], visit: Visit) -> list[PatternView]:
        """These patterns the way the shopper sees them."""
        saved = self._wish_lists.of(visit.user)
        return [self._viewer.view(pattern, visit, saved) for pattern in patterns]

    def by_id(self, product_id: int, visit: Visit) -> PatternView | None:
        """One pattern the way the shopper sees it, or nothing when it does not exist."""
        pattern = self._patterns.get(product_id)
        return self.views([pattern], visit)[0] if pattern else None

    def wish_list(self, visit: Visit) -> list[PatternView]:
        """The shopper's saved patterns, the newest first."""
        return self.views([self._patterns[saved] for saved in self._wish_lists.of(visit.user)], visit)

    def filter_panel(self, ticked: dict[str, list[str]]) -> list[dict]:
        """The filter groups, with the ticked boxes and the number of patterns behind each box."""
        return [{"name": group.name, "title": group.title,
                 "options": [{"value": option.value, "label": option.label,
                              "count": self._count(group, option.value),
                              "ticked": option.value in ticked.get(group.name, [])}
                             for option in group.options]}
                for group in FILTER_GROUPS]

    def _count(self, group: FilterGroup, value: str) -> int:
        """How many patterns fit one box."""
        return sum(self._fits(pattern, group, [value]) for pattern in self._patterns.values())

    def _fits(self, pattern: Pattern, group: FilterGroup, ticked: list[str]) -> bool:
        """Whether the pattern, with its stock right now, fits the ticked boxes of a group."""
        return group.accepts(pattern, self._stock.left(pattern.id), ticked)
