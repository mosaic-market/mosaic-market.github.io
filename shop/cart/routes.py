"""The screens from the cart to the thank-you page."""

from __future__ import annotations

from dataclasses import dataclass

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from shop.address.service import AddressService
from shop.cart.cart import Cart, cart_of
from shop.catalogue.pattern import Pattern
from shop.discounts import is_known_code
from shop.errors import NotFound
from shop.request_body import json_body
from shop.screens import go_to, screen
from shop.stock.stock import Stock
from shop.visit import Visit, VisitReader


@dataclass(frozen=True)
class CartRoutes:
    """Answers requests about the cart and the checkout."""

    patterns: tuple[Pattern, ...]
    stock: Stock
    addresses: AddressService
    visits: VisitReader

    def all(self) -> list[Route]:
        """The addresses to add to the shop."""
        return [
            Route("/api/discounts", self._discount, methods=["POST"]),
            Route("/api/screens/cart", self._cart, methods=["POST"]),
            Route("/api/screens/checkout/overview", self._overview, methods=["POST"]),
            Route("/api/screens/checkout/complete/{order_id}", self._complete, methods=["POST"]),
            Route("/api/screens/checkout/{step:path}", self._details, methods=["POST"]),
            Route("/api/screens/checkout", self._details, methods=["POST"]),
        ]

    async def _discount(self, request: Request) -> Response:
        """Says whether the shop knows a discount code."""
        code = str((await json_body(request)).get("code", ""))
        if not is_known_code(code):
            raise NotFound(f"{code} is not a discount code we know")
        return JSONResponse({"code": code})

    async def _cart(self, request: Request) -> Response:
        """The cart with its quantities."""
        visit = await self.visits.read(request)
        return screen("Cart", "cart/cart.html", cart=self._cart_of(visit), stock=self.stock,
                      persona=visit.persona)

    async def _details(self, request: Request) -> Response:
        """The first step of the checkout: where the sheets go."""
        visit = await self.visits.read(request)
        if not visit.cart:
            return go_to("/cart")
        delivery = visit.delivery or self.addresses.of(visit.user) or {}
        return screen("Your details", "cart/details.html", delivery=delivery, step=1,
                      persona=visit.persona)

    async def _overview(self, request: Request) -> Response:
        """The second step: everything once more before the order is placed."""
        visit = await self.visits.read(request)
        if not visit.cart:
            return go_to("/cart")
        if not visit.delivery:
            return go_to("/checkout/info")
        return screen("Overview", "cart/overview.html", cart=self._cart_of(visit),
                      delivery=visit.delivery, step=2, persona=visit.persona)

    async def _complete(self, request: Request) -> Response:
        """The last step: thanks and the order number."""
        await self.visits.read(request)
        return screen("Thank you", "cart/complete.html", order_id=request.path_params["order_id"], step=3)

    def _cart_of(self, visit: Visit) -> Cart:
        """The cart this shopper's browser remembers."""
        return cart_of(visit.cart, self.patterns, visit.discount_code)
