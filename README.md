# Mosaic Market

A small tile shop with the features of a classic practice store (test personas, sorting,
a cart, a three-step checkout), a smoother interface and a full Playwright suite (API and
UI) built on page objects. It is an application under test: a realistic shop with a suite
whose reports, traces and logs carry everything needed to investigate a failure.

- **Backend:** Starlette (the toolkit FastAPI is built on) on uvicorn, with in-memory data.
- **Frontend:** screens prepared in Python and shown by a little JavaScript, no build step: sign-in, twelve patterns with pictures (sort, search,
  filters by room, material, price and stock), product page,
  cart (quantities, undo), checkout (details, overview with discount, thank-you), my orders,
  my account (recent orders, order details, wish list, main address), a side menu. Cart, sign-in and
  sort order survive a reload; dark mode, phone layout and keyboard navigation work.
- **Tests:** everything on Playwright: API tests on its request context, UI tests with
  pytest-playwright, an Allure report with a screenshot per UI test, a Playwright trace per
  UI test. See [The test suite](#the-test-suite).
- **Logs:** every API request goes to `logs/app.log`, with the full traceback when a request
  crashes, so a failing test can be traced to what the server did.

## Try it online

<https://mosaic-market.github.io/> opens the shop with nothing to install. The page runs
the same `shop/` code inside your browser ([Pyodide](https://pyodide.org),
Python for browsers), so every visitor has a shop of their own, kept in that browser. The first
visit takes a few seconds. The request log and the test suite need the shop on your computer:
see [Run it yourself](#run-it-yourself-step-by-step).

## Test accounts and personas

`anna` / `anna-pass` and `bob` / `bob-pass` are the suite's customers; their shop behaves
normally. Six personas share the password `mosaic-pass`, each with a quirk that appears only
when you sign in as it:

| Persona | What it does |
|---|---|
| `standard` | Everything works |
| `locked` | Cannot sign in: "Sorry, this user has been locked out" |
| `problem` | One image on every pattern, sorting does nothing, some Add buttons do nothing, the last name will not type |
| `slow` | Signing in takes 2.5 s |
| `error` | Removing from the cart and placing an order fail with an error |
| `visual` | A tile is rotated, a button and the cart badge are out of place, one price is wrong |

## The test suite

Everything runs on Playwright: API tests use its request context, UI tests use
pytest-playwright. Tests never touch URLs or selectors directly; they go through a small
framework in `tests/framework/`, each part with one job:

| Part | Job |
|---|---|
| `data.py` | Accounts, products, delivery details, prices: test data by meaning |
| `api/session.py` | `ApiSession`: the transport (base URL, token), nothing else |
| `api/clients.py` | `AuthApi`, `CatalogueApi`, `OrdersApi`: one client per API area, returning responses, never asserting; `OrderSteps` builds orders in a given state |
| `pages/components.py` | `Header`, `SideMenu`, `Toast`: parts every screen shares |
| `pages/screens.py` | One page object per screen (`LoginPage`, `InventoryPage`, `CartPage`, `CheckoutInfoPage`, …); actions that change screen return the next page object |
| `flows.py` | `Shopper`: journeys across screens (sign in, fill the cart, start the checkout, buy) |
| `steps.py` | `step`: the numbered steps of a test; `@action`: names each page object, client or flow action, shown under the step that made it |
| `step_rules.py` | Checks before a run that every test is one numbered list of steps |
| `conftest.py` | Fixtures that hand these to tests (dependency injection) |

Adding a screen means a new page object and fixture, not edits to existing tests. A run
(`pytest`) covers auth, catalogue and orders over the API and every screen in the browser:
107 tests.

## Run it yourself, step by step

You need Python 3.12 and two terminals: one runs the shop, the other runs everything else.

### Step 1: Install (once)

```bash
git clone https://github.com/mosaic-market/mosaic-market.github.io mosaic-market && cd mosaic-market
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt        # starlette, uvicorn, pytest, allure-pytest, pytest-playwright
playwright install chromium            # the browser the UI tests drive (about 150 MB)
```

Check it worked:

```bash
python -c "import starlette, uvicorn, allure, pytest_playwright; print('ok')"
```

You'll also need the [Allure commandline](https://allurereport.org/docs/install/) (`allure
generate`/`allure open`) — `run_suite.sh` calls it directly, so it must be on your `PATH`.

On a fresh Linux machine Chromium may refuse to start because system libraries are
missing. `playwright install-deps chromium` installs them (it asks for sudo).

### Step 2: Start the shop (terminal 1)

```bash
cd mosaic-market
source venv/bin/activate
uvicorn shop.app:app --port 8765
```

Leave it running. Data lives in memory, so stopping the shop (Ctrl+C) empties it. Every
API request is logged to `logs/app.log`.

### Step 3: Try the shop in the browser

Open <http://127.0.0.1:8765>, sign in as `anna` / `anna-pass` (or pick `anna` under **Test
accounts**), and shop: sort and search the patterns, fill the cart, check out with the
discount code `TILE25` or `MOSAIC10`, then pay or cancel the order under **My orders**.
Every request lands in `logs/app.log`:

```bash
cd mosaic-market
tail -n 25 logs/app.log
```

### Step 4: Run the test suite (terminal 2)

```bash
bash run_suite.sh
```

The tests use the shop from step 2 if it is running, and start their own on port 8765 if
it is not. They empty the shop before each test, so the orders you made in the browser
disappear. A run is 107 tests and takes about three minutes.

`run_suite.sh` writes:

| Path | What it is |
|------|------------|
| `reports/allure-results/` | Raw Allure results, one JSON per test (with a screenshot attachment per UI test) |
| `reports/allure-report/` | The generated Allure report (`allure generate`), with history carried across runs for flaky-rate/trend charts |
| `reports/junit.xml` | JUnit XML, for CI |
| `test-results/` | A Playwright trace per UI test (open one with `playwright show-trace`), plus the screenshots as PNG files |
| `logs/app.log` | The shop's request log, with the traceback of any request that crashed |

Look at the results in the Allure report (use the pass/fail icons at the top to show
failed and broken tests first):

```bash
allure open reports/allure-report
```

In the Allure report, every test lists its numbered steps, with each verification as a step of
its own, and every UI test carries its screenshot. Some useful variations:

```bash
pytest tests/ui/test_sign_in.py::test_login -q             # one test
pytest tests/ui -k cancel --headed --slowmo 500             # watch the browser
pytest tests/api -q                                         # API tests only
pytest unit_tests -q                                        # unit tests of the shop, in a second
```

### Step 5: Start over

```bash
rm -rf reports test-results logs       # results of the last run
```

Restarting the shop empties its data. The shop and tests never write outside this folder.

### Troubleshooting

| Symptom | Fix |
|---------|-----|
| `address already in use` on port 8765 | A shop is already running. Use it, or stop it: `fuser -k 8765/tcp` |
| Results look stale or odd | The tests reuse whatever shop is on port 8765; restart it from this folder |
| You need another port | `uvicorn shop.app:app --port 9000`, then `DEMO_SHOP_URL=http://127.0.0.1:9000 bash run_suite.sh` |
| `Executable doesn't exist` from Playwright | `playwright install chromium` inside the activated venv |
| `ModuleNotFoundError: No module named 'shop'` | Run pytest from this repository's root; its `pytest.ini` adds the folder to the path |
| The shop's font looks plain | It loads Bricolage Grotesque from Google Fonts and falls back to a system font offline. Tests do not depend on it |

## Layout

**[How the shop is built](docs/architecture.md)** has the diagrams: a mind map, which part uses which,
what inherits from what, and what happens after a click.

```
mosaic-market/
├── shop/
│   ├── app.py          routes, request log
│   ├── store.py        orders, payments, refunds
│   ├── errors.py       the errors a shopper can cause
│   ├── catalogue/      patterns and filters
│   ├── stock/          sheets left of each pattern
│   ├── orders/         one order and its details screen
│   ├── wish_list/      patterns saved for later
│   ├── address/        the main address
│   ├── account/        my account screens
│   ├── cart/           the cart and the checkout
│   ├── sign_in/        sign in, about, test accounts
│   ├── personas/       what each persona sees differently
│   └── static/         the page's frame, its styles and its JavaScript
├── index.html         the online shop's entry page (GitHub Pages)
├── pages/             runs shop/ inside the visitor's browser for that page
├── tests/
│   ├── conftest.py     starts the shop if needed, resets it per test, fixtures, screenshots
│   ├── framework/      data, API clients, page objects, the Shopper flow
│   ├── api/            auth, catalogue, orders
│   └── ui/             sign-in, patterns, cart, checkout, orders, menu
├── docs/              how the shop is built, in diagrams
├── unit_tests/        short tests of the shop's modules, no server or browser
├── pytest.ini
├── requirements.txt
├── run_suite.sh       runs the suite, writes reports/
├── CLAUDE.md          rules for code and tests in this repository
└── .github/workflows/ the suite and code review on every pull request
```

## Continuous integration

Every pull request runs two workflows:

| Workflow | What it checks |
|---|---|
| `suite.yml` | The shop starts, the whole suite runs to the end and writes its reports. Some tests fail on a normal run, so a red test does not fail this job; a suite that crashes or writes no report does, and so does a failing unit test |
| `code-review.yml` | Claude reviews the change against `CLAUDE.md`. Needs the `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY` repository secret, and skips quietly without one |

## Stock

A pattern shows how many sheets are left once there are six or fewer. An order takes its sheets
from the stock, and cancelling it puts them back. A fresh shop has 3 sheets of Midnight Star and
Cross, no Confetti Terrazzo, and 200 sheets of every other pattern.

The accounts (`anna` / `anna-pass`, `bob` / `bob-pass`, the personas with `mosaic-pass`)
and the `/api/test/reset` endpoint exist only for this demo.
