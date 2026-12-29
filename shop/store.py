"""Shop logic, kept free of the web framework so it is easy to read and test."""

from __future__ import annotations

import itertools
import random
import secrets
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

from shop.address.address import checked_address
from shop.catalogue.pattern import Pattern
from shop.catalogue.patterns import PATTERNS
from shop.discounts import is_known_code, price_with_code
from shop.errors import BadRequest, Conflict, Forbidden, NotFound, Unauthorized
from shop.orders.order import Order
from shop.sign_in.accounts import CUSTOMERS, PERSONAS
from shop.stock.stock import MOST_PER_ORDER, Stock

# Test accounts for this demo only. anna and bob are the suite's users. The personas share
# one password and each brings a quirk, like the users of a classic practice shop:
# locked (cannot sign in), problem (broken UI), slow (slow sign-in), error (actions fail),
# visual (layout glitches). The quirks only appear when you sign in as that persona.
USERS = {account.username: account.password for account in CUSTOMERS + PERSONAS}

_BY_ID = {pattern.id: pattern for pattern in PATTERNS}

# Share of the paid amount refunded on cancel, per discount code.
REFUND_RULES = {"mosaic10": 1.0, "tile25": 1.0}


def _now() -> datetime:
    """The time right now, the same all over the world."""
    return datetime.now(timezone.utc)


def _order_line(item: dict) -> dict:
    """Turns one asked item into an order line. Refuses an unknown pattern or a wrong number."""
    pattern = _BY_ID.get(item.get("product_id"))
    qty = item.get("qty")
    if pattern is None:
        raise BadRequest(f"unknown product {item.get('product_id')}")
    if not isinstance(qty, int) or not 1 <= qty <= MOST_PER_ORDER:
        raise BadRequest(f"qty must be a whole number from 1 to {MOST_PER_ORDER}")
    return {"product_id": pattern.id, "name": pattern.name, "qty": qty, "price": pattern.price}


def _known_code(typed: str | None) -> str | None:
    """The discount code without spaces around it, or nothing. Refuses an unknown code."""
    code = typed.strip() if typed else None
    if code and not is_known_code(code):
        raise BadRequest(f"unknown discount code {typed}")
    return code


@dataclass
class Store:
    """Keeps the sign-ins, orders and payments."""

    stock: Stock
    orders: dict[int, Order] = field(default_factory=dict)
    tokens: dict[str, str] = field(default_factory=dict)
    charges: list[dict] = field(default_factory=list)
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1001))
    _lock: threading.Lock = field(default_factory=threading.Lock)

    # --- accounts -----------------------------------------------------------------------
    def login(self, username: str, password: str) -> str:
        """Checks the password and answers with a new sign-in token."""
        if USERS.get(username) != password:
            raise Unauthorized("Username and password do not match any user in this shop")
        if username == "locked":
            raise Forbidden("Sorry, this user has been locked out")
        if username == "slow":
            time.sleep(2.5)  # persona quirk: a slow sign-in
        token = "tok-" + secrets.token_hex(12)
        self.tokens[token] = username
        return token

    def user_for(self, token: str | None) -> str:
        """Names the user a token belongs to. Refuses an unknown token."""
        if not token or token not in self.tokens:
            raise Unauthorized("log in first")
        return self.tokens[token]

    # --- catalogue ----------------------------------------------------------------------
    def recommendations(self) -> list[Pattern]:
        """Picks three patterns for the shopper."""
        # Stands in for the recommendations service, which answers in its own time.
        time.sleep(random.uniform(0.0, 1.2))
        return random.sample(PATTERNS, 3)

    # --- orders -------------------------------------------------------------------------
    def create_order(self, user: str, items: list[dict], discount_code: str | None,
                     ship_to: dict | None = None) -> Order:
        """Places an order and takes its sheets from the stock. Refuses wrong or missing details."""
        if not items:
            raise BadRequest("an order needs at least one item")
        lines = [_order_line(item) for item in items]
        subtotal = sum(line["price"] * line["qty"] for line in lines)
        code = _known_code(discount_code)
        total = price_with_code(subtotal, code)
        ship_to = checked_address(ship_to) if ship_to is not None else None
        order = Order(id=next(self._ids), owner=user, items=lines, subtotal=subtotal,
                      discount_code=code, total=total, ship_to=ship_to)
        self.stock.take(order.sheets())
        order.move_to("created", _now())
        self.orders[order.id] = order
        return order

    def owned_order(self, user: str, order_id: int) -> Order:
        """Finds an order of this shopper. Refuses any other order."""
        order = self.orders.get(order_id)
        if order is None or order.owner != user:
            raise NotFound(f"order {order_id} not found")
        return order

    def get_order(self, user: str, order_id: int) -> Order:
        """Finds one of the user's orders."""
        order = self.orders[order_id]
        if order.owner != user:
            raise NotFound(f"order {order_id} not found")
        return order

    def my_orders(self, user: str) -> list[Order]:
        """Lists the user's orders for My orders."""
        return [o for o in self.orders.values() if o.owner == user and o.status != "cancelled"]

    def pay(self, user: str, order_id: int) -> Order:
        """Charges a new order. Refuses an order with any other status."""
        order = self.owned_order(user, order_id)
        with self._lock:
            if order.status != "created":
                raise Conflict(f"order {order_id} is {order.status}")
            time.sleep(0.05)  # the payment provider call
            self.charges.append({"order_id": order.id, "amount": order.total})
            order.move_to("paid", _now())
        return order

    def ship(self, user: str, order_id: int) -> Order:
        """Sends a paid order. Refuses an order with any other status."""
        order = self.owned_order(user, order_id)
        if order.status != "paid":
            raise Conflict(f"only paid orders ship; order {order_id} is {order.status}")
        order.move_to("shipped", _now())
        return order

    def cancel(self, user: str, order_id: int) -> Order:
        """Cancels an order and puts its sheets back. Refuses a sent or cancelled one."""
        order = self.owned_order(user, order_id)
        if order.status == "cancelled":
            raise Conflict(f"order {order_id} is already cancelled")
        was = order.status
        if was == "shipped":
            raise Conflict("shipped orders cannot be cancelled")
        order.move_to("cancelled", _now())
        self.stock.give_back(order.sheets())
        if was == "paid":
            share = REFUND_RULES[order.discount_code.lower()] if order.discount_code else 1.0
            order.refunded = round(order.total * share)
        return order

    def charges_for(self, user: str, order_id: int) -> list[dict]:
        """Lists the payments of an order."""
        self.owned_order(user, order_id)
        return [c for c in self.charges if c["order_id"] == order_id]

    def reset(self) -> None:
        """Empties the shop and refills the stock."""
        self.orders.clear()
        self.charges.clear()
        self.stock.refill()
        self._ids = itertools.count(1001)
