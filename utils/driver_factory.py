"""Creates configured WebDriver instances.

Selenium Manager (part of Selenium 4) finds or downloads the right driver
binary, so no driver path has to be configured.
"""

from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from utils.exceptions import ConfigurationError, FrameworkError

# On Ubuntu /usr/bin/firefox is only a script that starts the snap package,
# and Selenium needs the real program.
SNAP_FIREFOX = Path("/snap/firefox/current/usr/lib/firefox/firefox")


class DriverFactory:
    """Builds a browser from its name."""

    @classmethod
    def create(cls, browser, headless, window_size):
        builders = {"chrome": cls._chrome, "firefox": cls._firefox}
        try:
            builder = builders[browser.lower()]
        except KeyError:
            raise ConfigurationError(
                f"Unsupported browser '{browser}'. Use one of: {', '.join(builders)}"
            ) from None
        try:
            driver = builder(headless)
        except WebDriverException as error:
            raise FrameworkError(f"Could not start {browser}: {error.msg}") from error
        driver.set_window_size(*window_size)
        return driver

    @staticmethod
    def _chrome(headless):
        options = webdriver.ChromeOptions()
        options.add_argument("--incognito")
        # The demo password is in public breach lists. Without these settings
        # Chrome shows a "change your password" dialog that blocks the page.
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        })
        if headless:
            options.add_argument("--headless=new")
        return webdriver.Chrome(options=options)

    @staticmethod
    def _firefox(headless):
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        if SNAP_FIREFOX.exists():
            options.binary_location = str(SNAP_FIREFOX)
        return webdriver.Firefox(options=options)
