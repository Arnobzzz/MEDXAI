#!/usr/bin/env python3
"""Generate the synthetic fixture used by the sprint scripts and CI.

This is **not market data**. It is a deterministic, synthetic table that
resembles the canonical pack-level schema so that every sprint script has
something runnable to work against before the real export arrives, and so CI
has something to assert on.

The real dataset replaces it the moment `data/processed/products.csv` exists.

Usage:
    python scripts/make_fixture.py [--rows 400] [--out tests/fixtures/sample_products.csv]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from medxai import build, match_columns  # noqa: E402

SEED = 20261207

GENERICS = [
    ("Paracetamol", "Analgesic", [250, 500, 650]),
    ("Omeprazole", "Antacid", [10, 20, 40]),
    ("Cetirizine", "Antihistamine", [5, 10]),
    ("Metformin", "Antidiabetic", [500, 850, 1000]),
    ("Amlodipine", "Antihypertensive", [5, 10]),
    ("Amoxicillin", "Antibiotic", [250, 500]),
    ("Azithromycin", "Antibiotic", [250, 500]),
    ("Albendazole", "Anthelmintic", [200, 400]),
    ("Loratadine", "Antihistamine", [10]),
    ("Pantoprazole", "Antacid", [20, 40]),
]

FORMS = ["Tablet", "Capsule", "Suspension", "Injection", "Syrup"]
MANUFACTURERS = [
    ("Square Pharmaceuticals Ltd.", "Local"),
    ("Opsonin Pharma Ltd.", "Local"),
    ("Beacon Pharmaceuticals Ltd.", "Local"),
    ("Incepta Pharmaceuticals Ltd.", "Local"),
    ("Beximco Pharmaceuticals Ltd.", "Local"),
    ("Hetero Pharma Limited", "Multinational"),
    ("Eisai Pharma Limited", "Multinational"),
]
BRANDS = ["Napa", "Seclo", "Fexo", "Amoclan", "Monas", "Zosyn", "Nexol", "Losec", "Tylol", "Pan"]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", type=int, default=400)
    parser.add_argument("--out", default="tests/fixtures/sample_products.csv")
    args = parser.parse_args(argv)

    rng = np.random.default_rng(SEED)
    rows = []

    for _ in range(args.rows):
        generic, _class, strengths = GENERICS[rng.integers(len(GENERICS))]
        brand = BRANDS[rng.integers(len(BRANDS))]
        manufacturer, mfr_type = MANUFACTURERS[rng.integers(len(MANUFACTURERS))]
        form = FORMS[rng.integers(len(FORMS))]
        strength = float(strengths[rng.integers(len(strengths))])
        pack_size = int(rng.choice([10, 14, 20, 30, 100]))

        # price tracks a generic baseline, modulated by form, pack size, and mfr type
        base = 0.8 + strength * 0.004
        if form in {"Suspension", "Syrup"}:
            base *= 1.8
        if form == "Injection":
            base *= 2.6
        base *= 1.0 + 0.06 * (pack_size / 10)
        if mfr_type == "Multinational":
            base *= 1.45
        price = round(float(base + rng.gamma(2.0, 0.25)), 2)

        rows.append({
            "brand_name": f"{brand} {int(strength)}",
            "generic_name": generic,
            "strength": strength,
            "strength_unit": "mg",
            "dosage_form": form,
            "pack_size": pack_size,
            "manufacturer": manufacturer,
            "manufacturer_type": mfr_type,
            "mrrp_bdt": price,
            "is_essential": bool(rng.random() < 0.42),
        })

    source = pd.DataFrame(rows)
    mapping = match_columns(source.columns)
    canonical = build(source, mapping, source_id="synthetic-fixture")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canonical.to_csv(out_path, index=False)
    print(f"wrote {out_path}  ({len(canonical)} rows, {len(canonical.columns)} columns)")
    print("this fixture is SYNTHETIC, not market data")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
