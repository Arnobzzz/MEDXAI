# data/

Raw and processed data for Medprice-XAI-BD.

**Nothing in this directory is committed.** `data/raw/` and `data/processed/` are
git-ignored by design: the raw export is regenerated from its source, and every
derived artefact must be reproducible from a script in the repository rather than
copied in by hand. A reproducible dataset you can rebuild beats a CSV someone
uploaded once.

## Layout

| Path | Contents | In git? |
|---|---|---|
| `data/raw/` | Source exports exactly as received, untouched | No |
| `data/processed/` | Canonical pack-level table, rebuilt by `scripts/build_dataset.py` | No |
| `data/reports/` | Conformance and quality reports | No |
| `tests/fixtures/` | Small, redistributable sample rows used by the test suite | Yes |

## Putting a source export in place

1. Drop the raw file into `data/raw/` with a stable name, e.g.
   `data/raw/dgda_products_2026-12-07.csv`.
2. Check it against the canonical schema:

   ```bash
   python scripts/validate_dataset.py data/raw/dgda_products_2026-12-07.csv
   ```

   The report lists every source column, the canonical field it resolves to, and
   the required fields that did not resolve. Exit code `0` means the file is
   schema-complete; `1` means a required field is missing.

3. If a column name is ambiguous, map it explicitly:

   ```bash
   python scripts/validate_dataset.py data/raw/file.csv --map mapping.json
   ```

   where `mapping.json` is `{"mrrp_bdt": "Retail Price (BDT)"}`.

4. Build the canonical table:

   ```bash
   python scripts/build_dataset.py --raw data/raw/file.csv \
       --out data/processed/products.csv \
       --source-id dgda-2026-12-07 \
       --drop-duplicates
   ```

   The build prints how many rows it dropped, how many repeated `product_id`
   values it found, and the full column mapping it applied.

## Canonical schema

The full definition lives in `docs/data.md` and in `src/medxai/schema.py`.
One row = one **pack**: a brand + strength + dosage form + pack size sold by
one manufacturer.

`product_id` is derived by the build step, so a raw export never has to carry
it. `price_per_mg` is derived too, and is only populated for milligram
strengths with a known pack size.
