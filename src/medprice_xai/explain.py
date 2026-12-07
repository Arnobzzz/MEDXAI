"""SHAP feature importance, and the grouped view the paper reports.

CatBoost returns SHAP values directly for its own features, which avoids a
second model and keeps the attributions consistent with the shipped model.

These are model-internal associations, not causal claims, and the paper says
so explicitly. That caveat travels with the numbers.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from medprice_xai.config import SEED

#: the four groups used in the paper's grouped attribution table
FEATURE_GROUPS = {
    "Package and quantity": (
        "package_size_no_price",
        "package_container_no_price",
        "package_container_no_price_num",
        "package_size_no_price_num",
        "package_container_first_number",
        "package_container_first_number_num",
        "package_size_first_number",
        "package_size_first_number_num",
    ),
    "Formulation": ("dosage_form", "strength", "strength_num"),
    "Generic composition": ("generic",),
    "Brand and manufacturer": ("brand_name", "brand_id", "manufacturer", "slug", "type"),
}


def shap_importance(model, X_test, categorical, sample_size: int = 1000, seed: int = SEED):
    """Mean absolute SHAP value per feature, from the CatBoost model."""
    from catboost import Pool

    sample = X_test.sample(min(sample_size, len(X_test)), random_state=seed)
    cat_features_idx = [X_test.columns.get_loc(c) for c in categorical]
    pool = Pool(sample, cat_features=cat_features_idx)
    values = model.get_feature_importance(pool, type="ShapValues")

    # the last column is the expected value, not a feature attribution
    mean_abs = np.abs(values[:, :-1]).mean(axis=0)
    return pd.DataFrame(
        {"feature": list(X_test.columns), "mean_abs_shap": mean_abs}
    ).sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)


def grouped_importance(importance: pd.DataFrame) -> pd.DataFrame:
    """Total attribution per feature group."""
    lookup = dict(zip(importance["feature"], importance["mean_abs_shap"]))
    rows = []
    for group, members in FEATURE_GROUPS.items():
        total = float(sum(lookup.get(m, 0.0) for m in members))
        rows.append({"group": group, "total_mean_abs_shap": total, "members": len(members)})
    return pd.DataFrame(rows).sort_values("total_mean_abs_shap", ascending=False).reset_index(drop=True)
