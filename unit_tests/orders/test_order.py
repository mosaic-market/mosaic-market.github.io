"""An order knows how far it is."""

from datetime import datetime, timezone

from shop.orders.order import Order

MORNING = datetime(2026, 12, 9, 8, 5, tzinfo=timezone.utc)


def order_that_was(*statuses: str) -> Order:
    """An order that went through these statuses, all in one morning."""
    order = Order(id=1, owner="anna", items=[], subtotal=0, discount_code=None, total=0)
    for status in statuses:
        order.move_to(status, MORNING)
    return order


def steps_done(order: Order) -> list[tuple[str, bool]]:
    """The names of the steps, and whether the order reached them."""
    return [(step["name"], step["done"]) for step in order.timeline()]


def test_a_paid_order_still_has_to_be_sent():
    """Steps that did not happen yet are shown as open."""
    order = order_that_was("created", "paid")

    assert steps_done(order) == [("Placed", True), ("Paid", True), ("On its way", False)]


def test_a_cancelled_order_ends_with_cancelled():
    """Steps the order never reached are left out."""
    order = order_that_was("created", "cancelled")

    assert steps_done(order) == [("Placed", True), ("Cancelled", True)]


def test_a_step_shows_when_it_happened():
    """An open step has no time."""
    order = order_that_was("created")

    times = [step["time"] for step in order.timeline()]

    assert times == ["9 Dec, 08:05 UTC", "", ""]


def test_sheets_of_one_pattern_are_added_up():
    """Two lines of the same pattern count together."""
    order = order_that_was("created")
    order.items = [{"product_id": 1, "qty": 2}, {"product_id": 1, "qty": 3}]

    assert order.sheets() == {1: 5}
