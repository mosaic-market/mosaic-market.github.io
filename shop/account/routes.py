"""The addresses of everything that belongs to one signed-in shopper."""

from __future__ import annotations

from dataclasses import dataclass

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from shop.address.service import AddressService
from shop.catalogue.service import CatalogueService
from shop.orders.order import Order
from shop.request_body import json_body
from shop.screens import screen
from shop.store import Store
from shop.visit import VisitReader
from shop.wish_list.service import WishListService

SHOWN_ON_OVERVIEW = 3  # orders, and patterns of the wish list


@dataclass(frozen=True)
class AccountRoutes:
    """Answers requests about the shopper's own orders, wish list and address."""

    store: Store
    catalogue: CatalogueService
    wish_lists: WishListService
    addresses: AddressService
    visits: VisitReader

    def all(self) -> list[Route]:
        """The addresses to add to the shop."""
        return [
            Route("/api/screens/account", self._overview, methods=["POST"]),
            Route("/api/screens/orders", self._orders, methods=["POST"]),
            Route("/api/screens/orders/{order_id:int}", self._order, methods=["POST"]),
            Route("/api/screens/wish-list", self._wish_list, methods=["POST"]),
            Route("/api/screens/address", self._address_form, methods=["POST"]),
            Route("/api/wish-list", self._saved_patterns),
            Route("/api/wish-list", self._save_pattern, methods=["POST"]),
            Route("/api/wish-list/{product_id:int}", self._remove_pattern, methods=["DELETE"]),
            Route("/api/address", self._address),
            Route("/api/address", self._save_address, methods=["PUT"]),
        ]

    async def _overview(self, request: Request) -> Response:
        """The first screen of the account: newest orders, wish list and address."""
        visit = await self.visits.read(request)
        return screen("My account", "account/overview.html", user=visit.user,
                      orders=self._newest_orders(visit.user)[:SHOWN_ON_OVERVIEW],
                      patterns=self.catalogue.wish_list(visit)[:SHOWN_ON_OVERVIEW],
                      address=self.addresses.of(visit.user))

    async def _orders(self, request: Request) -> Response:
        """All orders, with the buttons to pay or cancel them."""
        visit = await self.visits.read(request)
        return screen("My orders", "orders/orders.html", orders=self._newest_orders(visit.user))

    async def _order(self, request: Request) -> Response:
        """One order in detail."""
        visit = await self.visits.read(request)
        order = self.store.owned_order(visit.user, request.path_params["order_id"])
        sheets = [{"id": product_id, "quantity": quantity, "most": self.store.stock.most_per_order(product_id)}
                  for product_id, quantity in order.sheets().items()]
        return screen(f"Order {order.id}", "orders/order.html", order=order, sheets=sheets)

    async def _wish_list(self, request: Request) -> Response:
        """The saved patterns with their price and stock right now."""
        patterns = self.catalogue.wish_list(await self.visits.read(request))
        return screen("Wish list", "wish_list/wish_list.html", patterns=patterns)

    async def _address_form(self, request: Request) -> Response:
        """The form for the main address, filled in with the saved one."""
        visit = await self.visits.read(request)
        address = self.addresses.of(visit.user) or {}
        return screen("Main address", "address/address.html", address=address)

    async def _saved_patterns(self, request: Request) -> Response:
        """The ids of the saved patterns."""
        return self._wish_list_of(self.visits.signed_in(request))

    async def _save_pattern(self, request: Request) -> Response:
        """Puts a pattern on the wish list."""
        user = self.visits.signed_in(request)
        self.wish_lists.add(user, (await json_body(request)).get("product_id"))
        return self._wish_list_of(user)

    async def _remove_pattern(self, request: Request) -> Response:
        """Takes a pattern off the wish list."""
        user = self.visits.signed_in(request)
        self.wish_lists.remove(user, request.path_params["product_id"])
        return self._wish_list_of(user)

    async def _address(self, request: Request) -> Response:
        """The main address, or null when none is saved."""
        return JSONResponse(self.addresses.of(self.visits.signed_in(request)))

    async def _save_address(self, request: Request) -> Response:
        """Replaces the main address."""
        user = self.visits.signed_in(request)
        return JSONResponse(self.addresses.save(user, await json_body(request)))

    def _newest_orders(self, user: str) -> list[Order]:
        """The shopper's orders, the newest first."""
        return self.store.my_orders(user)[::-1]

    def _wish_list_of(self, user: str) -> Response:
        """The answer every wish list request gets: what is saved now."""
        return JSONResponse({"product_ids": self.wish_lists.of(user)})
