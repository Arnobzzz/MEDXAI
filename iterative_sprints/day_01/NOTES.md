# Day 01 - The contract and the environment

**Sprint position:** Day 01 of 10 - fixes what the framework claims and refuses to claim, and records the library versions every later number depends on, before any data or model exists.
**Deliverables:** `iterative_sprints/day_01/day_01_script.py`, `iterative_sprints/day_01/figures/`, `iterative_sprints/day_01/outputs/`
**Run with:** `python3 iterative_sprints/day_01/day_01_script.py`

## What this day does

Day 01 is the only day with no data and no model, and that is its point. It writes down the framework's four promises - explainability by SHAP attribution over the shipped model, uncertainty by split conformal prediction with a distribution-free coverage guarantee, the dual task of exact price regression plus low/medium/high price category, and leakage control by stripping the price out of the text that carried it - together with three refusals: no causal claims from SHAP values, no global coverage number without the per-subgroup coverage beside it, and no training on the raw package strings that carry the price.

It then records the environment. A reproducibility claim that does not name its library versions is not a reproducibility claim, so the script probes the installed version of every library the sprint touches and writes them to `outputs/day_01_environment.json` with the Python version, the seed and the package version. The seed is 42, defined once in `src/medprice_xai/config.py` and imported by every later day through `medprice_xai.SEED`.

Days 02-04 build the data path, 05-07 the models, 08-10 the graph view, explainability, uncertainty and release. This day feeds all of them by fixing the constants and the vocabulary.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Framework claims (explainability, uncertainty, dual task, leakage control) | 4 | Paper abstract; Table I |
| Venue | 11th IEEE Asia-Pacific Conference on Computer Science and Data Engineering (IEEE CSDE 2026), Cox's Bazar, Bangladesh, 1-3 Nov 2026 | Paper title block |
| Dataset origin | "Assorted Medicine Dataset of Bangladesh", scraped from MedEx.com.bd | Paper Table I |
| Collection period | Circa 2022-2023 | Paper Table I |
| Seed driving the sprint | not published - repo constant 42 | `src/medprice_xai/config.py:SEED` |
| Library versions | not published - regenerated: scikit-learn 1.9.1, pandas 3.0.2, shap 0.51.0, catboost 1.2.10, xgboost 3.2.0, lightgbm 4.7.0, numpy 2.4.6, matplotlib 3.10.9, Python 3.11.2 | `outputs/day_01_environment.json` |

This day reproduces no metric from the paper. Its output is the environment record and the set of claims the rest of the sprint has to earn.

## Decisions and assumptions

- The four pillars are literal strings in `day_01_script.py` rather than library constants: a claim should be made in exactly one place.
- The version probe covers numpy, pandas, sklearn, catboost, xgboost, lightgbm, matplotlib and shap. `tabpfn` and `sentence-transformers` are deliberately absent because they are optional Day 08 extensions.
- A missing dependency is recorded as the literal string "NOT INSTALLED" rather than skipped, so the JSON keeps its shape and a missing library is visible instead of silent.
- The seed is imported from `medprice_xai.config` rather than typed here: one place defines it, every day consumes it.

## Honest caveats

- **Library versions differ from the published run.** Here scikit-learn is 1.9.1, pandas 3.0.2, shap 0.51.0, catboost 1.2.10, xgboost 3.2.0 and lightgbm 4.7.0, so boosted-model metrics move by a small amount relative to the paper. This bites on Days 06, 07 and 09.
- **The split differs from the paper in two rows.** The paper publishes 12,982 / 2,164 / 2,163 / 4,328 (train/validation/calibration/test); this repo's seeded split yields 12,980 / 2,164 / 2,164 / 4,328, because the calibration subset is sized as 12.5% of the post-test remainder. Day 05 measures it. It does not affect this day.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks, but the filled values differ from the notebook's. It first bites on Day 06.
- **The repository README describes an earlier sprint design** (`src/medxai/`, seed `20261207`) that does not match the shipped code (`src/medprice_xai/`, seed 42). The README was left untouched; trust the scripts and `src/medprice_xai/config.py`.
- **The published figure manifest names the framework "MedGraph-TFM-BD"** in the Fig. 1 caption while the paper title is MedPrice-XAI-BD. That drift is upstream in the artefact.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_01/day_01_script.py`, from the repository root.
- Seed: 42, set in `src/medprice_xai/config.py` and re-exported as `medprice_xai.SEED`. This day performs no randomised operation; it only records the seed.
- Writes under `outputs/`: `day_01_environment.json` (project, venue, pillars, seed, Python version, per-library versions, package version 1.0.0). It writes no figure.
- Two artefact locations are in play: the day scripts write regenerated artefacts into the repository-level `outputs/` folder, while `iterative_sprints/day_NN/outputs/` holds the paper's published reference artefacts.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_01_environment.json` | environment record and claim list | regenerated |
| `iterative_sprints/day_01/figures/Fig_1_Proposed_Framework.png` | the paper's framework diagram | published |
| `iterative_sprints/day_01/outputs/figures_manifest.csv` | captions for the paper's Fig. 1-10 set | published |
