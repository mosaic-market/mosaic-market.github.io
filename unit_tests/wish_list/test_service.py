"""The wish list keeps the patterns a shopper saved."""

import pytest

from shop.errors import BadRequest
from shop.wish_list.service import WishListService
from unit_tests.patterns import make_pattern


@pytest.fixture
def wish_lists() -> WishListService:
    """Empty wish lists in a shop with patterns 1 and 2."""
    return WishListService((make_pattern(1), make_pattern(2)))


def test_the_newest_pattern_comes_first(wish_lists):
    """The list is in the order a shopper remembers."""
    wish_lists.add("anna", 1)
    wish_lists.add("anna", 2)

    assert wish_lists.of("anna") == [2, 1]


def test_a_pattern_is_kept_only_once(wish_lists):
    """Saving the same pattern again changes nothing."""
    wish_lists.add("anna", 1)
    wish_lists.add("anna", 1)

    assert wish_lists.of("anna") == [1]


def test_each_shopper_has_a_list_of_their_own(wish_lists):
    """What anna saves does not show for bob."""
    wish_lists.add("anna", 1)

    assert wish_lists.of("bob") == []


def test_a_removed_pattern_is_gone(wish_lists):
    """The other patterns stay."""
    wish_lists.add("anna", 1)
    wish_lists.add("anna", 2)

    wish_lists.remove("anna", 1)

    assert wish_lists.of("anna") == [2]


@pytest.mark.parametrize("product_id", [99, None, "1", [1]])
def test_an_unknown_pattern_is_refused(wish_lists, product_id):
    """Only patterns the shop sells can be saved."""
    with pytest.raises(BadRequest, match="unknown product"):
        wish_lists.add("anna", product_id)
