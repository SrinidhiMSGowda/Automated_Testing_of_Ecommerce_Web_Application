"""Loads test data, so new cases can be added without changing test code."""

import csv
import json

from utils.config_reader import PROJECT_ROOT
from utils.exceptions import ConfigurationError

DATA_DIR = PROJECT_ROOT / "testdata"


def read_csv(filename):
    """Return the rows of a CSV file as a list of dictionaries."""
    try:
        with open(DATA_DIR / filename, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except OSError as error:
        raise ConfigurationError(f"Cannot read test data {filename}: {error}") from error


def read_json(filename):
    """Return the parsed content of a JSON file."""
    try:
        return json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ConfigurationError(f"Cannot read test data {filename}: {error}") from error
