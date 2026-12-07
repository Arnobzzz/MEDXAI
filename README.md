# 💊 Medprice-XAI-BD

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)]()
[![Sprint: Day 1-10](https://img.shields.io/badge/sprint-Day%201--10-green.svg)]()
[![CI](https://img.shields.io/badge/CI-reproducibility--check-blue.svg)]()

An **explainable and uncertainty-aware** machine learning framework for medicine price prediction in Bangladesh.

Medicine price is not a clean function of a molecule. One drug appears under many brands, from many manufacturers, in many dosage forms and pack sizes, and its price moves with distributor margin, import parity and market timing. A model that emits a bare price number is therefore wrong in three specific ways - it cannot explain itself, it cannot say how sure it is, and it cannot be checked for treating one kind of pack differently from another. This framework treats all three as design requirements rather than reporting-stage afterthoughts.

## 📂 Repository Structure

- `iterative_sprints/` — Day 1 to Day 10: the sprint, one directory per day, each with a runnable script and its notes.
- `src/medxai/` — the library: the canonical schema as code, and the deterministic build that derives the columns nobody should type by hand.
- `scripts/` — `validate_dataset.py` (read-only conformance report for any export) and `build_dataset.py` (builds the canonical table).
- `docs/` — data dictionary, methodology, data sources, model card, reproducibility notes.
- `data/` — raw and processed data. Deliberately **not** committed: everything derived is rebuilt by a script.
- `tests/` — unit tests plus the synthetic fixture the sprint runs against.

## 🗓 The 10-Day Sprint

Each day is one directory, one runnable script, one notes file, and a machine-readable artefact. The order is serial and each day depends on the one before it.

| Day | Script | Artefact | What the day establishes |
|---|---|---|---|
| 01 | `day_01_script.py` | canonical manifest | **The contract.** One row is one pack. 14 canonical fields, 2 required in a raw export, and the columns forbidden as model inputs. |
| 02 | `day_02_script.py` | provenance manifest | **Sources.** Where price data comes from, and a SHA-256 for every artefact in play. |
| 03 | `day_03_script.py` | build report | **Ingestion.** Messy export to canonical pack-level table, with the row accounting printed. |
| 04 | `day_04_script.py` | quality report | **Audit.** Completeness, outliers, duplication, and how price actually behaves by dosage form and manufacturer type. |
| 05 | `day_05_script.py` | feature manifest | **Features.** The modelling matrix, plus a leakage guard that fails the day rather than warning. |
| 06 | `day_06_script.py` | baseline metrics | **Baseline.** A transparent ridge on log price, scored against a mean predictor. |
| 07 | `day_07_script.py` | model comparison | **Models.** Ridge vs random forest vs gradient boosting, with 5-fold CV as a second opinion. |
| 08 | `day_08_script.py` | uncertainty report | **Uncertainty.** Split conformal intervals with a coverage guarantee, reported per subgroup. |
| 09 | `day_09_script.py` | explanations | **Explainability.** Global importance, partial dependence, and a per-pack explanation card. |
| 10 | `day_10_script.py` | subgroup audit + model card | **Audit and release.** Subgroup parity, a generated model card, and the reproducibility manifest. |

## 🚀 Quick Start

```bash
pip install -r requirements.txt
pip install -e .

# run one day
python iterative_sprints/day_05/day_05_script.py

# run the whole sprint, in order
for d in 01 02 03 04 05 06 07 08 09 10; do
  python iterative_sprints/day_$d/day_${d}_script.py
done
```

Each script prints its findings, writes a JSON artefact into `outputs/`, and draws figures into `outputs/figures/`.

## 📊 Using Your Own Data

1. Drop the export into `data/raw/`.
2. Check it against the canonical schema:
   ```bash
   python scripts/validate_dataset.py data/raw/your_export.csv
   ```
3. Build the canonical table:
   ```bash
   python scripts/build_dataset.py --raw data/raw/your_export.csv \
       --out data/processed/products.csv --source-id your-source --drop-duplicates
   ```
4. Run the sprint. Every day picks the real table up automatically.

Until a real export is in place the sprint runs against `tests/fixtures/sample_products.csv`, which is **synthetic** and labelled as such in every artefact that names it. A pipeline that passes on synthetic data has proved its plumbing, not its market fit.

## 🔁 Reproducibility

One seed (`20261207`) drives every split and every estimator. `outputs/day_10_reproducibility_manifest.json` records library versions and a SHA-256 for every script and artefact the sprint produced. The CI workflow runs the day scripts as smoke tests on every push.

## ⚖️ License

MIT — see [LICENSE](LICENSE).

## 📚 Citation

See [CITATION.cff](CITATION.cff) and the generated [model card](docs/MODEL_CARD.md).
