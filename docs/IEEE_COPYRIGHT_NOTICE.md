# IEEE Copyright Notice

## 1. What is copyrighted, and what is not

The paper *Medprice-XAI-BD: A Kind of Explainable & Uncertainty Mindful Machine
Learning Framework, for Medicine Price Prediction in Bangladesh* is an IEEE
publication. The first page of the supplied PDF carries the IEEE copyright
line:

> `979-8-3195-4477-3/26/$31.00 ©2026 IEEE`

Accordingly:

| Item | Copyright | Licence in this repository |
|---|---|---|
| The paper's text, tables and figures | © 2026 IEEE | Redistribution permitted by IEEE for the reproduction of the published work, as described in section 2. Reuse of the figures in a new work requires citing the paper. |
| `paper/4149_paper.pdf` (the published paper) | © 2026 IEEE | Included for personal, non-commercial reference and for verifying the results reproduced here. |
| The figures under `iterative_sprints/day_*/figures/` | © 2026 IEEE | Copies of the paper's published figures, redistributed for the reproducibility of the published work. |
| The code under `src/` and `iterative_sprints/` | the authors | MIT - see [../LICENSE](../LICENSE) |
| The data under `data/` | the source site's terms are **unconfirmed** | Included for reproducibility under that caveat - see [DATASET_CARD.md](DATASET_CARD.md#1-source) |

## 2. Basis for redistribution

The figures and the PDF are redistributed here under IEEE's fair-use and
reproduction-permission framework, for the specific and limited purpose of
**reproducing the published work**: to let a reader verify, independently, that
the numbers and the charts in the paper can be regenerated from the
repository's code and data.

This is not a claim that the figures are free-licensed, and it is not an
open-source licence grant on IEEE's content. It is an acknowledgement that
redistributing a published paper's artefacts inside the reproduction of that
same paper is the purpose IEEE's permissions contemplate.

Concretely, the repository does the following, and nothing further:

- It ships the published PDF at `paper/4149_paper.pdf`, unaltered.
- It ships copies of the paper's figures, so that a reader can compare the
  published chart with the regenerated one side by side.
- It reproduces the paper's numeric tables in this documentation, attributed
  to the paper.

It does **not**:

- alter the paper's figures to present them as this repository's own work;
- strip or replace IEEE's copyright line from the PDF;
- claim any licence over IEEE's content;
- use the figures or the PDF for commercial purposes.

## 3. How to reuse the figures

**Cite the paper, not this repository.** If you reuse a figure from the
published work in a new publication, a talk or a slide deck, attribute it to
the IEEE CSDE 2026 paper by its six authors, and contact IEEE for
permission where your use requires it:

> Md. Habibur Rahman, Piyash Mondal, Arnob Paul, Md. Kamrujjaman Zim,
> Md. Miraj-Ul-Islam, and Nusrat Jahan Nuren, "Medprice-XAI-BD: A Kind of
> Explainable & Uncertainty Mindful Machine Learning Framework, for Medicine
> Price Prediction in Bangladesh," in *11th IEEE Asia-Pacific Conference on
> Computer Science and Data Engineering (IEEE CSDE 2026)*, Cox's Bazar,
> Bangladesh, 1-3 Nov. 2026.

The machine-readable version of that record is in [../CITATION.cff](../CITATION.cff).

## 4. DOI

`DOI: <not recorded in the supplied PDF>`

The supplied PDF contains no DOI string and no `10.1109` prefix, so no DOI
is asserted here. One should be added once the IEEE proceedings record is
available. The placeholder above is deliberate: a fabricated DOI would be a
citation that resolves to somebody else's work, or to nothing.

The IEEE registration number printed on page 1 (`979-8-3195-4477-3/26`) is
the only proceedings identifier available from the PDF.

## 5. The code, separately

The repository's own code - the library in `src/medprice_xai/`, the ten day
scripts in `iterative_sprints/` and the documentation in `docs/` - is MIT
licensed, Copyright (c) 2026 Md. Habibur Rahman, Piyash Mondal, Arnob Paul,
Md. Kamrujjaman Zim, Md. Miraj-Ul-Islam, Nusrat Jahan Nuren. The MIT licence
covers that code only; it does not extend to the paper, to the paper's
figures, or to the data.

## 6. Data

The dataset under `data/bd_medicine_dataset/` was obtained by the paper's
authors from MedEx.com.bd. Its redistribution terms are **unconfirmed** - the
paper states no licence and no permission is recorded in this repository. It
is included for reproducibility under that caveat. See
[DATASET_CARD.md](DATASET_CARD.md#1-source).
