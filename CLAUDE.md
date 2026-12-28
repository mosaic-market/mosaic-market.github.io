# CLAUDE.md

Mosaic Market is a small tile shop (Starlette backend, one HTML page) and its Playwright test
suite. It is the application under test for [Tessella](https://github.com/sbqeng/tessella):
Tessella reads this suite's reports, logs and traces and explains its failures. The shop is a
realistic customer application, not part of Tessella.

## Where things are

| Path | What it is |
|---|---|
| `shop/app.py` | Routes and the request log (`logs/app.log`) |
| `shop/store.py` | Orders, payments, refunds: in-memory data |
| `shop/static/index.html` | The whole front end, no build step |
| `tests/framework/data.py` | Test data by meaning: accounts, products, delivery details, prices |
| `tests/framework/api/` | `ApiSession` (transport) and one client per API area, never asserting |
| `tests/framework/pages/` | Page objects: shared components and one class per screen |
| `tests/framework/flows.py` | `Shopper`: journeys across screens |
| `tests/conftest.py` | Fixtures: starts the shop if needed, empties it per test, attaches screenshots |
| `tests/api/`, `tests/ui/` | API tests and browser tests |
| `run_suite.sh` | Runs the suite and writes `reports/`, `test-results/`, `logs/` |
| `tessella.example.yaml` | Tessella's settings for this shop |
| `tessella-decisions/` | Review decisions that Tessella's CI pages commit |

## Run

```bash
pip install -r requirements.txt && playwright install chromium
uvicorn shop.app:app --port 8765      # optional: the tests start their own shop if none runs
bash run_suite.sh                     # the whole suite, about three minutes, writes the reports
pytest tests/api -q                   # one area while you work
```

## Rules for the shop

- **Never edit `tessella.yaml`.** It is the owner's own Tessella config. Change
  `tessella.example.yaml` and tell the owner the exact lines to change in theirs.
- **Never describe a failure's cause in the repository.** No comment, docstring, README line,
  commit message or test name says why a test fails or that a behaviour is unintended. Finding
  that out is Tessella's job, and a hint in the code would make its results meaningless. The
  answer key lives outside this repository.
- **Failing tests stay failing.** Never skip, xfail, loosen or delete a test to get green. A
  test that fails is reported; it is not hidden.
- Changing the shop's behaviour or a test's expectation changes what Tessella is measured on:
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
- Test good cases, bad cases (wrong input, unknown ids, wrong account) and edge cases (empty
  cart, first and last item, limits).
- No test depends on another test or on outside websites. Every test starts from an empty shop.
- Wait for the right thing (`expect(...)` on a locator), never a fixed sleep.
- Python code follows plain-English names, imports at the top of the module, short flat
  functions and no `except` that only passes.

## Continuous integration

`suite.yml` checks that the shop starts and the suite runs to the end with its reports; a
failing test does not fail it. `tessella.yml` runs Tessella's published GitHub Action on the
results and comments on the pull request. `code-review.yml` has Claude review every pull
request against this file.

## Working agreements

- Commit as `Sviatoslav <sbaqa@users.noreply.github.com>`; never a personal email address.
- One topic per pull request, with a plain-English description of what changed for a shopper
  or a tester.
