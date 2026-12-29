"""Orders and the stock stay in step."""

import pytest

from shop.catalogue.patterns import PATTERNS
from shop.stock.stock import OutOfStock, Stock
from shop.store import Store

PATTERN = PATTERNS[0]


@pytest.fixture
def store() -> Store:
    """An empty shop with its opening stock."""
    return Store(Stock(PATTERNS))


def items(*sheets: int) -> list[dict]:
    """One order line of the same pattern for each number of sheets."""
    return [{"product_id": PATTERN.id, "qty": qty} for qty in sheets]


def test_an_order_takes_all_its_lines_from_the_stock(store):
    """Two lines of one pattern count together."""
    store.create_order("anna", items(2, 3), None)

    assert store.stock.left(PATTERN.id) == PATTERN.opening_stock - 5


def test_cancelling_an_order_gives_the_sheets_back(store):
    """The shelf is as full as before the order."""
    order = store.create_order("anna", items(2), None)

    store.cancel("anna", order.id)

    assert store.stock.left(PATTERN.id) == PATTERN.opening_stock


def test_an_order_without_enough_stock_is_not_kept(store):
    """A refused order does not appear in My orders."""
    store.stock.restore({PATTERN.id: 1})

    with pytest.raises(OutOfStock):
        store.create_order("anna", items(2), None)

    assert store.my_orders("anna") == []
