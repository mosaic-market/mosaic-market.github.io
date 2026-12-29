"""Remembers the main address of every shopper."""

from __future__ import annotations

from shop.address.address import checked_address


class AddressService:
    """Keeps one main address per shopper."""

    def __init__(self) -> None:
        """Starts without addresses."""
        self.saved: dict[str, dict] = {}

    def of(self, user: str) -> dict | None:
        """The shopper's main address, or nothing when none is saved."""
        return self.saved.get(user)

    def save(self, user: str, details: dict) -> dict:
        """Replaces the shopper's main address. Refuses when a detail is missing."""
        self.saved[user] = checked_address(details)
        return self.saved[user]
