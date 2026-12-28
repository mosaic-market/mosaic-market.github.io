"""Catalogue API: health, products and recommendations."""

from __future__ import annotations

import time

from tests.framework.data import ALL_PRODUCTS, RECOMMENDATIONS_BUDGET, RECOMMENDATIONS_SHOWN
from tests.framework.steps import check


def test_health(catalogue):
    """The health check says the shop is up."""
    res = catalogue.health()
    with check("the shop says it is up"):
        assert res.status == 200
        assert res.json() == {"status": "ok"}


def test_products_are_listed(catalogue):
    """Every pattern is listed with the fields the page needs and a price."""
    products = catalogue.products().json()
    with check("every pattern has its fields and a price"):
        assert len(products) == len(ALL_PRODUCTS)
        assert {"id", "name", "price", "desc", "art"} <= products[0].keys()
        assert all(p["price"] > 0 for p in products)


def test_products_match_the_catalogue(catalogue):
    """The listed ids, names and prices are the catalogue's."""
    listed = {(p["id"], p["name"], p["price"]) for p in catalogue.products().json()}
    with check("ids, names and prices match the catalogue"):
        assert listed == {(p.id, p.name, p.price) for p in ALL_PRODUCTS}


def test_product_ids_are_unique(catalogue):
    """No two patterns share an id."""
    ids = [p["id"] for p in catalogue.products().json()]
    with check("no id appears twice"):
        assert len(ids) == len(set(ids))


def test_recommendations_are_three_known_products(catalogue):
    """Recommendations are three different patterns from the catalogue."""
    picks = catalogue.recommendations().json()
    known = {p.id for p in ALL_PRODUCTS}
    with check("there are three different patterns from the catalogue"):
        assert len(picks) == RECOMMENDATIONS_SHOWN
        assert len({p["id"] for p in picks}) == RECOMMENDATIONS_SHOWN
        assert {p["id"] for p in picks} <= known


def test_recommendations_respond_quickly(catalogue):
    """Recommendations answer within the page's time budget."""
    start = time.perf_counter()
    res = catalogue.recommendations()
    elapsed = time.perf_counter() - start
    with check("the recommendations arrive within the time budget"):
        assert res.status == 200
        assert len(res.json()) == RECOMMENDATIONS_SHOWN
        assert elapsed < RECOMMENDATIONS_BUDGET, (
            f"recommendations took {elapsed:.2f}s, budget is {RECOMMENDATIONS_BUDGET:.2f}s")
