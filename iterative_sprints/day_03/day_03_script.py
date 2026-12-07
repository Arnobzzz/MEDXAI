"""Day 03 - what the dataset is made of.

Table I of the paper: the composition of the corpus. It is worth stating plainly,
because a model trained on 21,714 records spread over 232 manufacturers and
1,661 generics is a very different proposition from one trained on a tidy
few thousand rows, and the results have to be read against that.

Outputs:
    outputs/day_03_dataset_summary.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403


def main() -> int:
    banner("Day 03 - dataset composition")

    tables, med, clean, report = load_medicine()

    composition = {
        "medicine_records": int(len(med)),
        "valid_price_records": int(report["valid_rows"]),
        "unique_manufacturers": int(med["manufacturer"].nunique()),
        "unique_generics": int(med["generic"].nunique()),
        "unique_dosage_forms": int(med["dosage_form"].nunique()),
        "indications_table_rows": int(len(tables["indication"])),
        "drug_class_table_rows": int(len(tables["drug_class"])),
        "dosage_form_table_rows": int(len(tables["dosage_form"])),
        "price_min": report["price_min_bdt"],
        "price_q1": report["price_q1_bdt"],
        "price_median": report["price_median_bdt"],
        "price_mean": report["price_mean_bdt"],
        "price_q3": report["price_q3_bdt"],
        "price_max": report["price_max_bdt"],
    }

    banner("Table I - dataset description")
    table([(k, f"{v:,.2f}" if isinstance(v, float) else v) for k, v in composition.items()],
          ["measure", "value"])

    banner("Category breadth")
    for column, label in (("manufacturer", "manufacturers"), ("generic", "generics"),
                           ("dosage_form", "dosage forms"), ("type", "medicine types")):
        if column in med.columns:
            counts = med[column].value_counts()
            print(f"  {label:<16} {counts.size:>6} distinct   top: {counts.index[0]} ({counts.iloc[0]})")

    frame = pd.DataFrame([composition])
    path = write_csv(frame, "day_03_dataset_summary.csv")
    print(f"\ncomposition written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
