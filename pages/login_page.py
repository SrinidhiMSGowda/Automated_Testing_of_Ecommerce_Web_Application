"""Login page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.ID, "user-name")
    PASSWORD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def open(self, base_url):
        self.driver.get(base_url)
        self.find_visible(self.LOGIN_BUTTON)

    def login(self, username, password):
        """Submit the form. The caller decides whether it should succeed."""
        self.log.info("Logging in as %r", username)
        self.type_text(self.USERNAME, username)
        self.type_text(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def is_displayed(self):
        return self.is_visible(self.LOGIN_BUTTON)
