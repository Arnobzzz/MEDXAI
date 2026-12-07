# Day 02 - Acquiring and loading the source tables

**Sprint position:** Day 02 of 10 - loads all six source CSV tables through one reader so every later stage sees the same normalised column names.
**Deliverables:** `iterative_sprints/day_02/day_02_script.py`, `iterative_sprints/day_02/figures/`, `iterative_sprints/day_02/outputs/`
**Run with:** `python3 iterative_sprints/day_02/day_02_script.py`

## What this day does

The source is the "Assorted Medicine Dataset of Bangladesh", a retail listing export from the national medicine index MedEx.com.bd, collected around 2022-2023. It arrives as six CSVs with different column spellings and encoding quirks: `medicine`, `generic`, `manufacturer`, `indication`, `drug_class` and `dosage_form`.

`medprice_xai.io.load_tables` walks the dataset directory, reads every CSV, and standardises each column name the same way - lowercased, with every run of non-alphanumeric characters collapsed to a single underscore. That is what makes `Package Size` and `package_size` the same column to every later stage, and it is why the extraction code can name one column without knowing which export it came from. Reading falls back from UTF-8 to a lossy Latin-1 decode rather than failing the sprint on one bad byte in a 21,714-row file.

The second thing this day establishes is the shape of the problem. The medicine table has ten columns and no price column. The script prints the dtype and non-null count for every column, then samples four package strings to show where the price actually lives: inside free text, as Taka amounts. Day 04 recovers that target; Day 03 counts the corpus.

## Published numbers this day reproduces

| quantity | published | source |
|---|---|---|
| Medicine records in the source export | 21,714 | Paper Table I, Section IV-A |
| Attributes on the medicine table | brand name, generic name, medicine type, dosage form, strength, manufacturer, package container, package size | Paper Section IV-A |
| Columns actually present on the medicine table | not published - regenerated 10, including `brand_id` and `slug` | `outputs/day_02_dataset_load.json` |
| Rows on the auxiliary tables | not published - regenerated: generic 1,711; indication 2,043; drug_class 453; manufacturer 240; dosage_form 113 | `outputs/day_02_dataset_load.json` |
| Dataset origin and collection period | MedEx.com.bd retail export, circa 2022-2023 | Paper Table I |

The paper publishes row counts for the medicine table only. The auxiliary table counts above are regenerated from this repo's data and are not published figures.

## Decisions and assumptions

- Column standardisation happens at read time rather than in each downstream script, so there is one spelling of every column in the sprint.
- The load order is the sorted glob order of the dataset directory and each table is keyed by its file stem, so the names in the JSON record are stable across machines.
- A record with no price is kept at this stage. Dropping it is Day 04's decision, and it belongs there because that is where the price parser lives.
- The sample of package strings is drawn with `random_state=42` so the printed illustration is identical on every run.

## Honest caveats

- **The paper describes a clean schema; the export does not have one.** This script exists precisely because column names, casing and encodings vary between exports of the same site.
- **The export carries no price column**, so the paper's 21,714 "records" are package listings, not priced products. Every downstream number depends on Day 04's parser being right.
- **Library versions differ from the published run** (pandas 3.0.2 here), and the **split differs in two rows** (12,980 / 2,164 / 2,164 / 4,328 here against the paper's 12,982 / 2,164 / 2,163 / 4,328, because the calibration subset is sized as 12.5% of the post-test remainder). Neither affects this day's counts, but both change what Days 05-10 report.
- **Numeric NaNs are imputed with `SimpleImputer(strategy="median")` inside the sklearn `ColumnTransformer`, median learned from training rows only**, rather than being filled before the split as the source notebook does. No test statistic leaks; the filled values differ from the notebook's. First bites on Day 06.
- The paper's published metrics are the authority; this repo's regenerated metrics are the reproduction. Never present the reproduction as identical to the paper.

## Reproducibility

- Command: `python3 iterative_sprints/day_02/day_02_script.py`, from the repository root.
- Seed: 42, from `src/medprice_xai/config.py`, used here only for the reproducible 4-row package-text sample.
- Writes under `outputs/`: `day_02_dataset_load.json` with the source description, the collection period, and for every table its row count, column count and column names.
- Reads from `data/bd_medicine_dataset/` via `medprice_xai.config.DATASET_DIR`. Writes no figure.

## Artefacts

| artefact path | what it is | published vs regenerated |
|---|---|---|
| `outputs/day_02_dataset_load.json` | table inventory: rows, columns and column names per source CSV | regenerated |
| `data/bd_medicine_dataset/*.csv` | the six source tables the sprint reads | published (source data, not a paper artefact) |
| `iterative_sprints/day_02/outputs/` | empty - the paper publishes no load-stage artefact | published (none) |
