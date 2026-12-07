"""Day 09 - explainability.

Explains the model that actually ships: what drives the global price structure,
how the price responds to a single feature, and why one particular pack was
priced the way it was.

Outputs:
    outputs/day_09_explanations.json
    outputs/figures/day_09_*.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt
from sklearn.inspection import permutation_importance


def load_model():
    import joblib
    path = OUTPUT_DIR / "best_model.joblib"
    if path.exists():
        return joblib.load(path)
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {"model": make_pipeline(StandardScaler(), Ridge(alpha=1.0)), "label": "ridge", "seed": SEED}


def shap_values(model, X):
    """SHAP values for whatever model is shipped, or None if it cannot be explained."""
    import shap
    try:
        if hasattr(model, "named_steps"):
            steps = model.named_steps
            scaler = steps.get("standardscaler")
            estimator = steps[[k for k in steps if k != "standardscaler"][-1]]
            if scaler is not None and hasattr(estimator, "coef_"):
                transformed = scaler.transform(X)
                explainer = shap.LinearExplainer(estimator, transformed)
                return np.asarray(explainer.shap_values(transformed)), "shap.LinearExplainer"
        explainer = shap.TreeExplainer(model)
        return np.asarray(explainer.shap_values(X)), "shap.TreeExplainer"
    except Exception as exc:  # noqa: BLE001 - explainability must not break the sprint
        print(f"  SHAP unavailable for this model ({exc}); falling back to permutation importance")
        return None, None


def main() -> int:
    banner("Day 09 - explainability")

    bundle = load_model()
    model = bundle["model"]
    print(f"model explained: {bundle.get('label', 'unknown')}")

    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    train_idx, test_idx = split_indices(len(y), test_size=0.2)
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    price_test = np.exp(y_test)

    model.fit(X_train, y_train)
    log_pred = np.clip(model.predict(X_test), -10.0, 20.0)
    point = np.exp(log_pred)

    banner("Global drivers (permutation importance, held-out)")
    perm = permutation_importance(model, X_test, y_test, n_repeats=20, random_state=SEED,
                                  scoring="neg_mean_absolute_error")
    ranked = sorted(zip(names, perm.importances_mean), key=lambda item: item[1], reverse=True)
    table([(n, f"{v:+.4f}") for n, v in ranked[:10]], ["feature", "importance (MAE increase)"])

    banner("SHAP attributions")
    values, method = shap_values(model, X_test)
    shap_importance = []
    if values is not None:
        shap_importance = sorted(zip(names, np.abs(values).mean(axis=0)), key=lambda item: item[1], reverse=True)
        table([(n, f"{v:.4f}") for n, v in shap_importance[:10]], ["feature", "mean |SHAP|"])
    else:
        print("  SHAP not available for this model; permutation importance stands alone")

    banner("Partial dependence on strength")
    frame = df.iloc[test_idx].copy()
    frame["strength"] = pd.to_numeric(frame["strength"], errors="coerce")
    frame = frame.dropna(subset=["strength"])
    nbins = min(12, max(2, int(frame["strength"].nunique())))
    bins = pd.qcut(frame["strength"], q=nbins, duplicates="drop")
    pd_values = []
    for _, block in frame.groupby(bins, observed=True):
        sample = X.loc[block.index]
        pd_values.append((float(block["strength"].mean()),
                         float(np.exp(np.clip(model.predict(sample), -10.0, 20.0)).mean())))
    pd_values.sort()
    table([(f"{s:,.0f}", f"{p:,.2f}") for s, p in pd_values], ["strength (mg)", "mean predicted BDT"])

    banner("Explanation card for one pack")
    pick = int(np.argsort(np.abs(price_test - point))[0])
    row = df.iloc[test_idx].iloc[pick]
    contributions = None
    if values is not None:
        contributions = {n: float(v) for n, v in zip(names, values[pick])}
        top = sorted(contributions.items(), key=lambda item: abs(item[1]), reverse=True)[:5]
        print(f"  {row['brand_name']} ({row['generic_name']} {row['strength']}{row['strength_unit']}, {row['dosage_form']})")
        print(f"  actual {price_test[pick]:,.2f} BDT   predicted {point[pick]:,.2f} BDT")
        print("  top contributions (log space):")
        for name, value in top:
            print(f"    {name:<28} {value:+.4f}")
    else:
        print(f"  {row['brand_name']}: actual {price_test[pick]:,.2f} BDT, predicted {point[pick]:,.2f} BDT")

    style()
    fig, ax = plt.subplots(figsize=(7, 5))
    top12 = ranked[:12]
    ax.barh([n for n, _ in top12][::-1], [v for _, v in top12][::-1], color="#2f7d6f")
    ax.set_xlabel("increase in MAE when the feature is permuted")
    ax.set_title("Global feature importance")
    p1 = savefig(fig, "day_09_importance.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot([s for s, _ in pd_values], [p for _, p in pd_values], "o-", color="#b5651d")
    ax.set_xlabel("strength (mg)")
    ax.set_ylabel("mean predicted MRP (BDT)")
    ax.set_title("Partial dependence: strength")
    p2 = savefig(fig, "day_09_partial_dependence.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    if contributions:
        top5 = sorted(contributions.items(), key=lambda item: abs(item[1]), reverse=True)[:5][::-1]
        colors = ["#b5651d" if v > 0 else "#2f7d6f" for _, v in top5]
        ax.barh([n for n, _ in top5], [v for _, v in top5], color=colors)
        ax.axvline(0, color="#333333", linewidth=1)
        ax.set_xlabel("contribution to log price")
    else:
        ax.bar(["actual", "predicted"], [price_test[pick], point[pick]], color="#2f7d6f")
        ax.set_ylabel("MRP (BDT)")
    ax.set_title("Explanation card")
    p3 = savefig(fig, "day_09_explanation_card.png")

    payload = {
        "day": 9,
        "source": source,
        "model": bundle.get("label", "unknown"),
        "shap_method": method,
        "permutation_importance": [{"feature": n, "importance": float(v)} for n, v in ranked[:15]],
        "shap_importance": [{"feature": n, "mean_abs_shap": float(v)} for n, v in shap_importance[:15]],
        "partial_dependence_strength": [{"strength": s, "mean_predicted_bdt": p} for s, p in pd_values],
        "example_card": {
            "brand_name": str(row["brand_name"]),
            "generic_name": str(row["generic_name"]),
            "strength": float(row["strength"]),
            "dosage_form": str(row["dosage_form"]),
            "actual_bdt": float(price_test[pick]),
            "predicted_bdt": float(point[pick]),
            "top_contributions": contributions,
        },
        "figures": [p1.name, p2.name, p3.name],
        "seed": SEED,
    }
    path = write_json(payload, "day_09_explanations.json")
    print(f"\nexplanation report written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
