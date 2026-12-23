"""Keyword-driven engine.

Runs scenarios written as rows of testdata/keyword_scenarios.csv:

    scenario, keyword, target, value

`keyword` is the name of a public method of Keywords. `target` is a locator
written as PageClass.LOCATOR, so locators stay defined only in page objects.
"""

import logging

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.header import Header
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.exceptions import KeywordError

PAGE_CLASSES = {
    page.__name__: page for page in (LoginPage, Header, InventoryPage, CartPage, CheckoutPage)
}


class Keywords:
    """Every public method is a keyword and takes (target, value)."""

    def __init__(self, store):
        self._store = store
        self._page = store.login_page  # any page object offers the generic actions

    def open_application(self, _target, _value):
        self._store.open()

    def type_text(self, target, value):
        self._page.type_text(target, value)

    def click(self, target, _value):
        self._page.click(target)

    def open_menu(self, _target, _value):
        self._store.header.open_menu()

    def add_product(self, _target, value):
        self._store.inventory.wait_until_loaded()
        self._store.inventory.add_to_cart(value)

    def verify_visible(self, target, _value):
        self._page.find_visible(target)

    def verify_url_contains(self, _target, value):
        self._page.wait_for_url(value)

    def verify_text_contains(self, target, value):
        actual = self._page.get_text(target)
        assert value in actual, f"Expected '{value}' in '{actual}'"


class KeywordEngine:
    """Translates scenario rows into calls on Keywords."""

    def __init__(self, store):
        self._keywords = Keywords(store)
        self._log = logging.getLogger(type(self).__name__)

    def run(self, steps):
        for number, step in enumerate(steps, start=1):
            self._log.info(
                "Step %d: %s %s %s", number, step["keyword"], step["target"], step["value"]
            )
            action = self._find_keyword(step["keyword"])
            action(self._find_locator(step["target"]), step["value"])

    def _find_keyword(self, name):
        action = None if name.startswith("_") else getattr(self._keywords, name, None)
        if action is None:
            raise KeywordError(f"Unknown keyword '{name}'")
        return action

    @staticmethod
    def _find_locator(target):
        if not target:
            return None
        page_name, _, locator_name = target.partition(".")
        locator = getattr(PAGE_CLASSES.get(page_name), locator_name, None)
        if not isinstance(locator, tuple):
            raise KeywordError(f"Unknown target '{target}'")
        return locator
