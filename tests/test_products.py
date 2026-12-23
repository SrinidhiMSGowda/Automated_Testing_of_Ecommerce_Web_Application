"""TC9 sorting, TC10 reset app state."""

import pytest

from utils.data_reader import read_csv

SORT_OPTIONS = read_csv("sort_options.csv")


class TestSorting:
    @pytest.mark.parametrize("sort", SORT_OPTIONS, ids=lambda sort: sort["option"])
    def test_tc09_sorting(self, logged_in_store, sort):
        """TC9: products are displayed in the order of the chosen sort option."""
        inventory = logged_in_store.inventory
        original = inventory.get_products()

        # Start from another option, so that the default option is tested too.
        inventory.sort_by(next(s["option"] for s in SORT_OPTIONS if s != sort))
        inventory.sort_by(sort["option"])
        displayed = inventory.get_products()

        # Compare only the sorted field: products with equal prices may swap.
        values = [getattr(product, sort["field"]) for product in displayed]
        assert values == sorted(values, reverse=sort["descending"] == "yes")
        assert set(displayed) == set(original), "sorting must not change the products"


class TestResetAppState:
    def test_tc10_reset_clears_cart(self, logged_in_store):
        """TC10: Reset App State empties the cart, and the default state is back on reload."""
        store = logged_in_store
        store.add_random_products(4)
        store.header.open_cart()
        store.header.reset_app_state()
        assert store.header.get_cart_count() == 0

        store.driver.refresh()
        assert store.cart.is_empty()

        store.driver.get(store.config.base_url + "inventory.html")
        store.inventory.wait_until_loaded()
        assert store.inventory.count_selected_products() == 0

    @pytest.mark.xfail(
        raises=AssertionError,
        reason="Known SauceDemo defect: after a reset on the product page, buttons "
        "still say 'Remove' until the page is reloaded",
    )
    def test_tc10_reset_restores_product_buttons(self, logged_in_store):
        """TC10: Reset App State also restores the product buttons without a reload."""
        store = logged_in_store
        store.add_random_products(4)
        store.header.reset_app_state()
        store.header.wait_until(
            lambda _: store.header.get_cart_count() == 0, "The cart was not cleared"
        )
        assert store.inventory.count_selected_products() == 0
