"""Catalogue API: health, products and recommendations."""

from __future__ import annotations

import time

from tests.framework.data import ALL_PRODUCTS, RECOMMENDATIONS_BUDGET, RECOMMENDATIONS_SHOWN
from tests.framework.steps import step


def test_health(catalogue):
    """The health check says the shop is up."""
    with step(1, "Ask whether the shop is up"):
        res = catalogue.health()

    with step(2, "Verify that the shop says it is up"):
        assert res.status == 200
        assert res.json() == {"status": "ok"}


def test_products_are_listed(catalogue):
    """Every pattern is listed with the fields the page needs and a price."""
    with step(1, "List the patterns"):
        products = catalogue.products().json()

    with step(2, "Verify that every pattern is listed"):
        assert len(products) == len(ALL_PRODUCTS)

    with step(3, "Verify that the patterns have the fields the page needs and a price"):
        assert {"id", "name", "price", "desc", "art"} <= products[0].keys()
        assert all(p["price"] > 0 for p in products)


def test_products_match_the_catalogue(catalogue):
    """The listed ids, names and prices are the catalogue's."""
    with step(1, "List the patterns"):
        listed = {(p["id"], p["name"], p["price"]) for p in catalogue.products().json()}

    with step(2, "Verify that ids, names and prices match the catalogue"):
        assert listed == {(p.id, p.name, p.price) for p in ALL_PRODUCTS}


def test_product_ids_are_unique(catalogue):
    """No two patterns share an id."""
    with step(1, "List the patterns"):
        ids = [p["id"] for p in catalogue.products().json()]

    with step(2, "Verify that no id appears twice"):
        assert len(ids) == len(set(ids))


def test_recommendations_are_three_known_products(catalogue):
    """Recommendations are three different patterns from the catalogue."""
    with step(1, "Ask for recommendations"):
        picks = catalogue.recommendations().json()

    with step(2, "Verify that there are three different patterns"):
        assert len(picks) == RECOMMENDATIONS_SHOWN
        assert len({p["id"] for p in picks}) == RECOMMENDATIONS_SHOWN

    with step(3, "Verify that they are all in the catalogue"):
        assert {p["id"] for p in picks} <= {p.id for p in ALL_PRODUCTS}


def test_recommendations_respond_quickly(catalogue):
    """Recommendations answer within the page's time budget."""
    with step(1, "Ask for recommendations and measure the time"):
        start = time.perf_counter()
        res = catalogue.recommendations()
        elapsed = time.perf_counter() - start

    with step(2, "Verify that the recommendations arrive"):
        assert res.status == 200
        assert len(res.json()) == RECOMMENDATIONS_SHOWN

    with step(3, "Verify that they arrive within the time budget"):
        assert elapsed < RECOMMENDATIONS_BUDGET, (
            f"recommendations took {elapsed:.2f}s, budget is {RECOMMENDATIONS_BUDGET:.2f}s")
