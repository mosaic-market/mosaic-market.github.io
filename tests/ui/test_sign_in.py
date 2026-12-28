"""Signing in and out in the browser."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from tests.framework.data import ALL_PRODUCTS, PASSWORDS, WRONG_PASSWORD, ShopText
from tests.framework.pages.screens import CartPage, CheckoutInfoPage, InventoryPage, OrdersPage
from tests.framework.steps import step

pytestmark = pytest.mark.ui


def test_login(login_page):
    """A customer signs in with the form and sees who they are signed in as."""
    with step(1, "Open the shop"):
        login_page.open_from_the_front_door()

    with step(2, "Sign in as anna"):
        login_page.sign_in("anna", PASSWORDS["anna"])

    with step(3, "Verify that the header names anna"):
        login_page.header.expect_signed_in_as("anna")


def test_sign_in_shows_the_patterns(shopper):
    """Signing in leads to all the patterns."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in("anna")

    with step(2, "Verify that all the patterns are shown"):
        expect(inventory.heading()).to_have_text(ShopText.PATTERNS_HEADING)
        expect(inventory.tiles).to_have_count(len(ALL_PRODUCTS))


def test_wrong_password_shows_an_error_that_can_be_dismissed(login_page):
    """A wrong password is explained and marked on the form until the message is closed."""
    with step(1, "Open the sign-in screen"):
        login_page.open()

    with step(2, "Try to sign in as anna with a wrong password"):
        login_page.sign_in("anna", WRONG_PASSWORD)

    with step(3, "Verify that the error says the details do not match"):
        login_page.expect_error(ShopText.BAD_CREDENTIALS)

    with step(4, "Verify that the form is marked invalid"):
        login_page.expect_fields_marked_invalid(True)

    with step(5, "Dismiss the error"):
        login_page.dismiss_error()

    with step(6, "Verify that the form is no longer marked invalid"):
        login_page.expect_fields_marked_invalid(False)


@pytest.mark.parametrize("user,password,message", [("", "x", ShopText.required("Username")),
                                                   ("anna", "", ShopText.required("Password"))])
def test_sign_in_checks_empty_fields(login_page, user, password, message):
    """An empty username or password is named."""
    with step(1, "Open the sign-in screen"):
        login_page.open()

    with step(2, "Send the form with one field left empty"):
        login_page.sign_in(user, password)

    with step(3, "Verify that the error names the empty field"):
        login_page.expect_error(message)


def test_locked_user_is_told_they_are_locked_out(login_page):
    """The locked persona is told why they cannot sign in."""
    with step(1, "Open the sign-in screen"):
        login_page.open()

    with step(2, "Try to sign in as the locked persona"):
        login_page.sign_in("locked", PASSWORDS["locked"])

    with step(3, "Verify that the error says the user is locked out"):
        login_page.expect_error(ShopText.LOCKED_OUT)


def test_picking_a_test_account_fills_the_form(login_page):
    """Choosing a test account fills in its username and password."""
    with step(1, "Open the sign-in screen"):
        login_page.open()

    with step(2, "Pick the test account bob"):
        login_page.pick_account("bob")

    with step(3, "Verify that the form has bob's username and password"):
        expect(login_page.username).to_have_value("bob")
        expect(login_page.password).to_have_value(PASSWORDS["bob"])


@pytest.mark.parametrize("path", [InventoryPage.path, CartPage.path, CheckoutInfoPage.path, OrdersPage.path])
def test_screens_need_a_signed_in_user(login_page, path):
    """Every shop screen sends a signed-out visitor to sign in."""
    with step(1, "Go to a shop screen without signing in"):
        login_page.visit(path)

    with step(2, "Verify that the sign-in screen is shown at its own address"):
        login_page.expect_address()
        login_page.expect_shown()


def test_session_survives_a_reload(shopper):
    """Reloading the page keeps the customer signed in."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in("anna")

    with step(2, "Reload the page"):
        inventory.reload()

    with step(3, "Verify that the patterns are shown"):
        inventory.expect_loaded()

    with step(4, "Verify that anna is still signed in"):
        inventory.header.expect_signed_in_as("anna")


def test_log_out_returns_to_sign_in(shopper, login_page):
    """Logging out leads to sign in and closes the patterns to the visitor."""
    with step(1, "Sign in as anna"):
        inventory = shopper.sign_in("anna")

    with step(2, "Log out from the menu"):
        inventory.menu.open().go("logout")

    with step(3, "Verify that the sign-in form is shown"):
        login_page.expect_shown()

    with step(4, "Verify that the header says nobody is signed in"):
        login_page.header.expect_signed_out()

    with step(5, "Go to the patterns without signing in"):
        login_page.visit(InventoryPage.path)

    with step(6, "Verify that the sign-in form is shown again"):
        login_page.expect_shown()
