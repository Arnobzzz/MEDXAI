# Day 10 - Subgroup audit, model card and release

Checked the thing the whole framework exists to check, then wrote the release documents.

- The audit reports MAE and interval coverage per subgroup: manufacturer type, dosage form and EML membership. A good average can hide a bad subgroup completely.
- The interesting row is manufacturer type. Multinational packs sit above local packs at the same generic, strength and form, and the model has no reason to know that, so if its coverage differs between the two, that is the audit doing its job.
- The model card is generated, not hand-written, so it cannot drift from the run that produced it. It states intended use, out-of-scope cases, held-out performance, uncertainty, the subgroup table and the limitations.
- The card says plainly whether the dataset was synthetic. A pipeline that passes on synthetic data has proved its plumbing, not its market fit, and the document should not let anyone forget the difference.
- The reproducibility manifest records library versions and a SHA-256 for every script and every artefact.
- Artefacts: `outputs/day_10_subgroup_audit.csv`, `outputs/day_10_reproducibility_manifest.json`, `docs/MODEL_CARD.md`.
