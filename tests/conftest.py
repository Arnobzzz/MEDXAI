"""Shared fixtures for the medprice_xai test suite.

Every fixture here is synthetic. The suite has to run in about a second:
no dataset download, no model training, no network. The only thing that
touches the real repository is the path check in test_io.py.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from medprice_xai.extraction import build_clean_table
from medprice_xai.features import build_features

#: the real Taka sign, exactly as it appears in the scraped medicine table
TAKA = "\u09f3"


def _find_repo_root(start: Path) -> Path:
    """Walk up from 'start' until the repository's pyproject.toml appears."""
    for candidate in start.parents:
        if (candidate / "pyproject.toml").is_file():
            return candidate
    raise RuntimeError(f"could not find pyproject.toml above {start}")


@pytest.fixture(scope="session")
def repo_root() -> Path:
    """The repository root, found by walking up from this file."""
    return _find_repo_root(Path(__file__).resolve())


@pytest.fixture
def medicine_table() -> pd.DataFrame:
    """A small stand-in for medicine.csv after column standardisation.

    The rows are deliberately mixed, the way the real export is:

    * rows whose price is written with the Taka sign, in the real formats
      "100 ml bottle: 397.00," and "Unit Price: 18.00,(30's pack: 540.00),";
    * one row whose amount is zero, which has to be dropped as non-positive;
    * rows with no parsable price at all -- an empty cell, and two rows that
      carry an amount without the Taka sign, so the extractor finds nothing.
    """
    rows = [
        # brand_id, brand_name, type, slug, dosage_form, generic, strength,
        # manufacturer, package_container, package_size
        (
            4077, "A-Cold", "allopathic", "a-cold-syrup-4-mg-5-ml", "Syrup",
            "Bromhexine Hydrochloride", "4 mg/5 ml", "ACME Laboratories Ltd.",
            f"100 ml bottle: {TAKA} 397.00,", None,
        ),
        (
            4006, "A-Cof", "allopathic", "a-cof-syrup-10-mg-30-mg-125-mg-5-ml", "Syrup",
            "Dextromethorphan + Pseudoephedrine + Triprolidine",
            "(10 mg+30 mg+1.25 mg)/5 ml", "ACME Laboratories Ltd.",
            f"100 ml bottle: {TAKA} 1,250.00,", None,
        ),
        (
            6174, "A-Clox", "allopathic", "a-clox-injection-500-mg-vial", "Injection",
            "Cloxacillin Sodium", "500 mg/vial", "ACME Laboratories Ltd.",
            f"500 mg vial: {TAKA} 28.43,(5's pack: {TAKA} 142.15),",
            f"(5's pack: {TAKA} 142.15)",
        ),
        (
            6171, "A-Clox", "allopathic", "a-clox-capsule-500-mg", "Capsule",
            "Cloxacillin Sodium", "500 mg", "ACME Laboratories Ltd.",
            f"Unit Price: {TAKA} 18.00,(30's pack: {TAKA} 540.00),",
            f"(30's pack: {TAKA} 540.00)",
        ),
        (
            14006, "A-Care", "allopathic", "a-care-tablet-500-mg", "Tablet",
            "Metformin Hydrochloride", "500 mg", "Square Pharmaceuticals Ltd.",
            f"10 tablet: {TAKA} 5.98,", "10 tablet",
        ),
        (
            5555, "A-Zero", "allopathic", "a-zero-syrup", "Syrup",
            "Dummy Compound", "100 mg", "ACME Laboratories Ltd.",
            f"100 ml bottle: {TAKA} 0.00,", "100 ml bottle",
        ),
        (
            6666, "A-Blank", "allopathic", "a-blank-syrup", "Syrup",
            "Dummy Compound", "100 mg", "ACME Laboratories Ltd.",
            None, None,
        ),
        (
            7777, "A-NoSign", "allopathic", "a-nosign-syrup", "Syrup",
            "Dummy Compound", "100 mg", "ACME Laboratories Ltd.",
            "100 ml bottle: 397.00", "100 ml bottle",
        ),
        (
            8888, "A-NoSignPack", "allopathic", "a-nosignpack-capsule", "Capsule",
            "Dummy Compound", "500 mg", "ACME Laboratories Ltd.",
            "Unit Price: 18.00,(30's pack: 540.00),", "30's pack",
        ),
        (
            9999, "A-Pack", "allopathic", "a-pack-tablet-20-mg", "Tablet",
            "Omeprazole", "20 mg", "Beximco Pharmaceuticals Ltd.",
            f"20 tablet: {TAKA} 240.00,", "20 tablet",
        ),
        (
            1010, "A-Small", "allopathic", "a-small-drop-500-mg", "Drop",
            "Dichlorophenol", "500 mg", "ACME Laboratories Ltd.",
            f"100 ml bottle: {TAKA} 100.00,", None,
        ),
        (
            1111, "A-Tiny", "allopathic", "a-tiny-drop-5-mg", "Drop",
            "Dummy Compound", "5 mg", "ACME Laboratories Ltd.",
            f"500 mg: {TAKA} 12.50,", "500 mg",
        ),
    ]
    columns = [
        "brand_id",
        "brand_name",
        "type",
        "slug",
        "dosage_form",
        "generic",
        "strength",
        "manufacturer",
        "package_container",
        "package_size",
    ]
    return pd.DataFrame(rows, columns=columns)


@pytest.fixture
def clean_table(medicine_table: pd.DataFrame) -> pd.DataFrame:
    """The build_clean_table output: the rows that carry a usable price."""
    frame, _report = build_clean_table(medicine_table)
    return frame


@pytest.fixture
def feature_frame(clean_table: pd.DataFrame):
    """The build_features output: (X, y_price, y_log, categorical, numeric)."""
    return build_features(clean_table)
