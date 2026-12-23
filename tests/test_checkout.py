"""TC8 checkout."""

from decimal import Decimal

import pytest

from utils.data_reader import read_json

CHECKOUT_DATA = read_json("checkout.json")
TAX_RATE = Decimal("0.08")
CENT = Decimal("0.01")


class TestCheckout:
    @pytest.mark.smoke
    def test_tc08_complete_checkout(self, logged_in_store, capture_screenshot):
        """TC8: the order summary is correct and the order is confirmed."""
        store = logged_in_store
        selected = store.add_random_products(4)
        store.header.open_cart()
        store.cart.start_checkout()
        store.checkout.submit_customer(**CHECKOUT_DATA["valid_customer"])
        store.checkout.wait_for_overview()

        screenshot = capture_screenshot("order_summary")
        assert screenshot.stat().st_size > 0

        expected_subtotal = sum(product.price for product in selected)
        expected_tax = (expected_subtotal * TAX_RATE).quantize(CENT)
        assert set(store.checkout.get_products()) == set(selected)
        # Rounded because the site can show float noise such as $91.96000000000001;
        # test_tc08_item_total_format reports that defect on its own.
        assert store.checkout.get_subtotal().quantize(CENT) == expected_subtotal
        assert store.checkout.get_tax() == expected_tax
        assert store.checkout.get_total() == expected_subtotal + expected_tax

        store.checkout.finish_order()
        capture_screenshot("order_confirmation")
        assert store.checkout.get_confirmation() == "Thank you for your order!"
        assert store.header.get_cart_count() == 0

    @pytest.mark.xfail(
        raises=AssertionError,
        reason="Known SauceDemo defect: the item total of some product combinations "
        "is displayed with float noise, for example $91.96000000000001",
    )
    def test_tc08_item_total_format(self, logged_in_store):
        """TC8: the item total is displayed with exactly two decimals."""
        store = logged_in_store
        # Fixed products, added in this order, because only some sums show the defect.
        for name in (
            "Sauce Labs Bike Light",
            "Test.allTheThings() T-Shirt (Red)",
            "Sauce Labs Bolt T-Shirt",
            "Sauce Labs Fleece Jacket",
        ):
            store.inventory.add_to_cart(name)
        store.header.open_cart()
        store.cart.start_checkout()
        store.checkout.submit_customer(**CHECKOUT_DATA["valid_customer"])
        store.checkout.wait_for_overview()

        assert store.checkout.get_text(store.checkout.SUBTOTAL) == "Item total: $91.96"

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "customer", CHECKOUT_DATA["invalid_customers"], ids=lambda customer: customer["case"]
    )
    def test_tc08_customer_information_is_required(self, logged_in_store, customer):
        """TC8: checkout does not continue while a customer field is empty."""
        store = logged_in_store
        store.add_random_products(1)
        store.header.open_cart()
        store.cart.start_checkout()
        store.checkout.submit_customer(
            customer["first_name"], customer["last_name"], customer["postal_code"]
        )

        assert store.checkout.get_error_message() == customer["expected_error"]
        assert "checkout-step-one" in store.driver.current_url
