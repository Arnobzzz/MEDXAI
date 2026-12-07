# Dataset Card - Assorted Medicine Dataset of Bangladesh

## 1. Source

| Field | Value |
|---|---|
| Name | Assorted Medicine Dataset of Bangladesh |
| Publisher | MedEx.com.bd - online medicine index and health portal for Bangladesh |
| Collection method | Custom Python web-scraping routine, run by the paper authors (paper Section IV-A) |
| Collection period | Circa 2022-2023 (paper Table I; "collected around 2022-2023", paper Section IV-A) |
| Geographic coverage | Bangladesh national pharmaceutical retail market |
| Format | Six CSV exports, one per entity type |
| Present in this repo | `data/bd_medicine_dataset/` (6 files, ~12 MB) |

The scraping routine itself is not part of this repository. What is here is the
export it produced, together with the deterministic pipeline that turns that
export into a modelling table.

### Licence and redistribution status - READ THIS

**The redistribution terms of the source export are unconfirmed.** The paper
does not state a licence for the scraped data, the source export carries no
licence file, and no permission from MedEx.com.bd is recorded anywhere in this
repository. The dataset is therefore included here **for reproducibility of the
published work only**, under the explicit caveat that its redistribution status
is unverified. Anyone redistributing this data further does so at their own
risk and should clear the terms with the source first. The code in this
repository is MIT licensed; the MIT licence of the code does **not** extend to
the data under `data/`.

See [IEEE_COPYRIGHT_NOTICE.md](IEEE_COPYRIGHT_NOTICE.md) for the separate
copyright position on the paper's figures and text.

## 2. The six source tables

Row and column counts below are read from `outputs/day_02_dataset_load.json`,
produced by `python3 iterative_sprints/day_02/day_02_script.py`.

| File | Rows | Columns | Key columns |
|---|---:|---:|---|
| `medicine.csv` | 21,714 | 10 | `brand_id`, `brand_name`, `type`, `slug`, `dosage_form`, `generic`, `strength`, `manufacturer`, `package_container`, `package_size` |
| `generic.csv` | 1,711 | 22 | `generic_id`, `generic_name`, `drug_class`, `indication`, plus monograph text fields (pharmacology, dosage, interactions, contraindications, ...) |
| `indication.csv` | 2,043 | 4 | `indication_id`, `indication_name`, `slug`, `generics_count` |
| `manufacturer.csv` | 240 | 5 | `manufacturer_id`, `manufacturer_name`, `slug`, `generics_count`, `brand_names_count` |
| `drug class.csv` | 453 | 4 | `drug_class_id`, `drug_class_name`, `slug`, `generics_count` |
| `dosage form.csv` | 113 | 4 | `dosage_form_id`, `dosage_form_name`, `slug`, `brand_names_count` |

Column names in the raw exports carry spaces and mixed case (`brand id`,
`Package Size`). `medprice_xai.io.standardize_columns` lowercases every name
and collapses non-alphanumeric runs to `_`, so `Package Size` and
`package_size` are the same column to every later stage.

### Breadth of the medicine table

These are distinct values *within* `medicine.csv`, not row counts of the
lookup tables. Read from
`iterative_sprints/day_03/outputs/dataset_summary.csv` (published run) and
`outputs/day_03_dataset_summary.csv` (regenerated run) - both agree.

| Measure | Value |
|---|---:|
| Medicine records (raw) | 21,714 |
| Records with a usable price | 21,636 |
| Unique manufacturers | 232 |
| Unique generics | 1,661 |
| Unique dosage forms | 112 |

## 3. The price, and how it is extracted

**There is no price column in this dataset.** That is the central difficulty of
the whole project. Prices live inside free text, for example:

```python
100 ml bottle: ৳ 40.12
"500 mg vial: ৳ 28.43,(5's pack: ৳ 142.15),"
```

### The extraction rule

> Take the **first** Taka amount in the `package_container` field.

Implemented as a single regular expression in `medprice_xai.extraction`:

```python
PRICE_PATTERN = re.compile("\u09f3\\s*([0-9][0-9,]*(?:\\.[0-9]+)?)")   # ৳ + amount
```

The later amounts in a string are *pack* prices (the price of a multi-pack of
the same medicine), not the price of the item being described.

### The evidence for the rule

Applying both candidate rules to the same 21,714 rows:

| Statistic | First amount (the rule) | Last amount | Published in paper |
|---|---:|---:|---:|
| min | 0.09 | 0.20 | 0.09 |
| q1 | 6.04 | 100.30 | 6.04 |
| median | **16.04** | **220.00** | **16.04** |
| mean | **344.745** | **889.687** | **344.745** |
| q3 | 66.20 | 360.00 | 66.20 |
| max | 340,000 | 340,000 | 340,000 |

The first-amount rule reproduces all six published statistics. The last-amount
rule moves the median from 16.04 BDT to 220.00 BDT and the mean from
344.745 BDT to 889.687 BDT - a different dataset, not a rounding difference.
The extraction rule is therefore settled empirically, not by assumption.

### Row accounting

From `outputs/day_04_extraction_report.json`:

| Stage | Rows |
|---|---:|
| Raw medicine records loaded | 21,714 |
| Records with no parsable Taka amount | 78 |
| Records with a non-positive price | 0 |
| **Valid records kept** | **21,636** |

The 78 dropped rows are the whole difference between the paper's "21,714
records" and "21,636 valid records". The drop is logged in the extraction
report, not silent.

### Price distribution (BDT)

| Statistic | Value | Source |
|---|---:|---|
| minimum | 0.09 | published + regenerated |
| 5th percentile | 1.7575 | regenerated (`outputs/day_05_price_distribution.csv`) |
| q1 | 6.04 | published + regenerated |
| median | 16.04 | published + regenerated |
| mean | 344.745166948142 (published) / 344.7450679423183 (regenerated) | see note |
| q3 | 66.20 | published + regenerated |
| 95th percentile | 500.00 | regenerated |
| maximum | 340,000 | published + regenerated |

*Note on the mean.* The published mean and the regenerated mean differ from the
8th significant figure (344.745166948142 vs 344.7450679423183). The difference
is float summation order in `pandas.Series.mean`, not a data difference: the
median, quartiles, minimum and maximum are bit-identical, and the underlying
rows are identical.

## 4. Price bands

Used by the classification task (paper Section IV-E) and by the error analysis
in days 09 and 10.

| Band | Rule | Definition in code |
|---|---|---|
| Low | price <= 10.00 BDT | `medprice_xai.splits.price_bands` |
| Medium | 10.00 BDT < price <= 50.00 BDT | same |
| High | price > 50.00 BDT | same |

## 5. Known limitations

- **Retail snapshot, not a time series.** Every price comes from a single
  crawl around 2022-2023. Nothing here supports a statement about how a price
  moved, only about what it was at collection time.
- **No inflation adjustment.** BDT values are nominal. Comparisons against any
  other year, or against today's market, need an inflation adjustment this
  dataset cannot supply.
- **No pack-level unit normalisation.** The price is the price of one listed
  pack. There is no `price_per_mg` or `price_per_unit`, so a 500 mg vial and
  a 5 mg tablet are not directly comparable. The paper's own design compares
  packs, not doses.
- **The extracted price is a listing, not a transaction.** It is the first
  Taka amount in the description, which is the price of the item as listed,
  not a verified sale price, and not necessarily the lowest price for that
  molecule.
- **78 records are missing a price** (0.36% of the corpus). They are dropped,
  not imputed.
- **Extreme tail.** The maximum is 340,000 BDT against a median of 16.04 BDT -
  four orders of magnitude. Any summary statistic that ignores that skew is
  misleading, which is why the target is log-transformed.
- **Brand-level, not molecule-level.** Rows are brands. The same generic
  appears under many brands at very different prices, and the dataset contains
  no substitution or equivalence information.
- **Licence unconfirmed.** See section 1.

## 6. Intended uses

- Reproducing the results published in *Medprice-XAI-BD* (IEEE CSDE 2026).
- Methodological work on leakage-free extraction from semi-structured
  pharmaceutical text.
- Educational work on split conformal prediction and SHAP attribution applied
  to a real, messy marketplace dataset.
- Baseline work on Bangladesh medicine price prediction, where a later,
  better-licensed dataset can be dropped in behind the same feature pipeline.

## 7. Out-of-scope uses

- **Clinical or regulatory use.** Nothing here is a validated basis for
  setting, approving, or checking a medicine price.
- **Affordability analysis.** Without inflation adjustment, unit
  normalisation, or the out-of-pocket prices patients actually pay, this
  dataset cannot answer affordability questions.
- **Drug-safety, substitution, or supply decisions.** The dataset carries no
  regulatory status, no availability, and no quality information.
- **Claims about cause.** A model trained on packaging metadata cannot
  establish what causes a price to move.
- **Commercial redistribution** before the source terms are confirmed.

## 8. Reproduction

```bash
python3 iterative_sprints/day_02/day_02_script.py   # load record, table shapes
python3 iterative_sprints/day_03/day_03_script.py   # composition, price stats
python3 iterative_sprints/day_04/day_04_script.py   # row accounting, extraction report
```

The pipeline is deterministic: seed 42 (`src/medprice_xai/config.py`), and the
extraction step depends on no randomness at all.
