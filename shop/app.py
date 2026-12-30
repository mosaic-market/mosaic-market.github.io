"""HTTP layer of Mosaic Market (Starlette, the toolkit FastAPI is built on).

Run it:  uvicorn shop.app:app --port 8765

Every request is written to logs/app.log (DEMO_SHOP_LOG overrides the path), with the
full traceback when a request crashes. It is the backend evidence for a failing test.
"""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from shop.account.routes import AccountRoutes
from shop.address.service import AddressService
from shop.cart.routes import CartRoutes
from shop.catalogue.patterns import PATTERNS
from shop.catalogue.routes import CatalogueRoutes
from shop.catalogue.service import CatalogueService
from shop.errors import ShopError
from shop.request_body import json_body
from shop.sign_in.accounts import PERSONAS
from shop.sign_in.routes import SignInRoutes
from shop.stock.stock import Stock
from shop.store import Store
from shop.visit import VisitReader
from shop.wish_list.service import WishListService

PERSONA_NAMES = [persona.username for persona in PERSONAS]
STATIC = Path(__file__).parent / "static"
LOG_PATH = Path(os.environ.get("DEMO_SHOP_LOG", Path(__file__).parent.parent / "logs" / "app.log"))
store = Store(Stock(PATTERNS))
wish_lists = WishListService(PATTERNS)
catalogue = CatalogueService(PATTERNS, store.stock, wish_lists)
addresses = AddressService()

log = logging.getLogger("shop")
if not log.handlers:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_PATH)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    log.propagate = False


class RequestLog(BaseHTTPMiddleware):
    """One line per API request; the traceback too when a request crashes."""

    async def dispatch(self, request: Request, call_next):
        """Answers the request and logs how it went."""
        start = time.perf_counter()
        line = f"{request.method} {request.url.path}"
        try:
            response = await call_next(request)
        except Exception:
            log.exception("%s -> 500 unhandled error", line)
            raise
        if request.url.path.startswith("/api/") and request.url.path != "/api/test/reset":
            ms = (time.perf_counter() - start) * 1000
            level = logging.WARNING if response.status_code >= 400 else logging.INFO
            log.log(level, "%s -> %s in %.0f ms", line, response.status_code, ms)
        return response


def _token(request: Request) -> str | None:
    """The sign-in token a request carries, or nothing."""
    header = request.headers.get("authorization", "")
    return header.removeprefix("Bearer ").strip() or None


def _user(request: Request) -> str:
    """Names the signed-in user. Refuses a visitor who is not signed in."""
    return store.user_for(_token(request))


async def index(request: Request):
    """The shop's page."""
    return FileResponse(STATIC / "index.html")


async def health(request: Request):
    """Says that the shop is up."""
    return JSONResponse({"status": "ok"})


async def login(request: Request):
    """Signs a user in and answers with their token."""
    body = await json_body(request)
    username = str(body.get("username", ""))
    token = await run_in_threadpool(store.login, username, str(body.get("password", "")))
    return JSONResponse({"token": token, "username": username,
                         "persona": username if username in PERSONA_NAMES else None})


async def list_orders(request: Request):
    """Lists the user's orders."""
    user = _user(request)
    return JSONResponse([o.public() for o in store.my_orders(user)])


async def create_order(request: Request):
    """Places an order."""
    user = _user(request)
    body = await json_body(request)
    ship_to = body.get("ship_to") if isinstance(body.get("ship_to"), dict) else None
    order = await run_in_threadpool(store.create_order, user, body.get("items") or [],
                                    body.get("discount_code"), ship_to)
    return JSONResponse(order.public(), status_code=201)


async def get_order(request: Request):
    """Shows one order."""
    user = _user(request)
    return JSONResponse(store.get_order(user, request.path_params["order_id"]).public())


async def pay(request: Request):
    """Pays for an order."""
    user = _user(request)
    order = await run_in_threadpool(store.pay, user, request.path_params["order_id"])
    return JSONResponse(order.public())


async def ship(request: Request):
    """Sends an order."""
    user = _user(request)
    return JSONResponse(store.ship(user, request.path_params["order_id"]).public())


async def cancel(request: Request):
    """Cancels an order."""
    user = _user(request)
    return JSONResponse(store.cancel(user, request.path_params["order_id"]).public())


async def charges(request: Request):
    """Lists the payments of an order."""
    user = _user(request)
    return JSONResponse(store.charges_for(user, request.path_params["order_id"]))


async def reset(request: Request):
    """Test helper: empty the shop between tests. A real shop would not expose this."""
    store.reset()
    wish_lists.saved.clear()
    addresses.saved.clear()
    return JSONResponse({"reset": True})


async def shop_error(request: Request, exc: ShopError):
    """Turns a refusal into an answer the page can show, and logs it."""
    log.warning("%s %s rejected: %s", request.method, request.url.path, exc)
    return JSONResponse({"error": str(exc)}, status_code=exc.status)


visits = VisitReader(signed_in=_user)
routes = [
    Route("/", index),
    Route("/api/health", health),
    Mount("/shop/static", StaticFiles(directory=STATIC)),
    *SignInRoutes(PATTERNS).all(),
    *CartRoutes(PATTERNS, store.stock, addresses, visits).all(),
    *AccountRoutes(store, catalogue, wish_lists, addresses, visits).all(),
    *CatalogueRoutes(catalogue, visits, store.recommendations).all(),
    Route("/api/auth/login", login, methods=["POST"]),
    Route("/api/orders", list_orders, methods=["GET"]),
    Route("/api/orders", create_order, methods=["POST"]),
    Route("/api/orders/{order_id:int}", get_order),
    Route("/api/orders/{order_id:int}/pay", pay, methods=["POST"]),
    Route("/api/orders/{order_id:int}/ship", ship, methods=["POST"]),
    Route("/api/orders/{order_id:int}/cancel", cancel, methods=["POST"]),
    Route("/api/orders/{order_id:int}/charges", charges),
    Route("/api/test/reset", reset, methods=["POST"]),
]

app = Starlette(
    routes=routes,
    middleware=[Middleware(RequestLog)],
    exception_handlers={ShopError: shop_error},
)
