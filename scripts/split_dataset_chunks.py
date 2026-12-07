"""Split the two largest source tables into row chunks.

The connector used to publish this repository caps a request at roughly half a
megabyte, and `medicine.csv` (3.8 MB) and `generic.csv` (8.5 MB) are far larger
than that. They are therefore committed as numbered chunks - `medicine.csv.part-01`,
`medicine.csv.part-02`, and so on - each holding a slice of the original rows.
The header row appears in the first chunk only, so concatenating the chunks in
order reproduces the original file byte for byte.

The split is done on **bytes**, not on decoded text. Both source tables use CRLF
line endings, and reading them in text mode would silently rewrite every
`\r\n` as `\n` - a different file, one byte shorter per row.

This script performs that split. `scripts/decode_binary_assets.py` reverses it.

    python3 scripts/split_dataset_chunks.py
"""

from __future__ import annotations

import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data" / "bd_medicine_dataset"

#: target size per chunk, comfortably under the connector's request cap
CHUNK_BYTES = 450_000

SOURCES = ["medicine.csv", "generic.csv"]


def split(name: str) -> int:
    source = DATA_DIR / name
    if not source.exists():
        print(f"  missing source: {source}")
        return 0
    for stale in DATA_DIR.glob(name + ".part-*"):
        stale.unlink()

    raw = source.read_bytes()
    # keep the line terminator with each line, so CRLF survives untouched
    blocks = raw.splitlines(keepends=True)
    assert b"".join(blocks) == raw, f"{name}: line split is not lossless"
    header, body = blocks[0], blocks[1:]

    chunks: list[list[bytes]] = []
    current: list[bytes] = []
    size = 0
    for block in body:
        current.append(block)
        size += len(block)
        if size >= CHUNK_BYTES:
            chunks.append(current)
            current, size = [], 0
    if current:
        chunks.append(current)

    for index, chunk in enumerate(chunks, start=1):
        path = DATA_DIR / f"{name}.part-{index:02d}"
        content = (header if index == 1 else b"") + b"".join(chunk)
        path.write_bytes(content)

    # the join must reproduce the original exactly
    joined = b"".join((DATA_DIR / f"{name}.part-{i:02d}").read_bytes()
                       for i in range(1, len(chunks) + 1))
    ok = joined == raw
    print(f"  {name}: {len(chunks)} part(s), {len(raw):,} bytes, round-trip exact={ok}")
    if not ok:
        raise SystemExit(f"  chunk round-trip is not byte-exact for {name}")
    return len(chunks)


def main() -> int:
    print("Splitting the large source tables into row chunks")
    for name in SOURCES:
        split(name)
    print("\nDone. scripts/decode_binary_assets.py reverses this.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
