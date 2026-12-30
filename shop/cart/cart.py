"""The cart, worked out from the sheets a shopper's browser remembers."""

from __future__ import annotations

from dataclasses import dataclass

from shop.catalogue.pattern import Pattern
from shop.discounts import is_known_code, price_with_code


@dataclass(frozen=True)
class CartLine:
    """One pattern in the cart."""

    pattern: Pattern
    quantity: int

    @property
    def total(self) -> int:
        """The price of the line, in cents."""
        return self.pattern.price * self.quantity


@dataclass(frozen=True)
class Cart:
    """The lines of a cart and what they cost."""

    lines: list[CartLine]
    code: str = ""

    @property
    def sheets(self) -> int:
        """How many sheets are in the cart."""
        return sum(line.quantity for line in self.lines)

    @property
    def subtotal(self) -> int:
        """The price before a discount."""
        return sum(line.total for line in self.lines)

    @property
    def total(self) -> int:
        """The price to pay. An unknown code changes nothing."""
        return price_with_code(self.subtotal, self.code if is_known_code(self.code) else None)

    @property
    def saving(self) -> int:
        """What the discount code takes off."""
        return self.subtotal - self.total


def cart_of(sheets: dict[int, int], patterns: tuple[Pattern, ...], code: str = "") -> Cart:
    """Builds the cart in the order it was filled. Leaves out patterns the shop does not know."""
    known = {pattern.id: pattern for pattern in patterns}
    lines = [CartLine(known[product_id], quantity)
             for product_id, quantity in sheets.items() if product_id in known]
    return Cart(lines, code)
