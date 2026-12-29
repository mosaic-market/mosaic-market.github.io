"""The catalogue's addresses."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.routing import Route

from shop.catalogue.filters import FILTER_GROUPS
from shop.catalogue.service import CatalogueService

TEMPLATES = Environment(loader=FileSystemLoader(Path(__file__).parent), autoescape=True)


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
        panel = TEMPLATES.get_template("filters.html")
        return HTMLResponse(panel.render(groups=self._service.filter_panel()))
