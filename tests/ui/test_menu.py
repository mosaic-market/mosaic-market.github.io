"""The side menu: navigation, about, reset and keyboard handling."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import LAPIS, OBSIDIAN, PERSONAS, ShopText
from tests.framework.steps import check

pytestmark = pytest.mark.ui


def test_menu_opens_and_closes_with_escape(shopper):
    """The menu opens from its button and closes with the Escape key."""
    inventory = shopper.sign_in()
    inventory.menu.open()
    inventory.header.expect_menu_open(True)
    inventory.menu.close_with_escape()
    inventory.header.expect_menu_open(False)


def test_about_lists_the_personas(shopper, about):
    """The about page lists every persona."""
    inventory = shopper.sign_in()
    inventory.menu.open().go("about")
    about.expect_shown()
    for persona in PERSONAS:
        with check(f"{persona} is listed"):
            expect(about.persona(persona)).to_be_visible()


def test_reset_app_state_empties_the_cart(shopper):
    """Reset app state empties the cart and says so."""
    inventory = shopper.sign_in()
    shopper.fill_cart(LAPIS, OBSIDIAN)
    inventory.menu.open().go("reset")
    inventory.toast.expect_text(ShopText.APP_RESET)
    inventory.header.expect_cart_count(0)


def test_all_items_returns_to_the_patterns(shopper, cart, inventory):
    """The menu leads from the cart back to the patterns."""
    shopper.sign_in()
    cart.open()
    cart.menu.open().go("all-items")
    with check("the patterns are shown"):
        expect(inventory.tile(LAPIS)).to_be_visible()
