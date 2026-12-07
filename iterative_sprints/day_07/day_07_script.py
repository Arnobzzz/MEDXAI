"""Day 07 - model comparison.

Three model families on the same split, with cross-validation as a second
opinion. The winner is saved so that days 8, 9 and 10 all explain and audit
the same model, rather than each picking its own favourite.

Outputs:
    outputs/day_07_model_comparison.csv
    outputs/day_07_model_comparison.json
    outputs/best_model.joblib
    outputs/figures/day_07_model_comparison.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CANDIDATES = {
    "ridge": lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "random_forest": lambda: RandomForestRegressor(n_estimators=300, min_samples_leaf=2,
                                                    random_state=SEED, n_jobs=-1),
    "gradient_boosting": lambda: GradientBoostingRegressor(n_estimators=300, learning_rate=0.05,
                                                            max_depth=3, random_state=SEED),
}


def main() -> int:
    banner("Day 07 - model comparison")

    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    train_idx, test_idx = split_indices(len(y), test_size=0.2)
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    price_test = np.exp(y_test)

    print(f"dataset  {source}   split {len(train_idx)}/{len(test_idx)}  (seed {SEED})")

    rows = []
    results = {}
    fitted = {}

    for label, factory in CANDIDATES.items():
        model = factory()
        model.fit(X_train, y_train)
        log_pred = np.clip(model.predict(X_test), -10.0, 20.0)
        metrics = price_metrics(price_test, np.exp(log_pred))
        cv = cross_val_score(factory(), X_train, y_train, cv=KFold(n_splits=5, shuffle=True, random_state=SEED),
                             scoring="neg_mean_absolute_error")
        metrics["cv_mae_log"] = float(-cv.mean())
        metrics["cv_mae_log_std"] = float(cv.std())
        results[label] = metrics
        fitted[label] = model
        rows.append((label, f"{metrics['MAE_BDT']:,.2f}", f"{metrics['RMSE_BDT']:,.2f}",
                     f"{metrics['MAPE_pct']:.1f}%", f"{metrics['R2']:+.3f}",
                     f"{metrics['R2_log']:+.3f}", f"{metrics['cv_mae_log']:.4f}"))

    banner("Held-out performance and 5-fold CV")
    table(rows, ["model", "MAE BDT", "RMSE BDT", "MAPE", "R2 (BDT)", "R2 (log)", "CV MAE log"])

    best_label = min(results, key=lambda k: results[k]["MAE_BDT"])
    print(f"\nbest on held-out MAE: {best_label}  ({results[best_label]['MAE_BDT']:,.2f} BDT)")

    import joblib
    ensure_dirs()
    model_path = OUTPUT_DIR / "best_model.joblib"
    joblib.dump({"model": fitted[best_label], "label": best_label, "features": names, "seed": SEED},
                 model_path)

    style()
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = [r[0] for r in rows]
    values = [results[l]["MAE_BDT"] for l in labels]
    ax.bar(labels, values, color=["#b5651d" if l == best_label else "#2f7d6f" for l in labels])
    ax.set_ylabel("held-out MAE (BDT)")
    ax.set_title("Model comparison (lower is better)")
    p = savefig(fig, "day_07_model_comparison.png")

    import csv
    csv_path = OUTPUT_DIR / "day_07_model_comparison.csv"
    ensure_dirs()
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["model", "MAE_BDT", "RMSE_BDT", "MAPE_pct", "R2", "R2_log", "cv_mae_log"])
        for label, *_ in rows:
            m = results[label]
            writer.writerow([label, m["MAE_BDT"], m["RMSE_BDT"], m["MAPE_pct"], m["R2"], m["R2_log"], m["cv_mae_log"]])

    payload = {"day": 7, "source": source, "best_model": best_label, "results": results,
               "split": {"seed": SEED, "n_train": int(len(train_idx)), "n_test": int(len(test_idx))},
               "model_path": str(model_path.relative_to(REPO_ROOT))}
    path = write_json(payload, "day_07_model_comparison.json")
    print(f"\ncomparison written to {csv_path}")
    print(f"metrics written to {path}")
    print(f"winning model ({best_label}) saved to {model_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
