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


def test_cancel_unpaid_order_mentions_no_refund(shopper, orders_page, orders, order_steps):
    """An unpaid order can be cancelled from My orders, and the message has no refund."""
    with step(1, "Place an order over the API without paying"):
        order = order_steps.created()

    with step(2, "Sign in as anna and open My orders"):
        shopper.sign_in()
        orders_page.open()

    with step(3, "Cancel the order"):
        orders_page.cancel(order["id"])

    with step(4, "Verify that the message says the order is cancelled without a refund"):
        orders_page.toast.expect_text(ShopText.cancelled_without_refund(order["id"]))

    with step(5, "Read the order over the API"):
        after = orders.get(order["id"]).json()

    with step(6, "Verify that the order is cancelled"):
        assert after["status"] == "cancelled"


def test_a_shipped_order_offers_no_actions(shopper, orders_page, order_steps):
    """A shipped order can be neither paid nor cancelled from My orders."""
    with step(1, "Place, pay and ship an order over the API"):
        order = order_steps.shipped()

    with step(2, "Sign in as anna and open My orders"):
        shopper.sign_in()
        orders_page.open()

    with step(3, "Verify that the order is listed as shipped"):
        expect(orders_page.status(order["id"])).to_have_text("shipped")

    with step(4, "Verify that the order has no Pay and no Cancel button"):
        expect(orders_page.pay_button(order["id"])).to_have_count(0)
        expect(orders_page.cancel_button(order["id"])).to_have_count(0)


def test_newest_order_is_listed_first(shopper, orders_page, order_steps):
    """My orders lists the latest order at the top."""
    with step(1, "Place two orders over the API"):
        older = order_steps.created()
        newer = order_steps.created()

    with step(2, "Sign in as anna and open My orders"):
        shopper.sign_in()
        orders_page.open()

    with step(3, "Verify that the newer order is listed above the older one"):
        expect(orders_page.all_orders).to_contain_text(
            [ShopText.order(newer["id"]), ShopText.order(older["id"])])
