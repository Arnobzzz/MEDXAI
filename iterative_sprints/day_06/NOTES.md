# Day 06 - The transparent baseline

A regularised linear model on log price, scored against a mean predictor on a held-out split.

- One seed for the whole sprint (`20261207`), so every later day is comparable to this one.
- The baseline is deliberately dull. If a boosted forest cannot beat a ridge by a wide margin on the same split, the boosted forest is not earning its complexity.
- Bias is reported next to the error metrics, because MAPE flatters a model that under-predicts cheap packs: the percentage error looks fine while the absolute error on expensive packs is large.
- Artefacts: `outputs/day_06_baseline_metrics.json` and two figures.
