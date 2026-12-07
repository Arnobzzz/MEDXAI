"""Day 08 - uncertainty quantification.

A point estimate with no interval is a promise of precision the data cannot
support. Split conformal prediction gives an interval with a coverage
guarantee that holds without any distributional assumption: calibrate the
residual quantile on data the model has never seen, and the interval covers at
the stated rate on fresh data.

Outputs:
    outputs/day_08_uncertainty.json
    outputs/figures/day_08_*.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

ALPHAS = [0.05, 0.10, 0.20, 0.30]
TARGET_ALPHA = 0.10


def load_model():
    """The model chosen on day 07, so this day audits what actually ships."""
    import joblib
    path = OUTPUT_DIR / "best_model.joblib"
    if path.exists():
        return joblib.load(path)
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {"model": make_pipeline(StandardScaler(), Ridge(alpha=1.0)), "label": "ridge",
            "features": None, "seed": SEED}


def main() -> int:
    banner("Day 08 - uncertainty quantification")

    bundle = load_model()
    model = bundle["model"]
    print(f"model under audit: {bundle.get('label', 'unknown')}")

    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    train_idx, test_idx = split_indices(len(y), test_size=0.2)

    # Split the training portion again: one part to fit, one to calibrate.
    fit_idx, cal_idx = train_test_split(train_idx, test_size=0.3, random_state=SEED)
    fit_idx, cal_idx = np.sort(fit_idx), np.sort(cal_idx)

    X_fit, X_cal = X.iloc[fit_idx], X.iloc[cal_idx]
    y_fit, y_cal = y[fit_idx], y[cal_idx]
    X_test, y_test = X.iloc[test_idx], y[test_idx]
    price_test = np.exp(y_test)

    print(f"dataset  {source}")
    print(f"fit {len(fit_idx)} / calibrate {len(cal_idx)} / test {len(test_idx)}  (seed {SEED})")

    model.fit(X_fit, y_fit)
    log_pred_test = np.clip(model.predict(X_test), -10.0, 20.0)
    log_pred_cal = np.clip(model.predict(X_cal), -10.0, 20.0)
    cal_residuals = np.abs(y_cal - log_pred_cal)

    banner("Conformal coverage across alpha")
    rows = []
    for alpha in ALPHAS:
        q = float(np.quantile(cal_residuals, 1 - alpha, method="higher"))
        lower = np.exp(np.clip(log_pred_test - q, -10.0, 20.0))
        upper = np.exp(np.clip(log_pred_test + q, -10.0, 20.0))
        covered = ((price_test >= lower) & (price_test <= upper)).mean()
        width = float(np.mean(upper - lower))
        rows.append((f"{alpha:.2f}", f"{1 - alpha:.0%}", f"{covered:.1%}", f"{width:,.2f}", f"{q:.4f}"))
    table(rows, ["alpha", "nominal", "empirical coverage", "mean width BDT", "q (log)"])
    print("\n  the guarantee is one-sided and finite-sample: empirical coverage sits at")
    print("  or above the nominal rate, and never depends on the data being normal.")

    q_star = float(np.quantile(cal_residuals, 1 - TARGET_ALPHA, method="higher"))
    lower = np.exp(np.clip(log_pred_test - q_star, -10.0, 20.0))
    upper = np.exp(np.clip(log_pred_test + q_star, -10.0, 20.0))
    covered = ((price_test >= lower) & (price_test <= upper))
    point = np.exp(log_pred_test)

    banner(f"Shipped interval (alpha = {TARGET_ALPHA:.0%})")
    print(f"  coverage      {covered.mean():.1%}  (nominal {1 - TARGET_ALPHA:.0%})")
    print(f"  mean width    {np.mean(upper - lower):,.2f} BDT")
    print(f"  median width  {np.median(upper - lower):,.2f} BDT")

    banner("Coverage by subgroup")
    frame = df.iloc[test_idx].copy()
    frame["covered"] = np.asarray(covered)
    frame["abs_error"] = np.abs(price_test - point)
    subgroup_rows = []
    for column in ("manufacturer_type", "dosage_form", "is_essential"):
        for value, block in frame.groupby(column):
            subgroup_rows.append((column, str(value), len(block), f"{block['covered'].mean():.1%}",
                                  f"{block['abs_error'].mean():,.2f}"))
    table(subgroup_rows, ["subgroup", "value", "rows", "coverage", "MAE BDT"])
    worst = min(subgroup_rows, key=lambda r: float(r[3].rstrip("%")))
    print(f"\n  weakest coverage: {worst[0]} = {worst[1]} at {worst[3]} (nominal {1 - TARGET_ALPHA:.0%})")

    style()
    fig, ax = plt.subplots(figsize=(6, 4))
    nominal = [1 - a for a in ALPHAS]
    empirical = []
    for alpha in ALPHAS:
        q = float(np.quantile(cal_residuals, 1 - alpha, method="higher"))
        lo = np.exp(np.clip(log_pred_test - q, -10.0, 20.0))
        hi = np.exp(np.clip(log_pred_test + q, -10.0, 20.0))
        empirical.append(float(((price_test >= lo) & (price_test <= hi)).mean()))
    ax.plot(nominal, empirical, "o-", color="#2f7d6f", label="empirical")
    ax.plot([0, 1], [0, 1], "--", color="#b5651d", label="nominal")
    ax.set_xlabel("nominal coverage")
    ax.set_ylabel("empirical coverage")
    ax.set_title("Conformal calibration")
    ax.legend()
    p1 = savefig(fig, "day_08_calibration.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    order = np.argsort(point)
    ax.plot(point[order], lower[order], color="#2f7d6f", linewidth=1)
    ax.plot(point[order], upper[order], color="#2f7d6f", linewidth=1)
    ax.scatter(point[order], price_test[order], s=12, alpha=0.5, color="#b5651d", edgecolor="none")
    ax.set_xlabel("point prediction (BDT)")
    ax.set_ylabel("price / interval (BDT)")
    ax.set_title(f"Prediction intervals, alpha = {TARGET_ALPHA:.0%}")
    p2 = savefig(fig, "day_08_intervals.png")

    payload = {
        "day": 8, "source": source, "model": bundle.get("label", "unknown"),
        "method": "split conformal prediction on log price",
        "alpha": TARGET_ALPHA,
        "nominal_coverage": 1 - TARGET_ALPHA,
        "empirical_coverage": float(covered.mean()),
        "mean_width_bdt": float(np.mean(upper - lower)),
        "coverage_by_alpha": {f"{a:.2f}": {"nominal": 1 - a, "empirical": e}
                               for a, e in zip(ALPHAS, empirical)},
        "subgroups": [{"dimension": r[0], "value": r[1], "rows": r[2], "coverage": r[3]} for r in subgroup_rows],
        "split": {"seed": SEED, "n_fit": int(len(fit_idx)), "n_cal": int(len(cal_idx)), "n_test": int(len(test_idx))},
        "figures": [p1.name, p2.name],
    }
    path = write_json(payload, "day_08_uncertainty.json")
    print(f"\nuncertainty report written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
