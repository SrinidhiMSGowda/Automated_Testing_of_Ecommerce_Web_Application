"""Checkout: customer information, order overview and confirmation."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.product import parse_price


class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    SUBTOTAL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL = (By.CSS_SELECTOR, "[data-test='total-label']")
    FINISH_BUTTON = (By.ID, "finish")

    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    def submit_customer(self, first_name, last_name, postal_code):
        self.type_text(self.FIRST_NAME, first_name)
        self.type_text(self.LAST_NAME, last_name)
        self.type_text(self.POSTAL_CODE, postal_code)
        self.click(self.CONTINUE_BUTTON)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def wait_for_overview(self):
        self.wait_for_url("checkout-step-two.html")
        self.find_visible(self.FINISH_BUTTON)

    def get_subtotal(self):
        return parse_price(self.get_text(self.SUBTOTAL))

    def get_tax(self):
        return parse_price(self.get_text(self.TAX))

    def get_total(self):
        return parse_price(self.get_text(self.TOTAL))

    def finish_order(self):
        self.click(self.FINISH_BUTTON)
        self.wait_for_url("checkout-complete.html")

    def get_confirmation(self):
        return self.get_text(self.COMPLETE_HEADER)
