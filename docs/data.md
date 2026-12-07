# Data sourcing — Bangladesh medicine prices

This note records where the project's data is expected to come from and how it should be
treated. It is a **plan**, not a completed ingestion: no scraper has been written yet, and
every source below must be re-checked for its current URL, terms of use, and access method
before it is automated.

---

## 1. Regulatory and official sources

### DGDA — Directorate General of Drug Administration
- Publisher: Government of Bangladesh, Ministry of Health & Family Welfare.
- Portal: <https://dgda.gov.bd>
- Relevant material: registered drug products (brand name, generic name, strength, dosage
  form, pack size, manufacturer, registration number) and published retail/MRP price lists.
- Why it matters: this is the authoritative regulatory record for what is legally sold in
  Bangladesh, and the natural backbone of the canonical product table.
- Caveats: published price lists are revised periodically and are often distributed as
  files rather than APIs. Historical price movement therefore needs an archive, not just
  the latest snapshot.

### Ministry of Health & Family Welfare
- Portal: <https://mohfw.gov.bd>
- Relevant material: the national essential medicines list (EML) and policy circulars that
  affect ceiling pricing.
- Why it matters: EML membership is a useful subgroup label for auditing, and policy
  documents explain *why* particular prices move.

---

## 2. International reference (for cross-checking, not for local prices)

### WHO Essential Medicines List
- Portal: <https://www.who.int/medicines/listing>
- Relevant material: the EML and its explanatory notes.
- Why it matters: supports a defensible "on the national essential list" feature and
  enables comparison against other health systems. It does **not** provide Bangladeshi
  prices.

---

## 3. Private and market data

Retail price surveys and pharmacy-level data (own collection or licensed feeds) capture
what patients actually pay, which can differ from the official MRP. If such data is
obtained, its licence terms will constrain what may be published or redistributed — this
is the single most likely blocker for a fully open release of this project.

---

## 4. Canonical schema

The ingestion target is one row per **pack** (a brand + strength + dosage form + pack size
sold by one manufacturer), with these fields:

| Field | Type | Notes |
|---|---|---|
| `product_id` | string | **Derived** — stable hash of (brand, generic, strength, dosage_form, pack_size, manufacturer). Computed by the build step; a raw source export does not need to carry it. |
| `brand_name` | string | As printed on the pack |
| `generic_name` | string | Normalised, lowercase, salt-first |
| `strength` | float | mg / mL / IU as applicable |
| `strength_unit` | category | `mg`, `mL`, `IU`, `mcg` |
| `dosage_form` | category | tablet, capsule, syrup, injection, cream, drops, ... |
| `pack_size` | int | Number of units per pack |
| `manufacturer` | string | |
| `manufacturer_type` | category | generic / branded / multinational / local — a key audit dimension |
| `mrrp_bdt` | float | Maximum retail price in BDT |
| `price_per_mg` | float | Derived: `mrrp_bdt / (strength * pack_size)` |
| `is_essential` | bool | From the national EML |
| `source_id` | string | Provenance for every row |
| `retrieved_at` | date | |

### Deriving `price_per_mg`
Raw MRP is dominated by pack size, which makes naive models predict packaging rather than
value. Comparing on a unit basis is what makes the model meaningful — but unit-normalised
price is only comparable **within** a dosage form and unit type, so those must be part of
the modelling features rather than assumed away.

---

## 5. Handling rules

- **Provenance is mandatory.** Every row carries the source it came from; rows without
  provenance are dropped rather than assumed correct.
- **Never silently dedupe.** Collapsing two pack rows into one is a modelling decision and
  is logged, with the count of rows affected.
- **Missing is not zero.** An absent EML flag is `unknown`, not `False`.
- **Raw data is immutable.** `data/raw/` is git-ignored and treated as append-only; all
  cleaning happens in reproducible scripts that read from it.
- **Licence before publication.** Confirm redistribution terms for every source before
  any derived dataset is committed or released.
