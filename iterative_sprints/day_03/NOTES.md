# Day 03 - What the dataset is made of

**Sprint position:** Day 03 of 10 - counts the corpus and fixes the scale of the problem, so every later metric is read against 21,636 priced records spread over 232 manufacturers and 1,661 generics.
**Deliverables:** `iterative_sprints/day_03/day_03_script.py`, `iterative_sprints/day_03/figures/`, `iterative_sprints/day_03/outputs/`
**Run with:** `python3 iterative_sprints/day_03/day_03_script.py`

## What this day does

This day is the paper's Table I, and its job is to make the results interpretable rather than merely reportable. A model trained on 21,714 package listings spread over 232 manufacturers and 1,661 generics is a very different proposition from one trained on a tidy few thousand rows, and a reader who does not know the composition will read the R-squared as a modelling result when it is mostly a statement about the corpus.

The script loads the tables, runs the Day 04 extraction to obtain the priced subset, and prints the composition: total medicine records, valid price records, distinct manufacturers, generics and dosage forms, the row counts of the three auxiliary taxonomies, and six statistics of the extracted price distribution. It also reports category breadth by value count, so the dominant manufacturer and the dominant dosage form are visible rather than inferred.

The price distribution is why this day exists. The median medicine costs 16.04 BDT while the most expensive one costs 340,000 BDT - nearly four orders of magnitude. That skew is what forces the log target on Day 06, the three-band classification on Day 07, the per-band error analysis on Day 10, and the under-covered high band on Day 09. Composition is not context here; it is the reason the rest of the sprint is shaped the way it is.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Total initial records | 21,714 | Paper Table I, Section IV-A |
| Valid priced records | 21,636 | Paper Table I, Section IV-B |
| Unique manufacturers | 232 | Paper Table I, Section V-A |
| Unique generics | 1,661 | Paper Table I, Section V-A |
| Dosage forms | 112 | Paper Table I, Section V-A |
| Price minimum / median / maximum | 0.09 BDT / 16.04 BDT / 340,000 BDT | Paper Section V-A, Fig. 3 |
| Price mean | not published - regenerated 344.75 BDT | `outputs/day_03_dataset_summary.csv` |
| Price lower / upper quartile | not published - regenerated 6.04 BDT / 66.20 BDT | same |
| Indication / drug-class / dosage-form table rows | not published - regenerated 2,043 / 453 / 113 | same |

Every published row in this table is reproduced exactly by the regenerated CSV.

## Decisions and assumptions

- Composition counts are taken on the raw medicine table (21,714 records, 232 manufacturers, 1,661 generics) and the valid-record count on the priced subset, matching how the paper states them.
- The distinct dosage form count is 112 in the medicine table while the `dosage_form` taxonomy table holds 113 rows. Both are reported rather than reconciled, because the paper reports the 112 figure.
- The price summary is computed on the extracted target, not on raw text, so the numbers line up with the paper's Fig. 3 distribution.
- The script reuses the Day 04 extraction rather than duplicating the parser, so there is exactly one definition of the target in the sprint.

## Honest caveats

- **Library versions differ from the published run** (pandas 3.0.2 here), so the regenerated summary can differ in the last digits of a float. It already does: the published `day_03/outputs/dataset_summary.csv` records a mean of 344.745166948142 against the regenerated 344.7450679423183. Every other field matches exactly.
- **The split differs from the paper in two rows** (12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published), because the calibration subset is sized as 12.5% of the post-test remainder. Measured on Day 05.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. First bites on Day 06.
- **The published Fig. 2 counts a slightly different corpus from the regenerated summary.** The figure is the paper's own artefact; the regenerated numbers are the reproduction. They are not identical and should not be presented as such.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_03/day_03_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`. This day performs no randomised operation.
- Writes under `outputs/`: `day_03_dataset_summary.csv` - one row holding all fourteen composition and price-distribution measures. Writes no figure; the composition figure in `iterative_sprints/day_03/figures/` is the paper's published Fig. 2.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_03_dataset_summary.csv` | the regenerated composition table (one row, 14 measures) | regenerated |
| `iterative_sprints/day_03/outputs/dataset_summary.csv` | the published run's composition table, used as the reference | published |
| `iterative_sprints/day_03/figures/Fig_2_Dataset_Composition.png` | the paper's dataset composition figure | published |
