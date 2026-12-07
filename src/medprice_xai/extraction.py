"""Pulling a numeric price out of free-text package descriptions.

The source dataset has no price column. Prices live inside the package
descriptions as Bangladeshi Taka amounts, e.g. ``"100 ml bottle: ৳ 397.00"``
or ``"Unit Price: ৳ 18.00,(30's pack: ৳ 540.00),"``.

The rule that reproduces the published dataset exactly is: take the **first**
Taka amount in the container description. The later amounts in a string are
pack prices, and using them instead changes the distribution completely
(median 220 BDT instead of 16.04 BDT).
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

TAKA_SIGN = "\u09f3"

#: a Taka amount: optional sign, digits with thousands separators, optional decimals
PRICE_PATTERN = re.compile(TAKA_SIGN + r"\s*([0-9][0-9,]*(?:\.[0-9]+)?)")


def extract_taka_amount(text) -> float:
    """First Taka amount in a string, or ``nan`` when there is none."""
    if text is None or (isinstance(text, float) and np.isnan(text)):
        return np.nan
    match = PRICE_PATTERN.search(str(text))
    if not match:
        return np.nan
    try:
        return float(match.group(1).replace(",", ""))
    except ValueError:
        return np.nan


def strip_prices(text) -> str:
    """Remove every Taka amount from a string, leaving the description behind."""
    if text is None or (isinstance(text, float) and np.isnan(text)):
        return ""
    return PRICE_PATTERN.sub("", str(text)).strip()


def extract_target_price(df: pd.DataFrame, column: str = "package_container") -> pd.Series:
    """The numeric target price for each row, taken from the package text."""
    if column not in df.columns:
        raise KeyError(f"price source column {column!r} is not in the table")
    return df[column].map(extract_taka_amount)


def build_clean_table(med: pd.DataFrame, column: str = "package_container"):
    """Extract the target price and drop the rows that cannot supply one.

    Returns ``(clean_frame, report)``. The report records the row accounting so
    the loss is visible rather than silent: 21,714 raw records in, 21,636 with
    a usable price out.
    """
    raw_rows = len(med)
    frame = med.copy()
    frame["target_price"] = extract_target_price(frame, column)

    without_price = int(frame["target_price"].isna().sum())
    frame = frame.dropna(subset=["target_price"]).copy()

    non_positive = int((frame["target_price"] <= 0).sum())
    frame = frame[frame["target_price"] > 0].copy()

    report = {
        "raw_rows": raw_rows,
        "rows_without_price": without_price,
        "rows_non_positive": non_positive,
        "valid_rows": int(len(frame)),
        "price_source_column": column,
        "price_min_bdt": float(frame["target_price"].min()),
        "price_q1_bdt": float(frame["target_price"].quantile(0.25)),
        "price_median_bdt": float(frame["target_price"].median()),
        "price_mean_bdt": float(frame["target_price"].mean()),
        "price_q3_bdt": float(frame["target_price"].quantile(0.75)),
        "price_max_bdt": float(frame["target_price"].max()),
    }
    return frame.reset_index(drop=True), report
