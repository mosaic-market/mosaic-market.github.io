"""One tile pattern the shop sells."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Pattern:
    """A tile pattern, sold by the sheet."""

    id: int
    name: str
    price: int  # cents per sheet
    description: str
    picture: str  # file name in shop/static/pictures
    rooms: tuple[str, ...]
    material: str
    opening_stock: int  # sheets on the shelf when the shop opens

    @property
    def art(self) -> str:
        """The picture as a CSS background."""
        return f"url(shop/static/pictures/{self.picture}) center / cover"

    def public(self) -> dict:
        """What the page and the API show of this pattern."""
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "desc": self.description,
            "art": self.art,
            "rooms": list(self.rooms),
            "material": self.material,
        }
