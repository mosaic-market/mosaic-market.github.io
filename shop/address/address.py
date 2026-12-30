"""The details an order needs to reach the shopper."""

from __future__ import annotations

from shop.errors import BadRequest

ADDRESS_FIELDS = ("first_name", "last_name", "postal_code")
LONGEST_FIELD = 60  # characters


def checked_address(details: dict) -> dict:
    """The address without spaces around it. Refuses when a detail is missing."""
    for name in ADDRESS_FIELDS:
        if not str(details.get(name, "")).strip():
            raise BadRequest(f"{name.replace('_', ' ').capitalize()} is required")
    return {name: str(details[name]).strip()[:LONGEST_FIELD] for name in ADDRESS_FIELDS}
