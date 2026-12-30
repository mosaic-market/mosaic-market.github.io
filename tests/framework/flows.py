"""Journeys made of several screens. Tests that need a signed-in shopper or a placed order
reuse these, so each test spells out only the step it is about."""

from __future__ import annotations

from playwright.sync_api import Page

from tests.framework.data import PASSWORDS, Delivery, Product
from tests.framework.pages.screens import CartPage, CheckoutInfoPage, InventoryPage, LoginPage
from tests.framework.steps import action


class Shopper:
    """Someone using the shop in a browser."""

    def __init__(self, page: Page):
        self.page = page

    @action("Sign in as {user} and open the patterns")
    def sign_in(self, user: str = "anna") -> InventoryPage:
        """Signs in with the form and lands on the patterns."""
        login = LoginPage(self.page).open()
        login.sign_in(user, PASSWORDS[user])
        inventory = InventoryPage(self.page).expect_loaded()
        inventory.header.expect_signed_in_as(user)
        return inventory

    @action("Log out from the menu")
    def log_out(self) -> None:
        """Logs out and lands on the sign-in screen."""
        InventoryPage(self.page).menu.open().go("logout")
        LoginPage(self.page).expect_shown()

    @action("Fill the cart with {products}")
    def fill_cart(self, *products: Product) -> InventoryPage:
        """Adds one sheet of each pattern."""
        inventory = InventoryPage(self.page)
        for p in products:
            inventory.add(p)
        return inventory

    @action("Start the checkout with {products}")
    def start_checkout(self, *products: Product) -> CheckoutInfoPage:
        """Fills the cart from a signed-in session and goes to the delivery details."""
        self.fill_cart(*products).header.open_cart()
        return CartPage(self.page).checkout()

    @action("Buy {products}")
    def buy(self, *products: Product, code: str | None = None,
            delivery: Delivery = Delivery()) -> int:
        """Place and pay an order from a signed-in session; returns its number. A product
        listed twice is bought twice (added once, then its quantity raised in the cart)."""
        unique = list(dict.fromkeys(products))
        inventory = self.fill_cart(*unique)
        inventory.header.open_cart()
        cart = CartPage(self.page)
        for p in unique:
            for _ in range(products.count(p) - 1):
                cart.increase(p)
        overview = cart.checkout().continue_to_overview(delivery)
        if code:
            overview.apply_discount(code)
        return overview.place_order().order_number()
