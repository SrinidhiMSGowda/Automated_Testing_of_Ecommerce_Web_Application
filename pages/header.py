"""Header shown on every page after login: cart icon and side menu."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class Header(BasePage):
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    MENU_PANEL = (By.CLASS_NAME, "bm-menu-wrap")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    RESET_LINK = (By.ID, "reset_sidebar_link")

    def is_cart_icon_visible(self):
        return self.is_visible(self.CART_LINK)

    def get_cart_count(self):
        """Return the number on the cart icon. The site shows no badge for 0."""
        badges = self.driver.find_elements(*self.CART_BADGE)
        return int(badges[0].text) if badges else 0

    def open_cart(self):
        self.click(self.CART_LINK)
        self.wait_for_url("cart.html")

    def open_menu(self):
        """Open the side menu and wait for its slide-in animation to finish."""
        self.click(self.MENU_BUTTON)
        self.wait_until(
            lambda driver: driver.find_element(*self.MENU_PANEL).rect["x"] == 0,
            "Side menu did not open",
        )

    def is_logout_visible(self):
        return self.is_visible(self.LOGOUT_LINK)

    def logout(self):
        """Click Logout. The menu must already be open."""
        self.click(self.LOGOUT_LINK)

    def reset_app_state(self):
        self.open_menu()
        self.click(self.RESET_LINK)
        self.log.info("Clicked Reset App State")
