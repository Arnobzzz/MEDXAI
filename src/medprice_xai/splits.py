"""The four-way split the paper describes.

Train 60% for fitting, validation 10% for hyper-parameter selection,
calibration 10% held back for the conformal non-conformity scores, and test
20% kept for the final unbiased evaluation. The calibration set is the reason
there are four subsets and not three: it is spent on uncertainty, not on
fitting.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from medprice_xai.config import SEED, SPLIT_FRACTIONS


def four_way_split(X: pd.DataFrame, y_price: pd.Series, y_log: pd.Series, seed: int = SEED):
    """Split into train / validation / calibration / test.

    Returns a dict of index arrays plus a report of the realised sizes.
    """
    fractions = SPLIT_FRACTIONS
    test_fraction = fractions["test"]
    remaining = 1.0 - test_fraction

    all_idx = np.arange(len(X))
    train_pool, test_idx = train_test_split(all_idx, test_size=test_fraction, random_state=seed)

    # both the validation and the calibration share must be 10% of the ORIGINAL
    # total, so each is 12.5% of what is left after the test split
    validation_fraction = fractions["validation"] / remaining
    pool, validation_idx = train_test_split(train_pool, test_size=validation_fraction, random_state=seed)

    calibration_fraction = fractions["calibration"] / remaining
    train_idx, calibration_idx = train_test_split(
        pool,
        test_size=calibration_fraction / (1 - validation_fraction),
        random_state=seed,
    )

    train_idx = np.sort(train_idx)
    validation_idx = np.sort(validation_idx)
    calibration_idx = np.sort(calibration_idx)
    test_idx = np.sort(test_idx)

    report = {
        "seed": seed,
        "total": int(len(X)),
        "train": int(len(train_idx)),
        "validation": int(len(validation_idx)),
        "calibration": int(len(calibration_idx)),
        "test": int(len(test_idx)),
        "fractions": dict(fractions),
    }
    return {
        "train": train_idx,
        "validation": validation_idx,
        "calibration": calibration_idx,
        "test": test_idx,
        "report": report,
    }


def price_bands(prices: pd.Series) -> pd.Series:
    """Label each price as Low, Medium or High, per the paper's thresholds."""
    from medprice_xai.config import PRICE_BANDS

    labels = pd.Series(index=prices.index, dtype="object")
    for name, low, high in PRICE_BANDS:
        mask = (prices > low) & (prices <= high)
        labels[mask] = name
    labels[prices <= PRICE_BANDS[0][1]] = PRICE_BANDS[0][0]
    return labels
