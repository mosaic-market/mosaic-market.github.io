---
name: write-tests
description: Add, change, run or debug the Playwright API and browser tests of Mosaic Market (pytest). Use when the owner asks for such a test, when a test fails unexpectedly, or when asked what is covered.
---

# Write and run tests

The rules (page objects, test data in one place, plain-sentence names, good, bad and edge cases, never describing why a test fails) are in `CLAUDE.md`, "Rules for API and browser tests" and "Rules for the shop", and are not repeated here. This page has what the rules do not say: which test to choose, how to prove it works, and what failures mean.

## Which kind of test

A rule inside one module belongs in a unit test: use `write-unit-tests`.

Take the first one that can catch the problem. It is the fastest.

| Question | Kind | Where |
| --- | --- | --- |
| Is it about what an API answers (status, body, stored state)? | API | `tests/api/test_*_api.py`, through a client in `tests/framework/api/clients.py` |
| Does a shopper have to see, click or type? | Browser | `tests/ui/test_*.py`, through page objects and `Shopper` |

Do not test the same thing twice in two kinds.

## Add a test

1. Find the test file for that area and read it. Make a new file only for a new area.
2. Search `tests/framework/` for a page object, client, flow step or data value that already exists. Add what is missing there, not in the test.
3. Write the test by the rules, with a one-line docstring saying what behaviour it proves. Write it as numbered steps, each verification a step of its own:

   ```python
   with step(1, "Sign in as anna"):
       shopper.sign_in()

   with step(2, "Add one sheet of Lapis to the cart"):
       shopper.fill_cart(LAPIS)

   with step(3, "Verify that the badge shows 1"):
       cart.header.expect_cart_count(1)
   ```

   A new action in a page object, client or flow gets `@action("...")` where it is defined.
4. **See it fail once.** Break the behaviour for a moment (or point the test at a wrong expected value), run it, see it fail for the right reason, then undo. A test that passes both ways checks nothing.
5. If the shop behaves differently from what the owner described, test what was asked and ask the owner. Do not change the shop on the way, and do not explain the difference anywhere in the repository.

## Run

```bash
pytest tests/api/test_orders_api.py -q                  # one file
pytest tests/ui -k checkout --headed --slowmo 500        # watch the browser
bash run_suite.sh                                        # everything, writes the reports
```

While working, run only the tests you touched. Run the whole suite once at the end. Some tests fail on a normal run; compare with the last run on `master` to see whether your change made a new one fail.

## When a test fails

| What you see | Likely cause |
| --- | --- |
| Results look stale | An old shop still answers on port 8765. Stop it (`fuser -k 8765/tcp`) or let the tests start their own |
| `Executable doesn't exist` | Run `playwright install chromium` in the active virtual environment |
| `No module named 'shop'` | Run pytest from the repository root; `pytest.ini` adds it to the path |
| It fails only sometimes | The test does not wait for the right thing. Use `expect(...)` on a locator, never a fixed pause |
| A test that used to pass now fails | Your change altered the shop's behaviour or the test data. If that was the intent, say so in the pull request so the answer key outside the repository can be updated |

Never skip, xfail, delete or loosen a test to get green.
