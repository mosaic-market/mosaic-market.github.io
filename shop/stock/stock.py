"""Counts the sheets on the shelf."""

from __future__ import annotations

import threading

from shop.catalogue.pattern import Pattern
from shop.errors import Conflict

MOST_PER_ORDER = 20  # sheets of one pattern
FEW_LEFT = 6  # sheets; from here down the shopper sees the exact number


class OutOfStock(Conflict):
    """An order asks for more sheets than are left."""


class Stock:
    """The sheets left of each pattern."""

    def __init__(self, patterns: tuple[Pattern, ...]) -> None:
        """Starts with every pattern at its opening stock."""
        self._patterns = {pattern.id: pattern for pattern in patterns}
        self._left: dict[int, int] = {}
        self._lock = threading.Lock()
        self.refill()

    def refill(self) -> None:
        """Puts every pattern back to its opening stock."""
        self._left = {pattern.id: pattern.opening_stock for pattern in self._patterns.values()}

    def left(self, product_id: int) -> int:
        """How many sheets of a pattern are left."""
        return self._left[product_id]

    def most_per_order(self, product_id: int) -> int:
        """How many sheets of a pattern one order may have right now."""
        return min(MOST_PER_ORDER, self.left(product_id))

    def label(self, product_id: int) -> str:
        """What the shopper reads about the stock of a pattern."""
        labels = {"none": "Sold out", "few": f"Only {self.left(product_id)} left", "plenty": "In stock"}
        return labels[self.level(product_id)]

    def level(self, product_id: int) -> str:
        """Whether there are plenty of sheets, few, or none."""
        left = self.left(product_id)
        if left == 0:
            return "none"
        return "few" if left <= FEW_LEFT else "plenty"

    def take(self, sheets: dict[int, int]) -> None:
        """Takes sheets for an order: all of them, or none when one pattern has too few."""
        with self._lock:
            for product_id, wanted in sheets.items():
                self._refuse_too_many(product_id, wanted)
            for product_id, wanted in sheets.items():
                self._left[product_id] -= wanted

    def give_back(self, sheets: dict[int, int]) -> None:
        """Puts the sheets of a cancelled order back on the shelf."""
        with self._lock:
            for product_id, returned in sheets.items():
                self._left[product_id] += returned

    def levels(self) -> dict[int, int]:
        """The sheets left of every pattern, to be saved."""
        return dict(self._left)

    def restore(self, levels: dict[int, int]) -> None:
        """Goes back to saved levels. A pattern that was not saved keeps its opening stock."""
        self._left |= {product_id: left for product_id, left in levels.items()
                       if product_id in self._left}

    def _refuse_too_many(self, product_id: int, wanted: int) -> None:
        """Refuses an order for more sheets than are left."""
        if wanted <= self.left(product_id):
            return
        name = self._patterns[product_id].name
        raise OutOfStock(f"{name}: {self.label(product_id).lower()}")
