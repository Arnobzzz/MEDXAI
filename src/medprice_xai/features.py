"""Price-agnostic feature engineering, and the guard that keeps it that way.

The dataset's package fields carry the price inside free text. Handing that
text to a model is target leakage: the model reads the answer instead of
learning what drives price. So the price is stripped out and replaced by
engineered features that describe the package without naming its price.

Four features are derived per package column:

``<col>_no_price``            the description with every Taka amount removed
``<col>_no_price_num``        the first number of that stripped description
``<col>_first_number``        the first number of the raw description
``<col>_first_number_num``    the same number, numeric

``strength_num`` is added the same way. The raw package columns are then
dropped entirely.
"""

from __future__ import annotations

import pandas as pd

from medprice_xai.config import BASE_FEATURE_COLUMNS, PACKAGE_COLUMNS
from medprice_xai.extraction import strip_prices
from medprice_xai.io import clean_text_value, extract_first_number

#: the columns that must never reach a model
LEAKAGE_COLUMNS = ("target_price", "package_container", "package_size")


def engineer_package_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Add the price-free package features and drop the raw package columns."""
    out = frame.copy()

    for column in PACKAGE_COLUMNS:
        if column not in out.columns:
            continue
        raw = out[column].fillna("").astype(str)
        stripped = raw.map(strip_prices)

        out[f"{column}_no_price"] = stripped
        out[f"{column}_no_price_num"] = extract_first_number(stripped)
        out[f"{column}_first_number"] = extract_first_number(raw).astype("Float64").astype(str)
        out[f"{column}_first_number_num"] = extract_first_number(raw)

    if "strength" in out.columns:
        out["strength_num"] = extract_first_number(out["strength"].fillna("").astype(str))

    drop = [c for c in LEAKAGE_COLUMNS if c in out.columns]
    out = out.drop(columns=drop, errors="ignore")
    return out


def build_features(frame: pd.DataFrame):
    """Return ``(X, y_price, y_log, categorical_columns, numeric_columns)``.

    The target is logged because medicine prices are multiplicatively
    distributed: a pack at 3 BDT and one at 300 BDT differ by a factor, not an
    amount, and a linear model on raw BDT is pulled toward the cheap packs.
    """
    import numpy as np

    out = engineer_package_features(frame)

    keep = [c for c in BASE_FEATURE_COLUMNS if c in out.columns]
    engineered = [
        c
        for c in out.columns
        if c.endswith(("_no_price", "_no_price_num", "_first_number", "_first_number_num"))
        or c == "strength_num"
    ]
    columns = keep + [c for c in engineered if c not in keep]

    X = out[columns].copy()
    for column in X.columns:
        if str(X[column].dtype) in {"object", "str", "string", "boolean", "bool", "category"}:
            X[column] = X[column].map(clean_text_value)
        else:
            X[column] = pd.to_numeric(X[column], errors="coerce")

    # pandas 3 infers text columns as the `str` dtype, not `object`; both must be caught
    categorical = X.select_dtypes(include=["object", "category", "bool", "str"]).columns.tolist()
    numeric = [c for c in X.columns if c not in categorical]

    y_price = frame["target_price"].astype(float).reset_index(drop=True)
    y_log = np.log1p(y_price)
    return X.reset_index(drop=True), y_price, y_log, categorical, numeric


def leakage_report(columns, categorical, numeric) -> dict:
    """Proof that no price-carrying column reached the feature matrix."""
    leaked = sorted(set(columns) & set(LEAKAGE_COLUMNS))
    return {
        "features": list(columns),
        "n_features": len(columns),
        "categorical": list(categorical),
        "numeric": list(numeric),
        "leaked_columns": leaked,
        "ok": not leaked,
    }
