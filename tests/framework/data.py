"""Test data: accounts, products and delivery details, in one place.

Tests ask for data by meaning (a customer, a discounted order) instead of repeating raw
values, so a change to the shop's data is a change here only.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

PERSONAS = ("standard", "locked", "problem", "slow", "error", "visual")
PERSONA_PASSWORD = "mosaic-pass"

# Passwords come from the environment when set, for tools that sign in as these accounts.
PASSWORDS = {
    "anna": os.environ.get("A_PASS", "anna-pass"),
    "bob": os.environ.get("B_PASS", "bob-pass"),
    **{p: PERSONA_PASSWORD for p in PERSONAS},
}


@dataclass(frozen=True)
class Product:
    """A pattern in the catalogue."""

    id: int
    name: str
    price: int  # cents per sheet

    def __str__(self) -> str:
        """The name, as reports show it."""
        return self.name


LAPIS = Product(1, "Lapis Hexagon", 1450)
TERRACOTTA = Product(2, "Terracotta Square", 980)
VERDIGRIS = Product(3, "Verdigris Fish Scale", 1620)
MARBLE = Product(4, "Marble Arabesque", 2490)
SAFFRON = Product(5, "Saffron Penny Round", 1190)
OBSIDIAN = Product(6, "Obsidian Chevron", 1880)
SAGE = Product(7, "Sage Subway", 1040)
IVORY = Product(8, "Ivory Zellige", 2150)
MIDNIGHT = Product(9, "Midnight Star and Cross", 2760)
BLUSH = Product(10, "Blush Picket", 1730)
CONFETTI = Product(11, "Confetti Terrazzo", 1990)
COBALT = Product(12, "Cobalt Encaustic", 2240)
ALL_PRODUCTS = (LAPIS, TERRACOTTA, VERDIGRIS, MARBLE, SAFFRON, OBSIDIAN,
                SAGE, IVORY, MIDNIGHT, BLUSH, CONFETTI, COBALT)

DISCOUNTS = {"MOSAIC10": 0.10, "TILE25": 0.25}
MAX_QTY = 20  # sheets of one pattern in an order
RECOMMENDATIONS_SHOWN = 3
RECOMMENDATIONS_BUDGET = 0.8  # seconds
RECOMMENDATIONS_WAIT = 5000  # milliseconds a browser test allows them to appear
FIRST_ORDER_ID = 1001

# Values the shop does not know.
WRONG_PASSWORD = "not-her-password"
UNKNOWN_USER = "nobody"
UNKNOWN_CODE = "FREESTUFF"
UNKNOWN_PRODUCT_ID = 99
UNKNOWN_ORDER_ID = 424242
MADE_UP_TOKEN = "tok-made-up"
TOKEN_PREFIX = "tok-"

# What a shopper types into the search box.
SEARCH_MARBLE_BY_NAME = "marble"
SEARCH_SAFFRON_BY_DESCRIPTION = "corners"  # only in Saffron Penny Round's description
SEARCH_LAPIS_BY_NAME = "lapis"
SEARCH_WITHOUT_MATCH = "velvet"


class ShopText:
    """Wording the shop shows a shopper."""

    PATTERNS_HEADING = "Glazed tiles, sold by the sheet."
    SIGN_IN_HEADING = "Sign in"
    CART_HEADING = "Your cart"
    THANK_YOU_HEADING = "Thank you for your order!"
    ABOUT_HEADING = "About Mosaic Market"
    MARBLE_DETAIL = "Honed marble"
    NOT_SIGNED_IN = "Not signed in"
    BAD_CREDENTIALS = "Username and password do not match any user in this shop"
    LOCKED_OUT = "Sorry, this user has been locked out"
    APP_RESET = "App state reset"

    @staticmethod
    def required(field: str) -> str:
        """The message for a field left empty."""
        return f"{field} is required"

    @staticmethod
    def unknown_code(code: str) -> str:
        """The message for a discount code the shop does not know."""
        return f"{code} is not a discount code we know"

    @staticmethod
    def removed(product: Product) -> str:
        """The toast after a pattern leaves the cart."""
        return f"{product.name} removed"

    @staticmethod
    def order(order_id: int) -> str:
        """How My orders names an order."""
        return f"Order {order_id}"

    @staticmethod
    def cancelled(order_id: int) -> str:
        """The toast after an order is cancelled."""
        return f"Order {order_id} cancelled"

    @staticmethod
    def cancelled_without_refund(order_id: int) -> str:
        """The whole toast after an unpaid order is cancelled."""
        return f"{ShopText.cancelled(order_id)}."

    @staticmethod
    def cancelled_and_refunded(order_id: int, cents: int) -> str:
        """The toast after a paid order is cancelled."""
        return f"{ShopText.cancelled(order_id)}, {money(cents)} refunded"


class ApiErrors:
    """The part of each API error message that tests look for."""

    BAD_CREDENTIALS = "do not match"
    NOT_SIGNED_IN = "log in first"
    UNKNOWN_CODE = "unknown discount code"
    NO_ITEMS = "at least one item"
    UNKNOWN_PRODUCT = f"unknown product {UNKNOWN_PRODUCT_ID}"
    BAD_QTY = "qty must be"


@dataclass(frozen=True)
class Delivery:
    """Where an order goes."""

    first_name: str = "Anna"
    last_name: str = "Tiler"
    postal_code: str = "10115"

    def __str__(self) -> str:
        """The address, as reports show it."""
        return self.summary

    @property
    def summary(self) -> str:
        """How the overview prints the address."""
        return f"{self.first_name} {self.last_name}, {self.postal_code}"

    def as_json(self) -> dict:
        """The details as the API takes them."""
        return {"first_name": self.first_name, "last_name": self.last_name,
                "postal_code": self.postal_code}


def money(cents: int) -> str:
    """How the shop prints a price."""
    return f"${cents / 100:.2f}"


def discounted(cents: int, code: str | None) -> int:
    """The price after a discount code, rounded as the shop rounds it."""
    return round(cents * (1 - DISCOUNTS[code.upper()])) if code else cents
