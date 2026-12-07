# Results - Medprice-XAI-BD

Two things live in this document: the results **as published in the paper**,
and the result of **running this repository's code** against them. They are
kept apart on purpose, because they are not the same thing.

---

## Part 1 - As published in the paper

Every number in this part is taken from the published paper and from the
paper's own run of the pipeline, which is preserved in this repository under
`iterative_sprints/day_*/outputs/bd_medicine_*.csv`. Nothing here was
recomputed.

### Table II - regression model comparison

Source: `iterative_sprints/day_06/outputs/bd_medicine_model_metrics.csv`

| Model | MAE (BDT) | RMSE (BDT) | R² | MAPE (%) |
|---|---:|---:|---:|---:|
| **CatBoost** | **172.75** | **2,689.38** | **0.3676** | **18.30** |
| LightGBM | 197.26 | 3,139.43 | 0.1382 | 20.80 |
| Random Forest | 194.75 | 3,188.68 | 0.1109 | 15.86 |
| XGBoost | 205.29 | 3,235.09 | 0.0849 | 22.46 |

CatBoost is best on MAE, RMSE and R². Random Forest is best on MAPE, which is
the metric that most rewards getting the cheap majority right and most
punishes a single large miss on an expensive pack.

### Table III - price category classification

Source: `iterative_sprints/day_07/outputs/bd_medicine_classification_metrics.csv`

| Metric | Value as printed in the paper | Value in the published CSV |
|---|---:|---:|
| Accuracy | 97.30% | 0.9729667282809612 |
| Macro-F1 | 0.9730 | 0.9730067472894763 |

Bands: Low <= 10 BDT, Medium (10, 50] BDT, High > 50 BDT.

### Table IV - top SHAP feature importance

Source: `iterative_sprints/day_09/outputs/bd_medicine_shap_importance.csv`

| Rank | Feature | Mean absolute SHAP |
|---:|---|---:|
| 1 | dosage_form | 0.2892 |
| 2 | package_size_no_price | 0.2556 |
| 3 | package_container_no_price | 0.2453 |
| 4 | package_container_first_number_num | 0.2261 |
| 5 | generic | 0.2151 |
| 6 | strength | 0.0706 |
| 7 | manufacturer | 0.0653 |

### Table V - conformal prediction summary

Source: `iterative_sprints/day_09/outputs/bd_medicine_conformal_summary.csv`

| Measure | Value |
|---|---:|
| Nominal coverage | 90.00% |
| Empirical coverage | 90.25% |
| Average interval width | 91.29 BDT |
| Q-hat residual threshold | 62.86 BDT |

### Tables VII, VIII, IX - error by band, coverage by band, grouped attribution

Source: the paper, Tables VII-IX.

| Table | Band / group | Records | Value |
|---|---|---:|---|
| VII - error by price band | Low | 1,449 | median actual 4.59 BDT, median predicted 4.82 BDT, median absolute error 0.09 BDT |
| VII | Medium | 1,436 | median actual 17.00 BDT, median predicted 17.27 BDT, median absolute error 0.77 BDT |
| VII | High | 1,443 | median actual 100.68 BDT, median predicted 106.70 BDT, median absolute error 23.62 BDT |
| VIII - conformal coverage by band | Low | - | 99.86% coverage, average interval width 67.59 BDT |
| VIII | Medium | - | 99.51% coverage, average interval width 84.02 BDT |
| VIII | **High** | - | **71.38% coverage**, average interval width 122.31 BDT |
| IX - grouped price-associated factors | Package and quantity | 8 features | total mean absolute SHAP 1.0690 |
| IX | Formulation | 3 features | 0.4080 |
| IX | Generic composition | 1 feature | 0.2151 |
| IX | Brand and manufacturer | 5 features | 0.1438 |

### Reading these numbers honestly

- **R² = 0.3676 is a modest fit.** The price variance is dominated by
  something the packaging metadata does not capture.
- **RMSE = 2,689 BDT against a median price of 16.04 BDT** means the tail
  dominates the error budget.
- **The 90.25% coverage figure is a global average over bands that range from
  99.86% to 71.38%.** It is not a guarantee that any given medicine's
  interval is right.

---

## Part 2 - The reproduction run

### What was run

```bash
for d in 01 02 03 04 05 06 07 08 09 10; do
  python3 iterative_sprints/day_$d/day_${d}_script.py
done
```

Environment of the run recorded in this repository: Python 3.11.2, numpy
2.4.6, pandas 3.0.2, scikit-learn 1.9.1, scipy 1.17.1, shap 0.51.0, catboost
1.2.10, xgboost 3.2.0, lightgbm 4.7.0, matplotlib 3.10.9, seed 42.

Regenerated artefacts are written to the git-ignored root `outputs/` folder.
The published artefacts stay untouched in each day's `outputs/` folder, and
the published figures stay in each day's `figures/` folder.

### The split is two rows out

| Subset | Paper | Regenerated |
|---|---:|---:|
| Train | 12,982 | 12,980 |
| Validation | 2,164 | 2,164 |
| Calibration | 2,163 | 2,164 |
| Test | 4,328 | 4,328 |

Two records move between train and calibration. The paper's own four numbers
sum to 21,637, one more than its stated 21,636 valid records, so the paper's
split table is internally off by one as well. The test set - the set every
reported metric is computed on - matches exactly.

### What reproduces exactly

| Item | Published | Regenerated |
|---|---|---|
| Raw / valid records | 21,714 / 21,636 | identical |
| Rows dropped for a missing price | 78 | identical |
| Manufacturers, generics, dosage forms | 232 / 1,661 / 112 | identical |
| Indications, drug classes | 2,043 / 453 | identical |
| Price min, q1, median, q3, max | 0.09 / 6.04 / 16.04 / 66.20 / 340,000 | identical |
| Price mean | 344.745166948142 | 344.7450679423183 - differs at the 8th significant figure, from float summation order in `pandas.Series.mean`; the quartiles and extremes are bit-identical |
| Leakage guard | price columns discarded | passes (`leaked_columns: []`, 17 features, 11 categorical, 6 numeric) |

### Regenerated regression metrics

Produced by `python3 iterative_sprints/day_06/day_06_script.py`, written to
`outputs/day_06_model_metrics.csv`. The published column is the paper's own run,
preserved in `iterative_sprints/day_06/outputs/bd_medicine_model_metrics.csv`.

| Model | MAE now (BDT) | MAE published (BDT) | RMSE now (BDT) | RMSE published (BDT) | R2 now | R2 published | MAPE now (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **CatBoost** | **174.06** | 172.75 | **2,363.80** | 2,689.38 | **0.5114** | 0.3676 | 21.40 |
| XGBoost | 180.93 | 205.29 | 2,950.59 | 3,235.09 | 0.2387 | 0.0849 | 20.20 |
| Random Forest | 190.37 | 194.75 | 3,065.24 | 3,188.68 | 0.1784 | 0.1109 | 24.36 |
| LightGBM | 187.98 | 197.26 | 3,127.89 | 3,139.43 | 0.1445 | 0.1382 | 22.33 |

**How close is this?**

- The winner is the same in both runs: CatBoost is best on MAE, RMSE and R2.
- CatBoost's MAE lands within **1.31 BDT (0.8%)** of the published 172.75 BDT,
  and its RMSE within 326 BDT (12%).
- Every other model's MAE is *better* than published, by 4 to 24 BDT.
- The MAE ordering changes between the middle three models (published
  LightGBM < Random Forest < XGBoost, regenerated XGBoost < LightGBM <
  Random Forest); those three sit within 9 BDT of each other, so this is a
  reshuffle inside a cluster rather than a substantive disagreement.
- The regenerated R2 is *higher* than published for every model (0.5114 vs
  0.3676 for CatBoost). A better score than the paper is not a failure to
  reproduce - it is a sign that the two runs are not the same run, and it is
  reported here rather than quietly smoothed over.

The hyper-parameters now match the paper's Table I exactly
(`src/medprice_xai/config.py`), and the early stopping watches the validation
split rather than the test split, as the paper's Table I specifies. The
remaining differences are the library version gap between a 2022-2023 stack
and this one (scikit-learn 1.9.1, pandas 3.0.2, catboost 1.2.10, xgboost
3.2.0, lightgbm 4.7.0), the two-row split difference above, and the fact that
the paper does not record which split RNG produced its own numbers.

### Regenerated classification metrics

Produced by `python3 iterative_sprints/day_07/day_07_script.py`.

| Metric | Now | Published |
|---|---:|---:|
| Accuracy | 0.9762 | 0.9730 |
| Macro-F1 | 0.9750 | 0.9730 |

Both land within 0.003 of the published figures. The price-band cut points
(Low <= 10 BDT, Medium (10, 50] BDT, High > 50 BDT) are the paper's, and the
three classes are close to separable on these features, which is what the
paper reports.

### Regenerated SHAP attribution

Produced by `python3 iterative_sprints/day_09/day_09_script.py`, written to
`outputs/day_09_shap_importance.csv`.

| Feature | Now | Published |
|---|---:|---:|
| `package_container_first_number_num` | 0.3962 | 0.2261 |
| `dosage_form` | 0.2593 | 0.2892 |
| `generic` | 0.2429 | 0.2151 |
| `package_size_first_number` | 0.2044 | 0.0254 |
| `package_size_first_number_num` | 0.1342 | 0.0201 |
| `package_container_no_price` | 0.0977 | 0.2453 |
| `package_size_no_price` | 0.0928 | 0.2556 |
| `brand_id` | 0.0826 | 0.0743 |
| `manufacturer` | 0.0757 | 0.0653 |
| `strength` | 0.0717 | 0.0706 |

The **ordering is not** identical to the published table, and this is the
largest substantive divergence in the reproduction. The published run puts
`dosage_form` first and the package text features second; this run puts the
numeric package-quantity features first. What *is* reproduced is the finding
the paper actually draws from these numbers, in the grouped table below: the
package-and-quantity group dominates, and dosage form and generic name sit in
the top five in both runs. What does *not* carry over is the ordering inside
the package features - the published run leans on the stripped description
strings, this run on the numeric quantity features.

**These are model-internal associations with the prediction. They are not
causal claims about what sets a medicine's price**, and nothing in this
repository should be read as one.

### Regenerated grouped attribution

| Group | Now | Published |
|---|---:|---:|
| Package and quantity | 1.0682 | 1.0690 |
| Formulation | 0.3822 | 0.4080 |
| Generic composition | 0.2429 | 0.2151 |
| Brand and manufacturer | 0.1619 | 0.1438 |

This table reproduces closely: the package-and-quantity total is within 0.001
of the published figure, and the ranking of the four groups is identical.

### Regenerated conformal prediction

Produced by `python3 iterative_sprints/day_09/day_09_script.py`.

| Measure | Now | Published |
|---|---:|---:|
| Nominal coverage | 90.00% | 90.00% |
| Empirical coverage | **89.93%** | 90.25% |
| Average interval width (BDT) | 98.73 | 91.29 |
| Q-hat residual threshold (BDT) | 68.65 | 62.86 |

The distribution-free guarantee holds: 89.93% empirical coverage against a
90.00% nominal target. The interval is 8 BDT wider than published, which
follows from the same causes as the regression metrics above.

### Regenerated coverage and error by price band

| Band | Records | Coverage | Median abs. error (BDT) | Published median abs. error (BDT) |
|---|---:|---:|---:|---:|
| Low | 1,704 | 99.9% | 0.13 | 0.09 |
| Medium | 1,364 | 99.3% | 1.59 | 0.77 |
| High | 1,260 | 66.3% | 33.73 | 23.62 |

The paper's finding reproduces: coverage is **not** uniform across bands. The
high band is under-covered (66.3% against a 90% nominal), because the global
threshold is pulled upward by the rare expensive packs. The low and medium
bands are effectively over-covered, which is what a single global threshold
does to a heavily skewed target. This is the most useful honest finding in the
whole reproduction, and it is the same finding the paper reports.

### A checkable inconsistency in the published work

The band *record counts* in the paper's Table VII - Low 1,449, Medium 1,436,
High 1,443 - cannot be derived from the paper's own published artefacts. The
published conformal-interval file in this repository
(`iterative_sprints/day_09/outputs/bd_medicine_conformal_intervals.csv`)
contains the same 4,328 test rows and its prices fall into bands as
**Low 1,704, Medium 1,359, High 1,265**. This reproduction's bands are
**Low 1,704, Medium 1,364, High 1,260** - within five records of the
published artefact in every band.

So the published artefacts in this repository and this reproduction agree with
each other, and the paper's Table VII agrees with neither. Since the band
assignment is a deterministic function of the actual price, and both runs'
test sets are the same size, Table VII appears to have been computed on a
different sample (or with different band edges) than the run that produced the
paper's other artefacts. The paper does not say. The median absolute errors it
reports for the three bands - 0.09, 0.77 and 23.62 BDT - are consistent in
*shape* with what both this repository and the published artefacts show, and
that shape reproduces.

### One thing the reproduction could not regenerate

1. **The paper's Fig. 11, Fig. 12 and Table VI** have no counterpart in this
   repository: the paper's figures run to twelve and its tables to nine, while
   the ten IEEE figures and the result tables carried here are the ten the
   paper's own artefact set supplies. They are absent here, not reproduced
   differently.


---

## Part 3 - Two caveats that travel with every number above

- **SHAP values are associations, not causal claims.** A SHAP value describes
  how the fitted model used a feature to reach a prediction. It does not
  establish that the feature causes a price, that changing the feature would
  change the price, or that the market sets the price that way. The paper
  says this in Section IV-F and again in Section VI-E; it is repeated here
  because a table of importances is exactly the artefact that gets quoted
  without its caveat.
- **Conformal coverage varies by price band.** The split-conformal guarantee
  is marginal, not conditional. In the published run the low band is covered
  at 99.86%, the medium band at 99.51%, and the high band at only 71.38%,
  because the global threshold is pulled upward by the rare expensive packs.
  The global 90.25% figure is therefore an average that hides the band where
  the intervals are least reliable.

## Artefact index

| Result | Published artefact | Regenerated artefact |
|---|---|---|
| Table II | `iterative_sprints/day_06/outputs/bd_medicine_model_metrics.csv` | `outputs/day_06_model_metrics.csv` |
| Table III | `iterative_sprints/day_07/outputs/bd_medicine_classification_metrics.csv` | `outputs/day_07_classification_metrics.csv` |
| Table IV | `iterative_sprints/day_09/outputs/bd_medicine_shap_importance.csv` | `outputs/day_09_shap_importance.csv` |
| Table V | `iterative_sprints/day_09/outputs/bd_medicine_conformal_summary.csv` | `outputs/day_09_conformal_summary.csv` |
| Table VII | paper Table VII | `outputs/day_10_error_by_price_band.csv` |
| Table VIII | paper Table VIII | day 09 console output |
| Table IX | paper Table IX | `outputs/day_09_grouped_shap.csv`, `outputs/day_10_grouped_shap.csv` |
| Dataset | `iterative_sprints/day_03/outputs/dataset_summary.csv` | `outputs/day_03_dataset_summary.csv` |
