# Model card - Medprice-XAI-BD price model

- **Generated**: day 10 of the sprint, seed `20261207`
- **Dataset**: `tests/fixtures/sample_products.csv (SYNTHETIC)`
- **Model**: ridge
- **Target**: maximum retail price (MRP) in BDT, modelled in log space

## Intended use

Estimate a defensible price range for a medicine pack and show the reasoning
behind that range, for a pharmacist, an analyst or a reviewer. The model
supports judgement; it does not replace it and it does not set prices.

## Out of scope

- Not a pricing decision tool for a commercial launch.
- Not valid outside Bangladesh without refitting on local data.
- Not valid for packs outside the observed strengths, dosage forms or pack sizes.

## Held-out performance

| Metric | Value |
|---|---|
| MAE | 0.34 BDT |
| RMSE | 0.46 BDT |
| MAPE | 9.6% |
| R2 (BDT scale) | +0.980 |
| R2 (log scale) | +0.951 |
| Test rows | 80 |

## Uncertainty

- Method: split conformal prediction on log price.
- Nominal coverage 90%, empirical 93.8%.
- Mean interval width 1.93 BDT.

## Subgroup audit

| Dimension | Value | Rows | MAE BDT | Coverage |
|---|---|---|---|---|
| manufacturer_type | Local | 58 | 0.29 | 93.1% |
| manufacturer_type | Multinational | 22 | 0.45 | 95.5% |
| dosage_form | Capsule | 19 | 0.30 | 89.5% |
| dosage_form | Injection | 15 | 0.36 | 93.3% |
| dosage_form | Suspension | 14 | 0.33 | 100.0% |
| dosage_form | Syrup | 14 | 0.39 | 100.0% |
| dosage_form | Tablet | 18 | 0.32 | 88.9% |
| is_essential | False | 40 | 0.30 | 95.0% |
| is_essential | True | 40 | 0.38 | 92.5% |

## Limitations

- Coverage is a distribution-free guarantee over the calibration split, not a
  promise for every subgroup. Where a subgroup's coverage sits below nominal,
  that subgroup is under-served by the interval and should be flagged.
- The model sees no image, no clinical indication and no supply-side pressure.
  Price negotiation and supply shocks are outside its reach.
- If the dataset above is the synthetic fixture, these results describe the
  pipeline, not the market. That distinction is stated on purpose.

## Reproducibility

- Single seed `20261207` for every split and every estimator.
- `outputs/day_10_reproducibility_manifest.json` records library versions and
  the SHA-256 of every artefact this sprint produced.
