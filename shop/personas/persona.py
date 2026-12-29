"""What the shop looks like for each test persona.

The personas are described in README.md. Everyone else sees the shop of the plain Persona.
"""

from __future__ import annotations

from shop.catalogue.pattern import Pattern
from shop.catalogue.patterns import PATTERNS
from shop.catalogue.sorting import sorted_patterns


class Persona:
    """A shopper for whom everything works."""

    cannot_remove = ""  # the message when taking something out of the cart fails
    cannot_order = ""  # the message when placing an order fails
    can_type_last_name = True

    def picture(self, pattern: Pattern) -> str:
        """The picture shown for a pattern, as a CSS background."""
        return pattern.art

    def price(self, pattern: Pattern) -> int:
        """The price shown for a pattern, in cents."""
        return pattern.price

    def can_add(self, pattern: Pattern) -> bool:
        """Whether the Add to cart button of a pattern does something."""
        return True

    def in_order(self, patterns: list[Pattern], order: str) -> list[Pattern]:
        """The patterns in the chosen order."""
        return sorted_patterns(patterns, order, self.price)


class ProblemPersona(Persona):
    """Sees one picture everywhere, and some controls do nothing."""

    can_type_last_name = False

    def picture(self, pattern: Pattern) -> str:
        """The first pattern's picture, whatever the pattern."""
        return PATTERNS[0].art

    def can_add(self, pattern: Pattern) -> bool:
        """Only every other Add to cart button works."""
        return pattern.id % 2 == 1

    def in_order(self, patterns: list[Pattern], order: str) -> list[Pattern]:
        """The patterns as they come: sorting does nothing."""
        return patterns


class ErrorPersona(Persona):
    """Gets an error when removing from the cart and when placing an order."""

    cannot_remove = "Sorry, that item could not be removed."
    cannot_order = "Something went wrong placing your order. Please try again."


class VisualPersona(Persona):
    """Sees one wrong price. The stylesheet moves some parts out of place."""

    WRONG_PRICE_ID = 3
    WRONG_PRICE_BY = 360  # cents

    def price(self, pattern: Pattern) -> int:
        """The price, too low for one pattern."""
        return pattern.price - (self.WRONG_PRICE_BY if pattern.id == self.WRONG_PRICE_ID else 0)


_SPECIAL = {"problem": ProblemPersona(), "error": ErrorPersona(), "visual": VisualPersona()}
_EVERYONE_ELSE = Persona()


def persona_of(user: str) -> Persona:
    """The way this user sees the shop."""
    return _SPECIAL.get(user, _EVERYONE_ELSE)
