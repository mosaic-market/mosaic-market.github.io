"""The filters on the patterns screen. A new filter is a new group here, nothing else."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from shop.catalogue.pattern import Pattern
from shop.catalogue.patterns import MATERIALS, ROOMS
from shop.errors import BadRequest

MIDDLE_PRICE_FROM, MIDDLE_PRICE_TO = 1500, 2000  # cents


@dataclass(frozen=True)
class FilterOption:
    """One box a shopper can tick."""

    value: str
    label: str
    accepts: Callable[[Pattern, int], bool]  # gets the pattern and its sheets left


@dataclass(frozen=True)
class FilterGroup:
    """Boxes about one topic, such as the room."""

    name: str
    title: str
    options: tuple[FilterOption, ...]

    def accepts(self, pattern: Pattern, sheets_left: int, ticked: list[str]) -> bool:
        """Whether the pattern fits at least one ticked box. No ticked box means any pattern."""
        chosen = [self._option(value) for value in ticked]
        return not chosen or any(option.accepts(pattern, sheets_left) for option in chosen)

    def _option(self, value: str) -> FilterOption:
        """Finds a box by its value. Refuses a value this group does not have."""
        for option in self.options:
            if option.value == value:
                return option
        raise BadRequest(f"unknown {self.name} filter {value}")


def _room(room: str) -> FilterOption:
    """A box that accepts patterns made for this room."""
    return FilterOption(room, room, lambda pattern, _: room in pattern.rooms)


def _material(material: str) -> FilterOption:
    """A box that accepts patterns made of this material."""
    return FilterOption(material, material, lambda pattern, _: pattern.material == material)


FILTER_GROUPS = (
    FilterGroup("room", "Room", tuple(_room(room) for room in ROOMS)),
    FilterGroup("material", "Material", tuple(_material(material) for material in MATERIALS)),
    FilterGroup("price", "Price per sheet", (
        FilterOption("low", "Under $15", lambda pattern, _: pattern.price < MIDDLE_PRICE_FROM),
        FilterOption("middle", "$15 to $20",
                     lambda pattern, _: MIDDLE_PRICE_FROM <= pattern.price <= MIDDLE_PRICE_TO),
        FilterOption("high", "Over $20", lambda pattern, _: pattern.price > MIDDLE_PRICE_TO),
    )),
    FilterGroup("stock", "Availability", (
        FilterOption("available", "In stock only", lambda _, sheets_left: sheets_left > 0),
    )),
)
