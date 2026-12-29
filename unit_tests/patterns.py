"""Patterns made up for unit tests, so no test depends on the real catalogue."""

from shop.catalogue.pattern import Pattern


def make_pattern(number: int = 1, **changes) -> Pattern:
    """Makes a plain pattern. Name only what the test is about."""
    plain = {"name": "Plain", "price": 1000, "description": "", "picture": "plain.jpg",
             "rooms": ("Kitchen",), "material": "Clay", "opening_stock": 10}
    return Pattern(id=number, **(plain | changes))
