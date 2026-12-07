# Day 03 - Ingestion and harmonisation

Turned a source export into the canonical pack-level table, with the row accounting printed alongside the result.

- Column names are resolved against the canonical schema by alias, so `MRP (Tk)`, `MRP`, `Retail Price` and `price` all land on `mrrp_bdt`. Anything ambiguous is reported rather than guessed.
- Types are coerced, not trusted: `BDT 3.50` parses as a number, `free` becomes null rather than zero, and an unrecognised `is_essential` stays unknown instead of becoming `False`.
- `product_id`, `price_per_mg` and `source_id` are derived here, never copied from the source.
- Repeated packs are counted, not silently removed - dropping them is an explicit decision, made with `--drop-duplicates`.
- Artefacts: `outputs/day_03_build_report.json`, `outputs/day_03_canonical_preview.csv`.
