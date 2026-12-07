"""Split conformal prediction on a stub model, so the math is checkable."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from medprice_xai.conformal import conformal_threshold, split_conformal


class StubModel:
    """Always predicts the same log-price, so the conformal math is hand-checkable."""

    def __init__(self, price: float = 100.0):
        self.price = price

    def predict(self, X):
        return np.full(len(X), np.log1p(self.price))


def test_conformal_threshold_uses_the_documented_quantile_level():
    scores = np.arange(1, 21, dtype=float)
    alpha = 0.1
    n = len(scores)

    level = min(1.0, math.ceil((n + 1) * (1 - alpha)) / n)

    assert level == pytest.approx(0.95)
    assert conformal_threshold(scores, alpha) == pytest.approx(
        float(np.quantile(scores, level, method="higher"))
    )
    assert conformal_threshold(scores, alpha) == pytest.approx(20.0)


def test_conformal_threshold_caps_the_level_at_one():
    scores = np.array([1.0, 2.0, 3.0])

    # with alpha = 0 the level would be 4/3, which is capped at 1.0
    assert conformal_threshold(scores, 0.0) == pytest.approx(3.0)
    assert conformal_threshold(np.array([5.0]), 0.5) == pytest.approx(5.0)


def test_split_conformal_summary_and_intervals():
    model = StubModel(price=100.0)
    X_cal = pd.DataFrame({"x": range(5)})
    y_cal = pd.Series([90.0, 95.0, 105.0, 110.0, 100.0])
    X_test = pd.DataFrame({"x": range(4)}, index=[10, 11, 12, 13])
    y_test = pd.Series([100.0, 90.0, 110.0, 80.0])

    summary, intervals, covered = split_conformal(model, X_cal, y_cal, X_test, y_test)

    assert set(summary) == {
        "Nominal_Coverage",
        "Empirical_Coverage",
        "Average_Interval_Width_BDT",
        "Qhat_Residual_BDT",
        "n_calibration",
        "n_test",
    }
    assert summary["Nominal_Coverage"] == pytest.approx(90.0)
    assert 0.0 <= summary["Empirical_Coverage"] <= 100.0
    assert summary["Qhat_Residual_BDT"] >= 0.0
    assert summary["n_calibration"] == 5
    assert summary["n_test"] == 4


def test_split_conformal_math_matches_the_hand_calculation():
    model = StubModel(price=100.0)
    X_cal = pd.DataFrame({"x": range(5)})
    y_cal = pd.Series([90.0, 95.0, 105.0, 110.0, 100.0])
    X_test = pd.DataFrame({"x": range(4)}, index=[10, 11, 12, 13])
    y_test = pd.Series([100.0, 90.0, 110.0, 80.0])

    summary, intervals, covered = split_conformal(model, X_cal, y_cal, X_test, y_test)

    # residuals on the calibration set: |90-100|, |95-100|, |105-100|, |110-100|, |100-100|
    # with n = 5 and alpha = 0.1 the level is capped at 1.0, so Q-hat is the max residual
    assert summary["Qhat_Residual_BDT"] == pytest.approx(10.0)
    assert summary["Average_Interval_Width_BDT"] == pytest.approx(20.0)
    # the interval is [100 - 10, 100 + 10] for every test row
    assert intervals["lower_90pi"].tolist() == pytest.approx([90.0, 90.0, 90.0, 90.0])
    assert intervals["upper_90pi"].tolist() == pytest.approx([110.0] * 4)
    # 80 BDT falls outside [90, 110]
    assert covered.tolist() == [True, True, True, False]
    assert summary["Empirical_Coverage"] == pytest.approx(75.0)


def test_split_conformal_intervals_have_one_row_per_test_row_and_no_negative_bound():
    model = StubModel(price=100.0)
    X_cal = pd.DataFrame({"x": range(5)})
    y_cal = pd.Series([90.0, 95.0, 105.0, 110.0, 100.0])
    X_test = pd.DataFrame({"x": range(4)}, index=[10, 11, 12, 13])
    y_test = pd.Series([100.0, 90.0, 110.0, 80.0])

    _summary, intervals, _covered = split_conformal(model, X_cal, y_cal, X_test, y_test)

    assert len(intervals) == len(y_test)
    assert list(intervals.index) == [10, 11, 12, 13]
    assert (intervals["lower_90pi"] >= 0.0).all()
    assert (intervals["upper_90pi"] >= intervals["lower_90pi"]).all()
    assert set(intervals.columns) == {
        "actual_price",
        "predicted_price",
        "lower_90pi",
        "upper_90pi",
    }


def test_split_conformal_clamps_the_lower_bound_at_zero():
    # a small prediction with a wide Q-hat would give a negative lower bound
    model = StubModel(price=5.0)
    X_cal = pd.DataFrame({"x": range(5)})
    y_cal = pd.Series([90.0, 95.0, 105.0, 110.0, 100.0])
    X_test = pd.DataFrame({"x": range(3)})
    y_test = pd.Series([5.0, 5.0, 5.0])

    _summary, intervals, _covered = split_conformal(model, X_cal, y_cal, X_test, y_test)

    assert (intervals["lower_90pi"] >= 0.0).all()
    assert intervals["lower_90pi"].iloc[0] == pytest.approx(0.0, abs=1e-9)


def test_split_conformal_with_a_generous_alpha_covers_most_rows():
    model = StubModel(price=100.0)
    X_cal = pd.DataFrame({"x": range(4)})
    y_cal = pd.Series([100.0, 101.0, 99.0, 100.0])
    X_test = pd.DataFrame({"x": range(4)})
    y_test = pd.Series([100.0, 100.5, 99.5, 100.2])

    summary, _intervals, covered = split_conformal(model, X_cal, y_cal, X_test, y_test, alpha=0.5)

    assert summary["Qhat_Residual_BDT"] == pytest.approx(1.0)
    assert summary["Empirical_Coverage"] >= 90.0
    assert covered.all()
