# Day 10 - Error analysis, grouped attribution and release

**Sprint position:** Day 10 of 10 - asks where the shipped model is wrong, answers it by price band rather than in aggregate, and closes the sprint with a reproducibility manifest and the artefact inventory.
**Deliverables:** `iterative_sprints/day_10/day_10_script.py`, `iterative_sprints/day_10/figures/`, `iterative_sprints/day_10/outputs/`
**Run with:** `python3 iterative_sprints/day_10/day_10_script.py`

## What this day does

An average error hides a bad band completely, and the bands are where a user would be relying on the model most. This day loads the Day 06 winner from `outputs/best_model.joblib` - and refuses to proceed if it is missing - predicts on the held-out test set, and cuts the errors by price band using the same thresholds as Day 07 and Day 09.

For each band it reports the record count, the median actual price, the median predicted price, the median absolute error and the MAE. The median is the headline statistic because the distribution is heavy-tailed and a mean error in the high band is mostly the tail talking. The result is the paper's Table VII: the low and medium bands are predicted well, and the high band carries an order of magnitude more error. Those packs are rare, expensive and genuinely less predictable from packaging alone, which is the honest limit of this model rather than a bug in it.

The second half recomputes the grouped SHAP attribution (Table IX) on the same shipped model, and the third writes the reproducibility manifest: seed, Python version, platform, library versions, dataset provenance and counts, the realised split sizes, the model label, the list of sprint scripts and a byte-count inventory of every artefact the sprint produced.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Low-price band: records / median actual / median predicted / median absolute error | 1,449 / 4.59 BDT / 4.82 BDT / 0.09 BDT | Paper Table VII |
| Medium-price band | 1,436 / 17.00 BDT / 17.27 BDT / 0.77 BDT | same |
| High-price band | 1,443 / 100.68 BDT / 106.70 BDT / 23.62 BDT | same |
| Total records in the band analysis | 4,328, the held-out test set | Paper Sections IV-D and VI-C |
| Grouped SHAP totals | package and quantity 1.0690; formulation 0.4080; generic composition 0.2151; brand and manufacturer 0.1438 | Paper Table IX |
| Seed / library versions / artefact inventory | not published - regenerated | `outputs/day_10_reproducibility_manifest.json` |

The four published group totals are exactly the sums of the corresponding features in the published per-feature SHAP table, which this repo can reproduce.

## Decisions and assumptions

- The analysis runs on the **test set only**, 4,328 records, matching the paper's statement that the price-band error analysis uses exactly the held-out test set.
- Bands are cut with the shared `config.PRICE_BANDS` thresholds, so the table lines up with Day 07's classes and Day 09's coverage bands.
- Median absolute error is reported alongside MAE because the mean in the high band is dominated by a few very expensive packs.
- The manifest inventories artefacts by relative path and byte size rather than by re-reading them, so building the manifest cannot change the artefacts it describes.
- Grouped SHAP is recomputed here on the shipped model rather than copied from Day 09, so the release artefacts are self-consistent with the model that ships.

## Honest caveats

- **Grouped SHAP values are model-internal associations, not causal drivers of price.** The paper states this in Section VI-E and it belongs on the numbers themselves, not only in the discussion.
- **The manifest records byte counts, not SHA-256 hashes.** The repository README claims the manifest carries a hash for every script and artefact; this implementation does not. That gap is between the documentation and the code, and it was left unchanged because this day writes no code.
- **This day analyses the Day 06 model, not the Day 09 conformal model.** The two are different fits, so this day's grouped SHAP and Day 09's need not match exactly.
- **The Day 06 model was fitted with the validation split as its early-stopping evaluation set**, and the test rows were read once, to score a frozen model. The paper's description - test set held out for final unbiased evaluation - is what the code does.
- **Library versions differ from the published run**, so the band medians and errors move by a small amount relative to the paper.
- **The split differs from the paper in two rows**: 12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published, because the calibration subset is sized as 12.5% of the post-test remainder. The test set itself is 4,328 records in both.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. **This caveat does not bite directly here**, because the shipped model is CatBoost, which handles numeric NaN natively - but the imputation path is what fitted the competing sklearn models on Day 06.
- **The paper's Table VI (model rank stability) is not reproduced** anywhere in this sprint.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_10/day_10_script.py`, from the repository root. It requires Day 06 to have run first, because it loads `outputs/best_model.joblib`; if that file is missing the script prints the reason and exits with status 1.
- Seed: 42, from `src/medprice_xai/config.py`. It reaches the SHAP sample as `random_state` and the split through `four_way_split`.
- Writes under `outputs/`: `day_10_error_by_price_band.csv` (one row per band), `day_10_grouped_shap.csv` (four group totals), `day_10_reproducibility_manifest.json` (seed, python, platform, library versions, dataset provenance, split sizes, model label, script list, artefact inventory). Writes no figure.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_10_error_by_price_band.csv`, `day_10_grouped_shap.csv` | the paper's Table VII and Table IX, regenerated | regenerated |
| `outputs/day_10_reproducibility_manifest.json` | environment, split, scripts and artefact inventory | regenerated |
| `outputs/best_model.joblib` | the shipped model this day analyses (written by Day 06) | regenerated |
| `iterative_sprints/day_10/outputs/` | empty - the paper publishes no release-stage artefact | published (none) |
