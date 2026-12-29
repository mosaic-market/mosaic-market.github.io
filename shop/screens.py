"""Turns the HTML templates in the shop's folders into screens."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from starlette.responses import HTMLResponse


def money(cents: int) -> str:
    """A price as the shopper reads it, such as $14.50."""
    return f"${cents / 100:.2f}"


_TEMPLATES = Environment(loader=FileSystemLoader(Path(__file__).parent), autoescape=True)
_TEMPLATES.filters["money"] = money


def screen(template: str, **values: object) -> HTMLResponse:
    """Fills in a template, named by its path inside shop/, and answers with the HTML."""
    return HTMLResponse(_TEMPLATES.get_template(template).render(**values))
