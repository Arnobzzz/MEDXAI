# Data dictionary

The canonical pack-level schema for Medprice-XAI-BD. The machine-readable
version of this document is `src/medxai/schema.py`; the two are kept in step.

**One row = one pack**: a brand + strength + dosage form + pack size sold by
one manufacturer. A medicine appears in many rows because it is sold under many
brands, in many strengths, in many forms and in many pack sizes - and each of
those has its own price.

## Fields

| Field | Type | In a raw export? | Meaning |
|---|---|---|---|
| `product_id` | string | No - **derived** | Stable hash of the natural key. The same pack keeps the same id across rebuilds. |
| `brand_name` | string | **Yes - required** | Brand as printed on the pack. A proxy for price tier, so excluded from the model. |
| `generic_name` | string | No | Normalised salt, lowercase and salt-first, so brands of one molecule merge. |
| `strength` | float | No | Amount of active ingredient per unit, in `strength_unit`. |
| `strength_unit` | category | No | `mg`, `mL`, `IU` or `mcg`. Without it, strength values are not comparable. |
| `dosage_form` | category | No | Tablet, capsule, syrup, injection, cream, drops. A strong price driver and an audit dimension. |
| `pack_size` | int | No | Units per pack. Dominates raw MRP, so it becomes a feature rather than a confound. |
| `manufacturer` | string | No | Company name, free text. |
| `manufacturer_type` | category | No | generic / branded / multinational / local. A key audit dimension. |
| `mrrp_bdt` | float | **Yes - required** | Maximum retail price in Bangladeshi taka. The target. |
| `price_per_mg` | float | No - **derived** | `mrrp_bdt / (strength * pack_size)`. Never a model input - that is leakage. |
| `is_essential` | bool | No | On the national Essential Medicines List. Unknown stays unknown, never `False`. |
| `source_id` | string | No - **derived** | Provenance for every row. Mandatory. |
| `retrieved_at` | date | No | When the row was observed. Price lists are revised, so history needs an archive. |

Only `brand_name` and `mrrp_bdt` must be present in a raw export. Everything
else is either derived by the build or optional.

## Derivation rules

### `product_id`
SHA-1 of the natural key `(brand_name, generic_name, strength, dosage_form,
pack_size, manufacturer)`, truncated to 16 hex characters and prefixed `p_`.

```python
parts = [str(row[key]).strip().lower() for key in NATURAL_KEY]
digest = hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:16]
product_id = f"p_{digest}"
```

### `price_per_mg`
Only populated when `strength_unit == "mg"` and both `strength` and `pack_size`
are positive. Left empty otherwise rather than filled with a misleading number:
unit-normalised price is not comparable across dosage forms or unit types.

### `is_essential`
Parsed from `true/yes/y/1` and `false/no/n/0`. Anything else becomes `None`
(unknown). A missing flag is not evidence that a medicine is not on the list.

## Handling rules

- **Provenance is mandatory.** Every row carries the source it came from. Rows
  without provenance are dropped rather than assumed correct.
- **Never silently dedupe.** Collapsing two pack rows into one is a modelling
  decision and is logged. The build counts repeated `product_id` values and only
  removes them when `--drop-duplicates` is passed.
- **Missing is not zero.** An absent value stays `None`.
- **Raw data is immutable.** `data/raw/` is append-only; all cleaning happens in
  reproducible scripts that read from it.
- **Licence before publication.** Confirm redistribution terms for every source
  before any derived dataset is committed or released.

## Column alias resolution

A raw export will never agree with this schema on column names. `src/medxai/schema.py`
carries an alias table and resolves source columns by it, so `MRP (Tk)`, `MRP`,
`Retail Price` and `price` all land on `mrrp_bdt`. Resolution order per field:
explicit override (`--map`), exact normalised alias, then a token-level match. A
source column is never claimed by two canonical fields. Anything still unresolved
is reported, never guessed.
