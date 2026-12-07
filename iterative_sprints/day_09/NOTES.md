# Day 09 - Explainability and uncertainty

**Sprint position:** Day 09 of 10 - tests the framework's two headline promises on the model that actually ships: SHAP attribution for explainability, split conformal prediction for distribution-free uncertainty.
**Deliverables:** `iterative_sprints/day_09/day_09_script.py`, `iterative_sprints/day_09/figures/`, `iterative_sprints/day_09/outputs/`
**Run with:** `python3 iterative_sprints/day_09/day_09_script.py`

## What this day does

**Explainability.** A CatBoost regressor is fitted on log price and its SHAP values are read straight from the model through CatBoost's own `get_feature_importance(pool, type="ShapValues")`. The native implementation avoids a second surrogate model and keeps the attributions consistent with the shipped predictor. The mean absolute SHAP value per feature is computed over a 1,000-row sample of the test set drawn with the sprint seed, then rolled up into the paper's four groups: package and quantity, formulation, generic composition, brand and manufacturer.

**SHAP values are model-internal associations with the model's predictions. They are not causal claims about what sets a medicine's price.** A feature can carry a large attribution because it correlates with something causal, because the model uses it as a proxy, or because it happens to split the training data well. The paper states this caveat explicitly and so does the script.

**Uncertainty.** Split conformal prediction. The model is fitted on the training set, absolute residuals are computed on the calibration subset, the threshold Q-hat is the `ceil((n+1)(1-alpha))/n` quantile of those residuals, and every test interval is `[max(0, y-hat - Q-hat), y-hat + Q-hat]` with alpha = 0.10. Because the calibration subset was never used for fitting, the coverage guarantee is distribution free.

The day then does the thing the paper's Table VIII is really about - reporting coverage **per price band** rather than only globally. The global threshold is pulled upward by the rare expensive packs, so the high band is materially under-covered. A global 90% coverage number on its own would have hidden exactly the failure that matters.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Top SHAP features (mean absolute SHAP) | dosage_form 0.2892, package_size_no_price 0.2556, package_container_no_price 0.2453, package_container_first_number_num 0.2261, generic 0.2151, strength 0.0706, manufacturer 0.0653 | Paper Table IV; `day_09/outputs/bd_medicine_shap_importance.csv` |
| Conformal summary | nominal 90.00%, empirical 90.25% (90.24953789279112), mean width 91.29 BDT (91.28751937108107), Q-hat 62.86 BDT (62.860957612487695) | Paper Table V; `day_09/outputs/bd_medicine_conformal_summary.csv` |
| Coverage by band - Low / Medium / High | 99.86% / 99.51% / 71.38% | Paper Table VIII |
| Regenerated SHAP, grouped SHAP, conformal summary and intervals | regenerated on run | `outputs/day_09_*.csv` |

## Decisions and assumptions

- SHAP comes from CatBoost's native implementation rather than the standalone `shap` package, so the attributions belong to the shipped model rather than to a second approximation of it.
- The SHAP sample is 1,000 test rows drawn with seed 42; a larger sample would be more stable, but a fixed sample keeps the reported importances reproducible.
- The conformal threshold uses the `(1-alpha)(1 + 1/n)` quantile with `method="higher"`, exactly as the paper's methodology section describes.
- The lower bound is clipped at zero because a negative price is not meaningful - a physical constraint, not a statistical one.
- The conformal model is a CatBoost with the paper's Table I settings (1,000 iterations, lr 0.05, depth 6, l2_leaf_reg 3.0), fitted on the training split with the **validation** subset as its `eval_set`, leaving the calibration subset untouched for the non-conformity scores.
- Grouped importance sums the mean absolute SHAP of each group's members, so larger groups can accumulate more total attribution.

## Honest caveats

- **SHAP values are model-internal associations, not causal claims.** Nothing in this day's output shows that changing a feature would change a medicine's price. The paper makes this point in Sections V-E and VI-E and it is repeated here deliberately.
- **The calibration subset is reserved exclusively for the non-conformity scores.** The conformal model early-stops on the validation subset (`day_09_script.py`, `eval_set=(X_val, y_val_log)`), so the calibration rows are never seen during fitting - which is what the distribution-free guarantee requires. An earlier version of this day used the calibration subset as the `eval_set`, which would have let the model select its iteration count on the very rows the threshold is later calibrated from; that defect was found during the rebuild and fixed.
- **Intervals are symmetric in BDT space while the model is fitted in log space.** The paper describes the same construction, but a 10 BDT error is a very different relative error for a 16 BDT medicine than for a 16,000 BDT one, which is one reason the high band is under-covered.
- **The published Table VIII per-band average interval widths (67.59 / 84.02 / 122.31 BDT) are not produced by this script.** It reports band coverage and median absolute error per band; the per-band mean width is not printed.
- **The standalone `shap` package (0.51.0) is installed but not used** by the attribution code, so its version does not affect these numbers; CatBoost's own implementation does.
- **Library versions differ from the published run** (catboost 1.2.10, shap 0.51.0 here), so SHAP magnitudes and coverage move by a small amount relative to the paper.
- **The split differs from the paper in two rows**: 12,980 / 2,164 / 2,164 / 4,328 here against 12,982 / 2,164 / 2,163 / 4,328 published, because the calibration subset is sized as 12.5% of the post-test remainder. The calibration size directly determines the Q-hat quantile level.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. **This caveat does not bite on this day**, because the conformal model is pure CatBoost, which handles numeric NaN natively.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_09/day_09_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`. It reaches the regressor as `random_seed`, the SHAP sample as `random_state` and the split through `four_way_split`.
- Writes under `outputs/`: `day_09_shap_importance.csv` (per-feature mean absolute SHAP), `day_09_grouped_shap.csv` (four group totals), `day_09_conformal_summary.csv` (coverage, mean width, Q-hat, calibration and test counts), `day_09_conformal_intervals.csv` (per-row actual, predicted and bounds). Under `outputs/figures/`: `day_09_shap_importance.png` and `day_09_conformal_intervals.png`.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_09_shap_importance.csv`, `day_09_grouped_shap.csv` | per-feature and per-group mean absolute SHAP | regenerated |
| `outputs/day_09_conformal_summary.csv`, `day_09_conformal_intervals.csv` | coverage summary and per-row intervals | regenerated |
| `outputs/figures/day_09_shap_importance.png`, `day_09_conformal_intervals.png` | SHAP bar chart, interval plot against actual prices | regenerated (paper's Fig. 6, Fig. 8) |
| `iterative_sprints/day_09/outputs/bd_medicine_*.csv` | the published run's SHAP table, conformal summary and interval table | published |
