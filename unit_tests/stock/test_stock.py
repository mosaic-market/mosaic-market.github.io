"""The stock counts sheets and refuses to sell what is not there."""

import pytest

from shop.stock.stock import MOST_PER_ORDER, OutOfStock, Stock
from unit_tests.patterns import make_pattern


def stock_of(*sheets: int) -> Stock:
    """A shelf with patterns 1, 2, ... that have these numbers of sheets."""
    return Stock(tuple(make_pattern(number, opening_stock=left)
                       for number, left in enumerate(sheets, start=1)))


def test_an_order_takes_its_sheets():
    """Sold sheets leave the shelf."""
    stock = stock_of(10)

    stock.take({1: 4})

    assert stock.left(1) == 6


def test_the_last_sheets_can_be_sold():
    """An order may empty the shelf."""
    stock = stock_of(3)

    stock.take({1: 3})

    assert stock.left(1) == 0


def test_an_order_for_too_many_sheets_is_refused():
    """The message names the pattern and what is left."""
    stock = stock_of(3)

    with pytest.raises(OutOfStock, match="Plain: only 3 left"):
        stock.take({1: 4})


def test_a_refused_order_takes_nothing():
    """One pattern with too few sheets keeps the others on the shelf."""
    stock = stock_of(10, 0)

    with pytest.raises(OutOfStock):
        stock.take({1: 1, 2: 1})

    assert stock.left(1) == 10


def test_a_cancelled_order_gives_its_sheets_back():
    """Returned sheets can be sold again."""
    stock = stock_of(10)
    stock.take({1: 4})

    stock.give_back({1: 4})

    assert stock.left(1) == 10


@pytest.mark.parametrize("left, label", [
    (0, "Sold out"), (1, "Only 1 left"), (6, "Only 6 left"), (7, "In stock")])
def test_the_label_tells_how_much_is_left(left, label):
    """The exact number shows only when few sheets are left."""
    assert stock_of(left).label(1) == label


@pytest.mark.parametrize("left, most", [(3, 3), (MOST_PER_ORDER + 1, MOST_PER_ORDER)])
def test_one_order_is_limited_by_the_stock_and_the_order_limit(left, most):
    """The smaller of the two limits counts."""
    assert stock_of(left).most_per_order(1) == most


def test_refilling_brings_back_the_opening_stock():
    """An emptied shop starts full again."""
    stock = stock_of(10)
    stock.take({1: 4})

    stock.refill()

    assert stock.left(1) == 10


def test_saved_levels_can_be_restored():
    """A pattern missing from the saved levels keeps its opening stock."""
    stock = stock_of(10, 10)

    stock.restore({1: 2})

    assert stock.levels() == {1: 2, 2: 10}
