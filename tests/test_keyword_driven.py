"""Runs every scenario of testdata/keyword_scenarios.csv."""

from itertools import groupby

import pytest

from keywords.keyword_engine import KeywordEngine
from pages.store import Store
from utils.data_reader import read_csv

SCENARIOS = {
    name: list(steps)
    for name, steps in groupby(
        read_csv("keyword_scenarios.csv"), key=lambda step: step["scenario"]
    )
}


@pytest.mark.keyword
@pytest.mark.parametrize("scenario", SCENARIOS)
def test_keyword_scenario(driver, config, scenario):
    """Keyword-driven: run one scenario from the CSV file step by step."""
    KeywordEngine(Store(driver, config)).run(SCENARIOS[scenario])
