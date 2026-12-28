"""The cart: lines, quantities, removing with undo, and keeping it across reloads."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import ALL_PRODUCTS, LAPIS, OBSIDIAN, VERDIGRIS, ShopText
from tests.framework.steps import check

pytestmark = pytest.mark.ui


def test_cart_lists_what_was_added(shopper, cart):
    """Every pattern added is a line in the cart with one sheet."""
    shopper.sign_in()
    shopper.fill_cart(LAPIS, OBSIDIAN)
    cart.header.open_cart()
    with check("each pattern has a line with one sheet"):
        expect(cart.line(LAPIS)).to_contain_text(LAPIS.name)
        expect(cart.line(OBSIDIAN)).to_contain_text(OBSIDIAN.name)
        expect(cart.quantity(LAPIS)).to_have_text("1")
        expect(cart.quantity(OBSIDIAN)).to_have_text("1")


def test_quantity_can_go_up_and_down(shopper, cart):
    """The plus and minus buttons change the line and the cart badge."""
    shopper.sign_in()
    shopper.fill_cart(VERDIGRIS)
    cart.header.open_cart()
    cart.increase(VERDIGRIS)
    cart.increase(VERDIGRIS)
    with check("the line shows three sheets"):
        expect(cart.quantity(VERDIGRIS)).to_have_text("3")
    cart.header.expect_cart_count(3)
    cart.decrease(VERDIGRIS)
    with check("the line shows two sheets"):
        expect(cart.quantity(VERDIGRIS)).to_have_text("2")
    cart.header.expect_cart_count(2)


def test_decreasing_to_zero_removes_the_line(shopper, cart):
    """Taking away the last sheet empties the cart."""
    shopper.sign_in()
    shopper.fill_cart(LAPIS)
    cart.header.open_cart()
    cart.decrease(LAPIS)
    with check("the cart is empty"):
        expect(cart.empty).to_be_visible()


def test_removing_a_line_can_be_undone(shopper, cart):
    """Undo brings a removed line back and the badge counts it again."""
    shopper.sign_in()
    shopper.fill_cart(LAPIS, OBSIDIAN)
    cart.header.open_cart()
    cart.remove(LAPIS)
    with check("the line is gone"):
        expect(cart.line(LAPIS)).to_have_count(0)
    cart.toast.expect_text(ShopText.removed(LAPIS))
    cart.toast.undo()
    with check("the line is back"):
        expect(cart.line(LAPIS)).to_be_visible()
    cart.header.expect_cart_count(2)


def test_cart_is_kept_after_a_reload(shopper, cart):
    """Reloading the page does not empty the cart."""
    shopper.sign_in()
    shopper.fill_cart(OBSIDIAN)
    cart.reload()
    cart.open()
    with check("the line is still in the cart"):
        expect(cart.line(OBSIDIAN)).to_be_visible()


def test_empty_cart_offers_a_way_back(shopper, cart, inventory):
    """An empty cart links back to the patterns."""
    shopper.sign_in()
    cart.open()
    with check("the cart is empty"):
        expect(cart.empty).to_be_visible()
    cart.browse.click()
    with check("the patterns are shown"):
        expect(inventory.tile(LAPIS)).to_be_visible()


def test_continue_shopping_returns_to_patterns(shopper, cart):
    """Continue shopping leads from the cart to the patterns."""
    shopper.sign_in()
    shopper.fill_cart(LAPIS)
    cart.header.open_cart()
    inventory = cart.continue_shopping()
    with check("all the patterns are shown"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))
