# Reproducibility - Medprice-XAI-BD

How to reproduce the published results end to end: the environment, the seed,
the ten commands, what each day writes, how long it takes, and exactly where
a rerun stops being bit-identical.

---

## 1. Environment

The run recorded in this repository (`outputs/day_01_environment.json` and
`outputs/day_10_reproducibility_manifest.json`):

| Component | Version |
|---|---|
| Python | 3.11.2 |
| numpy | 2.4.6 |
| pandas | 3.0.2 |
| scikit-learn | 1.9.1 |
| scipy | 1.17.1 |
| shap | 0.51.0 |
| catboost | 1.2.10 |
| xgboost | 3.2.0 |
| lightgbm | 4.7.0 |
| matplotlib | 3.10.9 |
| joblib | 1.6.0 |
| seed | 42 |

The CI workflow (`.github/workflows/ci.yml`) tests against Python 3.11 and
3.12. Python 3.10 is not a supported target: the dependency floors in
`requirements.txt` (numpy 2.4, pandas 3.0) publish no wheels for 3.10, so
`pyproject.toml` declares `requires-python = ">=3.11"`.

`pandas` 3.x is worth a note: it infers text columns as the `str` dtype rather
than `object`, so the feature builder checks for both
(`src/medprice_xai/features.py`). On an older pandas the same code path
selects `object` and behaves identically.

## 2. The seed

**42**, defined once in `src/medprice_xai/config.py`:

```python
SEED = 42
```

It is threaded into `four_way_split(...)`, every scikit-learn estimator,
CatBoost (`random_seed`), the SHAP sample (`X_test.sample(..., 
random_state=seed)`) and the day scripts. Changing `SEED` in that one file
moves the whole pipeline together - which is also the quickest way to see how
much of a published number depends on the split.

## 3. Install

```bash
pip install -r requirements.txt

# optional, for the library as an installed package:
pip install -e .
```

`requirements.txt` carries the runtime floors this repository was verified
against, plus the lint and test tooling the CI workflow needs. Two extras are
**optional** and are not needed to reproduce the paper's numbers: `tabpfn`
and `sentence-transformers` (the day 08 extensions).

## 4. The ten commands, in order

```bash
python3 iterative_sprints/day_01/day_01_script.py
python3 iterative_sprints/day_02/day_02_script.py
python3 iterative_sprints/day_03/day_03_script.py
python3 iterative_sprints/day_04/day_04_script.py
python3 iterative_sprints/day_05/day_05_script.py
python3 iterative_sprints/day_06/day_06_script.py
python3 iterative_sprints/day_07/day_07_script.py
python3 iterative_sprints/day_08/day_08_script.py
python3 iterative_sprints/day_09/day_09_script.py
python3 iterative_sprints/day_10/day_10_script.py
```

or

```bash
for d in 01 02 03 04 05 06 07 08 09 10; do
  python3 iterative_sprints/day_$d/day_${d}_script.py
done
```

The order matters: day 10 loads `outputs/best_model.joblib`, which day 06
writes, and refuses to run without it.

## 5. Runtime per day

Measured on a 2-core container (the CI class of machine), so the boosted-tree
days dominate. These are wall-clock timings from an actual run of the ten
commands below:

| Day | Work | Approx. runtime |
|---:|---|---:|
| 01 | version and environment record | 12 s |
| 02 | load and profile six CSVs | 11 s |
| 03 | corpus composition and price statistics | 9 s |
| 04 | price extraction and feature build | 12 s |
| 05 | split, distribution, manufacturer counts, two figures | 16 s |
| 06 | four regressors on 12,980 rows | 351 s (~6 min) |
| 07 | three-class CatBoost classifier | 239 s (~4 min) |
| 08 | graph construction and statistics | 5 s |
| 09 | SHAP attribution and conformal prediction | 214 s (~3.5 min) |
| 10 | error analysis and manifest | 11 s |

Whole sprint, end to end: **~15 minutes**.

Days 06, 07 and 09 are the slow ones and they scale with the number of cores
available: the Random Forest, XGBoost and LightGBM estimators are all built
with `n_jobs=-1`, so they take every core the machine offers.

## 6. What each day writes

| Day | Published artefacts (kept) | Regenerated artefacts (git-ignored) |
|---:|---|---|
| 01 | `day_01/outputs/figures_manifest.csv` | `outputs/day_01_environment.json` |
| 02 | - | `outputs/day_02_dataset_load.json` |
| 03 | `day_03/outputs/dataset_summary.csv`, `day_03/figures/Fig_2_Dataset_Composition.png` | `outputs/day_03_dataset_summary.csv` |
| 04 | - | `outputs/day_04_extraction_report.json`, `outputs/day_04_feature_manifest.json` |
| 05 | `day_05/figures/Fig_3_Price_Distribution.png`, `Fig_4_Top_Manufacturers.png` | `outputs/day_05_split_report.json`, `outputs/day_05_price_distribution.csv`, `outputs/day_05_top_manufacturers.csv`, `outputs/figures/day_05_*.png` |
| 06 | `day_06/outputs/bd_medicine_model_metrics.csv`, `day_06/figures/Fig_5_Model_Comparison.png`, `Fig_7_Actual_vs_Predicted.png` | `outputs/day_06_model_metrics.csv`, `outputs/best_model.joblib`, `outputs/figures/day_06_*.png` |
| 07 | `day_07/outputs/bd_medicine_classification_metrics.csv`, `day_07/figures/Fig_9_Category_Classification.png` | `outputs/day_07_classification_metrics.csv`, `outputs/figures/day_07_category_performance.png` |
| 08 | - | `outputs/day_08_graph_statistics.json` |
| 09 | `day_09/outputs/bd_medicine_shap_importance.csv`, `bd_medicine_conformal_summary.csv`, `bd_medicine_conformal_intervals.csv`, `day_09/figures/Fig_6_SHAP_Feature_Importance.png`, `Fig_8_Conformal_Intervals.png`, `Fig_10_Conformal_Coverage.png` | `outputs/day_09_shap_importance.csv`, `outputs/day_09_grouped_shap.csv`, `outputs/day_09_conformal_summary.csv`, `outputs/day_09_conformal_intervals.csv`, `outputs/figures/day_09_*.png` |
| 10 | - | `outputs/day_10_error_by_price_band.csv`, `outputs/day_10_grouped_shap.csv`, `outputs/day_10_reproducibility_manifest.json` |

**Published versus regenerated.** The published artefacts in each day's
`outputs/` folder are the paper's own run of this pipeline. They are kept
unchanged. A regeneration writes to the root `outputs/` folder, which is
git-ignored, so the two never collide and the published record is never
overwritten by a rerun.

## 7. The day 10 manifest

`outputs/day_10_reproducibility_manifest.json` is the artefact to quote when
asking "what exactly produced these numbers". It records:

- the seed;
- the Python version and the platform string;
- the versions of numpy, pandas, scikit-learn and matplotlib;
- the dataset source, the raw and valid record counts, and the median price;
- the realised split sizes;
- the winning model label;
- the list of sprint scripts;
- every artefact found under `outputs/`, with its path and size in bytes.

It does **not** record the fitted model itself - that is `outputs/best_model.joblib`,
written by day 06 and loaded by day 10.

## 8. Where a rerun stops being bit-identical

Honest list, in rough order of how much each one moves a number:

1. **Library versions.** Boosted-tree libraries change their default
   behaviour between minor releases, and `pandas` 3.x changed string dtype
   inference. A metric can move in the third decimal place. This is why
   `requirements.txt` pins floors and why the manifest records versions.
2. **Thread scheduling in the `n_jobs=-1` estimators.** Random Forest, XGBoost
   and LightGBM fit their trees in parallel; the reduction order of the
   floating-point sums differs between runs and between core counts. This
   does not change the model materially, but it can change the last digits of
   an RMSE.
3. **CatBoost's own thread count** has the same effect, and CatBoost's
   `use_best_model=True` early stopping can stop at a different iteration when
   the evaluation score is flat.
4. **BLAS threading** in the scikit-learn preprocessing pipeline (the
   `StandardScaler` and the one-hot encoder).
5. **The split itself.** The seed is fixed, but if the row order of the
   input ever changes - a different export, a re-scrape, a reordering of the
   CSV - `train_test_split` assigns different rows to the subsets, and every
   downstream number moves. The published run and this reproduction do not
   select the same test rows: the index sets in
   `iterative_sprints/day_09/outputs/bd_medicine_conformal_intervals.csv` and
   `outputs/day_09_conformal_intervals.csv` differ, even though both hold 4,328
   rows, the split sizes match and the seed is the same. Their band counts
   agree to within five records per band, so the two test sets are near
   identical in composition but not identical. This is the single largest
   source of variation
   between the paper's run and this repository's run, and the reason the
   split sizes are reported side by side in the README.
6. **Nothing else, in principle.** The extraction and cleaning steps are
   pure functions of the input file, and there is no sampling anywhere in
   the pipeline outside the fixed-seed estimators.

## 9. No network access is needed

The pipeline is entirely local: it reads the CSVs under `data/`, trains,
writes artefacts and draws figures. Nothing downloads, nothing calls an API,
and the two optional extensions (`tabpfn`, `sentence-transformers`) are the
only components that would need model weights fetched from the network -
which is exactly why they are optional and not on the critical path.

`matplotlib` runs with the `Agg` backend (`iterative_sprints/common.py`), so
no display is needed.

## 10. Known blockers in the committed code

- **CI refers to the old package name.** `.github/workflows/ci.yml` runs
  `pytest -q --cov=medxai`, but the package is now `medprice_xai` (under
  `src/`), so the `--cov` target measures nothing. The workflow file has to be
  edited by someone with write access to `.github/workflows/`; the change is
  one word.

This one blocker is recorded here rather than fixed, because the app token in
use cannot write to `.github/workflows/`. It is also listed in the README's
*Deviations from the paper* section.
