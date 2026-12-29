# CLAUDE.md

Mosaic Market is a small tile shop (Starlette backend, one HTML page) and its Playwright test
suite. It is an application under test: a realistic shop whose reports, traces and request log
carry everything needed to investigate a failing test. It depends on no other project.

## Where things are

| Path | What it is |
|---|---|
| `shop/app.py` | Routes and the request log (`logs/app.log`) |
| `shop/store.py` | Orders, payments, refunds: in-memory data |
| `shop/catalogue/` | Patterns, filters and their addresses |
| `shop/stock/` | The sheets left of each pattern |
| `shop/static/index.html` | The whole front end, no build step |
| `index.html`, `pages/` | The GitHub Pages entry: runs `shop/` as it is inside the visitor's browser. The suite does not use it |
| `tests/framework/data.py` | Test data by meaning: accounts, products, delivery details, prices |
| `tests/framework/api/` | `ApiSession` (transport) and one client per API area, never asserting |
| `tests/framework/pages/` | Page objects: shared components and one class per screen |
| `tests/framework/flows.py` | `Shopper`: journeys across screens |
| `tests/framework/steps.py` | `step`: the numbered steps of a test; `@action`: names a page object, client or flow action in the Allure report |
| `tests/framework/step_rules.py` | Checks the numbered steps before a run |
| `tests/conftest.py` | Fixtures: starts the shop if needed, empties it per test, attaches screenshots |
| `tests/api/`, `tests/ui/` | API tests and browser tests |
| `run_suite.sh` | Runs the suite and writes `reports/`, `test-results/`, `logs/` |

## Run

```bash
pip install -r requirements.txt && playwright install chromium
uvicorn shop.app:app --port 8765      # optional: the tests start their own shop if none runs
bash run_suite.sh                     # the whole suite, about three minutes, writes the reports
pytest tests/api -q                   # one area while you work
```

## Rules for the shop

- **Never describe a failure's cause in the repository.** No comment, docstring, README line,
  commit message or test name says why a test fails or that a behaviour is unintended. The
  suite is used to measure how well failures are investigated, against an answer key kept
  outside this repository, and a hint in the code would make that measurement meaningless.
- **Failing tests stay failing.** Never skip, xfail, loosen or delete a test to get green. A
  test that fails is reported; it is not hidden.
- Changing the shop's behaviour or a test's expectation changes that measurement:
  say so in the pull request so the answer key can be updated outside the repository.
- The accounts, the personas and `/api/test/reset` exist only for testing.

## Rules for tests

- Page objects hold every selector. A test never writes a selector or a URL: it calls a page
  object, a component, an API client or the `Shopper` flow. A new screen is a new page object
  and fixture, never edits to other tests.
- No typed-in wording or numbers in tests: accounts, products, prices, messages and delays
  live in `tests/framework/data.py`. Repeat a check over a list with `pytest.mark.parametrize`
  so each value gets its own named test.
- API clients return responses and never assert; tests assert.
- Test names read as plain sentences about behaviour (`test_cancelled_order_shows_the_refund`),
  not about code. Every test and helper has a one-line docstring saying what it proves or does.
- A test is one numbered list of steps, `with step(1, "Sign in as anna"):`. Every line of the
  test sits in a step, and the numbers are typed and run 1, 2, 3. A step either does something
  or verifies something, never both: a verification is the next step after the action it
  checks, and its title starts with "Verify that" (or "Assert that" where it reads better).
  The last step is always a verification. A run stops before it starts when a test breaks this.
- Every action in a page object, client or flow has `@action("...")`; it shows without a number
  under the step that made it.
- Titles say what is done or expected in plain words, never a password and never why a test
  fails.
- Test good cases, bad cases (wrong input, unknown ids, wrong account) and edge cases (empty
  cart, first and last item, limits).
- No test depends on another test or on outside websites. Every test starts from an empty shop.
- Wait for the right thing (`expect(...)` on a locator), never a fixed sleep.
- Python code follows plain-English names, imports at the top of the module, short flat
  functions and no `except` that only passes.

## Continuous integration

`suite.yml` checks that the shop starts and the suite runs to the end with its reports; a
failing test does not fail it. `code-review.yml` has Claude review every pull request against
this file.

## Working agreements

- Commit as `Sviatoslav <sbaqa@users.noreply.github.com>`; never a personal email address.
- One topic per pull request, with a plain-English description of what changed for a shopper
  or a tester.
