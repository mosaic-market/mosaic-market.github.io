"""The three-step checkout: details, overview with discount, thank-you page."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import (
    FIRST_ORDER_ID,
    LAPIS,
    MARBLE,
    TERRACOTTA,
    UNKNOWN_CODE,
    Delivery,
    ShopText,
    discounted,
    money,
)
from tests.framework.pages.screens import CheckoutInfoPage
from tests.framework.steps import check

pytestmark = pytest.mark.ui


def _to_details(shopper, cart, *products) -> CheckoutInfoPage:
    """Signs in, fills the cart and starts the checkout."""
    shopper.sign_in()
    shopper.fill_cart(*products)
    cart.header.open_cart()
    return cart.checkout()


@pytest.mark.parametrize("blank,message", [("first_name", ShopText.required("First name")),
                                           ("last_name", ShopText.required("Last name")),
                                           ("postal_code", ShopText.required("Postal code"))])
def test_details_are_required(shopper, cart, blank, message):
    """Each delivery field left empty stops the checkout and is named."""
    info = _to_details(shopper, cart, LAPIS)
    info.fill(Delivery(**{blank: ""}))
    info.submit()
    info.expect_error(message)


def test_overview_shows_the_item_total(shopper, cart):
    """The overview adds up the prices and shows where the order goes."""
    overview = _to_details(shopper, cart, LAPIS, TERRACOTTA).continue_to_overview(Delivery())
    with check("the overview shows the total and the address"):
        expect(overview.item_total).to_have_text(money(LAPIS.price + TERRACOTTA.price))
        expect(overview.total).to_have_text(money(LAPIS.price + TERRACOTTA.price))
        expect(overview.delivery(Delivery())).to_be_visible()


def test_discount_lowers_the_total(shopper, cart):
    """A discount code typed in small letters lowers the total."""
    overview = _to_details(shopper, cart, MARBLE).continue_to_overview(Delivery())
    overview.apply_discount("tile25")
    with check("the total is lower by the discount"):
        expect(overview.total).to_have_text(money(discounted(MARBLE.price, "TILE25")))


def test_unknown_discount_is_explained(shopper, cart):
    """An unknown code is explained and leaves the total alone."""
    overview = _to_details(shopper, cart, MARBLE).continue_to_overview(Delivery())
    overview.apply_discount(UNKNOWN_CODE)
    with check("the code is explained and the total is unchanged"):
        expect(overview.code_error).to_have_text(ShopText.unknown_code(UNKNOWN_CODE))
        expect(overview.total).to_have_text(money(MARBLE.price))


def test_cancel_on_overview_returns_to_the_cart(shopper, cart):
    """Cancelling on the overview keeps the cart as it was."""
    overview = _to_details(shopper, cart, LAPIS).continue_to_overview(Delivery())
    back = overview.cancel()
    with check("the line is still in the cart"):
        expect(back.line(LAPIS)).to_be_visible()


def test_placing_an_order_thanks_you_and_empties_the_cart(shopper, thank_you):
    """Placing an order leads to the thank-you page and an empty cart."""
    shopper.sign_in()
    order_id = shopper.buy(LAPIS, TERRACOTTA)
    thank_you.expect_thanks()
    with check("the order has a number"):
        assert order_id >= FIRST_ORDER_ID
    thank_you.header.expect_cart_count(0)


def test_placed_order_shows_as_paid_in_my_orders(shopper, orders_page):
    """A placed order is listed as paid, with its discount code."""
    shopper.sign_in()
    order_id = shopper.buy(LAPIS, code="MOSAIC10")
    orders_page.menu.open().go("orders")
    with check("the order is paid and shows its code"):
        expect(orders_page.status(order_id)).to_have_text("paid")
        expect(orders_page.order(order_id)).to_contain_text("MOSAIC10")


def test_checkout_without_a_cart_goes_back_to_the_cart(shopper, checkout_info, cart):
    """Opening the checkout with an empty cart leads to the cart."""
    shopper.sign_in()
    checkout_info.open()
    cart.expect_shown()
