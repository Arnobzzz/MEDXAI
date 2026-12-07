"""Tests for the canonical schema resolution and conformance reporting."""

import pandas as pd

from medxai import (
    CANONICAL_FIELDS,
    OPTIONAL_FIELDS,
    REQUIRED_FIELDS,
    conformance_report,
    match_columns,
    normalise,
)


def test_normalise_is_case_and_punctuation_insensitive():
    assert normalise("MRP (Tk)") == "mrp_tk"
    assert normalise("  Brand Name  ") == "brand_name"
    assert normalise("pack-size") == "pack_size"


def test_required_and_optional_partition_the_schema():
    assert set(REQUIRED_FIELDS) | set(OPTIONAL_FIELDS) == set(CANONICAL_FIELDS)
    assert not set(REQUIRED_FIELDS) & set(OPTIONAL_FIELDS)


def test_match_columns_resolves_common_source_spellings():
    df = pd.DataFrame({
        "Brand Name": ["Napa Extra"],
        "Generic Name": ["Paracetamol"],
        "MRP (Tk)": [2.5],
        "Pack Size": [500],
    })
    mapping = match_columns(df.columns)
    assert mapping["brand_name"] == "Brand Name"
    assert mapping["generic_name"] == "Generic Name"
    assert mapping["mrrp_bdt"] == "MRP (Tk)"
    assert mapping["pack_size"] == "Pack Size"


def test_match_columns_never_claims_one_column_twice():
    df = pd.DataFrame({"price": [1.0], "mrrp": [2.0]})
    mapping = match_columns(df.columns)
    assert len(set(mapping.values())) == len(mapping)


def test_overrides_take_priority():
    df = pd.DataFrame({"a": [1], "b": [2]})
    mapping = match_columns(df.columns, {"brand_name": "b"})
    assert mapping["brand_name"] == "b"


def test_conformance_report_flags_missing_required_fields():
    df = pd.DataFrame({"unrelated": [1, 2]})
    report = conformance_report("x.csv", df)
    assert report["ok"] is False
    assert "mrrp_bdt" in report["missing_required"]
    assert "brand_name" in report["missing_required"]


def test_conformance_report_flags_unparseable_and_non_positive_prices():
    df = pd.DataFrame({"brand_name": ["A", "B", "C"], "mrrp_bdt": ["10", "free", "-5"]})
    report = conformance_report("x.csv", df)
    joined = " ".join(report["flags"])
    assert "non-numeric" in joined
    assert "non-positive" in joined


def test_conformance_report_succeeds_when_required_fields_resolve():
    df = pd.DataFrame({"brand_name": ["A", "B"], "mrrp_bdt": [10.0, 20.0]})
    report = conformance_report("x.csv", df)
    assert report["ok"] is True
    assert report["missing_required"] == []
