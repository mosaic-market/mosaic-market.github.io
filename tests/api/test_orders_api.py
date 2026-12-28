"""Orders over the API: pricing, validation, the order life cycle and ownership."""

from __future__ import annotations

import pytest

from tests.framework.data import (
    LAPIS,
    MARBLE,
    MAX_QTY,
    OBSIDIAN,
    TERRACOTTA,
    UNKNOWN_CODE,
    UNKNOWN_ORDER_ID,
    UNKNOWN_PRODUCT_ID,
    ApiErrors,
    Delivery,
    ShopText,
    discounted,
)
from tests.framework.steps import check


# --- creating orders -----------------------------------------------------------------------

def test_new_order_is_created_with_its_total(orders):
    """A new order belongs to its customer, lists its items and adds up their prices."""
    res = orders.create([{"product_id": LAPIS.id, "qty": 2}, {"product_id": TERRACOTTA.id, "qty": 1}])
    with check("the order is accepted"):
        assert res.status == 201
    order = res.json()
    with check("the order has its owner, items and total"):
        assert order["status"] == "created"
        assert order["owner"] == "anna"
        assert order["subtotal"] == order["total"] == 2 * LAPIS.price + TERRACOTTA.price
        assert [i["name"] for i in order["items"]] == [LAPIS.name, TERRACOTTA.name]


@pytest.mark.parametrize("typed", ["TILE25", "tile25", "  Tile25 "])
def test_discount_code_is_applied_in_any_case(orders, typed):
    """A discount code works in capitals, in small letters and with spaces around it."""
    order = orders.create([{"product_id": MARBLE.id, "qty": 2}], typed).json()
    with check("the order has the code and the lower total"):
        assert order["discount_code"] == "TILE25"
        assert order["total"] == discounted(2 * MARBLE.price, "TILE25")


def test_unknown_discount_code_is_rejected(orders):
    """An order with a code the shop does not know is refused."""
    res = orders.create([{"product_id": LAPIS.id, "qty": 1}], UNKNOWN_CODE)
    with check("the order is refused because of the code"):
        assert res.status == 400
        assert ApiErrors.UNKNOWN_CODE in res.json()["error"]


@pytest.mark.parametrize("items,error", [
    ([], ApiErrors.NO_ITEMS),
    ([{"product_id": UNKNOWN_PRODUCT_ID, "qty": 1}], ApiErrors.UNKNOWN_PRODUCT),
    ([{"product_id": LAPIS.id, "qty": 0}], ApiErrors.BAD_QTY),
    ([{"product_id": LAPIS.id, "qty": MAX_QTY + 1}], ApiErrors.BAD_QTY),
    ([{"product_id": LAPIS.id, "qty": "2"}], ApiErrors.BAD_QTY),
])
def test_invalid_items_are_rejected(orders, items, error):
    """An order with no items, an unknown pattern or a bad quantity is refused with the reason."""
    res = orders.create(items)
    with check("the order is refused with the reason"):
        assert res.status == 400
        assert error in res.json()["error"]


def test_delivery_details_are_stored(orders):
    """The delivery details sent with an order are kept on it."""
    order = orders.create([{"product_id": LAPIS.id, "qty": 1}], ship_to=Delivery()).json()
    with check("the order keeps the delivery details"):
        assert order["ship_to"] == Delivery().as_json()


@pytest.mark.parametrize("missing,message", [("first_name", "First name"), ("last_name", "Last name"),
                                             ("postal_code", "Postal code")])
def test_delivery_details_must_be_complete(orders, missing, message):
    """A blank delivery field is refused and named."""
    ship_to = {**Delivery().as_json(), missing: "  "}
    res = orders.create([{"product_id": LAPIS.id, "qty": 1}], ship_to=ship_to)
    with check("the order is refused and names the field"):
        assert res.status == 400
        assert res.json()["error"] == ShopText.required(message)


def test_each_user_lists_only_their_own_orders(orders, bob_orders, order_steps):
    """A customer's list leaves out other customers' orders."""
    mine = order_steps.created()
    bob_orders.create([{"product_id": OBSIDIAN.id, "qty": 1}])
    with check("only the customer's own order is listed"):
        assert [o["id"] for o in orders.list().json()] == [mine["id"]]


# --- paying and shipping -------------------------------------------------------------------

def test_paying_charges_the_total_once(orders, order_steps):
    """Paying an order marks it paid and makes one charge for its total."""
    order = order_steps.created(LAPIS.id, 2)
    paid = orders.pay(order["id"])
    with check("the order is paid and charged once for its total"):
        assert paid.status == 200 and paid.json()["status"] == "paid"
        assert orders.charges(order["id"]).json() == [{"order_id": order["id"], "amount": 3 * LAPIS.price}]


def test_a_paid_order_cannot_be_paid_again(orders, order_steps):
    """A second payment is refused and charges nothing more."""
    order = order_steps.paid()
    res = orders.pay(order["id"])
    with check("the second payment is refused and there is one charge"):
        assert res.status == 409
        assert len(orders.charges(order["id"]).json()) == 1


def test_only_paid_orders_ship(orders, order_steps):
    """An order ships after it is paid and not before."""
    order = order_steps.created()
    with check("an unpaid order does not ship"):
        assert orders.ship(order["id"]).status == 409
    orders.pay(order["id"])
    shipped = orders.ship(order["id"])
    with check("the paid order ships"):
        assert shipped.status == 200 and shipped.json()["status"] == "shipped"


def test_nobody_can_pay_someone_elses_order(bob_orders, order_steps):
    """Another customer's order looks missing to anyone who tries to pay it."""
    order = order_steps.created()
    with check("the order looks missing to another customer"):
        assert bob_orders.pay(order["id"]).status == 404


def test_charges_are_private(bob_orders, order_steps):
    """Another customer cannot see an order's charges."""
    order = order_steps.paid()
    with check("the charges look missing to another customer"):
        assert bob_orders.charges(order["id"]).status == 404


def test_unknown_order_is_not_found(orders):
    """Asking for an order number the shop never gave out answers not found."""
    with check("the order is not found"):
        assert orders.get(UNKNOWN_ORDER_ID).status == 404


# --- cancelling ----------------------------------------------------------------------------

def test_cancel_unpaid_order(orders, order_steps):
    """Cancelling an unpaid order refunds nothing."""
    order = order_steps.created()
    res = orders.cancel(order["id"])
    with check("the order is cancelled and nothing is refunded"):
        assert res.status == 200
        assert res.json()["status"] == "cancelled"
        assert res.json()["refunded"] == 0


def test_cancel_paid_order_refunds_in_full(orders, order_steps):
    """Cancelling a paid order refunds its total."""
    order = order_steps.paid()
    res = orders.cancel(order["id"])
    with check("the whole total is refunded"):
        assert res.status == 200
        assert res.json()["refunded"] == order["total"]


def test_cancel_paid_discounted_order_refunds_in_full(orders, order_steps):
    """A paid order bought with a discount code is refunded what was paid."""
    order = order_steps.paid(LAPIS.id, 2, code="MOSAIC10")
    res = orders.cancel(order["id"])
    with check("the whole total is refunded"):
        assert res.status == 200, f"cancel returned {res.status}: {res.text()}"
        assert res.json()["refunded"] == order["total"]


def test_cancelled_orders_stay_in_my_orders(orders, order_steps):
    """A cancelled order is still listed, marked cancelled."""
    order = order_steps.paid()
    orders.cancel(order["id"])
    listed = {o["id"]: o["status"] for o in orders.list().json()}
    with check("the order is listed as cancelled"):
        assert listed.get(order["id"]) == "cancelled"


def test_a_cancelled_order_cannot_be_cancelled_again(orders, order_steps):
    """A second cancel is refused."""
    order = order_steps.created()
    orders.cancel(order["id"])
    with check("the second cancel is refused"):
        assert orders.cancel(order["id"]).status == 409


def test_shipped_order_cannot_be_cancelled(orders, order_steps):
    """A shipped order refuses to be cancelled and stays shipped."""
    order = order_steps.shipped()
    res = orders.cancel(order["id"])
    with check("the cancel is refused and the order stays shipped"):
        assert res.status == 409
        assert orders.get(order["id"]).json()["status"] == "shipped"
