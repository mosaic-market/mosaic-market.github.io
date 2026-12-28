"""One small client per area of the shop's API. Each returns Playwright responses, so a test
decides what a status code means; a client never asserts."""

from __future__ import annotations

from playwright.sync_api import APIResponse

from tests.framework.api.session import ApiSession
from tests.framework.data import PASSWORDS, Delivery
from tests.framework.steps import action


class AuthApi:
    """Signing in."""

    def __init__(self, session: ApiSession):
        self._session = session

    @action('Ask for a token as "{username}"')
    def login(self, username: str, password: str) -> APIResponse:
        """Sends a username and password."""
        return self._session.post("/api/auth/login", {"username": username, "password": password})

    @action("Sign in over the API as {username}")
    def signed_in(self, username: str) -> ApiSession:
        """A session signed in as `username`; fails loudly if the shop refuses the account."""
        res = self.login(username, PASSWORDS[username])
        if not res.ok:
            raise AssertionError(f"could not sign in as {username}: {res.status} {res.text()}")
        return self._session.as_user(res.json()["token"])


class CatalogueApi:
    """Health, patterns and recommendations."""

    def __init__(self, session: ApiSession):
        self._session = session

    @action("Ask whether the shop is up")
    def health(self) -> APIResponse:
        """Asks whether the shop is up."""
        return self._session.get("/api/health")

    @action("List the patterns")
    def products(self) -> APIResponse:
        """Lists the patterns."""
        return self._session.get("/api/products")

    @action("Ask for recommendations")
    def recommendations(self) -> APIResponse:
        """Asks for recommended patterns."""
        return self._session.get("/api/recommendations")


class OrdersApi:
    """Orders and what can be done with them."""

    def __init__(self, session: ApiSession):
        self._session = session

    @property
    def token(self) -> str | None:
        """The signed-in user's token, for tests that must send requests another way."""
        return self._session.token

    @action("Place an order")
    def create(self, items: list[dict], discount_code: str | None = None,
               ship_to: Delivery | dict | None = None) -> APIResponse:
        """Places an order."""
        body: dict = {"items": items, "discount_code": discount_code}
        if ship_to is not None:
            body["ship_to"] = ship_to.as_json() if isinstance(ship_to, Delivery) else ship_to
        return self._session.post("/api/orders", body)

    @action("List my orders")
    def list(self) -> APIResponse:
        """Lists the signed-in user's orders."""
        return self._session.get("/api/orders")

    @action("Read order {order_id}")
    def get(self, order_id: int) -> APIResponse:
        """Reads one order."""
        return self._session.get(f"/api/orders/{order_id}")

    @action("Pay order {order_id}")
    def pay(self, order_id: int) -> APIResponse:
        """Pays an order."""
        return self._session.post(f"/api/orders/{order_id}/pay")

    @action("Ship order {order_id}")
    def ship(self, order_id: int) -> APIResponse:
        """Ships an order."""
        return self._session.post(f"/api/orders/{order_id}/ship")

    @action("Cancel order {order_id}")
    def cancel(self, order_id: int) -> APIResponse:
        """Cancels an order."""
        return self._session.post(f"/api/orders/{order_id}/cancel")

    @action("List the charges for order {order_id}")
    def charges(self, order_id: int) -> APIResponse:
        """Lists the charges made for an order."""
        return self._session.get(f"/api/orders/{order_id}/charges")


class OrderSteps:
    """Common set-ups built from OrdersApi: an order in a given state. Separate from the
    client so the client stays a thin map of endpoints."""

    def __init__(self, orders: OrdersApi):
        self._orders = orders

    @action("Set up an unpaid order")
    def created(self, product_id: int = 1, qty: int = 2, code: str | None = None) -> dict:
        """An order that is not paid yet."""
        res = self._orders.create([{"product_id": product_id, "qty": qty}], code)
        assert res.status == 201, res.text()
        return res.json()

    @action("Set up a paid order")
    def paid(self, product_id: int = 1, qty: int = 2, code: str | None = None) -> dict:
        """An order that is paid."""
        order = self.created(product_id, qty, code)
        res = self._orders.pay(order["id"])
        assert res.ok, res.text()
        return res.json()

    @action("Set up a shipped order")
    def shipped(self, product_id: int = 1, qty: int = 2) -> dict:
        """An order that is paid and shipped."""
        order = self.paid(product_id, qty)
        res = self._orders.ship(order["id"])
        assert res.ok, res.text()
        return res.json()
