"""Signing in and out in the browser."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import ALL_PRODUCTS, PASSWORDS, WRONG_PASSWORD, ShopText
from tests.framework.pages.screens import CartPage, CheckoutInfoPage, InventoryPage, OrdersPage
from tests.framework.steps import check

pytestmark = pytest.mark.ui


def test_login(login_page):
    """A customer signs in with the form and sees who they are signed in as."""
    login_page.open_from_the_front_door().sign_in("anna", PASSWORDS["anna"])
    login_page.header.expect_signed_in_as("anna")


def test_sign_in_shows_the_patterns(shopper):
    """Signing in leads to all the patterns."""
    inventory = shopper.sign_in("anna")
    with check("all the patterns are shown"):
        expect(inventory.heading()).to_have_text(ShopText.PATTERNS_HEADING)
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_wrong_password_shows_an_error_that_can_be_dismissed(login_page):
    """A wrong password is explained and marked on the form until the message is closed."""
    login_page.open().sign_in("anna", WRONG_PASSWORD)
    login_page.expect_error(ShopText.BAD_CREDENTIALS)
    login_page.expect_fields_marked_invalid(True)
    login_page.dismiss_error()
    login_page.expect_fields_marked_invalid(False)


@pytest.mark.parametrize("user,password,message", [("", "x", ShopText.required("Username")),
                                                   ("anna", "", ShopText.required("Password"))])
def test_sign_in_checks_empty_fields(login_page, user, password, message):
    """An empty username or password is named."""
    login_page.open().sign_in(user, password)
    login_page.expect_error(message)


def test_locked_user_is_told_they_are_locked_out(login_page):
    """The locked persona is told why they cannot sign in."""
    login_page.open().sign_in("locked", PASSWORDS["locked"])
    login_page.expect_error(ShopText.LOCKED_OUT)


def test_picking_a_test_account_fills_the_form(login_page):
    """Choosing a test account fills in its username and password."""
    login_page.open().pick_account("bob")
    with check("the form has the account's username and password"):
        expect(login_page.username).to_have_value("bob")
        expect(login_page.password).to_have_value(PASSWORDS["bob"])


@pytest.mark.parametrize("path", [InventoryPage.path, CartPage.path, CheckoutInfoPage.path, OrdersPage.path])
def test_screens_need_a_signed_in_user(login_page, path):
    """Every shop screen sends a signed-out visitor to sign in."""
    login_page.visit(path)
    login_page.expect_address()
    login_page.expect_shown()


def test_session_survives_a_reload(shopper):
    """Reloading the page keeps the customer signed in."""
    inventory = shopper.sign_in("anna")
    inventory.reload()
    inventory.expect_loaded()
    inventory.header.expect_signed_in_as("anna")


def test_log_out_returns_to_sign_in(shopper, login_page):
    """Logging out leads to sign in and closes the patterns to the visitor."""
    inventory = shopper.sign_in("anna")
    inventory.menu.open().go("logout")
    login_page.expect_shown()
    login_page.header.expect_signed_out()
    login_page.visit(InventoryPage.path)
    login_page.expect_shown()
