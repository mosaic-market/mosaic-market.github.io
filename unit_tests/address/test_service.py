"""The shop remembers where a shopper's orders go."""

import pytest

from shop.address.address import ADDRESS_FIELDS, LONGEST_FIELD
from shop.address.service import AddressService
from shop.errors import BadRequest

ADDRESS = {"first_name": "Anna", "last_name": "Tiler", "postal_code": "10115"}


def test_an_address_is_saved_without_spaces_around_it():
    """Spaces typed by accident are dropped."""
    addresses = AddressService()

    addresses.save("anna", ADDRESS | {"first_name": "  Anna "})

    assert addresses.of("anna") == ADDRESS


def test_a_shopper_starts_without_an_address():
    """Nothing is made up for a new shopper."""
    assert AddressService().of("anna") is None


@pytest.mark.parametrize("missing", ADDRESS_FIELDS)
def test_a_missing_detail_is_refused(missing):
    """The old address stays when the new one is incomplete."""
    addresses = AddressService()
    addresses.save("anna", ADDRESS)

    with pytest.raises(BadRequest, match="is required"):
        addresses.save("anna", ADDRESS | {missing: " "})

    assert addresses.of("anna") == ADDRESS


def test_a_very_long_detail_is_cut():
    """The limit protects the delivery label."""
    saved = AddressService().save("anna", ADDRESS | {"last_name": "x" * (LONGEST_FIELD + 1)})

    assert len(saved["last_name"]) == LONGEST_FIELD
