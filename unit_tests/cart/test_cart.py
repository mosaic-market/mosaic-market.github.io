"""The cart adds up what a shopper is about to pay."""

import pytest

from shop.cart.cart import Cart, cart_of
from unit_tests.patterns import make_pattern

PATTERNS = (make_pattern(1, price=1000), make_pattern(2, price=250))


def test_the_subtotal_counts_every_sheet():
    """Each line costs its price times its sheets."""
    cart = cart_of({1: 2, 2: 3}, PATTERNS)

    assert (cart.sheets, cart.subtotal) == (5, 2750)


def test_an_empty_cart_costs_nothing():
    """There are no lines to add up."""
    assert Cart([]).total == 0


def test_a_pattern_the_shop_does_not_know_is_left_out():
    """An old saved cart still opens."""
    cart = cart_of({1: 1, 99: 1}, PATTERNS)

    assert [line.pattern.id for line in cart.lines] == [1]


@pytest.mark.parametrize("code, total, saving", [("TILE25", 750, 250), ("", 1000, 0), ("NOPE", 1000, 0)])
def test_only_a_known_code_lowers_the_price(code, total, saving):
    """The saving is the difference to the subtotal."""
    cart = cart_of({1: 1}, PATTERNS, code)

    assert (cart.total, cart.saving) == (total, saving)
