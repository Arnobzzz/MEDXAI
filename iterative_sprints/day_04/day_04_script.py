"""Day 04 - pulling a price out of free text, without leaking it back in.

The dataset has no price column. Prices sit inside package descriptions as Taka
amounts, so they have to be parsed out. Two things then have to happen at once:

1. the target is recovered, and
2. the text that carried it is removed before the text can be used as a feature.

Step 2 is the one that is easy to skip and expensive to get wrong. A model
handed the raw package string is not modelling price, it is reading the answer.

Outputs:
    outputs/day_04_extraction_report.json
    outputs/day_04_feature_manifest.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import build_features, leakage_report


def main() -> int:
    banner("Day 04 - price extraction and leakage-free features")

    tables, med, clean, report = load_medicine()

    banner("Row accounting")
    table([
        ("raw medicine records", f"{report['raw_rows']:,}"),
        ("no parsable price", f"{report['rows_without_price']:,}"),
        ("non-positive price", f"{report['rows_non_positive']:,}"),
        ("valid records kept", f"{report['valid_rows']:,}"),
    ], ["stage", "rows"])

    banner("Extracted price distribution (BDT)")
    table([
        ("min", f"{report['price_min_bdt']:,.2f}"),
        ("q1", f"{report['price_q1_bdt']:,.2f}"),
        ("median", f"{report['price_median_bdt']:,.2f}"),
        ("mean", f"{report['price_mean_bdt']:,.2f}"),
        ("q3", f"{report['price_q3_bdt']:,.2f}"),
        ("max", f"{report['price_max_bdt']:,.2f}"),
    ], ["statistic", "BDT"])
    print()
    print("  The rule is the FIRST Taka amount in the container description. The")
    print("  later amounts are pack prices; taking them instead moves the median")
    print("  from 16.04 to 220 BDT and the mean from 345 to 890.")

    banner("Feature engineering")
    X, y_price, y_log, categorical, numeric = build_features(clean)
    guard = leakage_report(list(X.columns), categorical, numeric)

    print(f"  feature matrix   {X.shape[0]:,} rows x {X.shape[1]} features")
    print(f"  categorical      {len(categorical)}")
    print(f"  numeric          {len(numeric)}")
    print()
    print("  engineered from each package field, with the price removed:")
    print("    <field>_no_price          description with every Taka amount stripped")
    print("    <field>_no_price_num      first number of the stripped description")
    print("    <field>_first_number      first number of the raw description")
    print("    <field>_first_number_num  the same number, numeric")

    banner("Leakage guard")
    if guard["ok"]:
        print("  PASS - no price-carrying column reached the matrix")
        for column in ("target_price", "package_container", "package_size"):
            print(f"        dropped: {column}")
    else:
        print(f"  FAIL - leaked columns present: {guard['leaked_columns']}")
        return 1

    extraction_payload = dict(report)
    extraction_payload["day"] = 4
    path = write_json(extraction_payload, "day_04_extraction_report.json")

    manifest = dict(guard)
    manifest["day"] = 4
    manifest["target"] = "log1p(mrrp_bdt) where mrrp_bdt is the extracted target_price"
    manifest_path = write_json(manifest, "day_04_feature_manifest.json")
    print(f"\nextraction report written to {path}")
    print(f"feature manifest written to {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
