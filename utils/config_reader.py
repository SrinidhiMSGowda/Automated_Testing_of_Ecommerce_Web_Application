"""Read-only access to config/config.ini."""

from configparser import ConfigParser, Error
from pathlib import Path

from utils.exceptions import ConfigurationError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"


class Config:
    """Exposes each setting as a typed attribute."""

    def __init__(self, path=PROJECT_ROOT / "config" / "config.ini"):
        parser = ConfigParser()
        if not parser.read(path, encoding="utf-8"):
            raise ConfigurationError(f"Configuration file not found: {path}")
        try:
            self.base_url = parser.get("app", "base_url")
            self.standard_user = parser.get("app", "standard_user")
            self.password = parser.get("app", "password")
            self.browser = parser.get("browser", "name")
            self.headless = parser.getboolean("browser", "headless")
            self.window_size = (
                parser.getint("browser", "window_width"),
                parser.getint("browser", "window_height"),
            )
            self.timeout = parser.getint("waits", "explicit")
        except (Error, ValueError) as error:
            raise ConfigurationError(f"Invalid setting in {path}: {error}") from error
