"""The side menu: navigation, about, reset and keyboard handling."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import LAPIS, OBSIDIAN, PERSONAS, ShopText
from tests.framework.steps import step

pytestmark = pytest.mark.ui


def test_menu_opens_and_closes_with_escape(shopper):
    """The menu opens from its button and closes with the Escape key."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Open the menu"):
        inventory.menu.open()

    with step(3, "Verify that the menu is open"):
        inventory.header.expect_menu_open(True)

    with step(4, "Press Escape"):
        inventory.menu.close_with_escape()

    with step(5, "Verify that the menu is closed"):
        inventory.header.expect_menu_open(False)


def test_about_lists_the_personas(shopper, about):
    """The about page lists every persona."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Open the about page from the menu"):
        inventory.menu.open().go("about")

    with step(3, "Verify that the about page is shown"):
        about.expect_shown()

    with step(4, "Verify that every persona is listed"):
        for persona in PERSONAS:
            expect(about.persona(persona)).to_be_visible()


def test_reset_app_state_empties_the_cart(shopper):
    """Reset app state empties the cart and says so."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Add one sheet each of Lapis and Obsidian to the cart"):
        shopper.fill_cart(LAPIS, OBSIDIAN)

    with step(3, "Choose Reset app state in the menu"):
        inventory.menu.open().go("reset")

    with step(4, "Verify that the message says the app was reset"):
        inventory.toast.expect_text(ShopText.APP_RESET)

    with step(5, "Verify that the badge shows 0"):
        inventory.header.expect_cart_count(0)


def test_all_items_returns_to_the_patterns(shopper, cart, inventory):
    """The menu leads from the cart back to the patterns."""
    with step(1, "Sign in as anna"):
        shopper.sign_in()

    with step(2, "Open the cart"):
        cart.open()

    with step(3, "Choose All items in the menu"):
        cart.menu.open().go("all-items")

    with step(4, "Verify that the patterns are shown"):
        expect(inventory.tile(LAPIS)).to_be_visible()
