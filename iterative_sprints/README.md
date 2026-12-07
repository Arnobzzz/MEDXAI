# The 10-day sprint

Ten days, in order. Each day is one directory with a runnable script and a notes file. Run them in sequence: each day consumes the artefact the previous day wrote.

| Day | Focus | Reads | Writes |
|---|---|---|---|
| 01 | The canonical contract | - | `day_01_canonical_manifest.json` |
| 02 | Sources and provenance | `outputs/` | `day_02_provenance.json` |
| 03 | Ingestion and harmonisation | `data/raw/` | `day_03_build_report.json` |
| 04 | Data quality audit | canonical table | `day_04_quality_report.md` |
| 05 | Features and the leakage guard | canonical table | `day_05_feature_manifest.json` |
| 06 | Transparent baseline | features | `day_06_baseline_metrics.json` |
| 07 | Model comparison | features | `best_model.joblib` |
| 08 | Uncertainty | `best_model.joblib` | `day_08_uncertainty.json` |
| 09 | Explainability | `best_model.joblib` | `day_09_explanations.json` |
| 10 | Subgroup audit and release | days 06-09 | `day_10_subgroup_audit.csv`, `docs/MODEL_CARD.md` |

`common.py` holds everything the sprint shares: where the data comes from, the seed, the feature contract, and the columns that are forbidden as model inputs. A day script imports it and inherits all of that, so the ten days cannot drift apart.

```bash
for d in 01 02 03 04 05 06 07 08 09 10; do
  python iterative_sprints/day_$d/day_${d}_script.py
done
```
