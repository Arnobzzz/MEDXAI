"""Split conformal prediction for the price target.

The procedure, exactly as the paper states it:

1. train the regression model on the training set
2. compute non-conformity scores on the calibration set as absolute residuals
3. take the ``(1-alpha)(1 + 1/n)`` quantile of those residuals as the
   conformal threshold Q-hat
4. build every test interval as ``[y_hat - Q-hat, y_hat + Q-hat]``

The guarantee is distribution free: it holds whatever the price distribution
looks like, provided the calibration set was not used for fitting.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from medprice_xai.config import CONFORMAL_ALPHA


def conformal_threshold(scores: np.ndarray, alpha: float = CONFORMAL_ALPHA) -> float:
    """The conformal Q-hat for a given alpha."""
    n = len(scores)
    q_level = min(1.0, math.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(scores, q_level, method="higher"))


def split_conformal(model, X_cal, y_cal_price, X_test, y_test_price, alpha: float = CONFORMAL_ALPHA):
    """Fit on the training set, calibrate on the calibration set, predict on test.

    Returns a dict with the summary numbers and the per-row intervals.
    """
    cal_pred = np.expm1(np.asarray(model.predict(X_cal), dtype=float))
    cal_scores = np.abs(np.asarray(y_cal_price, dtype=float) - cal_pred)
    qhat = conformal_threshold(cal_scores, alpha)

    test_pred = np.expm1(np.asarray(model.predict(X_test), dtype=float))
    lower = np.maximum(0.0, test_pred - qhat)
    upper = test_pred + qhat

    actual = np.asarray(y_test_price, dtype=float)
    covered = (actual >= lower) & (actual <= upper)

    intervals = pd.DataFrame(
        {
            "actual_price": actual,
            "predicted_price": test_pred,
            "lower_90pi": lower,
            "upper_90pi": upper,
        },
        index=X_test.index,
    )

    summary = {
        "Nominal_Coverage": float((1 - alpha) * 100),
        "Empirical_Coverage": float(covered.mean() * 100),
        "Average_Interval_Width_BDT": float(np.mean(upper - lower)),
        "Qhat_Residual_BDT": qhat,
        "n_calibration": int(len(cal_scores)),
        "n_test": int(len(actual)),
    }
    return summary, intervals, covered
