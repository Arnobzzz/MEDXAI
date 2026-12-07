# Day 05 - Feature engineering and the leakage guard

Built the modelling matrix and proved what is not in it.

- Features: strength, pack size, total dose, and one-hot encodings of generic, dosage form, manufacturer type, strength unit and EML membership. 23 columns in total.
- The target is logged. Medicine prices are multiplicatively distributed, so a linear model on raw BDT would be biased toward the cheap packs and the error would grow with the price.
- The leakage guard runs on every execution and fails the day, not just warns: if `price_per_mg` or the target ever reach the matrix, the script exits non-zero. `price_per_mg` is derived from the target, so a model given it is simply reading the answer.
- `brand_name` is excluded on purpose. It is a proxy for price tier, and including it would let the model memorise brands instead of learning what drives price.
- Artefacts: `outputs/day_05_feature_manifest.json`, `outputs/figures/day_05_feature_correlation.png`.
