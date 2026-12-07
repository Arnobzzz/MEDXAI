"""The four-way split and the price bands."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from medprice_xai import config
from medprice_xai.splits import four_way_split, price_bands

N_ROWS = 1000


def _synthetic_frame(n: int = N_ROWS):
    """A tiny frame with the shape the splitter expects."""
    rng = np.random.default_rng(0)
    X = pd.DataFrame(
        {
            "brand_id": np.arange(n),
            "dosage_form": ["Syrup"] * (n // 2) + ["Tablet"] * (n - n // 2),
        }
    )
    y_price = pd.Series(rng.uniform(1.0, 500.0, size=n))
    y_log = np.log1p(y_price)
    return X, y_price, y_log


def _expected_band(price: float):
    """The band a price belongs to, derived from the configured thresholds.

    The convention is half-open: a band covers (low, high]. Anything at or
    below the first threshold belongs to the first band.
    """
    for name, low, high in config.PRICE_BANDS:
        if low < price <= high:
            return name
    if price <= config.PRICE_BANDS[0][1]:
        return config.PRICE_BANDS[0][0]
    return None


def test_four_way_split_partitions_the_index_set():
    X, y_price, y_log = _synthetic_frame()

    split = four_way_split(X, y_price, y_log, seed=config.SEED)

    parts = {
        name: set(indices.tolist())
        for name, indices in split.items()
        if name != "report"
    }

    union = set().union(*parts.values())
    assert union == set(range(N_ROWS))
    # disjoint: the sizes add up to the whole frame
    assert sum(len(part) for part in parts.values()) == N_ROWS


def test_four_way_split_realised_sizes_match_the_configured_fractions():
    X, y_price, y_log = _synthetic_frame()

    split = four_way_split(X, y_price, y_log, seed=config.SEED)

    assert len(split["train"]) == pytest.approx(600, abs=1)
    assert len(split["validation"]) == pytest.approx(100, abs=1)
    assert len(split["calibration"]) == pytest.approx(100, abs=1)
    assert len(split["test"]) == pytest.approx(200, abs=1)

    report = split["report"]
    assert report["total"] == N_ROWS
    assert report["train"] == len(split["train"])
    assert report["validation"] == len(split["validation"])
    assert report["calibration"] == len(split["calibration"])
    assert report["test"] == len(split["test"])
    assert report["seed"] == config.SEED
    assert report["fractions"] == config.SPLIT_FRACTIONS


def test_four_way_split_is_deterministic_for_the_same_seed():
    X, y_price, y_log = _synthetic_frame()

    first = four_way_split(X, y_price, y_log, seed=42)
    second = four_way_split(X, y_price, y_log, seed=42)

    for name in ("train", "validation", "calibration", "test"):
        assert first[name].tolist() == second[name].tolist()


def test_four_way_split_changes_with_the_seed():
    X, y_price, y_log = _synthetic_frame()

    first = four_way_split(X, y_price, y_log, seed=42)
    second = four_way_split(X, y_price, y_log, seed=7)

    assert first["train"].tolist() != second["train"].tolist()
    assert first["test"].tolist() != second["test"].tolist()


def test_price_bands_labels_the_documented_examples():
    labels = price_bands(pd.Series([5.0, 25.0, 100.0]))

    assert labels.tolist() == ["Low", "Medium", "High"]


def test_price_bands_boundaries_follow_the_configured_thresholds():
    # the configured thresholds are 10.00 and 50.00
    assert config.PRICE_BANDS[1][1] == pytest.approx(10.00)
    assert config.PRICE_BANDS[2][1] == pytest.approx(50.00)

    labels = price_bands(pd.Series([10.0, 50.0]))

    # a band covers (low, high]: exactly 10 stays Low, exactly 50 is Medium
    assert labels.tolist() == ["Low", "Medium"]
    assert labels.iloc[0] == _expected_band(10.0)
    assert labels.iloc[1] == _expected_band(50.0)


def test_price_bands_agree_with_the_config_for_a_price_grid():
    prices = pd.Series([0.0, 1.0, 9.99, 10.0, 10.01, 49.99, 50.0, 50.01, 1000.0])

    labels = price_bands(prices)

    assert labels.tolist() == [_expected_band(float(p)) for p in prices]
