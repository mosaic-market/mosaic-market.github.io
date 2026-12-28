"""My orders: paying and cancelling from the browser."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import LAPIS, MARBLE, ShopText
from tests.framework.steps import step

pytestmark = pytest.mark.ui


def test_cancel_discounted_order(shopper, orders_page):
    """A paid order bought with a discount code can be cancelled from My orders."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Buy two sheets of Marble with a discount code"):
        order_id = shopper.buy(MARBLE, MARBLE, code="TILE25")

    with step(3, "Open My orders"):
        orders_page.open()

    with step(4, "Verify that the order is paid"):
        expect(orders_page.status(order_id)).to_have_text("paid")

    with step(5, "Cancel the order"):
        orders_page.cancel(order_id)

    with step(6, "Verify that the message says the order is cancelled"):
        orders_page.toast.expect_text(ShopText.cancelled(order_id))


def test_cancel_paid_order_shows_the_refund(shopper, orders_page):
    """Cancelling a paid order says how much was refunded and marks it cancelled."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Buy one sheet of Lapis"):
        order_id = shopper.buy(LAPIS)

    with step(3, "Open My orders and cancel the order"):
        orders_page.open()
        orders_page.cancel(order_id)

    with step(4, "Verify that the message shows the refund"):
        orders_page.toast.expect_text(ShopText.cancelled_and_refunded(order_id, LAPIS.price))

    with step(5, "Verify that the order is marked cancelled"):
        expect(orders_page.status(order_id)).to_have_text("cancelled")


def test_an_unpaid_order_can_be_paid_from_my_orders(shopper, orders_page, orders):
    """An order placed elsewhere and not paid can be paid from My orders."""
    with step(1, "Sign in as anna"):
        shopper.sign_in("anna")

    with step(2, "Place an order over the API without paying"):
        created = orders.create([{"product_id": LAPIS.id, "qty": 1}]).json()

    with step(3, "Open My orders"):
        orders_page.open()

    with step(4, "Verify that the order is not paid yet"):
        expect(orders_page.status(created["id"])).to_have_text("created")

    with step(5, "Pay the order"):
        orders_page.pay(created["id"])

    with step(6, "Verify that the order is paid"):
        expect(orders_page.status(created["id"])).to_have_text("paid")


def test_no_orders_yet(shopper, orders_page):
    """A customer without orders is told so."""
    with step(1, "Sign in as bob"):
        shopper.sign_in("bob")

    with step(2, "Open My orders"):
        orders_page.open()

    with step(3, "Verify that the shop says there are no orders"):
        expect(orders_page.empty).to_be_visible()
