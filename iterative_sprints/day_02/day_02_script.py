"""Day 02 - acquiring and loading the source tables.

Six CSV tables, exported from the Bangladesh medicine index, each with its own
column spelling and its own encoding quirks. This day loads them all through one
reader so that every later stage sees the same normalised column names.

Outputs:
    outputs/day_02_dataset_load.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403


def main() -> int:
    banner("Day 02 - acquiring and loading the source tables")

    tables = load_tables(DATASET_DIR)
    if not tables:
        print("  no tables found - expected CSVs under data/bd_medicine_dataset/")
        return 1

    banner("Loaded tables")
    rows = []
    for name, frame in tables.items():
        rows.append((name, frame.shape[0], frame.shape[1], ", ".join(list(frame.columns)[:4])))
    table(rows, ["table", "rows", "cols", "first columns"])

    banner("Medicine table in full")
    med = tables["medicine"]
    for column in med.columns:
        print(f"  {column:<20} {str(med[column].dtype):<12} non-null {int(med[column].notna().sum()):>6}")

    banner("Where the price actually is")
    print("  There is no price column. The dataset has none, and that is the whole")
    print("  difficulty of day 04. Prices live inside the package descriptions as")
    print("  Taka amounts, for example:")
    samples = med["package_container"].dropna().astype(str)
    for value in samples.sample(4, random_state=42):
        print(f"    {value[:70]}")

    payload = {
        "day": 2,
        "source": "Bangladesh national medicine index (MedEx.com.bd), retail listing export",
        "collection_period": "2022-2023",
        "tables": {name: {"rows": int(f.shape[0]), "columns": int(f.shape[1]),
                             "column_names": list(f.columns)}
                   for name, f in tables.items()},
        "medicine_rows": int(len(med)),
    }
    path = write_json(payload, "day_02_dataset_load.json")
    print(f"\nload record written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
