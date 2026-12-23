"""Exceptions raised by the framework.

Tests see these instead of raw Selenium errors, so a failure says which page
action went wrong and not only which locator timed out.
"""


class FrameworkError(Exception):
    """Base class for every error raised by this framework."""


class ConfigurationError(FrameworkError):
    """A setting, browser name or test data file is missing or invalid."""


class PageActionError(FrameworkError):
    """An element could not be found or used within the allowed time."""


class KeywordError(FrameworkError):
    """A keyword scenario uses an unknown keyword or target."""
