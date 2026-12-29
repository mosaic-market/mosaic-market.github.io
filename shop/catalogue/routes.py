"""The catalogue's addresses."""

from __future__ import annotations

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from shop.catalogue.filters import FILTER_GROUPS
from shop.catalogue.service import CatalogueService
from shop.screens import screen


class CatalogueRoutes:
    """Answers requests about patterns."""

    def __init__(self, service: CatalogueService) -> None:
        """Passes every request on to this service."""
        self._service = service

    def all(self) -> list[Route]:
        """The addresses to add to the shop."""
        return [Route("/api/products", self._products),
                Route("/api/products/filters", self._filter_panel)]

    async def _products(self, request: Request) -> Response:
        """Lists the patterns. Filters come as ?room=Kitchen&room=Hall&price=low."""
        ticked = {group.name: request.query_params.getlist(group.name) for group in FILTER_GROUPS}
        return JSONResponse(self._service.matching(ticked))

    async def _filter_panel(self, request: Request) -> Response:
        """The filter boxes as HTML, ready to put on the patterns screen."""
        return screen("catalogue/filters.html", groups=self._service.filter_panel())
