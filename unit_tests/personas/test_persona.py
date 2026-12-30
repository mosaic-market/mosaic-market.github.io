"""Each persona sees the shop as README.md describes it."""

import pytest

from shop.catalogue.patterns import PATTERNS
from shop.personas.persona import persona_of

ODD, EVEN, THIRD = PATTERNS[0], PATTERNS[1], PATTERNS[2]


@pytest.mark.parametrize("user", ["anna", "bob", "standard", "slow"])
def test_everything_works_for_other_users(user):
    """They see every pattern as it is."""
    persona = persona_of(user)

    assert persona.price(THIRD) == THIRD.price
    assert persona.picture(EVEN) == EVEN.art
    assert persona.can_add(EVEN)
    assert not persona.cannot_order


def test_problem_sees_one_picture_everywhere():
    """It is the first pattern's picture."""
    assert persona_of("problem").picture(EVEN) == ODD.art


def test_problem_can_add_only_some_patterns():
    """Some Add buttons do nothing."""
    persona = persona_of("problem")

    assert [persona.can_add(ODD), persona.can_add(EVEN)] == [True, False]


def test_problem_cannot_sort():
    """The patterns stay as they come."""
    assert persona_of("problem").in_order([EVEN, ODD], "az") == [EVEN, ODD]


def test_error_cannot_remove_or_order():
    """Both actions have a message to show instead."""
    persona = persona_of("error")

    assert persona.cannot_remove and persona.cannot_order


def test_visual_sees_one_wrong_price():
    """All other prices are right."""
    persona = persona_of("visual")

    assert persona.price(THIRD) != THIRD.price
    assert persona.price(ODD) == ODD.price
