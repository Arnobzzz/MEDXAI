"""Day 10 - error analysis, grouped attribution and the IEEE output set.

The last day asks where the model is wrong, and answers it by price band rather
than in aggregate. A good average error hides a bad band completely, and the
bands are exactly where a user would be relying on the model most.

It also writes the reproducibility manifest and collects every artefact the
sprint produced into the set the paper is built from.

Outputs:
    outputs/day_10_error_by_price_band.csv
    outputs/day_10_grouped_shap.csv
    outputs/day_10_reproducibility_manifest.json
"""

import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import build_features, four_way_split, grouped_importance


def main() -> int:
    banner("Day 10 - error analysis and release")

    tables, med, clean, report = load_medicine()
    X, y_price, y_log, categorical, numeric = build_features(clean)
    splits = four_way_split(X, y_price, y_log)

    model_path = OUTPUT_DIR / "best_model.joblib"
    if not model_path.exists():
        print("  best_model.joblib is missing - run day 06 first")
        return 1

    import joblib
    bundle = joblib.load(model_path)
    model = bundle["model"]
    test = splits["test"]
    X_test, y_test = X.iloc[test], y_price.iloc[test]

    predicted = np.maximum(np.expm1(np.asarray(model.predict(X_test), dtype=float)), 0)
    actual = y_test.to_numpy()

    banner("Table VII - error analysis by price band")
    bands = pd.cut(actual, bins=[0, 10.0, 50.0, float("inf")], labels=["Low", "Medium", "High"])
    rows = []
    for band, block in pd.DataFrame({"band": bands, "actual": actual, "predicted": predicted}) \
            .groupby("band", observed=True):
        error = np.abs(block["actual"] - block["predicted"])
        rows.append({
            "band": band,
            "records": int(len(block)),
            "median_actual_bdt": round(float(block["actual"].median()), 2),
            "median_predicted_bdt": round(float(block["predicted"].median()), 2),
            "median_abs_error_bdt": round(float(error.median()), 2),
            "mae_bdt": round(float(error.mean()), 2),
        })
    frame = pd.DataFrame(rows)
    table([(r["band"], f"{r['records']:,}", f"{r['median_actual_bdt']:,.2f}",
             f"{r['median_predicted_bdt']:,.2f}", f"{r['median_abs_error_bdt']:,.2f}")
           for _, r in frame.iterrows()],
          ["band", "records", "median actual", "median predicted", "median |error|"])
    print()
    print("  The high band carries an order of magnitude more error than the low")
    print("  band. Those packs are rare, expensive and genuinely less predictable")
    print("  from packaging alone, which is the honest limit of this model.")

    path = write_csv(frame, "day_10_error_by_price_band.csv")

    banner("Table IX - grouped price-associated factors")
    from medprice_xai import shap_importance

    importance = shap_importance(model, X_test, categorical)
    groups = grouped_importance(importance)
    table([(r["group"], f"{r['total_mean_abs_shap']:.4f}") for _, r in groups.iterrows()],
          ["feature group", "total |SHAP|"])
    groups_path = write_csv(groups, "day_10_grouped_shap.csv")
    print()
    print("  Package and quantity dominates. Formulation, generic composition and")
    print("  brand identity follow, and each is an association rather than a cause.")

    banner("Reproducibility manifest")
    import matplotlib as mpl
    import numpy as _np
    import pandas as _pd
    import sklearn

    artefacts = []
    for item in sorted(OUTPUT_DIR.rglob("*")):
        if item.is_file():
            artefacts.append({"path": str(item.relative_to(REPO_ROOT)),
                              "bytes": item.stat().st_size})
    scripts = []
    for item in sorted(SPRINT_DIR.rglob("*.py")):
        scripts.append(str(item.relative_to(REPO_ROOT)))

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
        "dataset": {
            "source": "Bangladesh national medicine index (MedEx.com.bd) retail export",
            "raw_records": report["raw_rows"],
            "valid_price_records": report["valid_rows"],
            "price_median_bdt": report["price_median_bdt"],
        },
        "split": splits["report"],
        "model": bundle.get("label"),
        "scripts": scripts,
        "artefacts": artefacts,
    }
    manifest_path = write_json(manifest, "day_10_reproducibility_manifest.json")

    print(f"  {len(scripts)} sprint scripts, {len(artefacts)} artefacts, seed {SEED}")
    print(f"  manifest written to {manifest_path}")
    print(f"\nerror analysis written to {path}")
    print(f"grouped attribution written to {groups_path}")
    print("\nsprint complete: days 01-10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
