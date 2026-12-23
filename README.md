# Automated Testing of an E-commerce Web Application

**Submitted by:** Srinidhi

UI test automation for the demo shop <https://www.saucedemo.com/>, written in
**Python** with **Selenium 4**, **pytest** and the **Page Object Model**.

It covers login, logout, product selection, cart, checkout, sorting and
"Reset App State", with positive and negative data, and produces an HTML report
with screenshots. Details of each test are in [docs/TEST_PLAN.md](docs/TEST_PLAN.md).

## Features

| Feature | Where |
|---|---|
| Page Object Model with a shared base class | `pages/` |
| Data-driven tests (CSV and JSON) | `testdata/`, `utils/data_reader.py` |
| Keyword-driven tests (scenarios written in a CSV file) | `keywords/`, `testdata/keyword_scenarios.csv` |
| Explicit waits only, no fixed sleeps | `pages/base_page.py` |
| Custom exceptions with readable messages | `utils/exceptions.py` |
| Repeatable random product selection (`--seed`) | `conftest.py` |
| Self-contained HTML report with logs and screenshots | `conftest.py`, `reports/` |
| Browser closed after every test, pass or fail | `driver` fixture in `conftest.py` |
| Chrome and Firefox, with or without a window | `utils/driver_factory.py` |

## Architecture

```
testdata/ (CSV, JSON)          config/config.ini
        |                             |
        v                             v
     tests/  <---- fixtures ----  conftest.py ----> utils/driver_factory.py
        |                             |
        |                             +----> reports/ (HTML, screenshots)
        +----> keywords/ (keyword engine)
        |           |
        v           v
   pages/store.py  ->  LoginPage, Header, InventoryPage, CartPage, CheckoutPage
                                      |
                                      v
                       BasePage (waits, clicks, reading)  ->  Selenium
```

Tests contain the checks. Page objects contain the locators and actions. Only
the page objects and `conftest.py` talk to Selenium, so a change in the site is
fixed in one place.

```
├── config/config.ini          settings: URL, browser, timeout
├── conftest.py                fixtures, command-line options, report
├── docs/TEST_PLAN.md          test cases, expected results, known defects
├── keywords/keyword_engine.py keyword-driven engine
├── pages/                     page objects
├── testdata/                  test data and keyword scenarios
├── tests/                     test cases TC1 to TC10
└── utils/                     config, data, driver factory, exceptions
```

### Object-oriented design

- **Inheritance:** every page object extends `BasePage`.
- **Encapsulation:** locators and waits stay inside page objects; tests call
  methods such as `add_to_cart()`.
- **Composition:** `Store` combines the page objects of one browser session.
- **Factory:** `DriverFactory` creates the browser from its name.
- **Value object:** `Product` is immutable and compared by value, so "the cart
  matches what was added" is a plain `==`.

## Setup

Needs Python 3.10 or newer and Chrome or Firefox. Selenium Manager provides the
browser driver automatically.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the tests

```bash
pytest                           # all tests, with a browser window
pytest --headless                # without a window
pytest --headless -n 4           # four browsers in parallel
pytest --browser firefox
pytest -k tc08                   # one test case
pytest -m smoke                  # also: negative, keyword
pytest --seed 1234               # repeat the random choices of an earlier run
```

The seed of each run is printed at the top of the console output.

## Reports

Each run writes:

- `reports/report.html`: results, descriptions, logs and embedded screenshots in
  one file
- `reports/screenshots/`: order summary, cart, confirmation and any failures

The `reports/` folder is not committed; reports are shared through Google Drive.

## Known defects in the application

Two tests are marked as *expected failures* (`XFAIL`) because they find real
defects in SauceDemo:

1. **TC10:** after "Reset App State" on the product page, the buttons still say
   "Remove" although the cart is empty. Reloading the page corrects them.
2. **TC8:** the item total of some product combinations has float noise, for
   example `$91.96000000000001`.

If the site is fixed, these tests show as `XPASS` and the marker can be removed.

## Adding tests

- **New data:** add a row to a file in `testdata/`.
- **New keyword scenario:** add rows to `testdata/keyword_scenarios.csv`, with
  targets written as `PageClass.LOCATOR`.
- **New keyword:** add a public method to `Keywords`.
