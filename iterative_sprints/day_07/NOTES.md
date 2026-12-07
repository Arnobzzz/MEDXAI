# Day 07 - Model comparison

Three model families on one split, with 5-fold cross-validation as a second opinion, and a single saved winner.

- Candidates: ridge (the day 06 baseline), random forest, and gradient boosting.
- The winner is saved to `outputs/best_model.joblib` so that days 8, 9 and 10 all explain and audit **the same model**. Each day picking its own favourite would make the later comparisons meaningless.
- The winning bar is orange in the figure; the rest are the baseline green, so the gain is visible rather than asserted.
- Artefacts: `outputs/day_07_model_comparison.csv`, `outputs/day_07_model_comparison.json`, `outputs/best_model.joblib`, and one figure.
