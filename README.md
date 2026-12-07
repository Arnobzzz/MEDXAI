# Medprice-XAI-BD

**An explainable and uncertainty-aware machine learning framework for medicine price prediction in Bangladesh.**

> **Status: v0.1 — scaffolding.** This repository currently holds the project skeleton, CI, and data-sourcing notes. No model has been trained and no benchmark numbers are published yet. Every quantitative claim in this README is a *target*, not a result.

---

## Why this exists

Medicine prices in Bangladesh are not a clean function of a drug's molecular identity. One molecule appears on the shelf under many brands, from many manufacturers, in multiple dosage forms and pack sizes — and its price moves with distributor margin, import parity, and market timing.

A model that emits a bare price number is therefore three different kinds of wrong:

- **Uninterpretable.** A pharmacist or a regulator cannot see *why* a price was predicted, so the output cannot be acted on or challenged.
- **Overconfident.** Two packs that look identical in a feature table can legitimately differ by a large margin. A point estimate without an interval is a false promise of precision.
- **Unauditable.** Without subgroup analysis, it is impossible to tell whether the model treats generic and branded products, or different dosage forms, systematically differently.

Medprice-XAI-BD treats these as first-class design requirements rather than reporting-stage afterthoughts.

---

## Framework pillars

| Pillar | What it delivers |
|---|---|
| **Uncertainty quantification** | Aleatoric (irreducible) and epistemic (model) uncertainty separated; conformal prediction intervals with finite-sample coverage guarantees; calibration reported alongside point accuracy, never in place of it |
| **Explainability** | Global drivers (permutation importance, partial dependence) plus local evidence (SHAP), rendered as *explanation cards*: estimate, interval, top contributing features, nearest comparable real products |
| **Auditability** | Subgroup breakdowns by manufacturer type, dosage form, pack size, and therapeutic class, so disparities are visible instead of buried inside an aggregate RMSE |
| **Reproducibility** | Pinned dependencies, deterministic seeds, versioned datasets, and CI that runs on every push |

---

## Methodology outline

**Planned pipeline stages:**

1. **Ingest.** Retrieve drug registration and price records for Bangladesh; normalise brand, generic, strength, dosage form, pack size, and manufacturer into a canonical product table.
2. **Harmonise.** Map every brand to its generic where the mapping is verifiable. Collapse to a comparable unit basis (price per milligram, price per unit) so that pack size stops being a confound and becomes a feature.
3. **Represent.** Encode categorical attributes (dosage form, therapeutic class, manufacturer type) and numeric attributes (strength, pack size, price history) into a modelling matrix with explicit missing-value semantics.
4. **Model.** Gradient-boosted trees as the primary regressor, with a deep ensemble as the second opinion used to estimate epistemic spread. Both are compared against a transparent baseline (regularised linear model on log price) so that any gain is attributable rather than assumed.
5. **Calibrate.** Quantile regression for interval widths; split conformal prediction on a held-out calibration split for distribution-free coverage guarantees.
6. **Explain.** SHAP for local attributions, permutation importance and partial dependence for global structure, constrained to features a domain expert can actually interpret.
7. **Audit.** Subgroup error and interval-coverage tables across manufacturer type, dosage form, and therapeutic class, checked in CI as a regression test.
8. **Serve.** A prediction artifact that returns a point estimate, a calibrated interval, an explanation card, and its nearest comparable real products — so a user can sanity-check the model against the actual market.

---

## Repository layout

```
MEDXAI/
├── README.md
├── pyproject.toml
├── requirements.txt
├── docs/
│   └── data.md                  # where Bangladesh medicine price data comes from
├── src/medxai/
│   └── __init__.py
├── tests/
│   └── test_package.py
└── .github/workflows/
    └── ci.yml
```

---

## Getting started

```bash
git clone https://github.com/Arnobzzz/MEDXAI.git
cd MEDXAI

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

pytest -q
```

---

## Roadmap

- [ ] **M1 — Data.** Canonical product table from DGDA-sourced records; published data dictionary and a reproducible build script.
- [ ] **M2 — Baseline.** Transparent linear baseline on log price, with a documented split protocol and seeded folds.
- [ ] **M3 — Models.** Gradient-boosted trees and a deep ensemble; both evaluated against the baseline.
- [ ] **M4 — Uncertainty.** Conformal intervals and coverage reporting; calibration diagnostics per subgroup.
- [ ] **M5 — Explainability.** Explanation cards and global driver analysis.
- [ ] **M6 — Audit.** Subgroup parity table, checked in CI.
- [ ] **M7 — Release.** Reproducible evaluation artifact, model card, and a public demo entry point.

---

## Reproducibility notes

- All randomness flows through a single seeded splitter.
- Datasets are versioned by hash; derived artefacts are regenerated, never committed.
- `data/raw/` and `data/processed/` are git-ignored on purpose. Small, redistributable sample fixtures should live under `tests/fixtures/` instead.

---

## Citation

Not yet published. Cite as:

```bibtex
@software{medprice_xai_bd_2026,
  title  = {Medprice-XAI-BD: Explainable and Uncertainty-Aware Medicine Price Prediction for Bangladesh},
  author = {Arnob},
  year   = {2026},
  url    = {https://github.com/Arnobzzz/MEDXAI}
}
```

---

## License

**To be decided.** No `LICENSE` file is present yet — add one (MIT, Apache-2.0, or a restrictive license if the underlying data carries its own terms) before treating the repository as publicly licensed.
