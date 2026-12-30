"""Patterns can be sorted by name."""

import pytest

from shop.catalogue.sorting import sorted_patterns
from unit_tests.patterns import make_pattern

PATTERNS = [make_pattern(1, name="Beta"), make_pattern(2, name="Alpha")]


@pytest.mark.parametrize("order, names", [
    ("az", ["Alpha", "Beta"]), ("za", ["Beta", "Alpha"]), ("unknown", ["Alpha", "Beta"])])
def test_names_are_sorted(order, names):
    """An unknown order falls back to A to Z."""
    found = sorted_patterns(PATTERNS, order, lambda pattern: pattern.price)

    assert [pattern.name for pattern in found] == names
