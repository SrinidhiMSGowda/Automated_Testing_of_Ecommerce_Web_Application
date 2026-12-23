"""TC4 cart icon, TC5 random selection, TC6 add to cart, TC7 cart details."""

import pytest

from utils.data_reader import read_json

PRODUCTS_TO_SELECT = 4


class TestCart:
    def test_tc04_cart_icon_is_always_visible(self, logged_in_store):
        """TC4: the cart icon is visible on the listing and on every later page."""
        store = logged_in_store
        assert store.header.is_cart_icon_visible(), "missing on the product listing"

        product = store.inventory.get_products()[0]
        store.inventory.open_product(product.name)
        assert store.header.is_cart_icon_visible(), "missing on the product details page"

        store.header.open_cart()
        assert store.header.is_cart_icon_visible(), "missing on the cart page"

        store.cart.start_checkout()
        assert store.header.is_cart_icon_visible(), "missing on the customer information page"

        store.checkout.submit_customer(**read_json("checkout.json")["valid_customer"])
        store.checkout.wait_for_overview()
        assert store.header.is_cart_icon_visible(), "missing on the order overview page"

    def test_tc05_random_product_selection(self, logged_in_store):
        """TC5: 4 of the 6 products are picked at random; names and prices are logged."""
        inventory = logged_in_store.inventory
        assert len(inventory.get_products()) == 6

        selected = inventory.pick_random_products(PRODUCTS_TO_SELECT)

        assert len({product.name for product in selected}) == PRODUCTS_TO_SELECT
        for product in selected:
            assert product.name
            assert product.price > 0

    @pytest.mark.smoke
    def test_tc06_add_random_products_to_cart(self, logged_in_store):
        """TC6: after adding 4 random products the cart icon shows 4 and all are listed."""
        store = logged_in_store
        selected = store.add_random_products(PRODUCTS_TO_SELECT)
        assert store.header.get_cart_count() == PRODUCTS_TO_SELECT

        store.header.open_cart()
        listed = {product.name for product in store.cart.get_products()}
        assert listed == {product.name for product in selected}

    def test_tc07_cart_product_details(self, logged_in_store, capture_screenshot):
        """TC7: name, description, price and quantity in the cart match what was added."""
        store = logged_in_store
        selected = store.add_random_products(PRODUCTS_TO_SELECT)

        store.header.open_cart()
        capture_screenshot("cart_page")
        assert set(store.cart.get_products()) == set(selected)
        assert store.cart.get_quantities() == [1] * PRODUCTS_TO_SELECT
