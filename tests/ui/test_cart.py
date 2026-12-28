"""The cart: lines, quantities, removing with undo, and keeping it across reloads."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import ALL_PRODUCTS, LAPIS, MAX_QTY, OBSIDIAN, VERDIGRIS, ShopText
from tests.framework.steps import step

pytestmark = pytest.mark.ui


def test_cart_lists_what_was_added(shopper, cart):
    """Every pattern added is a line in the cart with one sheet."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet each of Lapis and Obsidian and open the cart"):
        shopper.fill_cart(LAPIS, OBSIDIAN)
        cart.header.open_cart()

    with step(3, "Verify that each pattern has a line"):
        expect(cart.line(LAPIS)).to_contain_text(LAPIS.name)
        expect(cart.line(OBSIDIAN)).to_contain_text(OBSIDIAN.name)

    with step(4, "Verify that each line shows one sheet"):
        expect(cart.quantity(LAPIS)).to_have_text("1")
        expect(cart.quantity(OBSIDIAN)).to_have_text("1")


def test_quantity_can_go_up_and_down(shopper, cart):
    """The plus and minus buttons change the line and the cart badge."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Verdigris and open the cart"):
        shopper.fill_cart(VERDIGRIS)
        cart.header.open_cart()

    with step(3, "Add two more sheets"):
        cart.increase(VERDIGRIS)
        cart.increase(VERDIGRIS)

    with step(4, "Verify that the line and the badge show 3"):
        expect(cart.quantity(VERDIGRIS)).to_have_text("3")
        cart.header.expect_cart_count(3)

    with step(5, "Take one sheet away"):
        cart.decrease(VERDIGRIS)

    with step(6, "Verify that the line and the badge show 2"):
        expect(cart.quantity(VERDIGRIS)).to_have_text("2")
        cart.header.expect_cart_count(2)


def test_decreasing_to_zero_removes_the_line(shopper, cart):
    """Taking away the last sheet empties the cart."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Lapis and open the cart"):
        shopper.fill_cart(LAPIS)
        cart.header.open_cart()

    with step(3, "Take the only sheet away"):
        cart.decrease(LAPIS)

    with step(4, "Verify that the cart is empty"):
        expect(cart.empty).to_be_visible()


def test_removing_a_line_can_be_undone(shopper, cart):
    """Undo brings a removed line back and the badge counts it again."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet each of Lapis and Obsidian and open the cart"):
        shopper.fill_cart(LAPIS, OBSIDIAN)
        cart.header.open_cart()

    with step(3, "Remove the line of Lapis"):
        cart.remove(LAPIS)

    with step(4, "Verify that the line is gone"):
        expect(cart.line(LAPIS)).to_have_count(0)

    with step(5, "Verify that the message says Lapis was removed"):
        cart.toast.expect_text(ShopText.removed(LAPIS))

    with step(6, "Undo the removal"):
        cart.toast.undo()

    with step(7, "Verify that the line is back"):
        expect(cart.line(LAPIS)).to_be_visible()

    with step(8, "Verify that the badge counts both patterns"):
        cart.header.expect_cart_count(2)


def test_cart_is_kept_after_a_reload(shopper, cart):
    """Reloading the page does not empty the cart."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Obsidian to the cart"):
        shopper.fill_cart(OBSIDIAN)

    with step(3, "Reload the page and open the cart"):
        cart.reload()
        cart.open()

    with step(4, "Verify that the line is still in the cart"):
        expect(cart.line(OBSIDIAN)).to_be_visible()


def test_empty_cart_offers_a_way_back(shopper, cart, inventory):
    """An empty cart links back to the patterns."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Open the cart without adding anything"):
        cart.open()

    with step(3, "Verify that the cart is empty"):
        expect(cart.empty).to_be_visible()

    with step(4, "Click the link to the patterns"):
        cart.browse.click()

    with step(5, "Verify that the patterns are shown"):
        expect(inventory.tile(LAPIS)).to_be_visible()


def test_continue_shopping_returns_to_patterns(shopper, cart):
    """Continue shopping leads from the cart to the patterns."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Lapis and open the cart"):
        shopper.fill_cart(LAPIS)
        cart.header.open_cart()

    with step(3, "Continue shopping"):
        inventory = cart.continue_shopping()

    with step(4, "Verify that all the patterns are shown"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_quantity_stops_at_the_largest_allowed(shopper, cart):
    """The plus button adds no more sheets once the line has as many as the shop allows."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Lapis and open the cart"):
        shopper.fill_cart(LAPIS)
        cart.header.open_cart()

    with step(3, "Press plus until the line has the largest quantity"):
        for _ in range(MAX_QTY - 1):
            cart.increase(LAPIS)

    with step(4, "Verify that the line shows the largest quantity"):
        expect(cart.quantity(LAPIS)).to_have_text(str(MAX_QTY))

    with step(5, "Press plus once more"):
        cart.increase(LAPIS)

    with step(6, "Verify that the line and the badge still show the largest quantity"):
        expect(cart.quantity(LAPIS)).to_have_text(str(MAX_QTY))
        cart.header.expect_cart_count(MAX_QTY)


def test_cart_is_kept_after_logging_out(shopper, cart):
    """A customer who logs out finds the same cart at the next sign-in."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Obsidian to the cart"):
        shopper.fill_cart(OBSIDIAN)

    with step(3, "Log out"):
        shopper.log_out()

    with step(4, "Sign in as anna again and open the cart"):
        shopper.sign_in()
        cart.header.open_cart()

    with step(5, "Verify that the line is still in the cart"):
        expect(cart.line(OBSIDIAN)).to_be_visible()


def test_each_customer_has_their_own_cart(shopper, cart):
    """A second customer in the same browser starts with an empty cart."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Add one sheet of Obsidian to the cart"):
        shopper.fill_cart(OBSIDIAN)

    with step(3, "Log out"):
        shopper.log_out()

    with step(4, "Sign in as bob and open the cart"):
        shopper.sign_in("bob")
        cart.header.open_cart()

    with step(5, "Verify that the cart of bob is empty"):
        expect(cart.empty).to_be_visible()
        cart.header.expect_cart_count(0)
