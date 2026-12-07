"""Price-agnostic feature engineering and the leakage guard."""

from __future__ import annotations

import pandas as pd
import pytest

from medprice_xai.features import LEAKAGE_COLUMNS, build_features, leakage_report

TAKA = "\u09f3"

#: the four features derived for each package column
PACKAGE_FEATURE_SUFFIXES = ("no_price", "no_price_num", "first_number", "first_number_num")


def test_engineered_feature_names_exist(feature_frame):
    X, _y_price, _y_log, _categorical, _numeric = feature_frame

    expected = {
        f"{column}_{suffix}"
        for column in ("package_container", "package_size")
        for suffix in PACKAGE_FEATURE_SUFFIXES
    }
    expected.add("strength_num")

    assert expected <= set(X.columns)


def test_leakage_report_is_ok_for_the_built_matrix(feature_frame):
    X, _y_price, _y_log, categorical, numeric = feature_frame

    report = leakage_report(X.columns.tolist(), categorical, numeric)

    assert report["ok"] is True
    assert report["leaked_columns"] == []
    assert report["n_features"] == len(X.columns)
    assert report["features"] == X.columns.tolist()


def test_leakage_report_flags_the_price_carrying_columns():
    columns = ["brand_id", "target_price", "package_container", "package_size", "strength_num"]

    report = leakage_report(columns, ["brand_id"], ["strength_num"])

    assert report["ok"] is False
    assert report["leaked_columns"] == ["package_container", "package_size", "target_price"]
    assert set(report["leaked_columns"]) <= set(LEAKAGE_COLUMNS)


def test_feature_matrix_carries_no_leakage_column(feature_frame):
    X, _y_price, _y_log, _categorical, _numeric = feature_frame

    assert "target_price" not in X.columns
    assert "package_container" not in X.columns
    assert "package_size" not in X.columns
    assert not set(LEAKAGE_COLUMNS) & set(X.columns)


def test_categorical_and_numeric_partition_the_columns(feature_frame):
    X, _y_price, _y_log, categorical, numeric = feature_frame

    assert set(categorical).isdisjoint(numeric)
    assert sorted(categorical + numeric) == sorted(X.columns)
    assert len(categorical) + len(numeric) == len(X.columns)
    assert all(column in X.columns for column in categorical)
    assert all(column in X.columns for column in numeric)


def test_no_price_feature_text_carries_no_taka_sign(feature_frame):
    X, _y_price, _y_log, _categorical, _numeric = feature_frame

    for column in ("package_container_no_price", "package_size_no_price"):
        assert TAKA not in set(X[column].astype(str))
        assert X[column].astype(str).str.contains("BDT").sum() == 0


def test_first_number_features_read_the_quantity_not_the_price(feature_frame):
    X, y_price, _y_log, _categorical, _numeric = feature_frame

    # row 0 is "100 ml bottle: 397.00": the first number is the volume
    assert X["package_container_first_number_num"].iloc[0] == pytest.approx(100.0)
    assert X["package_container_first_number"].iloc[0] == "100.0"
    assert y_price.iloc[0] == pytest.approx(397.0)
    # the numeric twin of the same number
    assert X["package_container_no_price_num"].iloc[0] == pytest.approx(100.0)


def test_strength_num_is_extracted_from_the_strength_text(feature_frame):
    X, _y_price, _y_log, _categorical, _numeric = feature_frame

    assert "strength_num" in X.columns
    assert X["strength_num"].notna().all()
    assert X["strength_num"].iloc[0] == pytest.approx(4.0)


def test_build_features_returns_the_log_target(feature_frame):
    _X, y_price, y_log, _categorical, _numeric = feature_frame

    import numpy as np

    assert len(y_price) == len(y_log)
    assert np.allclose(y_log.to_numpy(), np.log1p(y_price.to_numpy()))
