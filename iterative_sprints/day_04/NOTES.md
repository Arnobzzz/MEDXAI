# Day 04 - Data quality audit

Judged the data before modelling it: completeness, outliers, duplication, and how price actually behaves.

- Price is strongly grouped by dosage form. Tablet packs and syrup packs differ by more than the within-group spread, so a model that has not seen that structure will look acceptable on average and be useless per subgroup - which is exactly the failure the audit pillar is meant to catch.
- Multinational packs sit above local packs at the same generic, strength and form. That gap is a fairness-audit dimension, not noise, and it is carried into day 10.
- IQR bounds are reported rather than outliers silently clipped, because a genuine market price is not an error to be cleaned away.
- Artefacts: `outputs/day_04_quality_report.md` and three figures.
