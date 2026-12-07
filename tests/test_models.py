"""Metrics, the preprocessor, and the NaN regression it was built to prevent."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from medprice_xai.models import build_preprocessor, evaluate_log_predictions


def _branches(preprocessor: ColumnTransformer):
    return {name: transformer for name, transformer, _columns in preprocessor.transformers}


def test_evaluate_log_predictions_matches_the_manual_arithmetic():
    y_true_log = np.log1p([100.0, 200.0])
    pred_log = np.log1p([100.0, 100.0])

    metrics = evaluate_log_predictions("stub", y_true_log, pred_log)

    # back on the BDT scale: truth is [100, 200], prediction is [100, 100]
    y_true = np.array([100.0, 200.0])
    y_pred = np.array([100.0, 100.0])
    residuals = y_true - y_pred
    mae = float(np.mean(np.abs(residuals)))
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    mape = float(np.mean(np.abs(residuals / np.maximum(y_true, 1e-9))) * 100)

    assert metrics["MAE_BDT"] == pytest.approx(mae)
    assert metrics["MAE_BDT"] == pytest.approx(50.0)
    assert metrics["RMSE_BDT"] == pytest.approx(rmse)
    assert metrics["RMSE_BDT"] == pytest.approx(np.sqrt(5000.0))
    # R2 = 1 - SS_res/SS_tot = 1 - 10000/5000 = -1.0: the model explains
    # nothing here and does worse than the mean
    assert metrics["R2"] == pytest.approx(r2)
    assert metrics["R2"] == pytest.approx(-1.0)
    assert metrics["MAPE_percent"] == pytest.approx(mape)
    assert metrics["MAPE_percent"] == pytest.approx(25.0)
    assert metrics["model"] == "stub"


def test_evaluate_log_predictions_clamps_negative_predictions_to_zero():
    metrics = evaluate_log_predictions(
        "clamped", np.log1p([100.0, 200.0]), np.array([-3.0, -3.0])
    )

    # expm1(-3) is negative, so both predictions are clamped at 0 BDT
    assert metrics["MAE_BDT"] == pytest.approx(150.0)


def test_build_preprocessor_numeric_branch_imputes_then_scales():
    preprocessor = build_preprocessor(["dosage_form"], ["strength_num"])

    branches = _branches(preprocessor)
    numeric_branch = branches["num"]

    assert isinstance(numeric_branch, Pipeline)
    steps = numeric_branch.named_steps
    assert list(steps) == ["impute", "scale"]
    assert isinstance(steps["impute"], SimpleImputer)
    assert steps["impute"].strategy == "median"
    assert isinstance(steps["scale"], StandardScaler)


def test_the_imputer_sits_inside_the_pipeline_not_beside_it():
    """The median must be learned from the training rows only."""
    preprocessor = build_preprocessor(["dosage_form"], ["strength_num"])

    branches = _branches(preprocessor)
    numeric_branch = branches["num"]

    # the transformer itself is a Pipeline, so the imputer is fitted on the
    # training fold when the pipeline is fitted, never before
    assert isinstance(numeric_branch, Pipeline)
    assert "impute" in numeric_branch.named_steps
    assert not isinstance(numeric_branch, SimpleImputer)
    assert preprocessor.transformers[0][2] == ["strength_num"]


def test_build_preprocessor_categorical_branch_one_hot_encodes():
    preprocessor = build_preprocessor(["dosage_form"], ["strength_num"])

    branches = _branches(preprocessor)

    assert isinstance(branches["cat"], OneHotEncoder)
    assert preprocessor.transformers[1][2] == ["dosage_form"]


def test_preprocessor_fits_a_frame_with_missing_numeric_values(feature_frame):
    X, _y_price, _y_log, categorical, numeric = feature_frame
    X_missing = X.copy()
    X_missing["strength_num"] = X_missing["strength_num"].astype(float)
    X_missing.loc[0, "strength_num"] = np.nan
    X_missing["package_container_no_price_num"] = (
        X_missing["package_container_no_price_num"].astype(float)
    )
    X_missing.loc[1, "package_container_no_price_num"] = np.nan

    preprocessor = build_preprocessor(categorical, numeric)
    transformed = preprocessor.fit_transform(X_missing)
    matrix = transformed.toarray() if hasattr(transformed, "toarray") else np.asarray(transformed)

    assert not np.isnan(matrix).any()
    assert matrix.shape[0] == len(X_missing)


def test_the_imputer_uses_the_median_of_the_training_rows(feature_frame):
    X, _y_price, _y_log, categorical, numeric = feature_frame
    X_missing = X.copy()
    X_missing["strength_num"] = X_missing["strength_num"].astype(float)
    X_missing.loc[0, "strength_num"] = np.nan

    preprocessor = build_preprocessor(categorical, numeric)
    preprocessor.fit(X_missing)

    # the fitted copies live on transformers_, not on transformers
    fitted = {name: transformer for name, transformer, _columns in preprocessor.transformers_}
    imputer = fitted["num"].named_steps["impute"]
    position = list(numeric).index("strength_num")

    assert imputer.statistics_[position] == pytest.approx(
        float(np.nanmedian(X_missing["strength_num"].to_numpy()))
    )


def test_random_forest_pipeline_fits_when_numeric_values_are_missing(feature_frame):
    """Regression test: the raw matrix has NaN, the pipeline must not choke."""
    X, _y_price, y_log, categorical, numeric = feature_frame
    X_missing = X.copy()
    X_missing["strength_num"] = X_missing["strength_num"].astype(float)
    X_missing.loc[0, "strength_num"] = np.nan

    # a bare forest refuses NaN, which is exactly why the imputer is inside
    # the pipeline
    with pytest.raises(ValueError):
        RandomForestRegressor(n_estimators=5, random_state=0).fit(X_missing, y_log)

    pipeline = Pipeline(
        [
            ("prep", build_preprocessor(categorical, numeric)),
            ("model", RandomForestRegressor(n_estimators=5, random_state=0)),
        ]
    )
    pipeline.fit(X_missing, y_log)
    predictions = pipeline.predict(X_missing)

    assert len(predictions) == len(X_missing)
    assert not np.isnan(predictions).any()
