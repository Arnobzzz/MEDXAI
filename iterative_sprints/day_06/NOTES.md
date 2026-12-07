# Day 06 - Four regression models on one split

**Sprint position:** Day 06 of 10 - trains and compares the four regressors the paper reports, selects the winner, and persists it as the model the explainability and error-analysis days will use.
**Deliverables:** `iterative_sprints/day_06/day_06_script.py`, `iterative_sprints/day_06/figures/`, `iterative_sprints/day_06/outputs/`
**Run with:** `python3 iterative_sprints/day_06/day_06_script.py`

## What this day does

Random Forest, XGBoost, LightGBM and CatBoost are fitted on the same seeded split, the same log-transformed target, and scored on the same held-out test set. The paper expects CatBoost to win because the feature set is dominated by high-cardinality categoricals - generic names, brands, manufacturers, dosage forms - which is exactly what ordered boosting is for. This day is where that expectation is tested rather than assumed.

Two feature pipelines are used, and the difference is deliberate. CatBoost is fitted on the raw frame with its native categorical handling, because that is what makes it comparable to the paper's setup. The other three are wrapped in an sklearn `Pipeline`: a `ColumnTransformer` that median-imputes and standardises the numeric block and one-hot encodes the categorical block with `handle_unknown="ignore"` and `min_frequency=5` (rare levels collapsed), followed by the estimator.

All metrics are computed on the BDT scale, not in log space: predictions are exponentiated and clipped at zero before MAE, RMSE, R-squared and MAPE are taken. Reporting in log space would flatter every model and hide the fact that a 340,000 BDT pack is not predicted accurately.

The day ends by persisting the winner to `outputs/best_model.joblib` with its feature list and the seed. Day 10 loads that file for its error analysis, so this artefact is a contract with a later day.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| CatBoost MAE / RMSE / R2 / MAPE | 172.75 BDT / 2,689.38 BDT / 0.3676 / 18.30% | Paper Table II; `day_06/outputs/bd_medicine_model_metrics.csv` |
| LightGBM MAE / RMSE / R2 / MAPE | 197.26 / 3,139.43 / 0.1382 / 20.80% | same |
| Random Forest MAE / RMSE / R2 / MAPE | 194.75 / 3,188.68 / 0.1109 / 15.86% | same |
| XGBoost MAE / RMSE / R2 / MAPE | 205.29 / 3,235.09 / 0.0849 / 22.46% | same |
| Best model by MAE and RMSE | CatBoost | Paper Section V-C |
| Reason CatBoost wins | native handling of high-cardinality categoricals via ordered boosting | Paper Section V-C |
| Regenerated metrics for the four models | regenerated on run | `outputs/day_06_model_metrics.csv` |

The script prints a regenerated-versus-published table directly against `day_06/outputs/bd_medicine_model_metrics.csv` when that file is present, so the comparison need not be reconstructed by hand.

## Decisions and assumptions

- The target is `log1p(price)` during training and inverted before scoring. Prices are multiplicatively distributed, and a squared-error loss on raw BDT would be owned by a handful of expensive packs.
- `min_frequency=5` groups rare category levels instead of creating one column per rare brand; with 1,650 generics and 232 manufacturers most levels are singletons.
- CatBoost is fitted on the raw frame rather than through the sklearn pipeline, because routing high-cardinality categoricals through one-hot encoding would deny it the ordered-target-statistic handling that is the reason to use it.
- The winner is chosen by RMSE, the metric the paper's Table II leads with and the one that dominates Day 09's interval widths.
- Early stopping uses `early_stopping_rounds=100`, on the validation split, matching the paper's Table I.

## Honest caveats

- **The hyper-parameters are the ones published in Table I.** `config.MODEL_PARAMS` holds the paper's values exactly: CatBoost 1000 iterations / lr 0.05 / depth 6 / l2_leaf_reg 3.0, XGBoost 1000 trees / lr 0.05 / max_depth 6 / subsample 0.8 / colsample 0.8, LightGBM 1000 trees / lr 0.05 / num_leaves 31 / feature and bagging fraction 0.8, Random Forest 500 estimators / max_depth 15 / min_samples_split 5 / min_samples_leaf 2. An earlier version of this repo took them from the research notebook instead, and the metrics moved by several percent when the two sets were reconciled. The residual difference from the published table is the library version gap and the two-row split difference, not the hyper-parameters.
- **Early stopping watches the validation split, not the test set.** `train_regressors` takes the validation rows as the boosters' `eval_set` with `use_best_model=True`, and the test rows are read once, to score a frozen model. This matches the paper's Table I, which reserves the validation set for hyper-parameter tuning and early stopping and the test set for final unbiased evaluation. An earlier version of this code early-stopped on the test set; that defect was found during the rebuild and fixed.
- **Library versions differ from the published run** (scikit-learn 1.9.1, catboost 1.2.10, xgboost 3.2.0, lightgbm 4.7.0 here), so boosted-model metrics move by a small amount relative to the paper.
- **The split differs from the paper in two rows**: 12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published, because the calibration subset is sized as 12.5% of the post-test remainder. The test set size is identical.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. This affects the three sklearn models; CatBoost handles NaN natively and is not imputed.
- **The paper's Table VI (model rank stability across MAE, RMSE, R2 and MAPE) is not reproduced.** This day computes no per-metric ranks, so the published average ranks of 1.25 / 2.25 / 2.50 / 4.00 have no regenerated counterpart here.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_06/day_06_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`. It reaches every estimator as `random_state` / `random_seed`, and the split through `four_way_split`.
- Writes under `outputs/`: `day_06_model_metrics.csv` (one row per model, sorted by RMSE) and `best_model.joblib` (the winner, its feature list and the seed - required by Day 10). Under `outputs/figures/`: `day_06_model_comparison.png` and `day_06_actual_vs_predicted.png`.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_06_model_metrics.csv` | MAE / RMSE / R2 / MAPE for the four regressors | regenerated |
| `outputs/best_model.joblib` | the winning fitted model, feature list and seed | regenerated |
| `outputs/figures/day_06_*.png` | MAE/RMSE comparison; actual vs predicted on log-log axes | regenerated (paper's Fig. 5, Fig. 7) |
| `iterative_sprints/day_06/outputs/bd_medicine_model_metrics.csv` | the published run's Table II, used as the reference | published |
| `iterative_sprints/day_06/figures/Fig_5_Model_Comparison.png`, `Fig_7_Actual_vs_Predicted.png` | the paper's model comparison and actual-vs-predicted figures | published |
