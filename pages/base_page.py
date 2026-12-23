"""Behaviour common to all page objects: waiting, clicking, typing, reading."""

import logging

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.product import Product, parse_price
from utils.exceptions import PageActionError


class BasePage:
    """Parent of every page object.

    Only explicit waits are used: each action waits for the exact condition it
    needs, so there are no fixed sleeps.
    """

    # The inventory, cart and checkout overview pages share this markup.
    PRODUCT_ROWS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    PRODUCT_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRODUCT_DESCRIPTION = (By.CSS_SELECTOR, "[data-test='inventory-item-desc']")
    PRODUCT_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")

    def __init__(self, driver, timeout):
        self.driver = driver
        self.timeout = timeout
        self.log = logging.getLogger(type(self).__name__)

    def wait_until(self, condition, message):
        """Wait for a condition; raise PageActionError with `message` if it never holds."""
        wait = WebDriverWait(
            self.driver,
            self.timeout,
            # The page re-renders after most clicks, so these two are temporary.
            ignored_exceptions=[
                StaleElementReferenceException,
                ElementClickInterceptedException,
            ],
        )
        try:
            return wait.until(condition)
        except TimeoutException as error:
            text = f"{message} (waited {self.timeout}s on {self.driver.current_url})"
            self.log.error(text)
            raise PageActionError(text) from error

    def find_visible(self, locator):
        return self.wait_until(
            EC.visibility_of_element_located(locator), f"Element not visible: {locator}"
        )

    def click(self, locator):
        """Click an element, retrying while it is covered or being re-rendered."""

        def try_click(driver):
            element = EC.element_to_be_clickable(locator)(driver)
            if not element:
                return False
            element.click()
            return True

        self.wait_until(try_click, f"Element not clickable: {locator}")

    def type_text(self, locator, text):
        element = self.find_visible(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        return self.find_visible(locator).text

    def is_present(self, locator):
        """Check the current page immediately, without waiting."""
        return bool(self.driver.find_elements(*locator))

    def is_visible(self, locator):
        """Check visibility immediately, without waiting."""
        return any(e.is_displayed() for e in self.driver.find_elements(*locator))

    def wait_for_url(self, fragment):
        self.wait_until(EC.url_contains(fragment), f"URL never contained '{fragment}'")

    def get_products(self):
        """Read every product row on the current page, in display order."""

        def read_rows(driver):
            return [
                Product(
                    name=row.find_element(*self.PRODUCT_NAME).text,
                    description=row.find_element(*self.PRODUCT_DESCRIPTION).text,
                    price=parse_price(row.find_element(*self.PRODUCT_PRICE).text),
                )
                for row in driver.find_elements(*self.PRODUCT_ROWS)
            ]

        return self.wait_until(read_rows, "No products are listed")
