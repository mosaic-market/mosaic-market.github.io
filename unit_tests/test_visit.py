"""A visit is read from what the browser remembers."""

import pytest

from shop.errors import BadRequest
from shop.visit import visit_of


def test_a_visit_knows_the_cart():
    """The cart arrives as pairs of pattern and sheets."""
    assert visit_of("anna", {"cart": [[1, 2]]}).cart == {1: 2}


def test_a_new_browser_remembers_nothing():
    """Every choice starts empty."""
    visit = visit_of("anna", {})

    assert (visit.cart, visit.filters, visit.delivery, visit.search) == ({}, {}, None, "")


@pytest.mark.parametrize("remembered", [{"cart": 5}, {"cart": [["x", 1]]}, {"filters": [1]}])
def test_a_broken_memory_is_refused(remembered):
    """The shopper gets a clear error."""
    with pytest.raises(BadRequest, match="cannot be read"):
        visit_of("anna", remembered)
