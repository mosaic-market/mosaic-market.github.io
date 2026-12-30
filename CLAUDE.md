# CLAUDE.md

Mosaic Market is a small tile shop (Starlette backend, screens prepared in Python) and its Playwright test
suite. It is an application under test: a realistic shop whose reports, traces and request log
carry everything needed to investigate a failing test. It depends on no other project.

## Where things are

| Path | What it is |
|---|---|
| `shop/app.py` | Routes and the request log (`logs/app.log`) |
| `shop/store.py` | Orders, payments, refunds: in-memory data |
| `shop/catalogue/` | Patterns, filters and their addresses |
| `shop/stock/` | The sheets left of each pattern |
| `shop/orders/` | One order: its status, times and details screen |
| `shop/wish_list/`, `shop/address/` | What a shopper saves: patterns for later and the main address |
| `shop/account/` | My account: its screens and addresses |
| `shop/cart/` | The cart and the checkout screens |
| `shop/sign_in/` | The sign-in and about screens, and the test accounts |
| `shop/personas/` | What each test persona sees differently |
| `shop/visit.py` | What a screen may know: the user, and what their browser remembers |
| `shop/screens.py` | Fills in the HTML templates |
| `shop/static/index.html` | The frame around every screen: header, menu, toast |
| `shop/static/js/` | Opens the screens and passes on what the shopper does, one class per job. No build step |
| `docs/architecture.md` | Diagrams of how the parts use each other. Keep it true: a change to a module, class or screen it shows updates it in the same pull request |
| `index.html`, `pages/` | The GitHub Pages entry: runs `shop/` as it is inside the visitor's browser. The suite does not use it |
| `tests/framework/data.py` | Test data by meaning: accounts, products, delivery details, prices |
| `tests/framework/api/` | `ApiSession` (transport) and one client per API area, never asserting |
| `tests/framework/pages/` | Page objects: shared components and one class per screen |
| `tests/framework/flows.py` | `Shopper`: journeys across screens |
| `tests/framework/steps.py` | `step`: the numbered steps of a test; `@action`: names a page object, client or flow action in the Allure report |
| `tests/framework/step_rules.py` | Checks the numbered steps before a run |
| `tests/conftest.py` | Fixtures: starts the shop if needed, empties it per test, attaches screenshots |
| `tests/api/`, `tests/ui/` | API tests and browser tests |
| `unit_tests/` | Unit tests of the shop's modules: no server, no browser |
| `run_suite.sh` | Runs the suite and writes `reports/`, `test-results/`, `logs/` |

## Run

```bash
pip install -r requirements.txt && playwright install chromium
uvicorn shop.app:app --port 8765      # optional: the tests start their own shop if none runs
bash run_suite.sh                     # the whole suite, about three minutes, writes the reports
pytest unit_tests -q                  # the unit tests, in seconds
pytest tests/api -q                   # one area while you work
```

## Language

**Python, as much as possible:** the server, the rules, the HTML of new screens and every test.

- Python prepares what a screen shows: prices, labels, sorting, filtering and the HTML itself.
- JavaScript only does what a browser cannot do without it: send what the shopper did, and put
  the answer on the page. It never holds a business rule.
- A button names its action in `data-do`, a form in `data-form`, and the changing part of a screen
  is marked `data-part`. `shop/static/js/main.js` connects the names to the actions.
- JavaScript follows the same "Rules for code": small classes, short functions, a comment on each.

## Architecture

One folder per feature, named after what a shopper knows. Each layer knows only the one below it:

| Layer | Its one job | Example |
|---|---|---|
| Page | The HTML template of a screen | `shop/wish_list/page.html` |
| Route | Turns a request into a service call and the answer into a response | `shop/wish_list/routes.py` |
| Service | Carries out one shopper action from start to end | `shop/wish_list/service.py` |
| Entity | Holds data and the rules that keep it correct | `shop/wish_list/wish_list.py` |
| Store | Keeps and finds entities | `shop/wish_list/store.py` |

A route or a page never holds a business rule. An entity never knows about HTTP, the page or
storage. A feature uses another feature only through its service. Leave out a layer that would only
pass a call on. A folder or file appears when a feature needs it, never in advance.

The code from before these rules sits in `shop/app.py` and `shop/store.py`. A new feature gets a
folder of its own; an old one moves to a folder when it is next worked on.

## Rules for code

These rules are strict for all new and changed shop code. When two of them pull apart, choose
what a new team member would understand faster.

- **SOLID, with classes:**
  - *Single responsibility:* a class has one job that fits in one sentence without "and".
  - *Open for extension:* a new kind of something (a delivery, a payment) is a new class, not
    another branch in a growing `if`.
  - *Liskov substitution:* a class can stand in for its interface with no surprises: it never
    raises "not supported".
  - *Interface segregation:* an interface (a `Protocol`) has only the methods its caller uses.
  - *Dependency inversion:* a class receives the store, clock or payment it needs in its
    constructor and never creates them. One file puts the shop together.
- **Composition before inheritance.** Classes hold data together with its rules. A calculation
  with nothing to remember is a plain function.
- **DRY:** a rule, price or message lives in one place. Share code that means the same thing,
  not code that only looks alike.
- **YAGNI:** build what is asked now. No unused option, parameter, layer, setting or library. An
  interface needs two real uses; a stand-in in a unit test counts as one.
- **Short functions:** one job, at most 20 lines, three parameters and two levels of nesting.
  Handle the wrong case first and return early. A file has at most 200 lines.
- **Plain names:** `cancel_order`, not `proc_ord`. No abbreviations and no bare numbers: name them.
- **Type hints** on every function's parameters and answer.
- **Every function, method and class has a docstring in plain English.** One or two short sentences
  a new team member understands: what it does, and what it refuses or raises. Never how, line by
  line. The first rule under "Rules for the shop" applies to docstrings too.
- **Errors are clear.** Raise a named error with a message a shopper can read. Never swallow one.
- **No dead code:** no commented-out code, unused function or "for later".

## Rules for unit tests

- They are plain pytest functions in `unit_tests/`, apart from `tests/`, whose setup starts the
  shop and a browser. One file per shop module with logic:
  `shop/wish_list/service.py` has `unit_tests/wish_list/test_service.py`. A module and its tests
  arrive in the same pull request.
- One test checks one behaviour, in at most 10 lines: prepare, act, check.
- The name is a plain sentence: `test_a_pattern_is_kept_only_once`.
- No network, browser, files, real clock, randomness or waiting. Pass a simple stand-in through
  the constructor. No test needs another test.
- Cover the normal case, each refusal and the limits. Test what a caller sees, never private
  parts, and never a line that has no logic.
- "Failing tests stay failing" below applies here too.

## Skills for repeated work

| Job | Skill |
|---|---|
| Add a feature to the shop | `add-feature` |
| Write unit tests for a module | `write-unit-tests` |
| Tidy code or move logic to Python | `refactor-code` |
| Check a change before its pull request | `check-change` |
| Add or run API and browser tests | `write-tests` |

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

## Rules for API and browser tests

These cover `tests/api/` and `tests/ui/`. New tests are added there only when the owner asks.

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
- Before a pull request, use the `check-change` skill.
- One topic per pull request, with a plain-English description of what changed for a shopper
  or a tester.
