"""Entry point that gives tests every page object of one browser session."""

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.header import Header
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


class Store:
    """The whole web shop, plus the multi-page flows that many tests share."""

    def __init__(self, driver, config):
        self.driver = driver
        self.config = config
        self.login_page = LoginPage(driver, config.timeout)
        self.header = Header(driver, config.timeout)
        self.inventory = InventoryPage(driver, config.timeout)
        self.cart = CartPage(driver, config.timeout)
        self.checkout = CheckoutPage(driver, config.timeout)

    def open(self):
        self.login_page.open(self.config.base_url)

    def login_as_standard_user(self):
        self.login_page.login(self.config.standard_user, self.config.password)
        self.inventory.wait_until_loaded()

    def add_random_products(self, count):
        """Add `count` random products to the cart and return them."""
        products = self.inventory.pick_random_products(count)
        for product in products:
            self.inventory.add_to_cart(product.name)
        return products
