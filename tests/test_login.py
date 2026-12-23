"""TC1 predefined users, TC2 invalid credentials, TC3 logout."""

import time

import pytest

from utils.data_reader import read_csv

PREDEFINED_USERS = read_csv("predefined_users.csv")
INVALID_LOGINS = read_csv("invalid_logins.csv")
# A normal login takes well under a second; the glitch user takes about five.
SLOW_LOGIN_SECONDS = 3


class TestLogin:
    @pytest.mark.smoke
    @pytest.mark.parametrize("user", PREDEFINED_USERS, ids=lambda user: user["username"])
    def test_tc01_predefined_user_login(self, store, config, user):
        """TC1: each predefined user is let in or refused as expected."""
        store.login_page.login(user["username"], config.password)

        if user["expected_result"] == "success":
            store.inventory.wait_until_loaded()
            assert len(store.inventory.get_products()) == 6
        else:
            assert store.login_page.get_error_message() == user["expected_error"]
            assert store.login_page.is_displayed()

    @pytest.mark.parametrize(
        "user",
        [user for user in PREDEFINED_USERS if user["trait"]],
        ids=lambda user: f"{user['username']}-{user['trait']}",
    )
    def test_tc01_predefined_user_behaviour(self, store, config, user):
        """TC1: after login, each user sees the behaviour that account is designed to show."""
        inventory = store.inventory
        started = time.monotonic()
        store.login_page.login(user["username"], config.password)
        inventory.wait_until_loaded()
        login_seconds = time.monotonic() - started

        images = inventory.get_image_sources()
        products = inventory.get_products()
        for product in products:
            inventory.click_product_button(product.name)

        observed = {
            "slow_login": login_seconds > SLOW_LOGIN_SECONDS,
            "broken_images": all("404" in source for source in images),
            "cannot_add_all_products": store.header.get_cart_count() < len(products),
            "wrong_prices": self._prices_differ_for_standard_user(store, products),
        }
        store.inventory.log.info("%s: %s", user["username"], observed)
        if user["trait"] == "normal":
            assert not any(observed.values()), observed
        else:
            assert observed[user["trait"]], observed

    @staticmethod
    def _prices_differ_for_standard_user(store, products):
        """Log in again as standard_user and compare the prices."""
        store.header.open_menu()
        store.header.logout()
        store.login_as_standard_user()
        return products != store.inventory.get_products()

    @pytest.mark.negative
    @pytest.mark.parametrize("data", INVALID_LOGINS, ids=lambda data: data["case"])
    def test_tc02_invalid_credentials(self, store, data):
        """TC2: invalid credentials are refused with the correct message."""
        store.login_page.login(data["username"], data["password"])

        assert store.login_page.get_error_message() == data["expected_error"]
        assert "inventory" not in store.driver.current_url

    @pytest.mark.negative
    def test_tc02_direct_url_requires_login(self, store, config):
        """TC2: the product page cannot be opened by URL without logging in."""
        store.driver.get(config.base_url + "inventory.html")

        assert "when you are logged in" in store.login_page.get_error_message()
        assert store.login_page.is_displayed()

    @pytest.mark.smoke
    def test_tc03_logout(self, logged_in_store, config):
        """TC3: Logout is visible in the menu and returns the user to the login page."""
        store = logged_in_store
        store.header.open_menu()
        assert store.header.is_logout_visible()

        store.header.logout()
        store.login_page.find_visible(store.login_page.LOGIN_BUTTON)
        assert store.driver.current_url == config.base_url

        # The session must really be over, not only the page changed.
        store.driver.get(config.base_url + "inventory.html")
        assert "when you are logged in" in store.login_page.get_error_message()
