"""Remembers the patterns every shopper saved for later."""

from __future__ import annotations

from shop.catalogue.pattern import Pattern
from shop.errors import BadRequest


class WishListService:
    """Keeps one wish list per shopper."""

    def __init__(self, patterns: tuple[Pattern, ...]) -> None:
        """Starts with empty lists. Only these patterns can be saved."""
        self._known = [pattern.id for pattern in patterns]
        self.saved: dict[str, list[int]] = {}

    def of(self, user: str) -> list[int]:
        """The ids of the saved patterns, the newest first."""
        return list(reversed(self.saved.get(user, [])))

    def add(self, user: str, product_id: int) -> None:
        """Saves a pattern. Saving it again changes nothing. Refuses an unknown pattern."""
        if product_id not in self._known:
            raise BadRequest(f"unknown product {product_id}")
        wish_list = self.saved.setdefault(user, [])
        if product_id not in wish_list:
            wish_list.append(product_id)

    def remove(self, user: str, product_id: int) -> None:
        """Takes a pattern off the list. A pattern that is not on it changes nothing."""
        self.saved[user] = [saved for saved in self.saved.get(user, []) if saved != product_id]
