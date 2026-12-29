"""The addresses of everything that belongs to one signed-in shopper."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from shop.address.service import AddressService
from shop.catalogue.service import CatalogueService
from shop.request_body import json_body
from shop.screens import screen
from shop.store import Store
from shop.wish_list.service import WishListService

SHOWN_ON_OVERVIEW = 3  # orders, and patterns of the wish list


@dataclass(frozen=True)
class AccountRoutes:
    """Answers requests about the shopper's own orders, wish list and address."""

    store: Store
    catalogue: CatalogueService
    wish_lists: WishListService
    addresses: AddressService
    signed_in: Callable[[Request], str]  # names the shopper, or refuses

    def all(self) -> list[Route]:
        """The addresses to add to the shop."""
        return [
            Route("/api/screens/account", self._overview),
            Route("/api/screens/orders/{order_id:int}", self._order),
            Route("/api/screens/wish-list", self._wish_list),
            Route("/api/screens/address", self._address_form),
            Route("/api/wish-list", self._saved_patterns),
            Route("/api/wish-list", self._save_pattern, methods=["POST"]),
            Route("/api/wish-list/{product_id:int}", self._remove_pattern, methods=["DELETE"]),
            Route("/api/address", self._address),
            Route("/api/address", self._save_address, methods=["PUT"]),
        ]

    async def _overview(self, request: Request) -> Response:
        """The first screen of the account: newest orders, wish list and address."""
        user = self.signed_in(request)
        newest = self.store.my_orders(user)[::-1][:SHOWN_ON_OVERVIEW]
        patterns = self.catalogue.shown(self.wish_lists.of(user)[:SHOWN_ON_OVERVIEW])
        return screen("account/overview.html", user=user, orders=newest, patterns=patterns,
                      address=self.addresses.of(user))

    async def _order(self, request: Request) -> Response:
        """One order in detail."""
        order = self.store.owned_order(self.signed_in(request), request.path_params["order_id"])
        return screen("orders/order.html", order=order)

    async def _wish_list(self, request: Request) -> Response:
        """The saved patterns with their price and stock right now."""
        patterns = self.catalogue.shown(self.wish_lists.of(self.signed_in(request)))
        available = {pattern["id"]: 1 for pattern in patterns if pattern["most_per_order"]}
        return screen("wish_list/wish_list.html", patterns=patterns, available=available)

    async def _address_form(self, request: Request) -> Response:
        """The form for the main address, filled in with the saved one."""
        address = self.addresses.of(self.signed_in(request)) or {}
        return screen("address/address.html", address=address)

    async def _saved_patterns(self, request: Request) -> Response:
        """The ids of the saved patterns."""
        return self._wish_list_of(self.signed_in(request))

    async def _save_pattern(self, request: Request) -> Response:
        """Puts a pattern on the wish list."""
        user = self.signed_in(request)
        self.wish_lists.add(user, (await json_body(request)).get("product_id"))
        return self._wish_list_of(user)

    async def _remove_pattern(self, request: Request) -> Response:
        """Takes a pattern off the wish list."""
        user = self.signed_in(request)
        self.wish_lists.remove(user, request.path_params["product_id"])
        return self._wish_list_of(user)

    async def _address(self, request: Request) -> Response:
        """The main address, or null when none is saved."""
        return JSONResponse(self.addresses.of(self.signed_in(request)))

    async def _save_address(self, request: Request) -> Response:
        """Replaces the main address."""
        user = self.signed_in(request)
        return JSONResponse(self.addresses.save(user, await json_body(request)))

    def _wish_list_of(self, user: str) -> Response:
        """The answer every wish list request gets: what is saved now."""
        return JSONResponse({"product_ids": self.wish_lists.of(user)})
