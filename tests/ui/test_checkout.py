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
from tests.framework.steps import step

pytestmark = pytest.mark.ui


@pytest.mark.parametrize("blank,message", [("first_name", ShopText.required("First name")),
                                           ("last_name", ShopText.required("Last name")),
                                           ("postal_code", ShopText.required("Postal code"))])
def test_details_are_required(shopper, blank, message):
    """Each delivery field left empty stops the checkout and is named."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Start the checkout with one sheet of Lapis"):
        info = shopper.start_checkout(LAPIS)

    with step(3, "Send the delivery details with one field left empty"):
        info.fill(Delivery(**{blank: ""}))
        info.submit()

    with step(4, "Verify that the error names the field"):
        info.expect_error(message)


def test_overview_shows_the_item_total(shopper):
    """The overview adds up the prices and shows where the order goes."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Start the checkout with one sheet each of Lapis and Terracotta"):
        info = shopper.start_checkout(LAPIS, TERRACOTTA)

    with step(3, "Fill in the delivery details and go to the overview"):
        overview = info.continue_to_overview(Delivery())

    with step(4, "Verify that the overview adds up the prices"):
        expect(overview.item_total).to_have_text(money(LAPIS.price + TERRACOTTA.price))
        expect(overview.total).to_have_text(money(LAPIS.price + TERRACOTTA.price))

    with step(5, "Verify that the overview shows where the order goes"):
        expect(overview.delivery(Delivery())).to_be_visible()


def test_discount_lowers_the_total(shopper):
    """A discount code typed in small letters lowers the total."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Start the checkout with one sheet of Marble"):
        info = shopper.start_checkout(MARBLE)

    with step(3, "Fill in the delivery details and go to the overview"):
        overview = info.continue_to_overview(Delivery())

    with step(4, "Apply a discount code in small letters"):
        overview.apply_discount("tile25")

    with step(5, "Verify that the total is lower by the discount"):
        expect(overview.total).to_have_text(money(discounted(MARBLE.price, "TILE25")))


def test_unknown_discount_is_explained(shopper):
    """An unknown code is explained and leaves the total alone."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Start the checkout with one sheet of Marble"):
        info = shopper.start_checkout(MARBLE)

    with step(3, "Fill in the delivery details and go to the overview"):
        overview = info.continue_to_overview(Delivery())

    with step(4, "Apply a code the shop does not know"):
        overview.apply_discount(UNKNOWN_CODE)

    with step(5, "Verify that the message says the code is unknown"):
        expect(overview.code_error).to_have_text(ShopText.unknown_code(UNKNOWN_CODE))

    with step(6, "Verify that the total is unchanged"):
        expect(overview.total).to_have_text(money(MARBLE.price))


def test_cancel_on_overview_returns_to_the_cart(shopper):
    """Cancelling on the overview keeps the cart as it was."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Start the checkout with one sheet of Lapis"):
        info = shopper.start_checkout(LAPIS)

    with step(3, "Fill in the delivery details and go to the overview"):
        overview = info.continue_to_overview(Delivery())

    with step(4, "Cancel on the overview"):
        cart = overview.cancel()

    with step(5, "Verify that the line is still in the cart"):
        expect(cart.line(LAPIS)).to_be_visible()


def test_placing_an_order_thanks_you_and_empties_the_cart(shopper, thank_you):
    """Placing an order leads to the thank-you page and an empty cart."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Buy one sheet each of Lapis and Terracotta"):
        order_id = shopper.buy(LAPIS, TERRACOTTA)

    with step(3, "Verify that the shop thanks the shopper"):
        thank_you.expect_thanks()

    with step(4, "Verify that the order has a number"):
        assert order_id >= FIRST_ORDER_ID

    with step(5, "Verify that the cart is empty"):
        thank_you.header.expect_cart_count(0)


def test_placed_order_shows_as_paid_in_my_orders(shopper, orders_page):
    """A placed order is listed as paid, with its discount code."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Buy one sheet of Lapis with a discount code"):
        order_id = shopper.buy(LAPIS, code="MOSAIC10")

    with step(3, "Open My orders from the menu"):
        orders_page.menu.open().go("orders")

    with step(4, "Verify that the order is paid"):
        expect(orders_page.status(order_id)).to_have_text("paid")

    with step(5, "Verify that the order shows its discount code"):
        expect(orders_page.order(order_id)).to_contain_text("MOSAIC10")


def test_checkout_without_a_cart_goes_back_to_the_cart(shopper, checkout_info, cart):
    """Opening the checkout with an empty cart leads to the cart."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Open the checkout with an empty cart"):
        checkout_info.open()

    with step(3, "Verify that the cart is shown"):
        cart.expect_shown()
