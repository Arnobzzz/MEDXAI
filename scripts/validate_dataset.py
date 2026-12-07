#!/usr/bin/env python3
"""Report how a medicine-price export maps onto the canonical schema.

Usage:
    python scripts/validate_dataset.py PATH [--map overrides.json] [--json report.json]

The script is read-only. It never modifies the source file.

Exit codes:
    0   every required canonical field resolved
    1   one or more required canonical fields are missing
    2   the file could not be read or parsed
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from medxai import conformance_report, load_table  # noqa: E402


def render(report: dict) -> str:
    lines = []
    add = lines.append

    add(f"file    {report['path']}")
    add(f"format  {report['format'] or 'unknown'}   rows {report['n_rows']}   columns {report['n_columns']}")
    add("")

    add("canonical field mapping")
    add(f"  {'field':<20} {'source column':<32} status")
    for field_name, source in report["mapping"].items():
        add(f"  {field_name:<20} {str(source):<32} matched")
    for field_name in report["missing_required"]:
        add(f"  {field_name:<20} {'-':<32} MISSING (required)")
    for field_name in report["missing_optional"]:
        add(f"  {field_name:<20} {'-':<32} missing (optional)")
    add("")

    if report["unmapped_columns"]:
        add("columns with no canonical target (kept as extra features or dropped explicitly):")
        for col in report["unmapped_columns"]:
            add(f"  - {col}")
        add("")

    add("column inventory")
    add(f"  {'column':<32} {'dtype':<12} {'null %':>7} {'unique':>8}  samples")
    for item in report["inventory"]:
        samples = ", ".join(item["samples"])[:44]
        add(f"  {str(item['column']):<32} {item['dtype']:<12} {item['null_pct']:>7} {item['n_unique']:>8}  {samples}")
    add("")

    add("data quality flags")
    if report["flags"]:
        for flag in report["flags"]:
            add(f"  ! {flag}")
    else:
        add("  none")

    add("")
    add("RESULT: " + ("schema satisfied" if report["ok"]
                      else "required fields unresolved: " + ", ".join(report["missing_required"])))
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", help="source data file (csv, tsv, xlsx, json, jsonl)")
    parser.add_argument("--map", dest="overrides", help="JSON file of {canonical_field: source_column}")
    parser.add_argument("--json", dest="json_out", help="also write the full report as JSON")
    args = parser.parse_args(argv)

    path = Path(args.path)
    if not path.exists():
        print(f"error: no such file: {path}", file=sys.stderr)
        return 2

    overrides = {}
    if args.overrides:
        overrides = json.loads(Path(args.overrides).read_text(encoding="utf-8"))

    try:
        df = load_table(path)
    except Exception as exc:  # noqa: BLE001 - report the problem and exit, never crash
        print(f"error: could not read {path}: {exc}", file=sys.stderr)
        return 2

    report = conformance_report(path, df, overrides)
    print(render(report))

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        print(f"\nfull report written to {args.json_out}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
