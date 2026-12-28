"""Sign-in and tokens over the API."""

from __future__ import annotations

import pytest

from tests.framework.api.clients import OrdersApi
from tests.framework.data import (
    MADE_UP_TOKEN,
    PASSWORDS,
    TOKEN_PREFIX,
    UNKNOWN_USER,
    WRONG_PASSWORD,
    ApiErrors,
    ShopText,
)
from tests.framework.steps import check


def test_sign_in_returns_a_token(auth_api):
    """A customer with the right password gets a token and no persona."""
    res = auth_api.login("anna", PASSWORDS["anna"])
    with check("the shop accepts the sign-in"):
        assert res.status == 200
    body = res.json()
    with check("the reply has a token, the username and no persona"):
        assert body["token"].startswith(TOKEN_PREFIX)
        assert body["username"] == "anna"
        assert body["persona"] is None


@pytest.mark.parametrize("user,password", [("anna", WRONG_PASSWORD), (UNKNOWN_USER, "x"), ("", "")])
def test_sign_in_rejects_bad_credentials(auth_api, user, password):
    """A wrong password, an unknown user and empty fields are all refused."""
    res = auth_api.login(user, password)
    with check("the sign-in is refused with the reason"):
        assert res.status == 401
        assert ApiErrors.BAD_CREDENTIALS in res.json()["error"]


def test_locked_persona_is_refused(auth_api):
    """The locked persona is refused with the right password and told why."""
    res = auth_api.login("locked", PASSWORDS["locked"])
    with check("the sign-in is refused because the user is locked out"):
        assert res.status == 403
        assert res.json()["error"] == ShopText.LOCKED_OUT


@pytest.mark.parametrize("persona", ["standard", "problem", "error", "visual"])
def test_personas_are_named_in_the_sign_in_reply(auth_api, persona):
    """Signing in as a persona returns that persona's name."""
    res = auth_api.login(persona, PASSWORDS[persona])
    with check("the reply names the persona"):
        assert res.status == 200
        assert res.json()["persona"] == persona


def test_two_sign_ins_get_different_tokens(auth_api):
    """Each sign-in by the same customer gets a token of its own."""
    first = auth_api.login("anna", PASSWORDS["anna"]).json()["token"]
    second = auth_api.login("anna", PASSWORDS["anna"]).json()["token"]
    with check("the two tokens differ"):
        assert first != second


def test_orders_need_a_token(session):
    """Orders cannot be listed without signing in."""
    res = OrdersApi(session).list()
    with check("the shop asks for a sign-in"):
        assert res.status == 401
        assert res.json()["error"] == ApiErrors.NOT_SIGNED_IN


def test_a_made_up_token_is_refused(session):
    """A token the shop never issued does not open anyone's orders."""
    res = OrdersApi(session.as_user(MADE_UP_TOKEN)).list()
    with check("the token is refused"):
        assert res.status == 401
