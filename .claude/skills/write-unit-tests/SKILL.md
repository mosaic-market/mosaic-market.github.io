---
name: write-unit-tests
description: Write or fix short pytest unit tests for a Mosaic Market shop module. Use whenever a class or function with logic is added or changed, or when a module has no unit tests.
---

# Write unit tests

The rules are in `CLAUDE.md`, "Rules for unit tests". Unit tests call the shop's Python directly: no server, no browser.

1. **Read the module as its caller.** List what it promises: the normal result, each refusal, each limit. That list is the list of tests. Skip code without logic.
2. **Write one test per line of the list:** prepare, act, check, with an empty line between. The name is the promise as a sentence.
3. **Replace what is slow or random** by passing a small stand-in through the constructor. If that is impossible, the class creates its own helpers: change it to receive them. Do not patch its insides.
4. **See each test fail once.** Break the line it guards, run it, undo. A test that passes both ways checks nothing.
5. **Run** `pytest unit_tests -q`. Together they should take seconds.

## Example

```python
"""The wish list keeps the patterns a shopper saved."""

import pytest

from shop.wish_list.wish_list import WISH_LIST_LIMIT, WishList, WishListFull


def wish_list_with(count: int) -> WishList:
    """Makes a wish list that already holds the given number of patterns."""
    wish_list = WishList()
    for product_id in range(count):
        wish_list.add(product_id)
    return wish_list


def test_a_pattern_is_kept_only_once():
    """Saving the same pattern again changes nothing."""
    wish_list = WishList()

    wish_list.add(1)
    wish_list.add(1)

    assert wish_list.product_ids() == [1]


def test_a_full_wish_list_refuses_another_pattern():
    """The limit holds for the first pattern above it."""
    wish_list = wish_list_with(WISH_LIST_LIMIT)

    with pytest.raises(WishListFull):
        wish_list.add(WISH_LIST_LIMIT)
```

If a test shows that the shop does something else than the owner asked for, keep the test as asked, tell the owner directly, and explain nothing in the repository.
