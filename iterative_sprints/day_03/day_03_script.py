"""Day 03 - ingestion and harmonisation.

Turns a messy source export into the canonical pack-level table: column names
resolved, types coerced, derived columns computed, provenance stamped on every
row. The row accounting matters as much as the result - a build that quietly
loses a third of the rows is not a build.

Outputs:
    outputs/day_03_build_report.json
    outputs/day_03_canonical_preview.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medxai import build, load_table, match_columns


def main() -> int:
    banner("Day 03 - ingestion and harmonisation")

    raw_files = sorted(RAW_DIR.glob("*.csv")) if RAW_DIR.exists() else []
    mapping = {}
    source_label = ""

    if raw_files:
        raw = raw_files[0]
        raw_df = load_table(raw)
        mapping = match_columns(raw_df.columns)
        canonical = build(raw_df, mapping, source_id=raw.stem)
        source_label = f"data/raw/{raw.name}"
        print(f"raw export      {source_label}  ({len(raw_df)} rows, {len(raw_df.columns)} columns)")
    else:
        canonical, source_label = canonical_frame()
        mapping = {name: name for name in canonical.columns}
        print(f"raw export      none attached - using {source_label}")
        print("                (the attached export will be picked up automatically)")

    banner("Column resolution")
    rows = [(field, source, "resolved") for field, source in mapping.items()]
    rows += [(field, "-", "DERIVED") for field in ("product_id", "price_per_mg", "source_id")
             if field not in mapping]
    table(rows, ["canonical field", "source column", "status"])

    banner("Row accounting")
    incomplete = canonical["brand_name"].isna() | canonical["mrrp_bdt"].isna()
    dropped = int(incomplete.sum())
    kept = canonical.loc[~incomplete]
    duplicates = int(kept.duplicated(subset=["product_id"]).sum())

    print(f"  rows built          {len(canonical)}")
    print(f"  dropped (no brand or no price)   {dropped}")
    print(f"  rows kept           {len(kept)}")
    print(f"  repeated product_id {duplicates}")
    print(f"  unique product_id   {kept['product_id'].nunique()}")

    ensure_dirs()
    preview = OUTPUT_DIR / "day_03_canonical_preview.csv"
    kept.head(10).to_csv(preview, index=False)

    payload = {
        "day": 3,
        "source": source_label,
        "mapping": mapping,
        "rows_built": int(len(canonical)),
        "rows_dropped": dropped,
        "rows_kept": int(len(kept)),
        "duplicate_product_ids": duplicates,
        "unique_product_ids": int(kept["product_id"].nunique()),
        "derived_columns": ["product_id", "price_per_mg", "source_id"],
        "seed": SEED,
    }
    path = write_json(payload, "day_03_build_report.json")
    print(f"\nbuild report written to {path}")
    print(f"preview written to {preview}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
