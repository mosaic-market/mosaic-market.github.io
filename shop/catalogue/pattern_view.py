"""A pattern the way one shopper sees it."""

from __future__ import annotations

from dataclasses import dataclass

from shop.catalogue.pattern import Pattern
from shop.stock.stock import Stock
from shop.visit import Visit


@dataclass(frozen=True)
class PatternView:
    """Everything a template needs to show a pattern."""

    id: int
    name: str
    description: str
    rooms: str
    art: str
    price: int
    stock_label: str
    stock_level: str  # plenty, few or none
    most: int  # sheets one order may have
    in_cart: bool
    saved: bool
    can_add: bool


@dataclass(frozen=True)
class PatternViewer:
    """Prepares patterns for the templates."""

    stock: Stock

    def view(self, pattern: Pattern, visit: Visit, saved: list[int]) -> PatternView:
        """The pattern for this visit. `saved` is the shopper's wish list."""
        return PatternView(
            id=pattern.id, name=pattern.name, description=pattern.description,
            rooms=", ".join(pattern.rooms), art=visit.persona.picture(pattern),
            price=visit.persona.price(pattern), stock_label=self.stock.label(pattern.id),
            stock_level=self.stock.level(pattern.id), most=self.stock.most_per_order(pattern.id),
            in_cart=pattern.id in visit.cart, saved=pattern.id in saved,
            can_add=visit.persona.can_add(pattern))
