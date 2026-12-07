# Day 08 - Uncertainty quantification

Added calibrated prediction intervals with a coverage guarantee, not a plausible-looking error bar.

- Method: split conformal prediction on log price. The model is fitted on one part of the training data and the residual quantile is calibrated on a part it has never seen, so the coverage guarantee holds without assuming the price distribution is normal, log-normal or anything else.
- Coverage is reported per subgroup, not only overall. A global coverage of 90% that hides 78% for one manufacturer type is not a guarantee anyone should quote.
- The calibration curve is plotted against the nominal rate so the gap between promised and delivered coverage is visible rather than asserted.
- Intervals are produced in log space and exponentiated, so they are asymmetric in BDT - which is correct for a multiplicative quantity, and is why a symmetric Gaussian interval would be wrong here.
- Artefacts: `outputs/day_08_uncertainty.json` and two figures.
