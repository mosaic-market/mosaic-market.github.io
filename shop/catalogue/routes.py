"""The catalogue's addresses."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from shop.catalogue.filters import FILTER_GROUPS
from shop.catalogue.pattern import Pattern
from shop.catalogue.service import CatalogueService
from shop.catalogue.sorting import DEFAULT_ORDER, SORT_ORDERS
from shop.screens import go_to, screen
from shop.visit import VisitReader


@dataclass(frozen=True)
class CatalogueRoutes:
    """Answers requests about patterns."""

    service: CatalogueService
    visits: VisitReader
    recommend: Callable[[], list[Pattern]]

    def all(self) -> list[Route]:
        """The addresses to add to the shop, after those of all other screens."""
        return [
            Route("/api/products", self._products),
            Route("/api/recommendations", self._recommendations),
            Route("/api/screens/inventory", self._patterns, methods=["POST"]),
            Route("/api/screens/product/{product_id:int}", self._pattern, methods=["POST"]),
            Route("/api/screens/recommendations", self._picks, methods=["POST"]),
            Route("/api/screens/{any_other:path}", self._patterns, methods=["POST"]),
        ]

    async def _products(self, request: Request) -> Response:
        """Lists the patterns. Filters come as ?room=Kitchen&room=Hall&price=low."""
        ticked = {group.name: request.query_params.getlist(group.name) for group in FILTER_GROUPS}
        return JSONResponse([self.service.public(pattern) for pattern in self.service.matching(ticked)])

    async def _recommendations(self, request: Request) -> Response:
        """Three patterns the shopper may like."""
        return JSONResponse([pattern.public() for pattern in await run_in_threadpool(self.recommend)])

    async def _patterns(self, request: Request) -> Response:
        """All patterns, with search, sorting and filters. Also the answer to an unknown address."""
        visit = await self.visits.read(request)
        return screen("Patterns", "catalogue/patterns.html", patterns=self.service.found(visit),
                      groups=self.service.filter_panel(visit.filters), search=visit.search,
                      sort_orders=SORT_ORDERS, chosen_order=visit.sort or DEFAULT_ORDER,
                      cannot_remove=visit.persona.cannot_remove)

    async def _pattern(self, request: Request) -> Response:
        """One pattern in detail. An unknown one leads back to all patterns."""
        visit = await self.visits.read(request)
        pattern = self.service.by_id(request.path_params["product_id"], visit)
        if pattern is None:
            return go_to("/inventory")
        return screen(pattern.name, "catalogue/pattern.html", pattern=pattern,
                      cannot_remove=visit.persona.cannot_remove)

    async def _picks(self, request: Request) -> Response:
        """The recommendations at the bottom of the patterns screen."""
        visit = await self.visits.read(request)
        picks = await run_in_threadpool(self.recommend)
        return screen("Picked for you", "catalogue/picks.html", picks=self.service.views(picks, visit))
