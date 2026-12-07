"""Prepare the binary assets for the connector that publishes this repository.

The GitHub connector used here writes file content as the text it is given and
caps a request at roughly half a megabyte, so a PNG or a PDF cannot be sent as
raw bytes. Two encodings are used, chosen by size:

* a file under the cap becomes a single base64 sidecar - `Fig_1.png.b64`;
* a file over the cap is cut into byte chunks first, and each chunk becomes its
  own sidecar - `4149_paper.pdf.part-01.b64`, `4149_paper.pdf.part-02.b64`.

`scripts/decode_binary_assets.py` reverses the operation after a clone.

    python3 scripts/encode_binary_assets.py

The sidecars are generated artefacts and are not committed; only the publish
step consumes them.
"""

from __future__ import annotations

import base64
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]

#: the largest raw byte range that fits in one request once base64-encoded
MAX_RAW_CHUNK = 300_000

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


def encode(rel: str) -> bool:
    source = REPO_ROOT / rel
    if not source.exists():
        print(f"  missing: {rel}")
        return False

    for stale in REPO_ROOT.glob(rel + ".part-*.b64"):
        stale.unlink()
    plain = REPO_ROOT / (rel + ".b64")
    if plain.exists():
        plain.unlink()

    raw = source.read_bytes()
    if len(raw) <= MAX_RAW_CHUNK:
        (REPO_ROOT / (rel + ".b64")).write_text(
            base64.b64encode(raw).decode(), encoding="utf-8")
        print(f"  encoded {rel} -> {pathlib.Path(rel).name}.b64")
        return True

    parts = [raw[i:i + MAX_RAW_CHUNK]
             for i in range(0, len(raw), MAX_RAW_CHUNK)]
    for index, part in enumerate(parts, start=1):
        (REPO_ROOT / f"{rel}.part-{index:02d}.b64").write_text(
            base64.b64encode(part).decode(), encoding="utf-8")
    print(f"  encoded {rel} -> {len(parts)} part(s)")
    return True


def main() -> int:
    print("Encoding the binary assets for publication")
    failures = [rel for rel in TARGETS if not encode(rel)]
    if failures:
        print(f"\n{len(failures)} asset(s) missing: {', '.join(failures)}")
        return 1
    print(f"\nAll {len(TARGETS)} binary assets encoded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
