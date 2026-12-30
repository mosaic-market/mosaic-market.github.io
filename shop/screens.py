"""Answers the page with a screen: its title and the HTML that Python prepared."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from starlette.responses import JSONResponse, Response

from shop.money import money

_TEMPLATES = Environment(loader=FileSystemLoader(Path(__file__).parent), autoescape=True,
                         trim_blocks=True, lstrip_blocks=True)
_TEMPLATES.filters["money"] = money


def screen(title: str, template: str, **values: object) -> Response:
    """Fills in a template, named by its path inside shop/."""
    return JSONResponse({"title": title, "html": _TEMPLATES.get_template(template).render(**values)})


def go_to(address: str) -> Response:
    """Sends the shopper to another screen instead."""
    return JSONResponse({"go_to": address})
