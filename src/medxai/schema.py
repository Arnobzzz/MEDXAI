"""Canonical pack-level schema for Bangladesh medicine price data.

This module is the machine-readable form of the contract documented for humans
in ``docs/data.md``. Keeping the schema in code means the documentation and the
validation logic cannot drift apart.

One row represents one **pack**: a brand + strength + dosage form + pack size
sold by one manufacturer.

The schema module is deliberately tolerant on input and strict on output. It
accepts many source spellings for the same concept (a DGDA export and a
hand-collected survey will never agree on column names), but it resolves every
column to exactly one canonical field and reports the ones it could not.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

#: canonical field -> (dtype, required)
#:
#: ``product_id`` is **derived** by the build step from the natural key
#: (brand, generic, strength, dosage form, pack size, manufacturer), so a raw
#: source export is never required to carry it.
CANONICAL_FIELDS: dict = {
    "product_id": ("str", False),
    "brand_name": ("str", True),
    "generic_name": ("str", False),
    "strength": ("float", False),
    "strength_unit": ("cat", False),
    "dosage_form": ("cat", False),
    "pack_size": ("int", False),
    "manufacturer": ("str", False),
    "manufacturer_type": ("cat", False),
    "mrrp_bdt": ("float", True),
    "price_per_mg": ("float", False),
    "is_essential": ("bool", False),
    "source_id": ("str", False),
    "retrieved_at": ("date", False),
}

#: canonical field -> accepted source spellings, matched after normalisation
ALIASES: dict = {
    "product_id": ["product_id", "id", "uid", "sku", "row_id"],
    "brand_name": ["brand_name", "brand", "trade_name", "product_name", "product"],
    "generic_name": ["generic_name", "generic", "generics", "molecule", "salt", "chemical_name", "inn"],
    "strength": ["strength", "strengh", "dose", "dosage_strength", "strength_value", "potency"],
    "strength_unit": ["strength_unit", "unit", "unit_name"],
    "dosage_form": ["dosage_form", "form", "dosage", "presentation", "pharmaceutical_form"],
    "pack_size": ["pack_size", "pack", "package_size", "units", "qty", "quantity", "pack_qty"],
    "manufacturer": ["manufacturer", "mfr", "company", "company_name", "manufacturer_name"],
    "manufacturer_type": ["manufacturer_type", "mfr_type", "company_type", "manufacturer_category", "origin"],
    "mrrp_bdt": ["mrrp_bdt", "mrrp", "mrp", "mrp_bdt", "mrp_price", "price", "price_bdt",
                 "retail_price", "unit_price", "price_tk"],
    "price_per_mg": ["price_per_mg", "price_per_unit", "unit_cost"],
    "is_essential": ["is_essential", "essential", "eml", "in_eml", "is_eml", "on_eml"],
    "source_id": ["source_id", "source", "provenance", "dataset"],
    "retrieved_at": ["retrieved_at", "retrieved", "retrieval_date", "as_of", "updated_at", "timestamp"],
}


#: what each canonical field means, for humans
FIELD_DOCS: dict = {
    "product_id": "Stable hash of the natural key. Derived by the build step, never sourced.",
    "brand_name": "Brand as printed on the pack. A proxy for price tier, so excluded from the model.",
    "generic_name": "Normalised salt, lowercase and salt-first, so brands of one molecule merge.",
    "strength": "Amount of active ingredient per unit, in strength_unit.",
    "strength_unit": "mg, mL, IU or mcg. Without it, strength values are not comparable.",
    "dosage_form": "Tablet, capsule, syrup, injection, cream, drops. Strong price driver and an audit dimension.",
    "pack_size": "Units per pack. Dominates raw MRP, so it becomes a feature rather than a confound.",
    "manufacturer": "Company name, free text.",
    "manufacturer_type": "generic / branded / multinational / local. A key audit dimension.",
    "mrrp_bdt": "Maximum retail price in Bangladeshi taka. The target.",
    "price_per_mg": "mrrp_bdt / (strength * pack_size). Derived. Never a model input - that is leakage.",
    "is_essential": "On the national Essential Medicines List. Unknown stays unknown, never False.",
    "source_id": "Provenance for every row. Mandatory.",
    "retrieved_at": "When the row was observed. Price lists are revised, so history needs an archive.",
}

REQUIRED_FIELDS = [f for f, (_, req) in CANONICAL_FIELDS.items() if req]
OPTIONAL_FIELDS = [f for f, (_, req) in CANONICAL_FIELDS.items() if not req]


TRUE_WORDS = {"true", "yes", "y", "1"}
FALSE_WORDS = {"false", "no", "n", "0"}


def clean_text(value):
    """Trimmed string, or None for blanks. Never turns a missing value into an empty string."""
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    text = str(value).strip()
    return text if text else None


def to_bool(value):
    """Parse the usual truthy spellings; anything ambiguous becomes None, never False."""
    if isinstance(value, bool):
        return value
    text = clean_text(value)
    if text is None:
        return None
    low = text.lower()
    if low in TRUE_WORDS:
        return True
    if low in FALSE_WORDS:
        return False
    return None


def to_number(value):
    """Parse a number out of messy source text ('BDT 12.50', '1,200', '12 Tk')."""
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", "")
    text = "".join(ch for ch in text if ch.isdigit() or ch in ".-")
    if not text or text in {"-", ".", "-."}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def normalise(name: str) -> str:
    """Reduce a column name to a comparable token: lowercase, alphanumerics only."""
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def match_columns(columns, overrides=None) -> dict:
    """Map source column names onto canonical fields.

    Resolution order per canonical field: explicit override, exact normalised
    alias, then a token-level match. A source column is never claimed twice.
    """
    overrides = overrides or {}
    columns = list(columns)
    by_norm = {}
    for col in columns:
        by_norm.setdefault(normalise(col), col)

    mapping = {}
    claimed = set()

    for field_name in CANONICAL_FIELDS:
        found = None

        override = overrides.get(field_name)
        if override and override in columns:
            found = override
        else:
            for alias in ALIASES.get(field_name, []):
                hit = by_norm.get(alias)
                if hit is not None:
                    found = hit
                    break

        if found is None:
            tokens = set(ALIASES.get(field_name, []))
            for norm, actual in by_norm.items():
                if tokens & set(norm.split("_")):
                    found = actual
                    break

        if found is not None and found not in claimed:
            mapping[field_name] = found
            claimed.add(found)

    return mapping


def column_inventory(df) -> list:
    """Per-column facts: dtype, null rate, cardinality, a few sample values."""
    inventory = []
    for col in df.columns:
        series = df[col]
        non_null = int(series.notna().sum())
        total = int(len(series))
        samples = [str(v) for v in series.dropna().unique()[:3]]
        inventory.append({
            "column": col,
            "dtype": str(series.dtype),
            "non_null": non_null,
            "null_pct": round(100.0 * (total - non_null) / total, 2) if total else 0.0,
            "n_unique": int(series.nunique(dropna=True)),
            "samples": samples,
        })
    return inventory


def quality_flags(df, mapping) -> list:
    """Data-quality observations worth acting on before modelling."""
    flags = []
    total = len(df)

    if total == 0:
        return ["file contains no rows"]

    price_col = mapping.get("mrrp_bdt")
    if price_col:
        prices = df[price_col].map(to_number)
        unparsed = int((df[price_col].notna() & prices.isna()).sum())
        if unparsed:
            flags.append(f"{price_col}: {unparsed} non-numeric price value(s) that will not parse")
        non_positive = int((prices <= 0).sum())
        if non_positive:
            flags.append(f"{price_col}: {non_positive} non-positive price value(s)")
        if prices.notna().any():
            hi = prices.quantile(0.99)
            if hi and hi > 0:
                extreme = int((prices > hi).sum())
                if extreme:
                    flags.append(f"{price_col}: {extreme} value(s) above the 99th percentile ({hi:,.0f})")

    brand_col = mapping.get("brand_name")
    if brand_col:
        missing_brand = int(df[brand_col].isna().sum())
        if missing_brand:
            flags.append(f"{brand_col}: {missing_brand} row(s) without a brand name")

    key_cols = [mapping[f] for f in ("brand_name", "strength", "pack_size") if f in mapping]
    if len(key_cols) >= 2:
        dupes = int(df.duplicated(subset=key_cols).sum())
        if dupes:
            flags.append(f"{dupes} duplicate row(s) on ({', '.join(key_cols)})")

    if "strength" in mapping and "strength_unit" not in mapping:
        flags.append("strength present but no strength_unit column: strength values are not comparable")

    if "is_essential" not in mapping:
        flags.append("no is_essential column: EML membership cannot be used as an audit dimension")

    return flags


def load_table(path):
    """Read a tabular export into a DataFrame, tolerating common real-world quirks."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in {".csv", ".txt", ".tsv"}:
        sep = "\t" if suffix == ".tsv" else ","
        for encoding in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                try:
                    return pd.read_csv(path, sep=sep, encoding=encoding)
                except pd.errors.ParserError:
                    return pd.read_csv(path, encoding=encoding, engine="python")
            except UnicodeDecodeError:
                continue
        raise ValueError("could not decode the file as utf-8 or latin-1")

    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)

    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            for key in ("data", "rows", "records", "results", "items"):
                if isinstance(payload.get(key), list):
                    payload = payload[key]
                    break
        return pd.DataFrame(payload)

    if suffix in {".jsonl", ".ndjson"}:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        return pd.DataFrame(rows)

    raise ValueError(f"unsupported file type: {suffix or path.name}")


def conformance_report(path, df, overrides=None) -> dict:
    """Full conformance picture of a source table against the canonical schema."""
    path = Path(path)
    mapping = match_columns(df.columns, overrides)
    mapped_sources = set(mapping.values())
    missing_required = [f for f in REQUIRED_FIELDS if f not in mapping]
    missing_optional = [f for f in OPTIONAL_FIELDS if f not in mapping]

    return {
        "path": str(path),
        "format": path.suffix.lower().lstrip("."),
        "n_rows": int(len(df)),
        "n_columns": int(len(df.columns)),
        "mapping": mapping,
        "unmapped_columns": [c for c in df.columns if c not in mapped_sources],
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "inventory": column_inventory(df),
        "flags": quality_flags(df, mapping),
        "ok": not missing_required,
    }
