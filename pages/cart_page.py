"""Shopping cart page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    QUANTITIES = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    CHECKOUT_BUTTON = (By.ID, "checkout")

    def get_quantities(self):
        return [int(e.text) for e in self.driver.find_elements(*self.QUANTITIES)]

    def is_empty(self):
        self.find_visible(self.CHECKOUT_BUTTON)  # the page has finished loading
        return not self.is_present(self.PRODUCT_ROWS)

    def start_checkout(self):
        self.click(self.CHECKOUT_BUTTON)
        self.wait_for_url("checkout-step-one.html")
