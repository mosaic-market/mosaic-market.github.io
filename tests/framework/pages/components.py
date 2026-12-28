"""Parts every signed-in screen shares: the header, the side menu and the toast."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from tests.framework.data import ShopText
from tests.framework.steps import action


class Header:
    """The bar at the top: who is signed in, the cart and the menu button."""

    def __init__(self, page: Page):
        self.page = page
        self.who: Locator = page.locator("#who")
        self.cart_count: Locator = page.get_by_test_id("cart-count")
        self.cart_link: Locator = page.get_by_test_id("cart-link")
        self.menu_button: Locator = page.get_by_test_id("menu-button")

    @action("Open the cart")
    def open_cart(self) -> None:
        """Goes to the cart."""
        self.cart_link.click()

    @action("Check that the header names {user}")
    def expect_signed_in_as(self, user: str) -> None:
        """The header names the signed-in user."""
        expect(self.who).to_have_text(f"Signed in as {user}")

    @action("Check that the header says nobody is signed in")
    def expect_signed_out(self) -> None:
        """The header says nobody is signed in."""
        expect(self.who).to_have_text(ShopText.NOT_SIGNED_IN)

    @action("Check that the menu button says open: {is_open}")
    def expect_menu_open(self, is_open: bool) -> None:
        """The menu button tells assistive technology whether the menu is open."""
        expect(self.menu_button).to_have_attribute("aria-expanded", str(is_open).lower())

    @action("Check that the cart badge shows {n}")
    def expect_cart_count(self, n: int) -> None:
        """The cart badge shows this many sheets."""
        expect(self.cart_count).to_have_text(str(n))


class SideMenu:
    """The drawer with the links to other screens."""

    def __init__(self, page: Page):
        self.page = page
        self.drawer: Locator = page.locator("#drawer")

    @action("Open the menu")
    def open(self) -> SideMenu:
        """Opens the menu and waits until it is there."""
        self.page.get_by_test_id("menu-button").click()
        expect(self.drawer).to_have_attribute("aria-hidden", "false")
        return self

    @action("Close the menu with Escape")
    def close_with_escape(self) -> None:
        """Closes the menu from the keyboard."""
        self.page.keyboard.press("Escape")
        expect(self.drawer).to_have_attribute("aria-hidden", "true")

    @action("Choose {item} in the menu")
    def go(self, item: str) -> None:
        """item: all-items, orders, about, reset or logout."""
        self.page.get_by_test_id(f"menu-{item}").click()


class Toast:
    """The short message at the bottom of the screen."""

    def __init__(self, page: Page):
        self.locator: Locator = page.get_by_test_id("toast")

    @action('Check that the toast says "{text}"')
    def expect_text(self, text: str) -> None:
        """The toast says this."""
        expect(self.locator).to_contain_text(text)

    @action("Check that the toast is an error")
    def expect_error(self) -> None:
        """The toast is an error."""
        expect(self.locator).to_have_attribute("data-kind", "error")

    @action("Click Undo in the toast")
    def undo(self) -> None:
        """Takes back what the toast reports."""
        self.locator.get_by_test_id("undo").click()
