"""Build the canonical pack-level table from a raw medicine-price export.

The build is deterministic and idempotent: same input, same output. Derived
columns are computed here, never pasted in by hand.
"""

from __future__ import annotations

import hashlib

import pandas as pd

from medxai.schema import CANONICAL_FIELDS, clean_text, to_bool, to_number

#: the natural key a product_id is derived from
NATURAL_KEY = ("brand_name", "generic_name", "strength", "dosage_form", "pack_size", "manufacturer")

def derive_product_id(row) -> str:
    """Stable id from the natural key, so the same pack keeps the same id."""
    parts = []
    for key in NATURAL_KEY:
        value = row.get(key)
        parts.append("" if value is None else str(value).strip().lower())
    digest = hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"p_{digest}"


def build(df: pd.DataFrame, mapping: dict, source_id: str = "unknown") -> pd.DataFrame:
    """Project a source table onto the canonical schema and derive the rest."""
    canonical = pd.DataFrame(index=df.index)

    for field_name, (kind, _) in CANONICAL_FIELDS.items():
        source = mapping.get(field_name)
        if source is None:
            canonical[field_name] = None
            continue
        if kind == "float" or kind == "int":
            canonical[field_name] = df[source].map(to_number)
        elif kind == "bool":
            canonical[field_name] = df[source].map(to_bool)
        else:
            canonical[field_name] = df[source].map(clean_text)

    canonical["source_id"] = source_id

    # product_id is derived, never taken from the source
    canonical["product_id"] = [derive_product_id(row) for _, row in canonical.iterrows()]

    # price_per_mg is only meaningful for mg-strength packs with a known pack size
    strength = pd.to_numeric(canonical["strength"], errors="coerce")
    pack = pd.to_numeric(canonical["pack_size"], errors="coerce")
    price = pd.to_numeric(canonical["mrrp_bdt"], errors="coerce")
    denominator = strength * pack
    per_mg = price.where((denominator > 0) & (canonical["strength_unit"] == "mg")) / denominator
    canonical["price_per_mg"] = per_mg.round(6)

    ordered = list(CANONICAL_FIELDS.keys())
    return canonical[ordered]
