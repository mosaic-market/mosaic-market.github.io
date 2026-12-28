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
from tests.framework.steps import step


# --- creating orders -----------------------------------------------------------------------

def test_new_order_is_created_with_its_total(orders):
    """A new order belongs to its customer, lists its items and adds up their prices."""
    with step(1, "Order two sheets of Lapis and one of Terracotta"):
        res = orders.create([{"product_id": LAPIS.id, "qty": 2}, {"product_id": TERRACOTTA.id, "qty": 1}])

    with step(2, "Verify that the order is accepted"):
        assert res.status == 201

    with step(3, "Verify that the order is new and belongs to anna"):
        order = res.json()
        assert order["status"] == "created"
        assert order["owner"] == "anna"

    with step(4, "Verify that the order has the right total and items"):
        assert order["subtotal"] == order["total"] == 2 * LAPIS.price + TERRACOTTA.price
        assert [i["name"] for i in order["items"]] == [LAPIS.name, TERRACOTTA.name]


@pytest.mark.parametrize("typed", ["TILE25", "tile25", "  Tile25 "])
def test_discount_code_is_applied_in_any_case(orders, typed):
    """A discount code works in capitals, in small letters and with spaces around it."""
    with step(1, "Order two sheets of Marble with the discount code"):
        order = orders.create([{"product_id": MARBLE.id, "qty": 2}], typed).json()

    with step(2, "Verify that the order has the code and the lower total"):
        assert order["discount_code"] == "TILE25"
        assert order["total"] == discounted(2 * MARBLE.price, "TILE25")


def test_unknown_discount_code_is_rejected(orders):
    """An order with a code the shop does not know is refused."""
    with step(1, "Try to order with a code the shop does not know"):
        res = orders.create([{"product_id": LAPIS.id, "qty": 1}], UNKNOWN_CODE)

    with step(2, "Verify that the order is refused because of the code"):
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
    with step(1, "Try to order the invalid items"):
        res = orders.create(items)

    with step(2, "Verify that the order is refused with the reason"):
        assert res.status == 400
        assert error in res.json()["error"]


def test_an_order_can_have_the_largest_quantity(orders):
    """An order for as many sheets as the shop allows is accepted."""
    with step(1, "Order the largest quantity of Lapis"):
        res = orders.create([{"product_id": LAPIS.id, "qty": MAX_QTY}])

    with step(2, "Verify that the order is accepted"):
        assert res.status == 201

    with step(3, "Verify that the total covers every sheet"):
        assert res.json()["total"] == MAX_QTY * LAPIS.price


def test_delivery_details_are_stored(orders):
    """The delivery details sent with an order are kept on it."""
    with step(1, "Order one sheet of Lapis with delivery details"):
        order = orders.create([{"product_id": LAPIS.id, "qty": 1}], ship_to=Delivery()).json()

    with step(2, "Verify that the order keeps the delivery details"):
        assert order["ship_to"] == Delivery().as_json()


@pytest.mark.parametrize("missing,message", [("first_name", "First name"), ("last_name", "Last name"),
                                             ("postal_code", "Postal code")])
def test_delivery_details_must_be_complete(orders, missing, message):
    """A blank delivery field is refused and named."""
    with step(1, "Try to order with one delivery field left blank"):
        ship_to = {**Delivery().as_json(), missing: "  "}
        res = orders.create([{"product_id": LAPIS.id, "qty": 1}], ship_to=ship_to)

    with step(2, "Verify that the order is refused and the field is named"):
        assert res.status == 400
        assert res.json()["error"] == ShopText.required(message)


def test_each_user_lists_only_their_own_orders(orders, bob_orders, order_steps):
    """A customer's list leaves out other customers' orders."""
    with step(1, "Place an order as anna"):
        mine = order_steps.created()

    with step(2, "Place an order as bob"):
        bob_orders.create([{"product_id": OBSIDIAN.id, "qty": 1}])

    with step(3, "List the orders as anna"):
        listed = orders.list().json()

    with step(4, "Verify that only anna's own order is listed"):
        assert [o["id"] for o in listed] == [mine["id"]]


# --- paying and shipping -------------------------------------------------------------------

def test_paying_charges_the_total_once(orders, order_steps):
    """Paying an order marks it paid and makes one charge for its total."""
    with step(1, "Place an order for Lapis"):
        order = order_steps.created(LAPIS.id, 2)

    with step(2, "Pay the order"):
        paid = orders.pay(order["id"])

    with step(3, "Verify that the order is paid"):
        assert paid.status == 200
        assert paid.json()["status"] == "paid"

    with step(4, "List the charges for the order"):
        charges = orders.charges(order["id"]).json()

    with step(5, "Verify that there is one charge for the total"):
        assert charges == [{"order_id": order["id"], "amount": 3 * LAPIS.price}]


def test_a_paid_order_cannot_be_paid_again(orders, order_steps):
    """A second payment is refused and charges nothing more."""
    with step(1, "Place and pay an order"):
        order = order_steps.paid()

    with step(2, "Try to pay the order again"):
        res = orders.pay(order["id"])

    with step(3, "Verify that the second payment is refused"):
        assert res.status == 409

    with step(4, "List the charges for the order"):
        charges = orders.charges(order["id"]).json()

    with step(5, "Verify that there is only one charge"):
        assert len(charges) == 1


def test_only_paid_orders_ship(orders, order_steps):
    """An order ships after it is paid and not before."""
    with step(1, "Place an order without paying"):
        order = order_steps.created()

    with step(2, "Try to ship the unpaid order"):
        refused = orders.ship(order["id"])

    with step(3, "Verify that the shop refuses to ship it"):
        assert refused.status == 409

    with step(4, "Pay the order"):
        orders.pay(order["id"])

    with step(5, "Ship the paid order"):
        shipped = orders.ship(order["id"])

    with step(6, "Verify that the order is shipped"):
        assert shipped.status == 200
        assert shipped.json()["status"] == "shipped"


def test_nobody_can_pay_someone_elses_order(bob_orders, order_steps):
    """Another customer's order looks missing to anyone who tries to pay it."""
    with step(1, "Place an order as anna"):
        order = order_steps.created()

    with step(2, "Try to pay the order as bob"):
        res = bob_orders.pay(order["id"])

    with step(3, "Verify that the order looks missing to bob"):
        assert res.status == 404


def test_a_cancelled_order_cannot_be_paid(orders, order_steps):
    """Paying a cancelled order is refused and charges nothing."""
    with step(1, "Place an order and cancel it"):
        order = order_steps.created()
        orders.cancel(order["id"])

    with step(2, "Try to pay the cancelled order"):
        res = orders.pay(order["id"])

    with step(3, "Verify that the payment is refused"):
        assert res.status == 409

    with step(4, "List the charges for the order"):
        charges = orders.charges(order["id"]).json()

    with step(5, "Verify that nothing was charged"):
        assert charges == []


def test_a_shipped_order_cannot_be_shipped_again(orders, order_steps):
    """A second shipping of the same order is refused."""
    with step(1, "Place, pay and ship an order"):
        order = order_steps.shipped()

    with step(2, "Try to ship the order again"):
        res = orders.ship(order["id"])

    with step(3, "Verify that the second shipping is refused"):
        assert res.status == 409


def test_nobody_can_read_someone_elses_order(bob_orders, order_steps):
    """Another customer's order looks missing to anyone who tries to read it."""
    with step(1, "Place an order as anna"):
        order = order_steps.created()

    with step(2, "Try to read the order as bob"):
        res = bob_orders.get(order["id"])

    with step(3, "Verify that the order looks missing to bob"):
        assert res.status == 404


def test_nobody_can_ship_someone_elses_order(orders, bob_orders, order_steps):
    """Another customer cannot ship an order, which stays paid."""
    with step(1, "Place and pay an order as anna"):
        order = order_steps.paid()

    with step(2, "Try to ship the order as bob"):
        res = bob_orders.ship(order["id"])

    with step(3, "Verify that the order looks missing to bob"):
        assert res.status == 404

    with step(4, "Read the order as anna"):
        after = orders.get(order["id"]).json()

    with step(5, "Verify that the order is still paid"):
        assert after["status"] == "paid"


def test_charges_are_private(bob_orders, order_steps):
    """Another customer cannot see an order's charges."""
    with step(1, "Place and pay an order as anna"):
        order = order_steps.paid()

    with step(2, "Ask for the order's charges as bob"):
        res = bob_orders.charges(order["id"])

    with step(3, "Verify that the charges look missing to bob"):
        assert res.status == 404


def test_unknown_order_is_not_found(orders):
    """Asking for an order number the shop never gave out answers not found."""
    with step(1, "Ask for an order number the shop never gave out"):
        res = orders.get(UNKNOWN_ORDER_ID)

    with step(2, "Verify that the order is not found"):
        assert res.status == 404


# --- cancelling ----------------------------------------------------------------------------

def test_cancel_unpaid_order(orders, order_steps):
    """Cancelling an unpaid order refunds nothing."""
    with step(1, "Place an order without paying"):
        order = order_steps.created()

    with step(2, "Cancel the order"):
        res = orders.cancel(order["id"])

    with step(3, "Verify that the order is cancelled"):
        assert res.status == 200
        assert res.json()["status"] == "cancelled"

    with step(4, "Verify that nothing is refunded"):
        assert res.json()["refunded"] == 0


def test_cancel_paid_order_refunds_in_full(orders, order_steps):
    """Cancelling a paid order refunds its total."""
    with step(1, "Place and pay an order"):
        order = order_steps.paid()

    with step(2, "Cancel the order"):
        res = orders.cancel(order["id"])

    with step(3, "Verify that the shop accepts the cancel"):
        assert res.status == 200

    with step(4, "Verify that the whole total is refunded"):
        assert res.json()["refunded"] == order["total"]


def test_cancel_paid_discounted_order_refunds_in_full(orders, order_steps):
    """A paid order bought with a discount code is refunded what was paid."""
    with step(1, "Place and pay an order with a discount code"):
        order = order_steps.paid(LAPIS.id, 2, code="MOSAIC10")

    with step(2, "Cancel the order"):
        res = orders.cancel(order["id"])

    with step(3, "Verify that the shop accepts the cancel"):
        assert res.status == 200, f"cancel returned {res.status}: {res.text()}"

    with step(4, "Verify that the whole total is refunded"):
        assert res.json()["refunded"] == order["total"]


def test_cancelled_orders_stay_in_my_orders(orders, order_steps):
    """A cancelled order is still listed, marked cancelled."""
    with step(1, "Place and pay an order"):
        order = order_steps.paid()

    with step(2, "Cancel the order"):
        orders.cancel(order["id"])

    with step(3, "List the orders"):
        listed = {o["id"]: o["status"] for o in orders.list().json()}

    with step(4, "Verify that the order is listed as cancelled"):
        assert listed.get(order["id"]) == "cancelled"


def test_a_cancelled_order_cannot_be_cancelled_again(orders, order_steps):
    """A second cancel is refused."""
    with step(1, "Place an order without paying"):
        order = order_steps.created()

    with step(2, "Cancel the order"):
        orders.cancel(order["id"])

    with step(3, "Try to cancel the order again"):
        res = orders.cancel(order["id"])

    with step(4, "Verify that the second cancel is refused"):
        assert res.status == 409


def test_shipped_order_cannot_be_cancelled(orders, order_steps):
    """A shipped order refuses to be cancelled and stays shipped."""
    with step(1, "Place, pay and ship an order"):
        order = order_steps.shipped()

    with step(2, "Try to cancel the order"):
        res = orders.cancel(order["id"])

    with step(3, "Verify that the cancel is refused"):
        assert res.status == 409

    with step(4, "Read the order again"):
        after = orders.get(order["id"]).json()

    with step(5, "Verify that the order is still shipped"):
        assert after["status"] == "shipped"


def test_nobody_can_cancel_someone_elses_order(orders, bob_orders, order_steps):
    """Another customer cannot cancel an order, which stays paid."""
    with step(1, "Place and pay an order as anna"):
        order = order_steps.paid()

    with step(2, "Try to cancel the order as bob"):
        res = bob_orders.cancel(order["id"])

    with step(3, "Verify that the order looks missing to bob"):
        assert res.status == 404

    with step(4, "Read the order as anna"):
        after = orders.get(order["id"]).json()

    with step(5, "Verify that the order is still paid"):
        assert after["status"] == "paid"
