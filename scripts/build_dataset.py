#!/usr/bin/env python3
"""Build the canonical pack-level table from a raw medicine-price export.

Usage:
    python scripts/build_dataset.py --raw PATH --out PATH [--map overrides.json]
                                     [--source-id ID] [--keep-unmapped]

The build is deterministic and idempotent: same input, same output. Derived
columns are computed here, never pasted in by hand.

Exit codes:
    0   the canonical table was written
    1   the source could not be read or mapped
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from medxai import load_table, match_columns  # noqa: E402
from medxai.build import build  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw", required=True, help="raw source export")
    parser.add_argument("--out", required=True, help="path for the canonical CSV")
    parser.add_argument("--map", dest="overrides", help="JSON file of {canonical_field: source_column}")
    parser.add_argument("--source-id", default="unknown", help="provenance id recorded on every row")
    parser.add_argument("--keep-unmapped", action="store_true",
                        help="retain source columns with no canonical target")
    parser.add_argument("--drop-duplicates", action="store_true",
                        help="drop repeated product_id rows, keeping the first occurrence")
    args = parser.parse_args(argv)

    raw_path = Path(args.raw)
    if not raw_path.exists():
        print(f"error: no such file: {raw_path}", file=sys.stderr)
        return 1

    overrides = {}
    if args.overrides:
        overrides = json.loads(Path(args.overrides).read_text(encoding="utf-8"))

    try:
        df = load_table(raw_path)
    except Exception as exc:  # noqa: BLE001
        print(f"error: could not read {raw_path}: {exc}", file=sys.stderr)
        return 1

    mapping = match_columns(df.columns, overrides)
    for required in ("brand_name", "mrrp_bdt"):
        if required not in mapping:
            print(f"error: required source column for {required} could not be resolved", file=sys.stderr)
            resolved = ", ".join(f"{k} <- {v}" for k, v in mapping.items()) or "none"
            print(f"       resolved so far: {resolved}", file=sys.stderr)
            return 1

    before = len(df)
    canonical = build(df, mapping, args.source_id)
    incomplete = canonical["brand_name"].isna() | canonical["mrrp_bdt"].isna()
    dropped = int(incomplete.sum())
    canonical = canonical.loc[~incomplete]

    duplicate_mask = canonical.duplicated(subset=["product_id"], keep="first")
    duplicates = int(duplicate_mask.sum())
    if args.drop_duplicates:
        canonical = canonical.loc[~duplicate_mask]

    if args.keep_unmapped:
        extra = [c for c in df.columns if c not in set(mapping.values())]
        for col in extra:
            canonical[col] = df[col].values

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canonical.to_csv(out_path, index=False)

    print(f"source      {raw_path}  ({before} rows, {len(df.columns)} columns)")
    print(f"canonical   {out_path}  ({len(canonical)} rows, {len(canonical.columns)} columns)")
    print(f"dropped     {dropped} row(s) without brand_name or mrrp_bdt")
    print(f"unique ids  {canonical['product_id'].nunique()} distinct product_id")
    print(f"duplicates  {duplicates} repeated product_id row(s)"
          + (" (removed)" if args.drop_duplicates else " (kept)"))
    print("mapping:")
    for field_name, source in mapping.items():
        print(f"  {field_name:<20} <- {source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
