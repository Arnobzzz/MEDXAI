# Day 09 - Explainability

Explains the model that actually ships: global structure, one feature response curve, and one pack reasoning.

- Three levels of explanation, because a regulator needs all three: permutation importance for what drives the model overall, partial dependence for how price responds to strength, and a per-pack explanation card for a single product.
- The explanation card is the one that makes the output usable. A price with no reasoning cannot be challenged, and an unchallengeable output is not a decision tool.
- SHAP is used where the model supports it and degrades to permutation importance where it does not, rather than failing the sprint. The method actually used is recorded in the artefact, so the reader knows which one they are looking at.
- The card shows contributions in log space, which is the space the model reasons in; converting to BDT would misstate the magnitudes.
- Artefacts: `outputs/day_09_explanations.json` and three figures.
