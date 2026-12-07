# The Paper - Medprice-XAI-BD (IEEE CSDE 2026)

Bibliographic record, the artefact inventory that maps the paper's figures onto
this repository, and the paper's own claims.

---

## 1. Bibliographic record

| Field | Value |
|---|---|
| Title | Medprice-XAI-BD: A Kind of Explainable & Uncertainty Mindful Machine Learning Framework, for Medicine Price Prediction in Bangladesh |
| Venue | 11th IEEE Asia-Pacific Conference on Computer Science and Data Engineering (IEEE CSDE 2026) |
| Dates | 1-3 November 2026 |
| Location | Cox's Bazar, Bangladesh |
| Publisher | IEEE |
| Pages in the supplied PDF | 6 |
| IEEE registration line printed on page 1 | `979-8-3195-4477-3/26/$31.00 ©2026 IEEE` |
| DOI | **<not recorded in the supplied PDF>** - the PDF carries no DOI string and no `10.1109` prefix; nothing is invented here. |
| PDF in this repository | `paper/4149_paper.pdf` |

### Authors and affiliations

As printed on page 1 of the supplied PDF:

| # | Author | Affiliation as printed |
|---:|---|---|
| 1 | Md. Habibur Rahman | Dept. of EEE, Hajee Mohammad Danesh Science and Technology University, Bangladesh |
| 2 | Piyash Mondal | Dept. of CSE, Int. University of Business Agriculture and Technology, Bangladesh |
| 3 | Arnob Paul | Dept. of EEE, Shahjalal University of Science and Technology, Bangladesh |
| 4 | Md. Kamrujjaman Zim | Dept. of CSE, Int. University of Business Agriculture and Technology, Bangladesh |
| 5 | Md. Miraj-Ul-Islam | Dept. of CSE, Int. University of Business Agriculture and Technology, Bangladesh |
| 6 | Nusrat Jahan Nuren | Dept. of CSE, Int. University of Business Agriculture and Technology, Bangladesh |

*Note on IUBAT.* The PDF prints "Int. University of Business Agriculture and
Technology" for authors 2, 4, 5 and 6. IUBAT is the International University of
Business Agriculture and Technology; the affiliations in `CITATION.cff` follow
the PDF. The paper's own PDF does not spell the institution out in full, so the
expansion is the institution's own name, not an inference from the paper.

### Keywords

Medicine price prediction, explainable AI, SHAP, CatBoost, conformal
prediction, healthcare analytics, Bangladesh.

---

## 2. Figure inventory - paper figure to repository artefact

The paper numbers its figures 1 to 12. The repository's figure filenames use
their own numbering, and for four figures the two orders disagree. Both
columns are given so the mapping can be checked against the PDF directly.

| Paper figure | Paper caption | Repository artefact | Day folder |
|---|---|---|---|
| Fig. 1 | Proposed MedPrice-XAI-BD Framework | `Fig_1_Proposed_Framework.png` | `iterative_sprints/day_01/figures/` |
| Fig. 2 | Dataset composition showing valid records, manufacturers, generics, dosage forms, indications, and drug classes | `Fig_2_Dataset_Composition.png` | `iterative_sprints/day_03/figures/` |
| Fig. 3 | Distribution of extracted medicine prices using logarithmic scale | `Fig_3_Price_Distribution.png` | `iterative_sprints/day_05/figures/` |
| Fig. 4 | Top manufacturers by number of medicine brand records | `Fig_4_Top_Manufacturers.png` | `iterative_sprints/day_05/figures/` |
| Fig. 5 | Regression model comparison using MAE and RMSE | `Fig_5_Model_Comparison.png` | `iterative_sprints/day_06/figures/` |
| Fig. 6 | Actual versus predicted medicine prices on a log-log scale | `Fig_7_Actual_vs_Predicted.png` | `iterative_sprints/day_06/figures/` |
| Fig. 7 | Low, medium and high price category classification performance | `Fig_9_Category_Classification.png` | `iterative_sprints/day_07/figures/` |
| Fig. 8 | SHAP feature importance values from the CatBoost model | `Fig_6_SHAP_Feature_Importance.png` | `iterative_sprints/day_09/figures/` |
| Fig. 9 | Example 90% conformal prediction intervals, compared with actual prices | `Fig_8_Conformal_Intervals.png` | `iterative_sprints/day_09/figures/` |
| Fig. 10 | Nominal versus empirical coverage for conformal prediction | `Fig_10_Conformal_Coverage.png` | `iterative_sprints/day_09/figures/` |
| Fig. 11 | CatBoost learning curve showing training and validation RMSE across iterations | **not reproduced in this repository** | - |
| Fig. 12 | Overall model rank stability across MAE, RMSE, R² and MAPE | **not reproduced in this repository** | - |

The repository's own captions live in
`iterative_sprints/day_01/outputs/figures_manifest.csv`.

**The numbering mismatch is real and is not a typo in this file.** The paper
puts actual-vs-predicted at Fig. 6 and SHAP at Fig. 8; the repository puts
actual-vs-predicted at Fig. 7 and SHAP at Fig. 6. Cite by caption, or by the
paper's number, when referring to a specific figure.

### Table inventory

| Paper table | Content | Reproduced by | Artefact |
|---|---|---|---|
| Table I | Components of the system: dataset, preprocessing, splitting, model configuration | days 03, 04, 05 | `outputs/day_03_dataset_summary.csv`, `day_04_extraction_report.json`, `day_04_feature_manifest.json`, `day_05_split_report.json` |
| Table II | Regression model comparison (MAE, RMSE, R², MAPE) | day 06 | `iterative_sprints/day_06/outputs/bd_medicine_model_metrics.csv` |
| Table III | Price category classification metrics | day 07 | `iterative_sprints/day_07/outputs/bd_medicine_classification_metrics.csv` |
| Table IV | Top SHAP feature importance | day 09 | `iterative_sprints/day_09/outputs/bd_medicine_shap_importance.csv` |
| Table V | Conformal prediction summary | day 09 | `iterative_sprints/day_09/outputs/bd_medicine_conformal_summary.csv` |
| Table VI | Model rank stability across the four metrics | **not reproduced** | - |
| Table VII | Error analysis by price band | day 10 | `outputs/day_10_error_by_price_band.csv` (regenerated) |
| Table VIII | Conformal coverage by price band | day 09 (printed to console) | no published CSV in this repository |
| Table IX | Grouped price-associated factors | days 09 and 10 | `outputs/day_09_grouped_shap.csv`, `outputs/day_10_grouped_shap.csv` |

---

## 3. The paper's main claims

Stated in the paper's own terms, with the numbers it reports.

### 3.1 Contributions claimed in the abstract

1. **A leakage-free preprocessing pipeline for semi-structured pharmaceutical
   data.** A regex-driven extraction recovers prices from package text
   (21,714 records in, 21,636 valid out), the price-bearing columns are then
   discarded, and price-agnostic engineered features take their place.
2. **Explainability and distribution-free uncertainty quantification integrated
   in one framework.** SHAP attribution and split conformal prediction are
   built into the same pipeline, not bolted on afterwards.
3. **Price-band error analysis** showing where the model struggles, especially
   for medicines with higher variance.

### 3.2 Empirical claims

| Claim | Value reported by the paper |
|---|---|
| Best regressor | CatBoost - MAE 172.75 BDT, RMSE 2,689.38 BDT, R² 0.368, MAPE 18.30% |
| Reason given | The feature set is dominated by high-cardinality categoricals, which ordered boosting handles directly |
| Classifier | 97.30% accuracy, 0.973 macro-F1 over Low / Medium / High |
| Feature associations | Dosage form, package size, package container, generic name, strength and manufacturer are the features most tied to price variation |
| Interpretation caveat | SHAP values are model-internal associations and marginal contributions, **not** proof of causality |
| Uncertainty | 90.25% empirical coverage at a 90% nominal level; mean interval width 91.29 BDT; Q-hat residual threshold 62.86 BDT |
| Where it fails | Coverage drops to 71.38% on the high-price band (Low 99.86%, Medium 99.51%), attributed to an exchangeability violation in the heavy tail |
| Error by band | Median absolute error 0.09 BDT (Low), 0.77 BDT (Medium), 23.62 BDT (High) on the 4,328 held-out test records |
| Rank stability | CatBoost has the best average rank across MAE, RMSE, R² and MAPE (1.25) |
| R² interpretation | The moderate R² is attributed to the long-tailed price distribution and a few extreme outliers |

### 3.3 Stated future work

Conditional conformal prediction, and additional features to improve
reliability for rare, high-price medicines.

### 3.4 What the paper does not claim

- No causal claim about what sets a medicine price.
- No claim of uniform conformal coverage across subgroups - the band table
  (Table VIII) says the opposite, and the paper reports it.
- No claim about regulatory, clinical or affordability use of the dataset.
- No licence statement for the scraped dataset, and no data-availability
  statement.
- No explicit *Limitations* section. The limitations are distributed across the
  Discussion (moderate R², band-varying coverage, tail behaviour) and the
  Conclusion (future work). This repository states them explicitly in
  [README.md](../README.md#limitations) and
  [DATASET_CARD.md](DATASET_CARD.md#5-known-limitations) instead.

---

## 4. Relationship between the paper and this repository

This repository is a **reproduction**, not the paper's own code. The pipeline
was re-implemented from the paper's description in
`src/medprice_xai/` and executed day by day in `iterative_sprints/`.
Where the re-implementation differs from the paper - the split sizes, the
hyper-parameters, the imputation placement - the difference is listed in the
README under *Reproduction status* and *Deviations from the paper*. The
published artefacts (the paper's own run) are kept alongside the regenerated
ones, in each day's `outputs/` folder.
