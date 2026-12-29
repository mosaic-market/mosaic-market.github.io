"""The screens that need no sign-in details: sign in and about."""

from __future__ import annotations

from dataclasses import dataclass

from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from shop.catalogue.pattern import Pattern
from shop.screens import screen
from shop.sign_in.accounts import CUSTOMERS, PERSONA_PASSWORD, PERSONAS

# Which pattern each tile of the wall beside the form shows, by its place in the catalogue.
WALL = (0, 3, 1, 5, 2, 4, 3, 0, 4, 1, 5, 2, 1, 4, 0, 2, 5, 3, 2, 5, 3, 0, 1, 4)


@dataclass(frozen=True)
class SignInRoutes:
    """Answers requests for the sign-in and about screens."""

    patterns: tuple[Pattern, ...]

    def all(self) -> list[Route]:
        """The addresses to add to the shop."""
        return [Route("/api/screens/login", self._sign_in, methods=["POST"]),
                Route("/api/screens/about", self._about, methods=["POST"])]

    async def _sign_in(self, request: Request) -> Response:
        """The sign-in form and the test accounts."""
        return screen("Sign in", "sign_in/sign_in.html", accounts=CUSTOMERS + PERSONAS,
                      wall=[self.patterns[place].art for place in WALL],
                      persona_password=PERSONA_PASSWORD)

    async def _about(self, request: Request) -> Response:
        """What this shop is, and who the personas are."""
        return screen("About", "sign_in/about.html", personas=PERSONAS)
