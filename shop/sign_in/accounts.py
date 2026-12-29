"""The test accounts the sign-in screen lists."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    """An account anyone may use to try the shop."""

    username: str
    password: str
    description: str


CUSTOMERS = (
    Account("anna", "anna-pass", "a regular customer"),
    Account("bob", "bob-pass", "another customer"),
)
PERSONA_PASSWORD = "mosaic-pass"
PERSONAS = tuple(Account(name, PERSONA_PASSWORD, description) for name, description in (
    ("standard", "everything works"), ("locked", "cannot sign in"), ("problem", "a broken shop"),
    ("slow", "slow sign-in"), ("error", "actions fail"), ("visual", "layout glitches")))
