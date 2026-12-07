"""Day 06 - four regression models on the same split.

Random Forest, XGBoost, LightGBM and CatBoost, all trained on log price and all
scored in Bangladeshi Taka. CatBoost is expected to win because the feature
set is dominated by high-cardinality categoricals, which is exactly what
ordered boosting is for - but that is a hypothesis, and this is the day that
tests it.

Outputs:
    outputs/day_06_model_metrics.csv
    outputs/day_06_model_comparison.png
    outputs/day_06_actual_vs_predicted.png
    outputs/best_model.joblib
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import build_features, four_way_split, train_regressors

PUBLISHED = "bd_medicine_model_metrics.csv"


def main() -> int:
    banner("Day 06 - regression model comparison")

    tables, med, clean, report = load_medicine()
    X, y_price, y_log, categorical, numeric = build_features(clean)
    splits = four_way_split(X, y_price, y_log)

    train, validation, test = splits["train"], splits["validation"], splits["test"]
    X_train, X_val, X_test = X.iloc[train], X.iloc[validation], X.iloc[test]
    y_train_log, y_val_log, y_test_log = y_log.iloc[train], y_log.iloc[validation], y_log.iloc[test]
    y_test_price = y_price.iloc[test]

    print(f"  train {len(train):,}   test {len(test):,}   seed {SEED}")
    print("  training four models on log price; scoring on the BDT scale\n")

    metrics, fitted = train_regressors(
        X_train, y_train_log, X_val, y_val_log, X_test, y_test_log, categorical, numeric
    )

    banner("Table II - regression model comparison")
    table([(r["model"], f"{r['MAE_BDT']:,.2f}", f"{r['RMSE_BDT']:,.2f}", f"{r['R2']:.4f}",
            f"{r['MAPE_percent']:.2f}") for _, r in metrics.iterrows()],
          ["model", "MAE BDT", "RMSE BDT", "R2", "MAPE %"])

    best = metrics.iloc[0]
    print(f"\n  best on RMSE: {best['model']}  (MAE {best['MAE_BDT']:,.2f} BDT, R2 {best['R2']:.4f})")

    reference_path = published("06", PUBLISHED)
    if reference_path.exists():
        banner("Against the published run")
        reference = pd.read_csv(reference_path).set_index("model")
        rows = []
        for _, r in metrics.iterrows():
            name = r["model"]
            if name in reference.index:
                rows.append((name, f"{r['MAE_BDT']:,.2f}", f"{reference.loc[name, 'MAE_BDT']:,.2f}",
                             f"{r['RMSE_BDT']:,.2f}", f"{reference.loc[name, 'RMSE_BDT']:,.2f}"))
        table(rows, ["model", "MAE now", "MAE published", "RMSE now", "RMSE published"])
        print()
        print("  The published numbers come from the paper's run of this pipeline.")
        print("  A small difference here is expected: library versions and the split")
        print("  RNG can move a boosted model by a fraction of a BDT. A large one")
        print("  would mean the pipeline changed, not the hardware.")

    path = write_csv(metrics, "day_06_model_metrics.csv")

    import joblib
    ensure_dirs()
    model_path = OUTPUT_DIR / "best_model.joblib"
    joblib.dump({"model": fitted[str(best["model"])], "label": str(best["model"]),
                 "features": list(X.columns), "seed": SEED}, model_path)

    style()
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = metrics["model"].tolist()
    maes = metrics["MAE_BDT"].tolist()
    rmses = metrics["RMSE_BDT"].tolist()
    ax.bar([l for l in labels], maes, color="#2f7d6f", label="MAE")
    ax.set_ylabel("MAE (BDT)")
    ax2 = ax.twinx()
    ax2.bar([l for l in labels], rmses, color="#b5651d", alpha=0.55, label="RMSE")
    ax2.set_ylabel("RMSE (BDT)")
    ax.set_title("Regression model comparison")
    ax.legend(loc="upper left")
    p1 = savefig(fig, "day_06_model_comparison.png")

    predicted = fitted[str(best["model"])].predict(X_test)
    actual = y_test_price.to_numpy()
    predicted_price = np.maximum(np.expm1(np.asarray(predicted, dtype=float)), 0)

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(actual, predicted_price, s=10, alpha=0.5, color="#2f7d6f", edgecolor="none")
    lo, hi = float(min(actual.min(), predicted_price.min())), float(max(actual.max(), predicted_price.max()))
    ax.plot([lo, hi], [lo, hi], "--", color="#b5651d", linewidth=1.5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("actual price (BDT)")
    ax.set_ylabel("predicted price (BDT)")
    ax.set_title("Actual vs predicted (log-log)")
    p2 = savefig(fig, "day_06_actual_vs_predicted.png")

    print(f"\nmetrics written to {path}")
    print(f"best model ({best['model']}) saved to {model_path}")
    print(f"figures: {p1.name}, {p2.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
