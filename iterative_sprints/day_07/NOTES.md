# Day 07 - Price category classification

**Sprint position:** Day 07 of 10 - delivers the framework's second publishable task, the low/medium/high price category classifier, and tests whether price level is far more learnable than exact price.
**Deliverables:** `iterative_sprints/day_07/day_07_script.py`, `iterative_sprints/day_07/figures/`, `iterative_sprints/day_07/outputs/`
**Run with:** `python3 iterative_sprints/day_07/day_07_script.py`

## What this day does

Exact price is hard in the long tail; the price *level* is much easier. The paper splits medicine prices at empirical distribution thresholds - Low at or below 10.00 BDT, Medium above 10.00 and up to 50.00 BDT, High above 50.00 BDT - and reports 97.30% accuracy with a 0.973 macro-F1 from a CatBoost classifier.

The thresholds live in `config.PRICE_BANDS` and are applied by `splits.price_bands`, so the same definition is available to Day 09's band analysis and Day 10's error table. The script prints the band definitions, the number of records in each band across the corpus, and then trains a `CatBoostClassifier` with a MultiClass objective on the same seeded split used by Day 06 - 1,000 iterations, learning rate 0.05, depth 6, l2_leaf_reg 3.0 (the paper's Table I values, shared with the regressors), native categorical handling, no pre-processing pipeline, and early stopping on the validation split.

The interpretation matters for how the result should be read. The bands were cut from the empirical distribution of this same corpus, so a high accuracy is a description of the market the model has learned rather than a discovery about the market. The script says so in the run log. It is still a useful product: for a user who needs to know whether a medicine is cheap or expensive, the price tier is the decision that matters, and the paper's own framing is that exact price is "nudged around by extreme outliers" while the tier is dependable.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Accuracy | 97.30% (0.9729667282809612) | Paper Table III; `day_07/outputs/bd_medicine_classification_metrics.csv` |
| Macro-F1 | 0.9730 (0.9730067472894763) | same |
| Price band thresholds | Low at or below 10.00 BDT; Medium above 10.00 and up to 50.00 BDT; High above 50.00 BDT | Paper Section IV-E |
| Classifier configuration | not published - Table I lists only the regression models | - |
| Records per band, full corpus | not published - regenerated: Low 8,546, Medium 6,886, High 6,204 | printed by the script; `medprice_xai.price_bands` |
| Records per band, test split | not published - regenerated: Low 1,704, Medium 1,364, High 1,260 | same, on the seeded split |
| Regenerated accuracy and macro-F1 | regenerated on run | `outputs/day_07_classification_metrics.csv` |

## Decisions and assumptions

- Band thresholds are read from `config.PRICE_BANDS` rather than written inline, so the classifier labels, Day 09's conformal coverage bands and Day 10's error bands cannot drift apart.
- The classifier reuses the Day 06 split and feature matrix; any other split or feature set would make the two tasks incomparable.
- The classifier is CatBoost with native categoricals, matching the regression winner, so the two tasks share an encoder and a preprocessing story.
- Only accuracy and macro-F1 are reported, as the paper reports them. Macro-F1 is the more informative of the two here, because a majority-class-only classifier would still score well on accuracy.
- The class balance is printed before training so the reader can see the prior the model is scored against.

## Honest caveats

- **Early stopping watches the validation split.** `train_classifier` takes the validation rows as the `eval_set` with `use_best_model=True`, and the test rows are read once, to score the finished classifier - the arrangement the paper's Table I describes. An earlier version of this code early-stopped on the test set; that defect was found during the rebuild and fixed.
- **The paper publishes no hyper-parameters for the classifier.** The setting used here is the paper's Table I regressor configuration, reused for the classifier; it is a documented choice, not a published number.
- **Library versions differ from the published run** (catboost 1.2.10 here), so the classifier metrics move by a small amount relative to the paper.
- **The split differs from the paper in two rows**: 12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published, because the calibration subset is sized as 12.5% of the post-test remainder.
- **The imputation caveat does not apply to this day.** There is no `SimpleImputer` here: the classifier is pure CatBoost, which handles numeric NaN natively. The general deviation - median imputation inside the sklearn `ColumnTransformer`, learned from training rows only, rather than filling before the split as the source notebook does - applies only to the three sklearn regressors on Day 06.
- **The bands are derived from this corpus's own distribution**, so the accuracy figure is not evidence that the classes are separable in the abstract.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_07/day_07_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`. It reaches the classifier as `random_seed` and the split through `four_way_split`.
- Writes under `outputs/`: `day_07_classification_metrics.csv` (a single row with Accuracy and Macro_F1). Under `outputs/figures/`: `day_07_category_performance.png`.
- Reads the published reference at `iterative_sprints/day_07/outputs/bd_medicine_classification_metrics.csv` and prints a regenerated-versus-published comparison when it is present.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_07_classification_metrics.csv` | accuracy and macro-F1 for the three-band classifier | regenerated |
| `outputs/figures/day_07_category_performance.png` | accuracy and macro-F1 bar chart | regenerated (paper's Fig. 9) |
| `iterative_sprints/day_07/outputs/bd_medicine_classification_metrics.csv`, `figures/Fig_9_Category_Classification.png` | the published run's Table III and classification figure | published |
