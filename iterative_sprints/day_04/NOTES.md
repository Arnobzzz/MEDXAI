# Day 04 - Pulling a price out of free text, without leaking it back

**Sprint position:** Day 04 of 10 - creates the target every model in the sprint predicts, and removes the price-carrying text so no model can read the answer off its input.
**Deliverables:** `iterative_sprints/day_04/day_04_script.py`, `iterative_sprints/day_04/figures/`, `iterative_sprints/day_04/outputs/`
**Run with:** `python3 iterative_sprints/day_04/day_04_script.py`

## What this day does

The dataset has no price column, so this day has to manufacture one. The regex `extraction.PRICE_PATTERN` matches a Taka sign followed by an amount, optionally with thousands separators, and the rule is to take the **first** such amount in the package container description. That rule matters more than it looks: the later amounts in a string are pack prices, and the script states that taking them instead moves the median from 16.04 BDT to 220 BDT and the mean from 345 to 890 - a different dataset, not a different rounding.

Rows that cannot supply a price, or that supply a non-positive one, are dropped and the loss is recorded rather than hidden: 21,714 raw records in, 78 without a parsable price, 0 non-positive, 21,636 valid out.

The second half is the part that is easy to skip and expensive to get wrong. The raw package fields carried the price, so they cannot be model inputs. `features.engineer_package_features` strips every Taka amount out of both package fields, drops the raw `package_container`, `package_size` and `target_price` columns entirely, and replaces them with price-agnostic engineered features: the description with the price removed, the first number of that stripped description, the first number of the raw description, the numeric form of each, plus a parsed `strength_num`. `features.leakage_report` then checks the final matrix against the forbidden column list, and the day fails loudly if any of them survived.

This is the foundation the other nine stand on: the target, the row accounting, and the no-leakage guarantee.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Raw medicine records | 21,714 | Paper Table I |
| Records removed for missing / invalid / zero price | 78 | Paper Table I |
| Valid priced records retained | 21,636 | Paper Table I, Section IV-B |
| Extraction method | regex over BDT amounts in the package text fields | Paper Section IV-B |
| Leakage prevention | original price-bearing text columns discarded entirely post-extraction | Paper Table I, Section IV-C |
| Price minimum / median / maximum | 0.09 BDT / 16.04 BDT / 340,000 BDT | Paper Section V-A |
| Price lower quartile / mean / upper quartile | not published - regenerated 6.04 BDT / 344.75 BDT / 66.20 BDT | `outputs/day_04_extraction_report.json` |
| Feature count and leakage status | not published - regenerated 17 features, 11 categorical, 6 numeric, leakage guard PASS | `outputs/day_04_feature_manifest.json` |

The paper publishes 21,714 in, 78 removed, 21,636 out. The regenerated row accounting matches those three numbers exactly.

## Decisions and assumptions

- **First** Taka amount, not the last and not the largest: the first amount is the unit price the rest of the paper treats as the target, and it is the only choice that reproduces the published median of 16.04 BDT.
- The target is taken from `package_container` only; `package_size` is a feature field, not a price source.
- Prices are anchored on the Taka sign rather than a bare number, so quantities like "100 ml" are never mistaken for a price.
- Both the price-stripped text and its first number are kept as separate features: the stripped text carries container type, the number carries volume.
- `package_container_first_number` is kept as text as well as numerically, because the raw first number can carry a unit suffix that one-hot encoding can use.
- The leakage guard is a hard failure, not a warning. A sprint that quietly continued with a leaked column would produce a better-looking and worthless model.

## Honest caveats

- **The paper says prices were parsed from the package container *and* package size fields; this repo parses `package_container` only** (`config.PRICE_SOURCE_COLUMN`). The regenerated distribution matches the published median, mean and range, so the difference is in the description rather than in the outcome - but the code does not implement the two-field parse the paper describes.
- **Library versions differ from the published run**, so the last digits of float statistics can move.
- **The split differs from the paper in two rows** (12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published), because the calibration subset is sized as 12.5% of the post-test remainder.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. The engineered numeric features are where the NaNs live, so this first bites on Day 06.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_04/day_04_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`. This day performs no randomised operation; the extraction is fully deterministic.
- Writes under `outputs/`: `day_04_extraction_report.json` (row accounting and the price distribution) and `day_04_feature_manifest.json` (feature list, categorical/numeric split, leakage verdict, target definition). Writes no figure.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_04_extraction_report.json` | row accounting and price distribution of the extracted target | regenerated |
| `outputs/day_04_feature_manifest.json` | the 17-feature matrix definition plus the leakage verdict | regenerated |
| `iterative_sprints/day_04/outputs/` | empty - the paper publishes no extraction-stage artefact | published (none) |
