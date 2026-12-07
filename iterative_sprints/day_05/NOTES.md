# Day 05 - The split, and what the price distribution really looks like

**Sprint position:** Day 05 of 10 - fixes the four-way data split and quantifies the skew that motivates the log target, the three price bands and the per-band error analysis later in the sprint.
**Deliverables:** `iterative_sprints/day_05/day_05_script.py`, `iterative_sprints/day_05/figures/`, `iterative_sprints/day_05/outputs/`
**Run with:** `python3 iterative_sprints/day_05/day_05_script.py`

## What this day does

Four subsets, not three. Train for fitting, validation for hyper-parameter selection, **calibration** held back for the conformal non-conformity scores, and test for the final unbiased evaluation. The calibration subset is the reason there are four: it is spent on uncertainty, not on fitting, and if it were reused for fitting the coverage guarantee on Day 09 would not hold.

`splits.four_way_split` takes 20% for test first, then 12.5% of what remains for validation and 12.5% of the remainder for calibration, so validation and calibration are each 10% of the *original* total. The script prints each subset's size, its share and what it is spent on, so the roles are visible in the run log rather than buried in the code.

The second half quantifies the skew. The script reports eight order statistics of the extracted price - from 0.09 BDT at the minimum to 340,000 BDT at the maximum, with the mean at 344.75 BDT against a median of 16.04 BDT - and plots the distribution on a log x-axis. A mean pulled twenty times above the median by a small tail is exactly the distribution that makes a log target necessary: on raw BDT, a squared-error loss is owned by a handful of expensive packs.

It also counts the top 15 manufacturers by brand record and plots the top 10. The paper makes the same point in Section V-B: records are not spread evenly, and company identity can correlate with price through branding, dosage form, market position and pack format.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Total records split | 21,636 | Paper Table I, Section IV-D |
| Train / validation / calibration / test | 12,982 / 2,164 / 2,163 / 4,328 | Paper Table I, Section IV-D |
| Split fractions | 60% / 10% / 10% / 20% | Paper Table I |
| Price minimum / median / maximum | 0.09 BDT / 16.04 BDT / 340,000 BDT | Paper Section V-A, Fig. 3 |
| Price mean | not published - regenerated 344.75 BDT | `outputs/day_05_price_distribution.csv` |
| 5th and 95th percentile | not published - regenerated 1.7575 BDT / 500.00 BDT | same |
| Top manufacturers by brand count | not published - regenerated on run | `outputs/day_05_top_manufacturers.csv` |

## Decisions and assumptions

- The test share is taken first and the rest carved from the remainder, so the test set is exactly 20% of the cleaned corpus and is never touched by the other three roles.
- Validation and calibration are each sized as 12.5% of the post-test remainder. This is the arithmetic that produces the two-row difference from the paper, and it is stated in the open rather than hidden.
- The realised split sizes are written into `day_05_split_report.json` so a reader never has to trust the fractions.
- Prices are plotted on a log x-axis, matching the paper's Fig. 3, because a linear axis shows one spike and nothing else.
- The manufacturer chart shows the top 10 and the CSV the top 15, since the published Fig. 4 is a figure and the sprint keeps the wider table for downstream use.

## Honest caveats

- **The split differs from the paper in two rows.** The paper publishes 12,982 / 2,164 / 2,163 / 4,328; this repo's seeded split yields 12,980 / 2,164 / 2,164 / 4,328, because the calibration subset is sized as 12.5% of the post-test remainder. Train is 2 records short, calibration 1 record long; validation and test match exactly. The test set - the one every published result in Days 06, 07, 09 and 10 is computed on - is the same size.
- **Library versions differ from the published run**, so the last digits of float statistics can move.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. First bites on Day 06.
- **The published Fig. 3 and Fig. 4 are the paper's own artefacts** and are not re-rendered by this day; the regenerated figures in `outputs/figures/` are the reproduction and will differ in rendering.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_05/day_05_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`, passed into `four_way_split` as `random_state`. It is the only source of randomness in the split, so re-running with the same seed reproduces the same 12,980 / 2,164 / 2,164 / 4,328 partition.
- Writes under `outputs/`: `day_05_split_report.json` (seed, total, four subset sizes, fractions, price stats), `day_05_price_distribution.csv` (eight order statistics), `day_05_top_manufacturers.csv` (top 15 manufacturers by brand records). Under `outputs/figures/`: `day_05_price_distribution.png` and `day_05_top_manufacturers.png`.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_05_split_report.json`, `day_05_price_distribution.csv` | realised split sizes, fractions, and eight order statistics of the price | regenerated |
| `outputs/day_05_top_manufacturers.csv` | top 15 manufacturers by brand record count | regenerated |
| `outputs/figures/day_05_price_distribution.png`, `day_05_top_manufacturers.png` | log-scale price histogram; top-10 manufacturer bar chart | regenerated (paper's Fig. 3, Fig. 4) |
| `iterative_sprints/day_05/figures/Fig_3_Price_Distribution.png`, `Fig_4_Top_Manufacturers.png` | the paper's price distribution and top-manufacturers figures | published |
