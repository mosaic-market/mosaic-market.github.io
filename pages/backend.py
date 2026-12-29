"""Answers the page's requests with the shop's own app, inside the browser (GitHub Pages).

There is no web server here: `answer` hands each request straight to the Starlette app, and
`snapshot` / `restore` carry the shop's data over a page reload. Every visitor has a shop of
their own, kept in their browser.
"""

from __future__ import annotations

import itertools
import json
from dataclasses import asdict

import starlette.concurrency


async def _run_directly(work, *args, **kwargs):
    """Runs the work in place: a browser worker has no thread pool."""
    return work(*args, **kwargs)


# shop.app picks this up when it is imported below.
starlette.concurrency.run_in_threadpool = _run_directly

from shop.app import addresses, app, store, wish_lists  # noqa: E402
from shop.orders.order import Order  # noqa: E402

FIRST_ORDER_NUMBER = 1001


def snapshot() -> str:
    """The shop's data as JSON."""
    return json.dumps({"orders": [asdict(o) for o in store.orders.values()],
                       "tokens": store.tokens, "charges": store.charges,
                       "stock": store.stock.levels(),
                       "wish_lists": wish_lists.saved, "addresses": addresses.saved})


def restore(saved: str) -> None:
    """Puts back the data a snapshot holds; one that cannot be read leaves the shop empty."""
    try:
        data = json.loads(saved)
        orders = {o["id"]: Order(**o) for o in data["orders"]}
        tokens, charges = dict(data["tokens"]), list(data["charges"])
        levels = {int(product_id): left for product_id, left in data.get("stock", {}).items()}
        saved_patterns, saved_addresses = dict(data.get("wish_lists", {})), dict(data.get("addresses", {}))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"The saved shop could not be read, starting empty: {error}")
        return
    store.orders, store.tokens, store.charges = orders, tokens, charges
    store.stock.restore(levels)
    wish_lists.saved, addresses.saved = saved_patterns, saved_addresses
    store._ids = itertools.count(max(orders, default=FIRST_ORDER_NUMBER - 1) + 1)


async def answer(method: str, path: str, headers_json: str, body: str) -> str:
    """Sends one request through the app; returns the response and the new snapshot as JSON."""
    sent: list[dict] = []
    incoming = iter([{"type": "http.request", "body": body.encode(), "more_body": False}])

    async def receive() -> dict:
        return next(incoming, {"type": "http.disconnect"})

    async def send(message: dict) -> None:
        sent.append(message)

    route, _, query = path.partition("?")
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method,
             "scheme": "https", "path": route, "raw_path": route.encode(), "root_path": "",
             "query_string": query.encode(), "server": ("shop", 443), "client": ("browser", 0),
             "headers": [(k.lower().encode(), v.encode()) for k, v in json.loads(headers_json).items()]}
    try:
        await app(scope, receive, send)
    except Exception:
        # Starlette answers 500 first and then raises again for the web server to see.
        if not sent:
            raise
    start = next(m for m in sent if m["type"] == "http.response.start")
    content = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    return json.dumps({"status": start["status"],
                       "headers": {k.decode(): v.decode() for k, v in start["headers"]},
                       "body": content.decode(), "snapshot": snapshot()})
