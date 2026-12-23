"""Shared pytest fixtures, command-line options and report customisation."""

import base64
import logging
import random
import re

import pytest
import pytest_html
from selenium.common.exceptions import WebDriverException

from pages.store import Store
from utils.config_reader import SCREENSHOTS_DIR, Config
from utils.driver_factory import DriverFactory

log = logging.getLogger("conftest")
EXTRAS = pytest.StashKey[list]()


def pytest_addoption(parser):
    parser.addoption("--browser", help="chrome or firefox (default: config.ini)")
    parser.addoption("--headless", action="store_true", help="run without a browser window")
    parser.addoption("--seed", type=int, help="repeat the random choices of an earlier run")


def pytest_configure(config):
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    if config.option.seed is None:
        config.option.seed = random.randrange(1_000_000)


def pytest_report_header(config):
    return f"random seed: {config.option.seed} (repeat this run with --seed {config.option.seed})"


@pytest.fixture(scope="session")
def config(pytestconfig):
    """Settings from config.ini, with command-line options taking priority."""
    settings = Config()
    settings.browser = pytestconfig.option.browser or settings.browser
    settings.headless = pytestconfig.option.headless or settings.headless
    return settings


@pytest.fixture(autouse=True)
def seeded_random(pytestconfig, request):
    """Give each test its own repeatable random sequence, whatever the test order."""
    random.seed(f"{pytestconfig.option.seed}-{request.node.name}")


@pytest.fixture
def driver(config):
    """A fresh browser for each test, always closed afterwards, pass or fail."""
    browser = DriverFactory.create(config.browser, config.headless, config.window_size)
    try:
        yield browser
    finally:
        browser.quit()
        log.info("Browser closed")


@pytest.fixture
def store(driver, config):
    """The shop, opened on the login page."""
    shop = Store(driver, config)
    shop.open()
    return shop


@pytest.fixture
def logged_in_store(store):
    """The shop with standard_user logged in, on the product listing."""
    store.login_as_standard_user()
    return store


@pytest.fixture
def capture_screenshot(driver, request):
    """Return a function that saves a screenshot and adds it to the HTML report."""

    def capture(name):
        return _save_screenshot(driver, request.node, name)

    return capture


def _take_full_page_screenshot(driver):
    """Return a base64 PNG of the whole page, including the part below the fold."""
    if driver.capabilities["browserName"] == "firefox":
        return driver.get_full_page_screenshot_as_base64()
    size = driver.execute_script(
        "const page = document.documentElement;"
        "return {width: page.clientWidth, height: page.scrollHeight};"
    )
    clip = {"x": 0, "y": 0, "scale": 1, **size}
    options = {"captureBeyondViewport": True, "clip": clip}
    return driver.execute_cdp_cmd("Page.captureScreenshot", options)["data"]


def _save_screenshot(driver, item, name):
    path = SCREENSHOTS_DIR / f"{re.sub(r'[^A-Za-z0-9_-]+', '_', name)}.png"
    encoded = _take_full_page_screenshot(driver)
    path.write_bytes(base64.b64decode(encoded))
    image = pytest_html.extras.png(encoded, name=name)
    item.stash.setdefault(EXTRAS, []).append(image)
    log.info("Screenshot saved: %s", path)
    return path


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Add the test description, and a screenshot of each failure, to the report."""
    report = (yield).get_result()
    report.description = " ".join((item.function.__doc__ or "").split())
    if report.when != "call":
        return
    # Expected failures (known defects) are reported as skipped with `wasxfail`.
    if report.failed or hasattr(report, "wasxfail"):
        browser = item.funcargs.get("driver")
        if browser:
            try:
                _save_screenshot(browser, item, f"failure_{item.name}")
            except WebDriverException as error:
                log.warning("Could not capture the failure screenshot: %s", error.msg)
    report.extras = getattr(report, "extras", []) + item.stash.get(EXTRAS, [])


def pytest_html_report_title(report):
    report.title = "SauceDemo Automation Test Report"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Description</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'description', '')}</td>")
