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
from tests.framework.steps import check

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
    inventory = shopper.sign_in()
    inventory.sort_by(key)
    with check("the patterns are in the chosen order"):
        expect(inventory.tile_names).to_have_text([p.name for p in ORDERS[key]])


def test_sort_order_is_remembered(shopper):
    """The chosen sort order is still in use after a reload."""
    inventory = shopper.sign_in()
    inventory.sort_by("hilo")
    inventory.reload()
    inventory.expect_loaded()
    with check("the sort order is still in use"):
        expect(inventory.sort).to_have_value("hilo")
        assert inventory.prices() == sorted(inventory.prices(), reverse=True)


def test_prices_are_shown_per_sheet(shopper):
    """Every tile shows its pattern's catalogue price."""
    inventory = shopper.sign_in()
    inventory.sort_by("az")
    with check("every tile shows its price"):
        assert inventory.prices() == [p.price for p in ORDERS["az"]]
        expect(inventory.price(LAPIS)).to_contain_text(money(LAPIS.price))


def test_search_filters_by_name_and_description(shopper):
    """Search finds a pattern by a word in its name or its description."""
    inventory = shopper.sign_in()
    inventory.search_for(SEARCH_MARBLE_BY_NAME)
    with check("only the pattern with that name is shown"):
        expect(inventory.tiles).to_have_count(1)
        expect(inventory.tile(MARBLE)).to_be_visible()
    inventory.search_for(SEARCH_SAFFRON_BY_DESCRIPTION)
    with check("only the pattern with that description is shown"):
        expect(inventory.tile(SAFFRON)).to_be_visible()
        expect(inventory.tiles).to_have_count(1)


def test_search_results_update_as_you_type(shopper):
    """Typing in the search box narrows the patterns without another click."""
    inventory = shopper.sign_in()
    inventory.search_for(SEARCH_LAPIS_BY_NAME)
    with check("one pattern is shown"):
        expect(inventory.tiles).to_have_count(1)


def test_search_with_no_match_offers_to_clear(shopper):
    """A search that finds nothing names the word, and clearing it brings every pattern back."""
    inventory = shopper.sign_in()
    inventory.search_for(SEARCH_WITHOUT_MATCH)
    with check("the message names the search"):
        expect(inventory.no_results).to_contain_text(SEARCH_WITHOUT_MATCH)
    inventory.clear_search()
    with check("all the patterns are back"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_adding_and_removing_updates_the_cart_badge(shopper):
    """The cart badge follows patterns added and removed on their tiles."""
    inventory = shopper.sign_in()
    inventory.header.expect_cart_count(0)
    inventory.add(TERRACOTTA)
    inventory.add(SAFFRON)
    inventory.header.expect_cart_count(2)
    inventory.remove(TERRACOTTA)
    inventory.header.expect_cart_count(1)
    with check("the removed pattern can be added again"):
        expect(inventory.add_button(TERRACOTTA)).to_be_visible()


def test_product_page_shows_details_and_adds_to_cart(shopper):
    """A pattern's own page shows its description and price and can add it to the cart."""
    inventory = shopper.sign_in()
    product = inventory.open_product(MARBLE)
    with check("the page shows the description and price"):
        expect(product.detail(ShopText.MARBLE_DETAIL)).to_be_visible()
        expect(product.price(MARBLE)).to_be_visible()
    product.add(MARBLE)
    product.header.expect_cart_count(1)
    inventory = product.back()
    with check("all the patterns are shown"):
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_recommendations_show_three_patterns(shopper):
    """The patterns screen shows three recommended patterns."""
    inventory = shopper.sign_in()
    with check("three recommended patterns are shown"):
        expect(inventory.recommended).to_have_count(RECOMMENDATIONS_SHOWN, timeout=RECOMMENDATIONS_WAIT)
