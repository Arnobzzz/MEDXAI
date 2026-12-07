# Methodology - Medprice-XAI-BD

The full method, from the raw export to the published tables. Every constant
quoted here lives in code; the file and line reference is given so it can be
checked rather than believed.

---

## 0. Pipeline at a glance

```
raw CSV export
   |  io.load_tables / standardize_columns        (day 02)
   v
extraction.build_clean_table   -> target_price   (day 04)
   |
   v
features.build_features        -> 17 features    (day 04)
   |
   v
splits.four_way_split                           (day 05)
   |
   +--> models.train_regressors   (CatBoost et al.)      (day 06)  -> Table II
   +--> models.train_classifier   (CatBoost 3-class)     (day 07)  -> Table III
   +--> explain.shap_importance / grouped_importance      (day 09)  -> Table IV, IX
   +--> conformal.split_conformal (split conformal)      (day 09)  -> Table V, VIII
   +--> error analysis by price band                     (day 10)  -> Table VII
```

## 1. Data loading and column standardisation

`src/medprice_xai/io.py`

- `read_csv_safely(path)` reads with UTF-8 and `encoding_errors="ignore"`,
  falling back to latin1 if that fails. The exports contain non-ASCII
  characters (Bengali text, en-dashes) and inconsistent quoting.
- `standardize_columns(df)` lowercases every column name and collapses every
  run of non-alphanumeric characters to a single underscore. The raw export
  has `brand id`, `Package Size`, `package container`; after standardisation
  these become `brand_id`, `package_size`, `package_container`.
- `load_tables(root)` walks every `*.csv` under the dataset directory and
  keys the frames by file stem, so the six exports arrive as
  `medicine`, `generic`, `indication`, `manufacturer`, `drug_class`,
  `dosage_form`.
- `find_col(df, include_any=..., exclude_any=...)` locates a column by keyword
  rather than by hard-coded spelling, so a differently-named export does not
  silently break the price lookup.

## 2. Price extraction

`src/medprice_xai/extraction.py`

The dataset has no price column. Prices are embedded in package free text as
Bangladeshi Taka amounts. The rule:

> **Take the first Taka amount in `package_container`.**

```python
TAKA_SIGN = "\u09f3"
PRICE_PATTERN = re.compile(TAKA_SIGN + r"\s*([0-9][0-9,]*(?:\.[0-9]+)?)")

def extract_taka_amount(text) -> float:
    match = PRICE_PATTERN.search(str(text))
    ...  # float(match.group(1).replace(",", ""))
```

Thousands separators are stripped before the float conversion; a record with no
match yields `NaN`.

### 2.1 Why the first amount and not the last

The rule was fixed empirically, against the published dataset statistics.
Applying both candidate rules to the same 21,714 rows of
`data/bd_medicine_dataset/medicine.csv`:

| Statistic | First amount | Last amount | Published (paper) |
|---|---:|---:|---:|
| min | 0.09 | 0.20 | 0.09 |
| q1 | 6.04 | 100.30 | 6.04 |
| median | 16.04 | 220.00 | 16.04 |
| mean | 344.745 | 889.687 | 344.745 |
| q3 | 66.20 | 360.00 | 66.20 |
| max | 340,000 | 340,000 | 340,000 |

The first amount reproduces **all six** published statistics; the last amount
reproduces none of them. The later amounts in a string are pack prices (for
example `"500 mg vial: ৳ 28.43,(5's pack: ৳ 142.15),"` - 28.43 is the vial,
142.15 is a five-pack). Using them shifts the median by a factor of 13.7.

### 2.2 Row accounting

`build_clean_table(med)` extracts the price, drops rows with no parsable
amount, then drops rows with a non-positive price, and returns a report of
every count:

| Stage | Rows |
|---|---:|
| raw_rows | 21,714 |
| rows_without_price | 78 |
| rows_non_positive | 0 |
| valid_rows | 21,636 |

The report is written to `outputs/day_04_extraction_report.json`, so the loss
of 78 rows is visible in the artefacts rather than only in the console.

## 3. Leakage-free feature engineering

`src/medprice_xai/features.py`

The package fields carry the price inside free text. Handing that text to a
model is target leakage: the model reads the answer. So the price is stripped
and replaced by features that describe the package without naming its price.

For each column in `PACKAGE_COLUMNS = ("package_container", "package_size")`:

| Engineered feature | Definition |
|---|---|
| `<col>_no_price` | the description with every Taka amount removed |
| `<col>_no_price_num` | the first number of that stripped description |
| `<col>_first_number` | the first number of the raw description (as text) |
| `<col>_first_number_num` | the same number, numeric |

Plus `strength_num` - the first number parsed out of the `strength` field
(for example `4 mg/5 ml` -> `4`).

Then three columns are dropped outright and can never reach a model:

```python
LEAKAGE_COLUMNS = ("target_price", "package_container", "package_size")
```

### 3.1 The 17-feature matrix

Read from `outputs/day_04_feature_manifest.json` (regenerated) and
`iterative_sprints/day_04/outputs/` (published run) - identical.

**11 categorical**

`brand_name`, `type`, `slug`, `dosage_form`, `generic`, `strength`,
`manufacturer`, `package_container_no_price`, `package_container_first_number`,
`package_size_no_price`, `package_size_first_number`

**6 numeric**

`brand_id`, `package_container_no_price_num`,
`package_container_first_number_num`, `package_size_no_price_num`,
`package_size_first_number_num`, `strength_num`

### 3.2 The leakage guard

`leakage_report(columns, categorical, numeric)` intersects the feature list
with `LEAKAGE_COLUMNS` and returns a report including `"ok": true` and an
empty `"leaked_columns"`. The day_04 script fails the run (exit code 1) if
the guard fails, so a leak stops the sprint rather than producing a plausible
number. The guard is a set intersection over column names - it is cheap, and
it is the only automated check standing between a sloppy edit and a
meaningless R-squared.

### 3.3 Text normalisation

Categorical values are passed through `clean_text_value`, which trims
whitespace and collapses blanks and null markers (`nan`, `none`, `null`)
to the literal string `Unknown`. Missing is not zero.

## 4. The four-way split

`src/medprice_xai/splits.py`, `SPLIT_FRACTIONS` in `config.py`.

| Subset | Fraction | Purpose |
|---|---:|---|
| train | 60% | fitting |
| validation | 10% | hyper-parameter selection, early stopping |
| calibration | 10% | conformal non-conformity scores only |
| test | 20% | final unbiased evaluation |

The implementation first holds out the test set (`train_test_split` with
`test_size=0.20`), then splits the remainder so that validation and
calibration each come to 10% *of the original total* - that is 12.5% of what
is left over - and finally peels calibration off the training pool. Index
arrays are sorted before use.

**Why a fourth subset.** The conformal threshold has to be computed on
residuals of a model that never saw the residual rows. If the calibration set
were reused for fitting, or for tuning, the non-conformity scores would be
optimistically small and the intervals would be too narrow. This is the
reason the paper splits four ways rather than three, and it is why the
validation set cannot be folded into the calibration set either.

Seed: **42**, set once in `src/medprice_xai/config.py` and threaded through
every estimator.

## 5. The log1p target

`src/medprice_xai/features.py`:

```python
y_price = frame["target_price"].astype(float)
y_log = np.log1p(y_price)
```

Medicine prices are multiplicatively distributed: the median is 16.04 BDT and
the maximum is 340,000 BDT, four orders of magnitude apart. A pack at 3 BDT
and a pack at 300 BDT differ by a factor, not by an amount. Fitting on raw
BDT lets the expensive tail dominate a squared-error objective and drags the
fitted values toward the cheap majority. `log1p` (rather than `log`) keeps
the zero point finite, and the model is scored on the BDT scale by
exponentiating the prediction before the metrics are computed -
`evaluate_log_predictions` in `src/medprice_xai/models.py`.

## 6. The four regressors

`src/medprice_xai/models.py`, hyper-parameters in `config.MODEL_PARAMS`.

Random Forest, XGBoost and LightGBM are fitted inside a scikit-learn
`Pipeline` whose first step is a `ColumnTransformer`:

- numeric block: `SimpleImputer(strategy="median")` then `StandardScaler`
- categorical block: `OneHotEncoder(handle_unknown="ignore", min_frequency=5)`

CatBoost is fitted on the raw frame with its native categorical handling
(`cat_features` indices), because ordered boosting on high-cardinality
categoricals is the reason it wins.

### 6.1 Hyper-parameters used by this repository

These are the values in `config.MODEL_PARAMS`, and they are
**exactly the ones the paper's Table I lists** - `config.py` says so
in as many words:

| Model | Parameters |
|---|---|
| RandomForest | `n_estimators=500`, `max_depth=15`, `min_samples_split=5`, `min_samples_leaf=2`, `n_jobs=-1` |
| XGBoost | `n_estimators=1000`, `max_depth=6`, `learning_rate=0.05`, `subsample=0.8`, `colsample_bytree=0.8`, `objective="reg:squarederror"` |
| LightGBM | `n_estimators=1000`, `num_leaves=31`, `learning_rate=0.05`, `feature_fraction=0.8`, `bagging_fraction=0.8` |
| CatBoost | `iterations=1000`, `learning_rate=0.05`, `depth=6`, `l2_leaf_reg=3.0`, `loss_function="RMSE"`, `early_stopping_rounds=100` |

The conformal model (`CONFORMAL_MODEL_PARAMS`) is the same CatBoost:
`iterations=1000`, `learning_rate=0.05`, `depth=6`, `l2_leaf_reg=3.0`. It is fitted with the **validation**
split watching early stopping, leaving the calibration split untouched for
the non-conformity scores.

### 6.2 Early stopping watches the validation split, never the test split

`train_regressors` and `train_classifier` both take the validation rows
as their CatBoost `eval_set` with `use_best_model=True`. The test rows are read
once, at the end, to score a model that is already frozen.

This matters more than it sounds. The paper's Table I assigns the validation
set to "hyperparameter tuning and early stopping", and that is what the code
does. Letting early stopping watch the test labels instead would leak them
into model selection and inflate every reported metric - a failure mode that
is easy to miss precisely because the numbers come out *better*.


### 6.3 Metrics

`evaluate_log_predictions` exponentiates the log-space prediction (`expm1`,
clipped at 0) and reports MAE, RMSE, R-squared and MAPE **in BDT**, so every
reported error is a number of Taka and not a number of log-Taka.

## 7. The classification task

`src/medprice_xai/models.py::train_classifier`.

- CatBoostClassifier with the paper's CatBoost hyper-parameters:
  `iterations=1000`, `learning_rate=0.05`, `depth=6`, `l2_leaf_reg=3.0`,
  `loss_function="MultiClass"`, `eval_metric="MultiClass"`, `early_stopping_rounds=100`, native
  categorical features.
- It early-stops on the **validation** split and is scored once, on the test
  split.
- Target: the price band, from `price_bands(y_price)`.

| Band | Rule |
|---|---|
| Low | `price <= 10.00` BDT |
| Medium | `10.00 < price <= 50.00` BDT |
| High | `price > 50.00` BDT |

The thresholds are the paper's (Section IV-E) and are cut from the empirical
distribution of the target.

Reported metrics: accuracy and macro-F1.

## 8. Split conformal prediction

`src/medprice_xai/conformal.py`. The procedure, exactly as the paper states
it (Section IV-F):

1. train the regression model on the training set;
2. compute non-conformity scores on the **calibration** set as absolute
   residuals `|y - y_hat|`;
3. take the `(1-alpha)(1 + 1/n)` quantile of those residuals as the conformal
   threshold `Q-hat`;
4. build every test interval as `[y_hat - Q-hat, y_hat + Q-hat]`, with the
   lower bound clipped at 0 because a price cannot be negative.

```python
def conformal_threshold(scores, alpha=CONFORMAL_ALPHA):
    n = len(scores)
    q_level = min(1.0, math.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(scores, q_level, method="higher"))
```

With `alpha = 0.10` (`CONFORMAL_ALPHA`) the nominal coverage is 90%. The
`method="higher"` makes the threshold conservative.

The guarantee is distribution free: it holds whatever the price distribution
looks like, provided the calibration set was not used for fitting. It does
**not** promise uniform coverage across subgroups - see the coverage-by-band
table in [RESULTS.md](RESULTS.md), where the high-price band is materially
under-covered.

## 9. SHAP attribution

`src/medprice_xai/explain.py`.

`shap_importance(model, X_test, categorical)` builds a CatBoost `Pool`
with the categorical indices and calls
`model.get_feature_importance(pool, type="ShapValues")`. The last column
of that matrix is the expected value, not a feature attribution, so it is
dropped; the mean absolute value of each remaining column is the reported
importance. The sample is 1,000 test rows, drawn with the seed.

Using CatBoost's own SHAP implementation rather than the `shap` package
keeps the attributions consistent with the model that actually ships and
avoids refitting a surrogate.

### 9.1 The four feature groups

`FEATURE_GROUPS` in `explain.py`:

| Group | Members |
|---|---:|
| Package and quantity | 8 |
| Formulation | 3 |
| Generic composition | 1 |
| Brand and manufacturer | 5 |

`grouped_importance()` sums the member importances per group. The paper
reports this as Table IX.

**These are model-internal associations, not causal claims.** A SHAP value
describes how the fitted model used a feature, not how the pharmaceutical
market sets a price. The paper says so explicitly, and the caveat travels
with the numbers in every artefact here.

## 10. The heterogeneous graph

`iterative_sprints/day_08/day_08_script.py`.

The medicine table is not flat. A medicine connects to a generic, a generic to
a drug class and to indications, a medicine to a manufacturer and to a
dosage form. That is a heterogeneous graph - five node types, not a
bipartite one - and it is the natural input for the Graph Transformer
extension of the research notebook.

Counts on the cleaned table (`outputs/day_08_graph_statistics.json`):

| Node type | Count |
|---|---:|
| medicine | 21,636 |
| generic | 1,650 |
| manufacturer | 230 |
| dosage_form | 112 |
| **total nodes** | **23,628** |

| Edge type | Count |
|---|---:|
| medicine -> generic | 21,636 |
| medicine -> manufacturer | 21,636 |
| medicine -> dosage_form | 21,636 |
| generic -> drug_class | 453 |
| generic -> indication | 2,043 |
| **total edges** | **67,404** |

The generic and manufacturer node counts are lower here than the raw table's
232 / 1,661 because the graph is built on the 21,636 *clean* rows, i.e. after
the 78 unpriced records were dropped.

## 11. The conformal model, and where its artefacts land

`iterative_sprints/day_09/day_09_script.py` imports `CONFORMAL_MODEL_PARAMS`
from the package root:

```python
from medprice_xai import (CONFORMAL_ALPHA, CONFORMAL_MODEL_PARAMS, ...)
```

`src/medprice_xai/__init__.py` re-exports that name alongside
`CONFORMAL_ALPHA`, so `day_09_script.py` imports it directly from the package
root.

It did not, at one point. The package root exported `CONFORMAL_ALPHA` but not
`CONFORMAL_MODEL_PARAMS`, and day 09 raised `ImportError` before writing
anything. That was found while reproducing the sprint, and fixed by adding the
name to the package's import list and `__all__`. It is recorded here because
it is the kind of one-line breakage that costs a reader an afternoon.

The day 09 artefacts come in two sets: the published ones in
`iterative_sprints/day_09/outputs/`, which are the paper's own run, and the
regenerated ones in the git-ignored root `outputs/` folder.

## 12. What the method deliberately does not do

- It does not claim causality from SHAP values.
- It does not quote a global coverage number without also reporting coverage
  per price band.
- It does not train on the raw package text that carries the price.
- It does not impute missing prices; unpriced records are dropped and counted.
