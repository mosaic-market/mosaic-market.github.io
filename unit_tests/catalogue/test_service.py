"""The catalogue finds the patterns that fit what a shopper ticked."""

import pytest

from shop.catalogue.service import CatalogueService
from shop.errors import BadRequest
from shop.stock.stock import Stock
from shop.visit import visit_of
from shop.wish_list.service import WishListService
from unit_tests.patterns import make_pattern

PATTERNS = (
    make_pattern(1, rooms=("Kitchen",), price=1499),
    make_pattern(2, rooms=("Kitchen", "Hall"), price=1500, opening_stock=0),
    make_pattern(3, rooms=("Floor",), price=2000),
    make_pattern(4, rooms=("Floor",), price=2001, material="Stone"),
)


@pytest.fixture
def catalogue() -> CatalogueService:
    """A catalogue of the four patterns above."""
    return CatalogueService(PATTERNS, Stock(PATTERNS), WishListService(PATTERNS))


@pytest.mark.parametrize("ticked, expected", [
    ({}, [1, 2, 3, 4]),
    ({"room": ["Hall"]}, [2]),
    ({"room": ["Hall", "Floor"]}, [2, 3, 4]),
    ({"room": ["Floor"], "material": ["Stone"]}, [4]),
    ({"price": ["low"]}, [1]),
    ({"price": ["middle"]}, [2, 3]),
    ({"price": ["high"]}, [4]),
    ({"stock": ["available"]}, [1, 3, 4]),
    ({"room": ["Bathroom"]}, []),
])
def test_ticked_boxes_choose_the_patterns(catalogue, ticked, expected):
    """Boxes of one group widen the choice, and groups narrow it together."""
    found = catalogue.matching(ticked)

    assert [pattern.id for pattern in found] == expected


def test_an_unknown_filter_is_refused(catalogue):
    """A value that no box has is an error, not an empty list."""
    with pytest.raises(BadRequest, match="unknown room filter Garage"):
        catalogue.matching({"room": ["Garage"]})


def test_a_pattern_shows_its_stock(catalogue):
    """A sold out pattern says so and allows no sheets."""
    sold_out = catalogue.public(PATTERNS[1])

    assert sold_out["stock_label"] == "Sold out"
    assert sold_out["most_per_order"] == 0


def test_the_filter_panel_counts_patterns(catalogue):
    """The number beside a box is how many patterns it would show."""
    rooms = catalogue.filter_panel({})[0]["options"]

    counts = {option["label"]: option["count"] for option in rooms}

    assert counts == {"Kitchen": 2, "Bathroom": 0, "Floor": 2, "Hall": 1}


def test_a_shopper_sees_what_is_in_the_cart_and_saved(catalogue):
    """The buttons on a pattern depend on both."""
    visit = visit_of("anna", {"cart": [[1, 2]]})

    pattern = catalogue.by_id(1, visit)

    assert (pattern.in_cart, pattern.saved) == (True, False)


def test_an_unknown_pattern_is_not_found(catalogue):
    """There is nothing to show for an id the shop does not have."""
    assert catalogue.by_id(99, visit_of("anna", {})) is None


def test_the_filter_panel_remembers_ticked_boxes(catalogue):
    """A shopper who comes back finds the same boxes ticked."""
    rooms = catalogue.filter_panel({"room": ["Hall"]})[0]["options"]

    assert [option["label"] for option in rooms if option["ticked"]] == ["Hall"]
