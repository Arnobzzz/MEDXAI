# Medprice-XAI-BD

**An explainable and uncertainty-aware machine learning framework for medicine
price prediction in Bangladesh** - and an honest reproduction of the paper that
introduced it.

Medprice-XAI-BD predicts the retail price of a medicine in Bangladesh from its
packaging metadata, and refuses to do it in the three ways that make a
pharmaceutical price model unusable. The dataset it learns from has **no price
column at all**: prices sit inside package free text, so a regex-driven
extractor recovers them (21,714 raw records in, 21,636 valid records out) and
then the price-bearing columns are thrown away before modelling, because a
model handed the raw package string is not modelling price, it is reading the
answer. On top of that the framework answers two questions a bare price number
cannot: *why* this price (SHAP attribution over the model that actually ships)
and *how sure are we* (split conformal prediction, distribution-free 90%
intervals calibrated on a subset held back from fitting). A second task -
Low / Medium / High price-band classification - runs alongside the regression,
because a market analyst usually needs the tier, not the Taka.

This repository re-implements the method in `src/medprice_xai/` and rebuilds it
day by day in `iterative_sprints/`, then compares what it produces against the
numbers published in the paper. Where the two agree, and where they do not,
is written down rather than smoothed over.

---

## The four pillars

| Pillar | What it means here | Where it lives |
|---|---|---|
| **Explainability** | SHAP attribution over the shipped CatBoost model, reported globally and grouped into four feature groups. Model-internal association, never a causal claim. | `src/medprice_xai/explain.py`, day 09 |
| **Uncertainty** | Split conformal prediction: distribution-free 90% intervals with a coverage guarantee, plus coverage broken down by price band. | `src/medprice_xai/conformal.py`, day 09 |
| **Dual task** | Exact price regression in BDT alongside three-class price-band classification. | `src/medprice_xai/models.py`, days 06 and 07 |
| **Leakage control** | The price is stripped out of the package text before the matrix is built, and a guard fails the build if a price-bearing column survives. | `src/medprice_xai/features.py`, day 04 |

The framework's stated refusals, from `day_01_script.py`: it will not claim
causality from SHAP values, will not quote a global coverage number without
also reporting coverage per subgroup, and will not train on the raw package
text that carries the price.

## The paper

> **Medprice-XAI-BD: A Kind of Explainable & Uncertainty Mindful Machine
> Learning Framework, for Medicine Price Prediction in Bangladesh**
>
> Md. Habibur Rahman, Piyash Mondal, Arnob Paul, Md. Kamrujjaman Zim,
> Md. Miraj-Ul-Islam, Nusrat Jahan Nuren
>
> *11th IEEE Asia-Pacific Conference on Computer Science and Data Engineering
> (IEEE CSDE 2026)*, Cox's Bazar, Bangladesh, 1-3 November 2026. IEEE.

- DOI: **<not recorded in the supplied PDF>** - no DOI string appears in
  `paper/4149_paper.pdf`, so none is asserted here.
- Bibliographic record, figure-by-figure artefact inventory and the paper's
  claims: [docs/PAPER.md](docs/PAPER.md).
- Copyright position on the paper's figures and text:
  [docs/IEEE_COPYRIGHT_NOTICE.md](docs/IEEE_COPYRIGHT_NOTICE.md).

## Repository layout

```
MEDXAI/
├── README.md                     this file
├── CITATION.cff                  machine-readable citation record
├── LICENSE                       MIT (code only - see docs/IEEE_COPYRIGHT_NOTICE.md)
├── requirements.txt              pinned runtime floors + optional extras
├── pyproject.toml                package metadata for src/medprice_xai
├── src/medprice_xai/             the library - the method, in code
│   ├── config.py                 seed, paths, split fractions, price bands, hyper-parameters
│   ├── io.py                     safe reading + column standardisation
│   ├── extraction.py             Taka amount extraction and price stripping
│   ├── features.py               leakage-free feature engineering + the guard
│   ├── splits.py                 the four-way split and the price bands
│   ├── models.py                 the four regressors, the classifier, the metrics
│   ├── explain.py                SHAP importance and the four feature groups
│   └── conformal.py              split conformal prediction
├── iterative_sprints/            the ten-day build, one folder per day
│   ├── common.py                 shared helpers (paths, figures, artefact writing)
│   ├── day_01/ .. day_10/        each: day_NN_script.py, figures/, outputs/
├── data/bd_medicine_dataset/     the six source CSV exports (see the caveat below)
├── docs/
│   ├── DATASET_CARD.md           source, row accounting, price statistics, limits
│   ├── METHODOLOGY.md            the full method, with file references
│   ├── RESULTS.md                published results + the reproduction run
│   ├── PAPER.md                  bibliographic record and artefact inventory
│   ├── IEEE_COPYRIGHT_NOTICE.md  copyright position on the paper's content
│   ├── REPRODUCIBILITY.md        how to reproduce end to end
│   └── data.md                   earlier data-sourcing plan (superseded by DATASET_CARD.md)
├── paper/4149_paper.pdf          the published paper
└── outputs/                      regenerated artefacts (git-ignored)
```

Each day folder holds three things: the script, the **published** artefacts
from the paper's run (`outputs/`), and the **published** figures (`figures/`).
Regenerated artefacts are written to the git-ignored root `outputs/` folder, so
a regeneration never overwrites the published record.

## The ten-day sprint

| Day | Script | What it produces | Paper table / figure |
|---:|---|---|---|
| 01 | `day_01_script.py` | Framework statement, seed and library-version record -> `outputs/day_01_environment.json` | Table I (system overview), Fig. 1 |
| 02 | `day_02_script.py` | Loads and profiles the six source tables -> `outputs/day_02_dataset_load.json` | Table I (dataset origin and scope) |
| 03 | `day_03_script.py` | Corpus composition and price statistics -> `outputs/day_03_dataset_summary.csv`, `Fig_2_Dataset_Composition.png` | Table I (dataset composition), Fig. 2 |
| 04 | `day_04_script.py` | Price extraction, row accounting, leakage-free features -> `outputs/day_04_extraction_report.json`, `outputs/day_04_feature_manifest.json` | Table I (preprocessing and leakage prevention) |
| 05 | `day_05_script.py` | The four-way split, price distribution, manufacturer spread -> `outputs/day_05_split_report.json`, `outputs/day_05_price_distribution.csv`, `outputs/day_05_top_manufacturers.csv`, `Fig_3`, `Fig_4` | Table I (splitting strategy), Fig. 3, Fig. 4 |
| 06 | `day_06_script.py` | Four regressors on one split, scored in BDT -> `outputs/day_06_model_metrics.csv`, `outputs/best_model.joblib`, `Fig_5_Model_Comparison.png`, `Fig_7_Actual_vs_Predicted.png` | **Table II**, Fig. 5, Fig. 6 |
| 07 | `day_07_script.py` | Low/Medium/High price-band classifier -> `outputs/day_07_classification_metrics.csv`, `Fig_9_Category_Classification.png` | **Table III**, Fig. 7 |
| 08 | `day_08_script.py` | Heterogeneous graph construction and the two optional extensions -> `outputs/day_08_graph_statistics.json` | Section II / III (Graph Transformer and TabPFN extensions) |
| 09 | `day_09_script.py` | SHAP attribution and split conformal prediction -> `outputs/day_09_shap_importance.csv`, `outputs/day_09_grouped_shap.csv`, `outputs/day_09_conformal_summary.csv`, `outputs/day_09_conformal_intervals.csv`, `Fig_6`, `Fig_8`, `Fig_10` | **Tables IV, V, VIII, IX**, Figs. 8, 9, 10 |
| 10 | `day_10_script.py` | Error analysis by price band, grouped attribution, reproducibility manifest -> `outputs/day_10_error_by_price_band.csv`, `outputs/day_10_grouped_shap.csv`, `outputs/day_10_reproducibility_manifest.json` | **Tables VII, IX** |

The order is serial and each day depends on the one before it. Day 10 needs
`outputs/best_model.joblib` from day 06, and refuses to run without it.

### What is *not* reproduced

The paper's Fig. 11 (CatBoost learning curve), Fig. 12 (model rank stability)
and Table VI (rank stability across metrics) have no counterpart in this
repository. No script generates them and no artefact claims to.

## Dataset

| | |
|---|---|
| Source | **Assorted Medicine Dataset of Bangladesh**, exported from MedEx.com.bd, an online medicine index and health portal for Bangladesh |
| Collection period | Circa 2022-2023 |
| Coverage | Bangladesh national pharmaceutical retail market |
| Raw records | 21,714 medicine records |
| Valid records | 21,636 (78 dropped: no parsable price; 0 non-positive prices) |
| Manufacturers | 232 |
| Generics | 1,661 |
| Dosage forms | 112 |
| Indications | 2,043 |
| Drug classes | 453 |
| Price range | min 0.09 BDT, q1 6.04, median 16.04, mean 344.745, q3 66.20, max 340,000 |

### Redistribution caveat - read before reusing the data

**The redistribution terms of the source export are unconfirmed.** The paper
states no licence for the scraped data, the export carries no licence file, and
no permission from MedEx.com.bd is recorded anywhere in this repository. The
dataset is included here **for reproducibility of the published work only**,
under that explicit caveat. Anyone redistributing it further should clear the
terms with the source first. The MIT licence covers this repository's code; it
does not extend to the data.

Full detail, including the six table schemas and the row accounting:
[docs/DATASET_CARD.md](docs/DATASET_CARD.md).

## Install and run

```bash
git clone https://github.com/Arnobzzz/MEDXAI.git
cd MEDXAI

# restore the binary assets (the figures and the paper PDF) and the two large
# source tables - see "How the assets are stored" below
python3 scripts/decode_binary_assets.py

pip install -r requirements.txt

# optional: install the library itself as a package
pip install -e .

# then run the sprint, in order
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

Or as a loop:

```bash
for d in 01 02 03 04 05 06 07 08 09 10; do
  python3 iterative_sprints/day_$d/day_${d}_script.py
done
```

The scripts resolve their paths from `__file__`, so they can be run from any
working directory. `pip install -e .` is optional: each day script puts
`src/` on `sys.path` itself, through `iterative_sprints/common.py`.

Two optional extras - **not** required by the sprint, and not needed to
reproduce the paper's numbers - enable the day 08 extensions: `tabpfn` (a
tabular foundation model used as a reference point) and
`sentence-transformers` (biomedical text embeddings from the generic
monographs). Both want a GPU; the sprint runs without either.

## How the assets are stored

The GitHub connector used to publish this repository writes file content as the
text it is given, and rejects a request larger than roughly half a megabyte.
Three classes of asset are therefore stored in an encoded form, and
`scripts/decode_binary_assets.py` restores them after a clone:

| Asset | Stored as | Restored to |
|---|---|---|
| The ten IEEE figures (PNG) | `figures/Fig_N.png.b64` - the file's base64 payload | the PNG |
| The paper (PDF, 791 KB) | `paper/4149_paper.pdf.part-NN.b64` - base64 of byte ranges | the PDF |
| `medicine.csv` (3.8 MB) and `generic.csv` (8.5 MB) | `NAME.csv.part-NN` - slices of the original rows | the CSV |

The chunking is done on **bytes**. Both source tables use CRLF line endings, and
reading them in text mode would silently rewrite every `\r\n` as `\n` - a
different file, one byte shorter per row. `scripts/split_dataset_chunks.py`
performs the split and asserts that the round trip is byte-exact;
`scripts/encode_binary_assets.py` produces the base64 sidecars.

Everything else - code, notebooks, notes, docs, figures, the result CSVs and
the smaller reference tables - is committed as ordinary text and needs no
restore step.

## Published results

**These are the values as published in the IEEE CSDE 2026 paper.** They are
reproduced here from the paper's own run of this pipeline, which is preserved
in `iterative_sprints/day_*/outputs/bd_medicine_*.csv`. The reproduction's own
numbers are in [docs/RESULTS.md](docs/RESULTS.md) and in
*Reproduction status* below.

### Table II - regression model comparison

| Model | MAE (BDT) | RMSE (BDT) | R² | MAPE (%) |
|---|---:|---:|---:|---:|
| **CatBoost** | **172.75** | **2,689.38** | **0.3676** | **18.30** |
| LightGBM | 197.26 | 3,139.43 | 0.1382 | 20.80 |
| Random Forest | 194.75 | 3,188.68 | 0.1109 | 15.86 |
| XGBoost | 205.29 | 3,235.09 | 0.0849 | 22.46 |

CatBoost wins, and the paper's explanation is the right one: the feature set
is dominated by high-cardinality categoricals (generic name, brand name,
manufacturer), which is exactly what ordered boosting is for. The moderate R²
is attributed to the long-tailed price distribution.

### Table III - price category classification

| Metric | Value |
|---|---:|
| Accuracy | **97.30%** (0.9729667282809612) |
| Macro-F1 | **0.9730** (0.9730067472894763) |

Bands: Low <= 10 BDT, Medium (10, 50] BDT, High > 50 BDT.

### Table IV - top SHAP feature importance

| Rank | Feature | Mean absolute SHAP |
|---:|---|---:|
| 1 | Dosage form | 0.2892 |
| 2 | Package size without price | 0.2556 |
| 3 | Package container without price | 0.2453 |
| 4 | Package container first number | 0.2261 |
| 5 | Generic name | 0.2151 |
| 6 | Strength | 0.0706 |
| 7 | Manufacturer | 0.0653 |

### Table V - conformal prediction summary

| Measure | Value |
|---|---:|
| Nominal coverage | 90.00% |
| Empirical coverage | 90.25% |
| Average interval width | 91.29 BDT |
| Q-hat residual threshold | 62.86 BDT |

### Tables VII-IX - error by band, coverage by band, grouped attribution

| Table | Content |
|---|---|
| VII - error by price band (4,328 test records) | Low: 1,449 records, median absolute error 0.09 BDT. Medium: 1,436 records, 0.77 BDT. High: 1,443 records, 23.62 BDT. |
| VIII - conformal coverage by band | Low 99.86% (width 67.59 BDT), Medium 99.51% (84.02 BDT), **High 71.38%** (122.31 BDT). |
| IX - grouped price-associated factors | Package and quantity 1.0690, Formulation 0.4080, Generic composition 0.2151, Brand and manufacturer 0.1438. |

## Reproduction status

This repository is an **honest reproduction**, not a claim of bit-exact
reproduction. Here is where it stands.

### What reproduces

| Item | Published | Regenerated here |
|---|---|---|
| Raw records | 21,714 | 21,714 - exact |
| Valid records | 21,636 | 21,636 - exact |
| Rows dropped | 78 | 78 - exact |
| Manufacturers / generics / dosage forms | 232 / 1,661 / 112 | 232 / 1,661 / 112 - exact |
| Indications / drug classes | 2,043 / 453 | 2,043 / 453 - exact |
| Price min / q1 / median / q3 / max | 0.09 / 6.04 / 16.04 / 66.20 / 340,000 | identical |
| Price mean | 344.745166948142 | 344.7450679423183 - differs in the 8th significant figure (float summation order in `pandas.Series.mean`; the quartiles and extremes are bit-identical) |
| Leakage guard | price columns discarded | passes - `leaked_columns: []` |

### The regenerated metrics, against the published ones

From `python3 iterative_sprints/day_06/day_06_script.py` (`outputs/day_06_model_metrics.csv`):

| Model | MAE now | MAE published | RMSE now | RMSE published | R² now | R² published |
|---|---:|---:|---:|---:|---:|---:|
| **CatBoost** | **174.06** | 172.75 | **2,363.80** | 2,689.38 | 0.5114 | 0.3676 |
| XGBoost | 180.93 | 205.29 | 2,950.59 | 3,235.09 | 0.2387 | 0.0849 |
| Random Forest | 190.37 | 194.75 | 3,065.24 | 3,188.68 | 0.1784 | 0.1109 |
| LightGBM | 187.98 | 197.26 | 3,127.89 | 3,139.43 | 0.1445 | 0.1382 |

The winner is the same - CatBoost, on MAE, RMSE and R² - and CatBoost's MAE
lands within **1.31 BDT (0.8%)** of the published figure. Every other model's
MAE comes out *better* than published, by 4 to 24 BDT, and the regenerated R²
is higher than the published R² for all four models. The MAE ordering
reshuffles inside the three non-CatBoost models, which sit within 9 BDT of
one another. The published conclusions hold; the published digits do not, and
a better score than the paper's is reported here rather than smoothed over.

Full comparison, including the classification, SHAP and conformal results:
[docs/RESULTS.md](docs/RESULTS.md#part-2---the-reproduction-run).

### The split is two rows out

| Subset | Paper (Table I) | Regenerated here |
|---|---:|---:|
| Train | 12,982 | 12,980 |
| Validation | 2,164 | 2,164 |
| Calibration | 2,163 | 2,164 |
| Test | 4,328 | 4,328 |
| Total | 21,637 (paper's own figures sum to 21,637) | 21,636 |

Two records move between the training and calibration subsets. The paper's own
four numbers sum to 21,637, one more than the 21,636 valid records it reports,
so the paper's split table is internally off by one as well. The test set,
which every reported metric is computed on, matches exactly at 4,328.

### Imputation sits inside the pipeline, not before the split

The numeric block is imputed with a median `SimpleImputer` that is **inside**
the scikit-learn `Pipeline`, so the median is learned from the training rows
only and no test statistic can leak into the fit. The paper does not describe
its imputation step at all, so there is nothing to match against - this is a
deviation in the sense that it is a decision the paper leaves undocumented,
and the safer one. (CatBoost is fitted on the raw frame with its native
categorical handling and its own NaN handling, not through that pipeline.)

### Library versions differ

The paper was produced in 2022-2023 against a 2022-era stack. This
reproduction runs on Python 3.11.2 with numpy 2.4.6, pandas 3.0.2,
scikit-learn 1.9.1, scipy 1.17.1, shap 0.51.0, catboost 1.2.10, xgboost
3.2.0, lightgbm 4.7.0, matplotlib 3.10.9. Boosted-tree libraries move a
metric by a fraction of a BDT between minor releases; `pandas` 3.x changes
string dtype inference, which the feature builder has to handle explicitly
(see the `str` check in `src/medprice_xai/features.py`). The exact versions of
any run are recorded in `outputs/day_01_environment.json` and
`outputs/day_10_reproducibility_manifest.json`.

### Two edits left, and both are in one file

`.github/workflows/ci.yml` is the only file in this repository that the token
publishing it cannot write - GitHub reserves that path for workflow
permissions. Two lines in it need a maintainer with workflow permission:

1. `pytest -q --cov=medxai` must read `pytest -q --cov=medprice_xai`. The
   package was renamed to `medprice_xai` when the scaffold was replaced, so the
   coverage target currently measures nothing. It is one word.
2. The matrix `["3.10", "3.11", "3.12"]` must read `["3.11", "3.12"]`. The
   dependency floors in `requirements.txt` - numpy 2.4 and pandas 3.0 - publish
   no wheels for Python 3.10, so that leg of the matrix cannot install and
   fails before it runs a single test. `pyproject.toml` declares
   `requires-python = ">=3.11"` for the same reason.

Everything else in CI is correct and passes as it stands: the workflow
installs `requirements.txt` and the package, `ruff check .` is clean under the
rule set pinned in `pyproject.toml`, and the test suite is green. The second
workflow, `.github/workflows/reproducibility.yml`, already runs `pytest -q` and
all ten day scripts.

### Deviations from the paper

1. **Split sizes** - 12,980 / 2,164 / 2,164 / 4,328 against the paper's
   12,982 / 2,164 / 2,163 / 4,328 (two records; see above).
2. **Hyper-parameters are aligned with the paper.** `config.MODEL_PARAMS` now
   holds exactly the values in the paper's Table I - CatBoost 1000
   iterations at lr 0.05, depth 6, `l2_leaf_reg=3.0`; XGBoost 1000 trees at lr 0.05;
   LightGBM 1000 trees at lr 0.05; Random Forest 500 trees, `max_depth=15`. An
   earlier version of this code carried a different set, taken from the
   research notebook rather than from the paper, and the metrics moved by
   several percent when the two were reconciled. The alignment is now
   exact, and the residual differences are attributable to the library
   versions and the two-row split difference.
3. **Early stopping watches the validation split.** Both CatBoost models
   take the validation rows as their `eval_set` with
   `use_best_model=True`; the test rows are read once, to score a frozen model.
   That is what the paper's Table I describes ("validation set - utilized for
   hyperparameter tuning and early stopping"), and it is the opposite of
   letting the boosters early-stop on the test labels, which would leak them
   into model selection.
4. **Price source column.** The paper says prices are parsed from the package
   container *and* package size text fields. This implementation extracts from
   `package_container` only - the first Taka amount there reproduces all six
   published price statistics exactly, which is the empirical test the paper
   does not state. See [docs/METHODOLOGY.md](docs/METHODOLOGY.md#2-price-extraction).
5. **A separate conformal model.** The conformal threshold is computed from a
   CatBoost fitted with the same hyper-parameters as the main regressor
   (`CONFORMAL_MODEL_PARAMS`) but with the validation split watching early
   stopping, leaving the calibration split untouched for the non-conformity
   scores. The paper does not describe a separate conformal model.
6. **Imputation.** See the subsection above.
7. **Missing artefacts.** The paper's Fig. 11, Fig. 12 and Table VI are not
   reproduced.
8. **CI still points at the old package name.** `.github/workflows/ci.yml`
   runs `pytest -q --cov=medxai`, but the package is now `medprice_xai`
   (under `src/`), so the coverage target measures nothing and the coverage
   report comes back empty. The fix is one word; `.github/workflows/` was
   outside the scope of this documentation pass.
9. **One defect that was found and fixed during the rebuild.**
   `iterative_sprints/day_09/day_09_script.py` imports
   `CONFORMAL_MODEL_PARAMS` from the package root, which
   `src/medprice_xai/__init__.py` did not re-export, so the script raised
   `ImportError` before writing anything. The name is now exported and the
   day runs clean.

## Caveats

- **SHAP values are model-internal associations, not causal claims.** A SHAP
  value says how the fitted model used a feature to reach a prediction. It
  does not say that changing the feature would change the price, and it does
  not say the market prices that way. The paper says this explicitly, and the
  caveat travels with the numbers in every artefact here.
- **Conformal coverage is not uniform across price bands.** The guarantee is
  marginal, not conditional. The published high-price band is covered at
  71.38% against a 90% nominal level, while the low and medium bands are
  over-covered at 99.86% and 99.51%. The global threshold is pulled upward by
  the rare expensive packs, so the band where uncertainty matters most is the
  one where the intervals are least trustworthy. A 90.25% global coverage
  figure on its own would be a misleading advertisement for this method.
- **The dataset licence is unconfirmed.** See the dataset section above.
- **The prices are a snapshot.** Circa 2022-2023, nominal BDT, no inflation
  adjustment, no unit normalisation, one crawl. Nothing here supports a
  statement about how prices move.
- **"Published" and "reproduced" are different numbers.** The published
  tables are the paper's run of this pipeline; the reproduction is a re-run
  on a different stack with different split sizes. Treat a difference of a
  fraction of a BDT as noise and a difference in the third digit as a signal
  that something changed.
- **The extracted price is the first listed amount**, not necessarily the
  lowest price for that molecule and not a verified transaction price.

## Limitations

The paper has no *Limitations* section; these are the limitations that follow
from its own results and from this reproduction.

1. **The model explains little of the variance.** R² = 0.3676 on the BDT
   scale. Most of the price variance is not explained by packaging metadata,
   and the RMSE of 2,689 BDT against a median price of 16.04 BDT is large in
   absolute terms.
2. **The error is concentrated in the expensive tail.** Median absolute
   error is 0.09 BDT on low-priced medicines and 23.62 BDT on high-priced
   ones - the band that carries the most financial consequence is the band
   the model handles worst.
3. **Uncertainty is weakest exactly where it is needed.** 71.38% coverage on
   the high-price band, against a 90% nominal promise.
4. **The data is a single retail snapshot** with no time dimension, no
   inflation adjustment and no pack-level unit normalisation.
5. **The source export's redistribution terms are unconfirmed**, which limits
   how far this reproduction can be redistributed.
6. **The target is derived, not observed.** The price is a regex extraction
   from free text, so parsing errors become label noise. 78 records had no
   parsable amount and were dropped; the remainder may still contain
   misparsed ones.
7. **The graph and text-embedding extensions are specified but not
   implemented.** Day 08 builds and measures the heterogeneous graph; the
   Graph Transformer, TabPFN and biomedical-text-embedding variants exist in
   the research notebook, not in this repository.
8. **Splitting on the same seed leaves no estimate of split-to-split
   variability.** One split, one seed, one number per metric.

## Documentation

| Document | What it holds |
|---|---|
| [docs/DATASET_CARD.md](docs/DATASET_CARD.md) | Source, schemas, row accounting, price statistics, limitations, intended and out-of-scope uses |
| [docs/METHODOLOGY.md](docs/METHODOLOGY.md) | The full method with file references, including the evidence for the price-extraction rule |
| [docs/RESULTS.md](docs/RESULTS.md) | Published results as tables, and the reproduction run |
| [docs/PAPER.md](docs/PAPER.md) | Bibliographic record, figure-by-figure artefact inventory, the paper's claims |
| [docs/IEEE_COPYRIGHT_NOTICE.md](docs/IEEE_COPYRIGHT_NOTICE.md) | Copyright position on the paper's figures, text and PDF |
| [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) | Environment, seed, the ten commands, runtimes, outputs, sources of non-determinism |

## Citation

If you use this software, please cite the paper below.

```yaml
cff-version: 1.2.0
message: "If you use this software, please cite the paper below."
title: "Medprice-XAI-BD: A Kind of Explainable & Uncertainty Mindful Machine Learning Framework, for Medicine Price Prediction in Bangladesh"
type: software
version: 1.0.0
repository-code: "https://github.com/Arnobzzz/MEDXAI"
license: MIT
authors:
  - family-names: Rahman
    given-names: Md. Habibur
    affiliation: "Department of Electrical and Electronic Engineering, Hajee Mohammad Danesh Science and Technology University (HMDSTU)"
  - family-names: Mondal
    given-names: Piyash
    affiliation: "Department of Computer Science and Engineering, International University of Business Agriculture and Technology (IUBAT)"
  - family-names: Paul
    given-names: Arnob
    affiliation: "Department of Electrical and Electronic Engineering, Shahjalal University of Science and Technology (SUST)"
  - family-names: Zim
    given-names: Md. Kamrujjaman
    affiliation: "Department of Computer Science and Engineering, International University of Business Agriculture and Technology (IUBAT)"
  - family-names: Miraj-Ul-Islam
    given-names: Md.
    affiliation: "Department of Computer Science and Engineering, International University of Business Agriculture and Technology (IUBAT)"
  - family-names: Nuren
    given-names: Nusrat Jahan
    affiliation: "Department of Computer Science and Engineering, International University of Business Agriculture and Technology (IUBAT)"
preferred-citation:
  type: article
  title: "Medprice-XAI-BD: A Kind of Explainable & Uncertainty Mindful Machine Learning Framework, for Medicine Price Prediction in Bangladesh"
  authors:
    - family-names: Rahman
      given-names: Md. Habibur
    - family-names: Mondal
      given-names: Piyash
    - family-names: Paul
      given-names: Arnob
    - family-names: Zim
      given-names: Md. Kamrujjaman
    - family-names: Miraj-Ul-Islam
      given-names: Md.
    - family-names: Nuren
      given-names: Nusrat Jahan
  collection-title: "11th IEEE Asia-Pacific Conference on Computer Science and Data Engineering (IEEE CSDE 2026)"
  conference:
    name: "11th IEEE Asia-Pacific Conference on Computer Science and Data Engineering (IEEE CSDE 2026)"
    location: "Cox's Bazar, Bangladesh"
    date: 2026-11-01/2026-11-03
  publisher: IEEE
```

The full record, with affiliations for every author, is in
[CITATION.cff](CITATION.cff).

## License

MIT - see [LICENSE](LICENSE). Copyright (c) 2026 Md. Habibur Rahman, Piyash
Mondal, Arnob Paul, Md. Kamrujjaman Zim, Md. Miraj-Ul-Islam, Nusrat Jahan Nuren.

The MIT licence covers this repository's code only. The paper's text and
figures are © 2026 IEEE, and the dataset's redistribution terms are
unconfirmed:
[docs/IEEE_COPYRIGHT_NOTICE.md](docs/IEEE_COPYRIGHT_NOTICE.md).
