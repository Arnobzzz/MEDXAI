"""Day 10 - subgroup audit, model card and release.

The last day checks the thing the whole framework exists to check: does the
model treat subgroups the same way? A good average error can hide a bad
subgroup entirely, and a model that systematically misprices multinational
packs is a pricing-power question, not just an accuracy question.

Outputs:
    outputs/day_10_subgroup_audit.csv
    outputs/day_10_reproducibility_manifest.json
    docs/MODEL_CARD.md
"""

import csv
import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from sklearn.model_selection import train_test_split

AUDIT_DIMENSIONS = ["manufacturer_type", "dosage_form", "is_essential"]
ALPHA = 0.10


def load_model():
    import joblib
    path = OUTPUT_DIR / "best_model.joblib"
    if path.exists():
        return joblib.load(path)
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {"model": make_pipeline(StandardScaler(), Ridge(alpha=1.0)), "label": "ridge", "seed": SEED}


def read_json(name):
    path = OUTPUT_DIR / name
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def main() -> int:
    banner("Day 10 - subgroup audit, model card and release")

    bundle = load_model()
    model = bundle["model"]
    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    train_idx, test_idx = split_indices(len(y), test_size=0.2)
    fit_idx, cal_idx = train_test_split(train_idx, test_size=0.3, random_state=SEED)
    fit_idx, cal_idx = np.sort(fit_idx), np.sort(cal_idx)

    X_fit, X_cal, X_test = X.iloc[fit_idx], X.iloc[cal_idx], X.iloc[test_idx]
    y_fit, y_cal, y_test = y[fit_idx], y[cal_idx], y[test_idx]
    price_test = np.exp(y_test)

    model.fit(X_fit, y_fit)
    log_test = np.clip(model.predict(X_test), -10.0, 20.0)
    point = np.exp(log_test)
    cal_residuals = np.abs(y_cal - np.clip(model.predict(X_cal), -10.0, 20.0))
    q = float(np.quantile(cal_residuals, 1 - ALPHA, method="higher"))
    lower = np.exp(np.clip(log_test - q, -10.0, 20.0))
    upper = np.exp(np.clip(log_test + q, -10.0, 20.0))
    covered = np.asarray((price_test >= lower) & (price_test <= upper))

    banner("Subgroup parity audit")
    frame = df.iloc[test_idx].copy()
    frame["abs_error"] = np.abs(price_test - point)
    frame["covered"] = covered

    audit_rows = []
    for dimension in AUDIT_DIMENSIONS:
        for value, block in frame.groupby(dimension):
            audit_rows.append({
                "dimension": dimension,
                "value": str(value),
                "rows": int(len(block)),
                "mae_bdt": round(float(block["abs_error"].mean()), 4),
                "median_error_bdt": round(float(block["abs_error"].median()), 4),
                "coverage": round(float(block["covered"].mean()), 4),
                "nominal_coverage": round(1 - ALPHA, 4),
                "mean_price_bdt": round(float(np.exp(np.log(pd.to_numeric(block["mrrp_bdt"], errors="coerce").clip(lower=0.01))).mean()), 4),
            })
    table([(r["dimension"], r["value"], r["rows"], f"{r['mae_bdt']:,.2f}", f"{r['coverage']:.1%}")
           for r in audit_rows], ["dimension", "value", "rows", "MAE BDT", "coverage"])

    worst_coverage = min(audit_rows, key=lambda r: r["coverage"])
    worst_mae = max(audit_rows, key=lambda r: r["mae_bdt"])
    print()
    print(f"  weakest coverage   {worst_coverage['dimension']} = {worst_coverage['value']}"
          f"  ({worst_coverage['coverage']:.1%} vs nominal {1 - ALPHA:.0%})")
    print(f"  largest MAE        {worst_mae['dimension']} = {worst_mae['value']}"
          f"  ({worst_mae['mae_bdt']:,.2f} BDT)")

    ensure_dirs()
    csv_path = OUTPUT_DIR / "day_10_subgroup_audit.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audit_rows[0].keys()))
        writer.writeheader()
        writer.writerows(audit_rows)

    banner("Model card")
    overall = price_metrics(price_test, point)
    card = REPO_ROOT / "docs" / "MODEL_CARD.md"
    card.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Model card - Medprice-XAI-BD price model",
        "",
        f"- **Generated**: day 10 of the sprint, seed `{SEED}`",
        f"- **Dataset**: `{source}`",
        f"- **Model**: {bundle.get('label', 'unknown')}",
        "- **Target**: maximum retail price (MRP) in BDT, modelled in log space",
        "",
        "## Intended use",
        "",
        "Estimate a defensible price range for a medicine pack and show the reasoning",
        "behind that range, for a pharmacist, an analyst or a reviewer. The model",
        "supports judgement; it does not replace it and it does not set prices.",
        "",
        "## Out of scope",
        "",
        "- Not a pricing decision tool for a commercial launch.",
        "- Not valid outside Bangladesh without refitting on local data.",
        "- Not valid for packs outside the observed strengths, dosage forms or pack sizes.",
        "",
        "## Held-out performance",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| MAE | {overall['MAE_BDT']:,.2f} BDT |",
        f"| RMSE | {overall['RMSE_BDT']:,.2f} BDT |",
        f"| MAPE | {overall['MAPE_pct']:.1f}% |",
        f"| R2 (BDT scale) | {overall['R2']:+.3f} |",
        f"| R2 (log scale) | {overall['R2_log']:+.3f} |",
        f"| Test rows | {overall['n']} |",
        "",
        "## Uncertainty",
        "",
        "- Method: split conformal prediction on log price.",
        f"- Nominal coverage {1 - ALPHA:.0%}, empirical {float(covered.mean()):.1%}.",
        f"- Mean interval width {float(np.mean(upper - lower)):,.2f} BDT.",
        "",
        "## Subgroup audit",
        "",
        "| Dimension | Value | Rows | MAE BDT | Coverage |",
        "|---|---|---|---|---|",
    ]
    for r in audit_rows:
        lines.append(f"| {r['dimension']} | {r['value']} | {r['rows']} | {r['mae_bdt']:,.2f} | {r['coverage']:.1%} |")
    lines += [
        "",
        "## Limitations",
        "",
        "- Coverage is a distribution-free guarantee over the calibration split, not a",
        "  promise for every subgroup. Where a subgroup's coverage sits below nominal,",
        "  that subgroup is under-served by the interval and should be flagged.",
        "- The model sees no image, no clinical indication and no supply-side pressure.",
        "  Price negotiation and supply shocks are outside its reach.",
        "- If the dataset above is the synthetic fixture, these results describe the",
        "  pipeline, not the market. That distinction is stated on purpose.",
        "",
        "## Reproducibility",
        "",
        f"- Single seed `{SEED}` for every split and every estimator.",
        "- `outputs/day_10_reproducibility_manifest.json` records library versions and",
        "  the SHA-256 of every artefact this sprint produced.",
        "",
    ]
    card.write_text("\n".join(lines), encoding="utf-8")
    print(f"model card written to {card}")

    banner("Reproducibility manifest")
    import matplotlib as mpl
    import numpy as _np
    import pandas as _pd
    import sklearn

    artefacts = []
    for item in sorted(OUTPUT_DIR.rglob("*")):
        if item.is_file():
            artefacts.append({"path": str(item.relative_to(REPO_ROOT)),
                              "bytes": item.stat().st_size, "sha256": sha256(item)})
    scripts = []
    for item in sorted(SPRINT_DIR.rglob("*.py")):
        scripts.append({"path": str(item.relative_to(REPO_ROOT)), "sha256": sha256(item)})

    manifest = {
        "day": 10,
        "seed": SEED,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "libraries": {
            "numpy": _np.__version__,
            "pandas": _pd.__version__,
            "scikit-learn": sklearn.__version__,
            "matplotlib": mpl.__version__,
        },
        "dataset": source,
        "model": bundle.get("label", "unknown"),
        "held_out_metrics": overall,
        "scripts": scripts,
        "artefacts": artefacts,
    }
    path = write_json(manifest, "day_10_reproducibility_manifest.json")
    print(f"manifest written to {path}  ({len(scripts)} scripts, {len(artefacts)} artefacts)")
    print()
    print("sprint complete: days 01-10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
