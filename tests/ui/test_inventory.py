"""The patterns screen: sorting, searching, adding to the cart, the product page."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import (
    ALL_PRODUCTS,
    LAPIS,
    MARBLE,
    RECOMMENDATIONS_SHOWN,
    RECOMMENDATIONS_WAIT,
    SAFFRON,
    SEARCH_LAPIS_BY_NAME,
    SEARCH_MARBLE_BY_NAME,
    SEARCH_SAFFRON_BY_DESCRIPTION,
    SEARCH_WITHOUT_MATCH,
    TERRACOTTA,
    ShopText,
    money,
)
from tests.framework.steps import step

pytestmark = pytest.mark.ui

ORDERS = {
    "az": sorted(ALL_PRODUCTS, key=lambda p: p.name),
    "za": sorted(ALL_PRODUCTS, key=lambda p: p.name, reverse=True),
    "lohi": sorted(ALL_PRODUCTS, key=lambda p: p.price),
    "hilo": sorted(ALL_PRODUCTS, key=lambda p: p.price, reverse=True),
}


@pytest.mark.parametrize("key", ORDERS)
def test_sorting_orders_the_patterns(shopper, key):
    """Each sort option puts the patterns in its order."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Choose the sort order"):
        inventory.sort_by(key)

    with step(3, "Verify that the patterns are in that order"):
        expect(inventory.tile_names).to_have_text([p.name for p in ORDERS[key]])


def test_sort_order_is_remembered(shopper):
    """The chosen sort order is still in use after a reload."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Sort by price from high to low"):
        inventory.sort_by("hilo")

    with step(3, "Reload the page"):
        inventory.reload()

    with step(4, "Verify that the sort order is still chosen"):
        inventory.expect_loaded()
        expect(inventory.sort).to_have_value("hilo")

    with step(5, "Verify that the prices go from high to low"):
        assert inventory.prices() == sorted(inventory.prices(), reverse=True)


def test_prices_are_shown_per_sheet(shopper):
    """Every tile shows its pattern's catalogue price."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Sort by name"):
        inventory.sort_by("az")

    with step(3, "Verify that every tile shows its catalogue price"):
        assert inventory.prices() == [p.price for p in ORDERS["az"]]
        expect(inventory.price(LAPIS)).to_contain_text(money(LAPIS.price))


def test_search_filters_by_name_and_description(shopper):
    """Search finds a pattern by a word in its name or its description."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Search for a word in the name of Marble"):
        inventory.search_for(SEARCH_MARBLE_BY_NAME)

    with step(3, "Verify that only Marble is shown"):
        expect(inventory.tiles).to_have_count(1)
        expect(inventory.tile(MARBLE)).to_be_visible()

    with step(4, "Search for a word in the description of Saffron"):
        inventory.search_for(SEARCH_SAFFRON_BY_DESCRIPTION)

    with step(5, "Verify that only Saffron is shown"):
        expect(inventory.tile(SAFFRON)).to_be_visible()
        expect(inventory.tiles).to_have_count(1)


def test_search_results_update_as_you_type(shopper):
    """Typing in the search box narrows the patterns without another click."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Type the name of a pattern into the search box"):
        inventory.search_for(SEARCH_LAPIS_BY_NAME)

    with step(3, "Verify that one pattern is shown"):
        expect(inventory.tiles).to_have_count(1)


def test_search_with_no_match_offers_to_clear(shopper):
    """A search that finds nothing names the word, and clearing it brings every pattern back."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Search for a word no pattern has"):
        inventory.search_for(SEARCH_WITHOUT_MATCH)

    with step(3, "Verify that the message names the word"):
        expect(inventory.no_results).to_contain_text(SEARCH_WITHOUT_MATCH)

    with step(4, "Clear the search"):
        inventory.clear_search()

    with step(5, "Verify that all the patterns are back"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_adding_and_removing_updates_the_cart_badge(shopper):
    """The cart badge follows patterns added and removed on their tiles."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Verify that the badge shows 0"):
        inventory.header.expect_cart_count(0)

    with step(3, "Add Terracotta and Saffron to the cart"):
        inventory.add(TERRACOTTA)
        inventory.add(SAFFRON)

    with step(4, "Verify that the badge shows 2"):
        inventory.header.expect_cart_count(2)

    with step(5, "Remove Terracotta from the cart"):
        inventory.remove(TERRACOTTA)

    with step(6, "Verify that the badge shows 1"):
        inventory.header.expect_cart_count(1)

    with step(7, "Verify that Terracotta can be added again"):
        expect(inventory.add_button(TERRACOTTA)).to_be_visible()


def test_product_page_shows_details_and_adds_to_cart(shopper):
    """A pattern's own page shows its description and price and can add it to the cart."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Open the page of Marble"):
        product = inventory.open_product(MARBLE)

    with step(3, "Verify that the page shows the description and price"):
        expect(product.detail(ShopText.MARBLE_DETAIL)).to_be_visible()
        expect(product.price(MARBLE)).to_be_visible()

    with step(4, "Add Marble to the cart"):
        product.add(MARBLE)

    with step(5, "Verify that the badge shows 1"):
        product.header.expect_cart_count(1)

    with step(6, "Go back to the patterns"):
        inventory = product.back()

    with step(7, "Verify that all the patterns are shown"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_recommendations_show_three_patterns(shopper):
    """The patterns screen shows three recommended patterns."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in()

    with step(2, "Verify that three recommended patterns are shown"):
        expect(inventory.recommended).to_have_count(RECOMMENDATIONS_SHOWN, timeout=RECOMMENDATIONS_WAIT)
