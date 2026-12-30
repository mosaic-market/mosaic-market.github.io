"""Page objects: one class per screen of the shop.

Each knows its own screen's selectors and actions and nothing else (single
responsibility). Tests talk to these, never to selectors, so a markup change is fixed in
one place. Actions that land on another screen return that screen's object.
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, expect

from tests.framework.data import Delivery, Product, ShopText, money
from tests.framework.pages.components import Header, SideMenu, Toast
from tests.framework.steps import action


class Screen:
    """What every screen has: the page, the shared header, menu and toast."""

    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.header = Header(page)
        self.menu = SideMenu(page)
        self.toast = Toast(page)

    @action("Open the screen at {self.path}")
    def open(self):
        """Goes to this screen's address and waits for the shop to be ready."""
        self.page.goto(f"/#{self.path}")
        expect(self.page.locator("body[data-ready=true]")).to_be_attached()
        return self

    @action("Go to the address {path}")
    def visit(self, path: str) -> None:
        """Types an address of the shop, wherever it leads."""
        self.page.goto(f"/#{path}")

    @action("Reload the page")
    def reload(self) -> None:
        """Reloads the page in the browser."""
        self.page.reload()

    def heading(self) -> Locator:
        """The screen's main heading."""
        return self.page.get_by_role("heading", level=1)


class LoginPage(Screen):
    """The sign-in form and the list of test accounts."""

    path = "/login"

    def __init__(self, page: Page):
        super().__init__(page)
        self.username = page.get_by_label("Username")
        self.password = page.get_by_label("Password")
        self.submit = page.get_by_role("button", name="Sign in")
        self.error = page.get_by_test_id("login-error")

    @action("Open the shop")
    def open_from_the_front_door(self) -> LoginPage:
        """Opens the shop's bare address, which leads a signed-out visitor here."""
        self.page.goto("/")
        expect(self.page.locator("body[data-ready=true]")).to_be_attached()
        return self

    @action("Check that the sign-in form is shown")
    def expect_shown(self) -> None:
        """The sign-in form is on the screen."""
        expect(self.page.get_by_role("heading", name=ShopText.SIGN_IN_HEADING)).to_be_visible()

    @action("Check that the address is the sign-in screen's")
    def expect_address(self) -> None:
        """The browser's address is the sign-in screen's."""
        expect(self.page).to_have_url(re.compile(rf"#{self.path}$"))

    @action("Check that the username is marked invalid: {marked}")
    def expect_fields_marked_invalid(self, marked: bool) -> None:
        """The username is marked invalid, or not, for assistive technology."""
        field = expect(self.username)
        check = field.to_have_attribute if marked else field.not_to_have_attribute
        check("aria-invalid", "true")

    @action('Send the sign-in form as "{user}"')
    def sign_in(self, user: str, password: str) -> None:
        """Fills in the form and sends it."""
        self.username.fill(user)
        self.password.fill(password)
        self.submit.click()

    @action("Pick the test account {user}")
    def pick_account(self, user: str) -> None:
        """Clicks a name in the list of test accounts."""
        self.page.locator(f"[data-fill='{user}']").click()

    @action('Check that the error says "{text}"')
    def expect_error(self, text: str) -> None:
        """The error box is shown and says this."""
        expect(self.error).to_be_visible()
        expect(self.error).to_contain_text(text)

    @action("Dismiss the error")
    def dismiss_error(self) -> None:
        """Closes the error box."""
        self.error.get_by_role("button", name="Dismiss").click()
        expect(self.error).to_be_hidden()


class InventoryPage(Screen):
    """All patterns, with search, sorting and recommendations."""

    path = "/inventory"

    def __init__(self, page: Page):
        super().__init__(page)
        self.tiles = page.get_by_test_id(re.compile(r"^product-\d+$"))
        self.sort = page.get_by_test_id("sort")
        self.search = page.get_by_test_id("search")
        self.no_results = page.get_by_test_id("no-results")
        self.recommendations = page.get_by_test_id("recommendations")
        self.recommended = self.recommendations.locator("a.pick")
        self.tile_names = page.locator(".tile-name")

    def expect_loaded(self) -> InventoryPage:
        """The patterns are on the screen."""
        expect(self.tiles.first).to_be_visible()
        return self

    def tile(self, product: Product) -> Locator:
        """A pattern's tile in the grid."""
        return self.page.get_by_test_id(f"product-{product.id}")

    def price(self, product: Product) -> Locator:
        """The price on a pattern's tile."""
        return self.page.get_by_test_id(f"price-{product.id}")

    def add_button(self, product: Product) -> Locator:
        """The Add to cart button on a pattern's tile."""
        return self.page.get_by_test_id(f"add-{product.id}")

    @action('Search for "{text}"')
    def search_for(self, text: str) -> None:
        """Types into the search box."""
        self.search.fill(text)

    @action("Clear the search")
    def clear_search(self) -> None:
        """Empties the search from the no-results message."""
        self.page.get_by_role("button", name="Clear the search").click()

    @action("Add {product} to the cart")
    def add(self, product: Product) -> None:
        """Adds a pattern and waits until its button says so."""
        self.add_button(product).click()
        expect(self.page.get_by_test_id(f"remove-{product.id}")).to_be_visible()

    @action("Remove {product} from the cart")
    def remove(self, product: Product) -> None:
        """Takes a pattern out of the cart from its tile."""
        self.page.get_by_test_id(f"remove-{product.id}").click()

    def names(self) -> list[str]:
        """The pattern names, in the order shown."""
        return self.tile_names.all_inner_texts()

    def prices(self) -> list[int]:
        """The prices in cents, in the order shown."""
        texts = self.page.get_by_test_id(re.compile(r"^price-\d+$")).all_inner_texts()
        return [round(float(re.search(r"\$([\d.]+)", t).group(1)) * 100) for t in texts]

    @action("Sort by {key}")
    def sort_by(self, key: str) -> None:
        """az, za, lohi or hilo."""
        self.sort.select_option(key)

    @action("Open the page of {product}")
    def open_product(self, product: Product) -> ProductPage:
        """Opens a pattern's own page."""
        self.page.get_by_test_id(f"name-{product.id}").click()
        return ProductPage(self.page).expect_loaded(product)


class ProductPage(Screen):
    """One pattern in detail."""

    def price(self, product: Product) -> Locator:
        """The price on the page."""
        return self.page.get_by_text(money(product.price), exact=False).first

    def detail(self, text: str) -> Locator:
        """A piece of the description."""
        return self.page.get_by_text(text)

    def expect_loaded(self, product: Product) -> ProductPage:
        """This pattern's page is on the screen."""
        expect(self.page.get_by_test_id("product-detail")).to_be_visible()
        expect(self.heading()).to_have_text(product.name)
        return self

    @action("Add {product} to the cart")
    def add(self, product: Product) -> None:
        """Adds the pattern to the cart."""
        self.page.get_by_test_id(f"add-{product.id}").click()

    @action("Go back to the patterns")
    def back(self) -> InventoryPage:
        """Goes back to the patterns."""
        self.page.get_by_test_id("back-to-products").click()
        return InventoryPage(self.page).expect_loaded()


class CartPage(Screen):
    """The cart and its lines."""

    path = "/cart"

    def __init__(self, page: Page):
        super().__init__(page)
        self.empty = page.get_by_test_id("cart-empty")
        self.browse = page.get_by_role("link", name="Browse patterns")

    @action("Check that the cart is shown")
    def expect_shown(self) -> None:
        """The cart is on the screen."""
        expect(self.page.get_by_role("heading", name=ShopText.CART_HEADING)).to_be_visible()

    def line(self, product: Product) -> Locator:
        """A pattern's line in the cart."""
        return self.page.get_by_test_id(f"cart-line-{product.id}")

    def quantity(self, product: Product) -> Locator:
        """How many sheets a line has."""
        return self.page.get_by_test_id(f"qty-{product.id}")

    @action("Add one sheet of {product}")
    def increase(self, product: Product) -> None:
        """Adds one sheet."""
        self.page.locator(f"[data-inc='{product.id}']").click()

    @action("Take away one sheet of {product}")
    def decrease(self, product: Product) -> None:
        """Takes one sheet away."""
        self.page.locator(f"[data-dec='{product.id}']").click()

    @action("Remove the line of {product}")
    def remove(self, product: Product) -> None:
        """Removes a pattern's line."""
        self.line(product).get_by_test_id(f"remove-{product.id}").click()

    @action("Start the checkout")
    def checkout(self) -> CheckoutInfoPage:
        """Starts the checkout."""
        self.page.get_by_test_id("checkout").click()
        return CheckoutInfoPage(self.page)

    @action("Continue shopping")
    def continue_shopping(self) -> InventoryPage:
        """Goes back to the patterns."""
        self.page.get_by_test_id("continue-shopping").click()
        return InventoryPage(self.page).expect_loaded()


class CheckoutInfoPage(Screen):
    """Checkout step one: delivery details."""

    path = "/checkout/info"

    def __init__(self, page: Page):
        super().__init__(page)
        self.first_name = page.get_by_label("First name")
        self.last_name = page.get_by_label("Last name")
        self.postal_code = page.get_by_label("Postal code")
        self.error = page.get_by_test_id("checkout-error")

    @action("Fill in the delivery details: {delivery}")
    def fill(self, delivery: Delivery) -> CheckoutInfoPage:
        """Fills in the delivery details."""
        self.first_name.fill(delivery.first_name)
        self.last_name.fill(delivery.last_name)
        self.postal_code.fill(delivery.postal_code)
        return self

    @action("Send the delivery details")
    def submit(self) -> None:
        """Sends the delivery details."""
        self.page.get_by_test_id("continue").click()

    @action("Go to the overview")
    def continue_to_overview(self, delivery: Delivery) -> CheckoutOverviewPage:
        """Fills in the details and goes to step two."""
        self.fill(delivery).submit()
        return CheckoutOverviewPage(self.page).expect_loaded()

    @action('Check that the error says "{text}"')
    def expect_error(self, text: str) -> None:
        """The error box is shown and says this."""
        expect(self.error).to_be_visible()
        expect(self.error).to_contain_text(text)


class CheckoutOverviewPage(Screen):
    """Checkout step two: totals, discount and placing the order."""

    path = "/checkout/overview"

    def __init__(self, page: Page):
        super().__init__(page)
        self.item_total = page.get_by_test_id("item-total")
        self.total = page.get_by_test_id("total")
        self.discount = page.get_by_test_id("discount")
        self.code_error = page.locator("#code-error")

    def expect_loaded(self) -> CheckoutOverviewPage:
        """The overview is on the screen."""
        expect(self.heading()).to_have_text("Overview")
        return self

    def delivery(self, delivery: Delivery) -> Locator:
        """The address the order goes to."""
        return self.page.get_by_text(delivery.summary)

    @action("Apply the discount code {code}")
    def apply_discount(self, code: str) -> None:
        """Types a discount code and applies it."""
        self.discount.fill(code)
        self.page.get_by_test_id("apply-discount").click()

    @action("Place the order")
    def place_order(self) -> CheckoutCompletePage:
        """Places the order."""
        self.page.get_by_test_id("finish").click()
        return CheckoutCompletePage(self.page)

    @action("Cancel on the overview")
    def cancel(self) -> CartPage:
        """Goes back to the cart."""
        self.page.get_by_test_id("cancel-overview").click()
        return CartPage(self.page)


class AboutPage(Screen):
    """The page that lists the personas."""

    path = "/about"

    @action("Check that the about page is shown")
    def expect_shown(self) -> None:
        """The about page is on the screen."""
        expect(self.page.get_by_role("heading", name=ShopText.ABOUT_HEADING)).to_be_visible()

    def persona(self, name: str) -> Locator:
        """A persona's entry in the list."""
        return self.page.locator("dt", has_text=name)


class CheckoutCompletePage(Screen):
    """The thank-you page."""

    @action("Check that the shop thanks the shopper")
    def expect_thanks(self) -> None:
        """The shop thanks the shopper."""
        expect(self.page.get_by_role("heading", name=ShopText.THANK_YOU_HEADING)).to_be_visible()

    @action("Read the order number")
    def order_number(self) -> int:
        """The number of the order just placed."""
        number = self.page.get_by_test_id("order-number")
        expect(number).to_be_visible()
        return int(number.inner_text())


class OrdersPage(Screen):
    """My orders."""

    path = "/orders"

    def __init__(self, page: Page):
        super().__init__(page)
        self.empty = page.get_by_test_id("orders-empty")
        self.all_orders = page.get_by_test_id(re.compile(r"^order-\d+$"))

    def order(self, order_id: int) -> Locator:
        """One order in the list."""
        return self.page.get_by_test_id(f"order-{order_id}")

    def status(self, order_id: int) -> Locator:
        """An order's status."""
        return self.page.get_by_test_id(f"status-{order_id}")

    def pay_button(self, order_id: int) -> Locator:
        """The Pay button of an order."""
        return self.page.get_by_test_id(f"pay-{order_id}")

    def cancel_button(self, order_id: int) -> Locator:
        """The Cancel order button of an order."""
        return self.page.get_by_test_id(f"cancel-{order_id}")

    @action("Pay order {order_id}")
    def pay(self, order_id: int) -> None:
        """Pays an order."""
        self.pay_button(order_id).click()

    @action("Cancel order {order_id}")
    def cancel(self, order_id: int) -> None:
        """Cancels an order."""
        self.cancel_button(order_id).click()
