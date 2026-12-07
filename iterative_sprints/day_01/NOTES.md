# Day 01 - The canonical contract

Fixed the vocabulary before any modelling: one row is one pack, 14 canonical fields, only 2 of them required in a raw export because the rest are derived or provenance.

- Locked the schema in code (`src/medxai/schema.py`) and in prose (`docs/DATA_DICTIONARY.md`) so the two cannot drift.
- Declared the forbidden model inputs up front. The important one is `price_per_mg`: it is derived from the target, so feeding it to the model would let the model read the answer. `brand_name` is also excluded so the model has to generalise to brands it has never seen.
- `product_id` is derived, not sourced - a raw export never has to carry it.
- Artefact: `outputs/day_01_canonical_manifest.json`.
