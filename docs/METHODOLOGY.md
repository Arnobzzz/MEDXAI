# Methodology

Why the framework is built the way it is. Each section is a decision, and each
decision has a failure mode it is designed to prevent.

## 1. Model the pack, not the molecule

Medicine price is a property of a *pack*: a brand, a strength, a dosage form, a
pack size, sold by one manufacturer. The same molecule appears under dozens of
brands at different prices, so the row unit has to be the pack. Everything
downstream - the schema, the features, the audit dimensions - follows from that
one choice.

## 2. Log the target

Prices are multiplicatively distributed: a pack that costs 3 BDT and one that
costs 300 BDT differ by a factor, not an amount. A linear model on raw BDT would
be pulled toward the cheap packs and its error would grow with the price. The
target is therefore `log(mrrp_bdt)`, and metrics are reported on both scales so
the BDT-scale error is never hidden behind a flattering log-scale R2.

## 3. Unit-normalise, but only where it is valid

Raw MRP is dominated by pack size, so a naive model learns packaging. Price per
milligram fixes that - but only within a dosage form and unit type. The derived
`price_per_mg` is computed for that comparison and is explicitly **not** a model
input, because it is derived from the target.

## 4. Forbid the target's relatives (the leakage guard)

`price_per_mg` is target leakage by construction. `brand_name` is a softer version
of the same problem: it is a proxy for price tier, and a model given brands will
memorise brands rather than learn what drives price. Both are excluded, and the
guard in day 05 fails the run rather than warning if either ever appears in the
matrix.

## 5. Baseline first

Day 06 is a ridge regression on log price, scored against a mean predictor. Day
07 compares it against a random forest and gradient boosting on the same split,
with 5-fold cross-validation as a second opinion. The dull baseline exists so
that any gain from a complex model is attributable rather than assumed - and so
that if the complex model does not win, the honest thing to ship is the ridge.

## 6. Intervals, not error bars

A point estimate with no interval promises a precision the data cannot support.
Split conformal prediction gives an interval whose coverage guarantee holds
without any distributional assumption: the residual quantile is calibrated on a
part of the training data the model has never seen. Intervals are built in log
space and exponentiated, so they are asymmetric in BDT - correct for a
multiplicative quantity, where a symmetric Gaussian interval would be wrong.

Coverage is reported **per subgroup**. A global 90% that hides 78% for one
manufacturer type is not a guarantee anyone should quote.

## 7. Explain at three levels

Global structure (permutation importance, SHAP), response curves (partial
dependence), and per-pack reasoning (an explanation card). The third is what
makes the output usable: a price with no reasoning cannot be challenged, and an
unchallengeable output is not a decision tool.

## 8. Audit before release

The last day measures MAE and interval coverage across manufacturer type,
dosage form and EML membership. A good average can hide a bad subgroup entirely.
This is the check the whole framework exists to support, so it runs as part of the
release rather than as an optional extra.

## 9. Reproducibility over convenience

One seed drives every split and every estimator. Derived columns are computed by
the build, never typed by hand. The model card is generated from the run that
produced it, so it cannot drift. The reproducibility manifest records library
versions and a SHA-256 for every script and artefact.

## Known limitations

- The model sees no image, no clinical indication and no supply-side pressure.
  Price negotiation and supply shocks are outside its reach.
- Coverage is a distribution-free guarantee over the calibration split, not a
  promise for every subgroup.
- Results on the synthetic fixture describe the pipeline, not the market.
