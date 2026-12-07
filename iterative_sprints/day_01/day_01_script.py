"""Day 01 - the canonical contract.

Before a single price is predicted, the vocabulary is fixed: what a row is, what
each field means, and which columns are forbidden as model inputs. Get this
wrong and every later day inherits the error.

Outputs:
    outputs/day_01_canonical_manifest.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medxai import CANONICAL_FIELDS, FIELD_DOCS, OPTIONAL_FIELDS, REQUIRED_FIELDS


def main() -> int:
    banner("Day 01 - the canonical contract")

    print()
    print("A row is one PACK: a brand + strength + dosage form + pack size sold by")
    print("one manufacturer. Everything downstream depends on this being right.")
    print()

    rows = []
    for name, (dtype, required) in CANONICAL_FIELDS.items():
        rows.append((name, dtype, "required" if required else "optional", FIELD_DOCS.get(name, "")))
    table(rows, ["field", "dtype", "status", "meaning"])

    banner("Columns forbidden as model inputs")
    for name, reason in sorted(EXCLUDED_WITH_REASON.items()):
        print(f"  {name:<16} {reason}")
    print()
    print("  price_per_mg is the important one: it is derived from the target, so")
    print("  feeding it to a model would let the model read the answer.")

    payload = {
        "day": 1,
        "row_unit": "one pack: brand + strength + dosage form + pack size + manufacturer",
        "canonical_fields": {
            name: {"dtype": dtype, "required": required, "meaning": FIELD_DOCS.get(name, "")}
            for name, (dtype, required) in CANONICAL_FIELDS.items()
        },
        "required_fields": REQUIRED_FIELDS,
        "optional_fields": OPTIONAL_FIELDS,
        "excluded_from_model": EXCLUDED_WITH_REASON,
        "seed": SEED,
    }
    path = write_json(payload, "day_01_canonical_manifest.json")
    print(f"\ncanonical manifest written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
