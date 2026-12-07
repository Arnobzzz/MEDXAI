"""Restore the assets that the GitHub connector cannot store as raw bytes.

The connector used to publish this repository writes file content as the text
it is given, and it caps a request at roughly half a megabyte. So:

* a PNG or a PDF is committed with a ``.b64`` suffix holding its base64 payload;
* a large CSV is committed as numbered chunks, ``<name>.csv.part-01`` and so on,
  each holding a slice of the original rows.

This script turns both back into the originals.

Run it once after cloning:

    python3 scripts/decode_binary_assets.py

It is idempotent: a file that has already been restored is left alone, and the
``.b64`` and ``.part-NN`` sources are kept so the operation can be repeated.
"""

from __future__ import annotations

import base64
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]

#: the paper PDF, carried under paper/
TARGETS = [
    "paper/4149_paper.pdf",
    "iterative_sprints/day_01/figures/Fig_1_Proposed_Framework.png",
    "iterative_sprints/day_03/figures/Fig_2_Dataset_Composition.png",
    "iterative_sprints/day_05/figures/Fig_3_Price_Distribution.png",
    "iterative_sprints/day_05/figures/Fig_4_Top_Manufacturers.png",
    "iterative_sprints/day_06/figures/Fig_5_Model_Comparison.png",
    "iterative_sprints/day_06/figures/Fig_7_Actual_vs_Predicted.png",
    "iterative_sprints/day_07/figures/Fig_9_Category_Classification.png",
    "iterative_sprints/day_09/figures/Fig_6_SHAP_Feature_Importance.png",
    "iterative_sprints/day_09/figures/Fig_8_Conformal_Intervals.png",
    "iterative_sprints/day_09/figures/Fig_10_Conformal_Coverage.png",
]


#: large CSVs, committed as numbered row chunks
CHUNKED = [
    "data/bd_medicine_dataset/medicine.csv",
    "data/bd_medicine_dataset/generic.csv",
]


def decode(rel: str) -> bool:
    """Restore one binary asset from its base64 source(s)."""
    target = REPO_ROOT / rel
    if target.exists():
        print(f"  already present: {rel}")
        return True

    parts = sorted(REPO_ROOT.glob(rel + ".part-*.b64"))
    if parts:
        body = b"".join(base64.b64decode(part.read_text(encoding="utf-8").strip())
                        for part in parts)
        source = f"{len(parts)} part(s)"
    else:
        source_path = REPO_ROOT / (rel + ".b64")
        if not source_path.exists():
            print(f"  missing source: {source_path.relative_to(REPO_ROOT)}")
            return False
        body = base64.b64decode(source_path.read_text(encoding="utf-8").strip())
        source = "1 sidecar"

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    print(f"  decoded {rel} from {source} ({target.stat().st_size:,} bytes)")
    return True


def restore_chunks(rel: str) -> bool:
    """Rebuild a large CSV from its numbered parts."""
    target = REPO_ROOT / rel
    parts = sorted(REPO_ROOT.glob(rel + ".part-*"))
    if not parts:
        print(f"  no chunks found for {rel}")
        return False
    if target.exists():
        print(f"  already present: {rel}")
        return True
    body = b"".join(part.read_bytes() for part in parts)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    print(f"  restored {rel} from {len(parts)} part(s) ({len(body):,} bytes)")
    return True


def main() -> int:
    print("Restoring binary assets from their base64 sources")
    failures = [rel for rel in TARGETS if not decode(rel)]
    for rel in CHUNKED:
        if not restore_chunks(rel):
            failures.append(rel)
    if failures:
        print(f"\n{len(failures)} asset(s) could not be restored: {', '.join(failures)}")
        return 1
    print(f"\nAll {len(TARGETS) + len(CHUNKED)} assets restored.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
