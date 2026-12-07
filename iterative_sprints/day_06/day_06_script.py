"""Day 06 - the transparent baseline.

A regularised linear model on log price, scored against a mean predictor. The
baseline is deliberately dull: if a boosted forest cannot beat a ridge by a
wide margin on a held-out split, the boosted forest is not earning its
complexity and the honest thing is to ship the ridge.

Outputs:
    outputs/day_06_baseline_metrics.json
    outputs/figures/day_06_*.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main() -> int:
    banner("Day 06 - the transparent baseline")

    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    train_idx, test_idx = split_indices(len(y), test_size=0.2)

    print(f"dataset   {source}")
    print(f"split     {len(train_idx)} train / {len(test_idx)} test   (seed {SEED})")

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    price_test = np.exp(y_test)

    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    model.fit(X_train, y_train)
    log_pred = np.clip(model.predict(X_test), -10.0, 20.0)
    pred = np.exp(log_pred)

    mean_pred = np.full(len(y_test), np.exp(y_train.mean()))

    banner("Held-out performance")
    ridge = price_metrics(price_test, pred)
    naive = price_metrics(price_test, mean_pred)
    table([
        ("ridge on log price", f"{ridge['MAE_BDT']:,.2f}", f"{ridge['RMSE_BDT']:,.2f}",
         f"{ridge['MAPE_pct']:.1f}%", f"{ridge['R2']:+.3f}", f"{ridge['R2_log']:+.3f}"),
        ("mean predictor", f"{naive['MAE_BDT']:,.2f}", f"{naive['RMSE_BDT']:,.2f}",
         f"{naive['MAPE_pct']:.1f}%", f"{naive['R2']:+.3f}", f"{naive['R2_log']:+.3f}"),
    ], ["model", "MAE BDT", "RMSE BDT", "MAPE", "R2 (BDT)", "R2 (log)"])

    banner("Bias")
    print(f"  mean signed error   {ridge['bias_BDT']:+.2f} BDT")
    print("  a negative bias means the model under-predicts: it is pricing cheap")
    print("  packs too high and expensive packs too low, which flatters MAPE.")

    style()

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(price_test, pred, s=18, alpha=0.6, color="#2f7d6f", edgecolor="none")
    lo = float(min(price_test.min(), pred.min()))
    hi = float(max(price_test.max(), pred.max()))
    ax.plot([lo, hi], [lo, hi], "--", color="#b5651d", linewidth=1.5)
    ax.set_xlabel("actual MRP (BDT)")
    ax.set_ylabel("predicted MRP (BDT)")
    ax.set_title("Ridge baseline: predicted vs actual")
    p1 = savefig(fig, "day_06_predicted_vs_actual.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    residuals = price_test - pred
    ax.hist(residuals, bins=40, color="#2f7d6f", edgecolor="white")
    ax.axvline(0, color="#b5651d", linestyle="--", linewidth=1.5)
    ax.set_title("Residual distribution (BDT)")
    ax.set_xlabel("actual - predicted")
    ax.set_ylabel("packs")
    p2 = savefig(fig, "day_06_residuals.png")

    payload = {
        "day": 6,
        "source": source,
        "model": "StandardScaler + Ridge(alpha=1.0) on log price",
        "split": {"seed": SEED, "n_train": int(len(train_idx)), "n_test": int(len(test_idx))},
        "ridge": ridge,
        "mean_predictor": naive,
        "figures": [p1.name, p2.name],
    }
    path = write_json(payload, "day_06_baseline_metrics.json")
    print(f"\nbaseline metrics written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
