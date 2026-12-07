"""Reading the source tables without breaking on them.

The exported CSVs carry spaces, mixed case and non-ASCII characters. Every
reader here normalises the same way, so a column called ``Package Size`` and
one called ``package_size`` are the same column to every later stage.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Lowercase column names and collapse every non-alphanumeric run to ``_``."""
    df = df.copy()
    df.columns = [
        re.sub(r"[^0-9a-zA-Z]+", "_", str(c).strip().lower()).strip("_")
        for c in df.columns
    ]
    return df


def read_csv_safely(path: str | Path) -> pd.DataFrame:
    """Read a CSV, falling back through encodings, and standardise the columns."""
    try:
        df = pd.read_csv(path, encoding="utf-8", encoding_errors="ignore")
    except TypeError:
        df = pd.read_csv(path, encoding="utf-8")
    except Exception:  # noqa: BLE001 - fall back to a lossy but readable encoding
        df = pd.read_csv(path, encoding="latin1")
    return standardize_columns(df)


def load_tables(root: str | Path) -> dict:
    """Load every CSV under ``root`` into a dict keyed by its file stem."""
    root = Path(root)
    tables = {}
    for csv_path in sorted(root.rglob("*.csv")):
        name = csv_path.stem.lower().replace(" ", "_").replace("-", "_")
        tables[name] = read_csv_safely(csv_path)
    return tables


def find_col(df: pd.DataFrame, include_any=None, include_all=None, exclude_any=None):
    """First column matching the keyword rules, or ``None``.

    Used to locate the price column when a source names it in an unexpected
    way, rather than hard-coding one spelling that only fits one export.
    """
    include_any = include_any or []
    include_all = include_all or []
    exclude_any = exclude_any or []

    for column in df.columns:
        text = column.lower()
        if include_any and not any(k.lower() in text for k in include_any):
            continue
        if include_all and not all(k.lower() in text for k in include_all):
            continue
        if exclude_any and any(k.lower() in text for k in exclude_any):
            continue
        return column
    return None


def extract_first_number(series: pd.Series) -> pd.Series:
    """First number appearing in each string, with thousands separators removed."""
    return pd.to_numeric(
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.extract(r"([-+]?\d*\.?\d+)", expand=False),
        errors="coerce",
    )


def clean_text_value(value):
    """Trimmed text, with blanks and null markers collapsed to ``Unknown``."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "Unknown"
    text = str(value).strip()
    if text == "" or text.lower() in {"nan", "none", "null"}:
        return "Unknown"
    return text
