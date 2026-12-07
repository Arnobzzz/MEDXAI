"""The readers and the small text helpers in medprice_xai.io."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from medprice_xai.io import (
    clean_text_value,
    extract_first_number,
    find_col,
    load_tables,
    read_csv_safely,
    standardize_columns,
)

#: the six files the real dataset directory is expected to hold
EXPECTED_DATASET_CSV = (
    "medicine.csv",
    "generic.csv",
    "manufacturer.csv",
    "indication.csv",
    "drug class.csv",
    "dosage form.csv",
)


def _repo_root_from_here():
    for candidate in Path(__file__).resolve().parents:
        if (candidate / "pyproject.toml").is_file():
            return candidate
    return None


_ROOT = _repo_root_from_here()
_DATASET_DIR = None if _ROOT is None else _ROOT / "data" / "bd_medicine_dataset"


def test_standardize_columns_collapses_spaces_case_and_punctuation():
    frame = pd.DataFrame(columns=["Package Size", "MRP (BDT)", "Brand ID", "  Dosage Form  "])

    standardised = standardize_columns(frame)

    assert list(standardised.columns) == [
        "package_size",
        "mrp_bdt",
        "brand_id",
        "dosage_form",
    ]


def test_standardize_columns_leaves_the_frame_otherwise_untouched():
    frame = pd.DataFrame({"Package Size": ["10 tablet"], "MRP (BDT)": [12.5]})

    standardised = standardize_columns(frame)

    assert standardised["package_size"].tolist() == ["10 tablet"]
    assert standardised["mrp_bdt"].tolist() == [12.5]
    assert list(frame.columns) == ["Package Size", "MRP (BDT)"]


def test_read_csv_safely_standardises_the_header(tmp_path):
    path = tmp_path / "medicine.csv"
    pd.DataFrame(
        {
            "Brand ID": [1, 2],
            "Brand Name": ["A-Cold", "A-Cof"],
            "Package Size": ["10 tablet", "500 mg"],
        }
    ).to_csv(path, index=False)

    frame = read_csv_safely(path)

    assert list(frame.columns) == ["brand_id", "brand_name", "package_size"]
    assert len(frame) == 2


def test_load_tables_keys_by_file_stem_with_spaces_replaced(tmp_path):
    pd.DataFrame({"a": [1]}).to_csv(tmp_path / "Drug Class.csv", index=False)
    pd.DataFrame({"b": [2]}).to_csv(tmp_path / "Price List.csv", index=False)
    pd.DataFrame({"c": [3]}).to_csv(tmp_path / "price-list-2.csv", index=False)

    tables = load_tables(tmp_path)

    assert set(tables) == {"drug_class", "price_list", "price_list_2"}
    assert list(tables["drug_class"].columns) == ["a"]
    assert len(tables["price_list"]) == 1


def test_find_col_matches_include_any():
    frame = pd.DataFrame(columns=["brand_id", "package_container", "package_size"])

    assert find_col(frame, include_any=["package"]) == "package_container"


def test_find_col_matches_include_all():
    frame = pd.DataFrame(columns=["brand_id", "package_container", "package_size"])

    assert find_col(frame, include_all=["package", "size"]) == "package_size"


def test_find_col_honours_exclude_any():
    frame = pd.DataFrame(columns=["brand_id", "package_container", "package_size"])

    found = find_col(frame, include_any=["package"], exclude_any=["container"])

    assert found == "package_size"


def test_find_col_returns_none_when_nothing_matches():
    frame = pd.DataFrame(columns=["brand_id", "package_container"])

    assert find_col(frame, include_any=["absent"]) is None
    assert find_col(frame, include_any=["package"], exclude_any=["package"]) is None


def test_extract_first_number_strips_thousands_separators():
    series = pd.Series(["1,250.00 BDT", "500 mg", "BDT 42.75"])

    numbers = extract_first_number(series)

    assert numbers.tolist() == [1250.0, 500.0, 42.75]


def test_extract_first_number_returns_nan_for_text_without_a_number():
    numbers = extract_first_number(pd.Series(["no number here", "unit price only", ""]))

    assert numbers.isna().all()


def test_clean_text_value_maps_null_markers_to_unknown():
    assert clean_text_value(None) == "Unknown"
    assert clean_text_value(float("nan")) == "Unknown"
    assert clean_text_value("") == "Unknown"
    assert clean_text_value("   ") == "Unknown"
    assert clean_text_value("nan") == "Unknown"
    assert clean_text_value("None") == "Unknown"
    assert clean_text_value("null") == "Unknown"


def test_clean_text_value_trims_whitespace_and_keeps_real_values():
    assert clean_text_value("  Syrup  ") == "Syrup"
    assert clean_text_value("Tablet") == "Tablet"
    assert clean_text_value(5) == "5"


@pytest.mark.skipif(
    _DATASET_DIR is None or not _DATASET_DIR.is_dir(),
    reason="the scraped dataset directory is not present in this checkout",
)
def test_dataset_directory_holds_the_six_expected_csv_files(repo_root):
    dataset_dir = repo_root / "data" / "bd_medicine_dataset"

    assert dataset_dir.is_dir()
    present = {p.name for p in dataset_dir.glob("*.csv")}

    assert set(EXPECTED_DATASET_CSV) <= present
