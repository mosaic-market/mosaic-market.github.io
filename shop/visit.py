"""What the shop knows about a shopper while it prepares a screen."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from starlette.requests import Request

from shop.errors import BadRequest
from shop.personas.persona import Persona, persona_of
from shop.request_body import json_body


@dataclass(frozen=True)
class Visit:
    """The signed-in user, and what their browser remembers for them."""

    user: str
    persona: Persona
    cart: dict[int, int] = field(default_factory=dict)  # sheets by pattern id
    sort: str = ""
    search: str = ""
    filters: dict[str, list[str]] = field(default_factory=dict)  # ticked boxes by group
    delivery: dict | None = None
    discount_code: str = ""


def visit_of(user: str, remembered: dict) -> Visit:
    """Puts a visit together. Refuses a cart or filters that cannot be read."""
    try:
        cart = {int(product_id): int(sheets) for product_id, sheets in remembered.get("cart") or []}
        filters = {str(group): list(values) for group, values in (remembered.get("filters") or {}).items()}
    except (TypeError, ValueError, AttributeError) as error:
        raise BadRequest("the cart or the filters cannot be read") from error
    return Visit(user=user, persona=persona_of(user), cart=cart, filters=filters,
                 sort=str(remembered.get("sort") or ""), search=str(remembered.get("search") or ""),
                 delivery=remembered.get("delivery") or None,
                 discount_code=str(remembered.get("discount_code") or ""))


@dataclass(frozen=True)
class VisitReader:
    """Reads the visit a request belongs to."""

    signed_in: Callable[[Request], str]  # names the user, or refuses

    async def read(self, request: Request) -> Visit:
        """The visit behind a request for a screen. Refuses a visitor who is not signed in."""
        return visit_of(self.signed_in(request), await json_body(request))
