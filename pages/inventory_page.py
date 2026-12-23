"""Product listing page."""

import random

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage
from utils.exceptions import PageActionError


class InventoryPage(BasePage):
    SORT_DROPDOWN = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    PRODUCT_IMAGES = (By.CSS_SELECTOR, "img.inventory_item_img")
    ROW_BUTTON = (By.TAG_NAME, "button")
    REMOVE_BUTTONS = (By.CSS_SELECTOR, "button[data-test^='remove-']")

    def wait_until_loaded(self):
        self.wait_for_url("inventory.html")
        self.find_visible(self.PRODUCT_ROWS)

    def pick_random_products(self, count):
        """Return `count` different products chosen at random."""
        chosen = random.sample(self.get_products(), count)
        self.log.info("Randomly selected: %s", ", ".join(map(str, chosen)))
        return chosen

    def click_product_button(self, name):
        """Click the Add to cart / Remove button of one product."""
        self._find_row(name).find_element(*self.ROW_BUTTON).click()

    def add_to_cart(self, name):
        """Add a product and wait until its button confirms it with 'Remove'."""
        self.click_product_button(name)
        self.wait_until(
            lambda _: self._find_row(name).find_element(*self.ROW_BUTTON).text == "Remove",
            f"'{name}' was not added to the cart",
        )
        self.log.info("Added to cart: %s", name)

    def open_product(self, name):
        self._find_row(name).find_element(*self.PRODUCT_NAME).click()
        self.wait_for_url("inventory-item.html")

    def count_selected_products(self):
        """Number of products whose button says 'Remove'."""
        return len(self.driver.find_elements(*self.REMOVE_BUTTONS))

    def sort_by(self, option):
        Select(self.find_visible(self.SORT_DROPDOWN)).select_by_visible_text(option)
        self.wait_until(
            lambda _: self.get_selected_sort_option() == option,
            f"Sort option '{option}' was not applied",
        )

    def get_selected_sort_option(self):
        dropdown = self.driver.find_element(*self.SORT_DROPDOWN)
        return Select(dropdown).first_selected_option.text

    def get_image_sources(self):
        return [i.get_attribute("src") for i in self.driver.find_elements(*self.PRODUCT_IMAGES)]

    def _find_row(self, name):
        for row in self.driver.find_elements(*self.PRODUCT_ROWS):
            if row.find_element(*self.PRODUCT_NAME).text == name:
                return row
        raise PageActionError(f"Product '{name}' is not on the page")
