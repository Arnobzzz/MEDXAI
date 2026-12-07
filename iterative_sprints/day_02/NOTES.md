# Day 02 - Sources, provenance and acquisition

Recorded where the data is supposed to come from, what has actually been acquired, and a SHA-256 for every artefact in play.

- Registered the four candidate sources (DGDA, MoHFW, WHO EML, retail survey) together with what each provides and what it cannot provide. The retail survey is flagged as the most likely blocker for an open release, because its licence terms are the ones most likely to restrict redistribution.
- Established that provenance is mandatory rather than optional: price lists get revised, and without a hash you cannot say which revision a result came from.
- Artefact: `outputs/day_02_provenance.json`.

Until the export is attached, the sprint runs on `tests/fixtures/sample_products.csv`, which is **synthetic** and labelled as such in every artefact that names it.
