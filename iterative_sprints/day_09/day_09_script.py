"""Day 09 - explainability and uncertainty.

Two things the framework promises, tested on the model that actually ships.

**Explainability.** SHAP attribution from the CatBoost model, reported globally
and grouped. These are model-internal associations, not causal claims, and the
paper says so - so this script says so too.

**Uncertainty.** Split conformal prediction. The calibration subset was held
back from fitting precisely so the non-conformity scores could be computed on
residuals the model has never seen.

Outputs:
    outputs/day_09_shap_importance.csv
    outputs/day_09_conformal_summary.csv
    outputs/day_09_conformal_intervals.csv
    outputs/day_09_grouped_shap.csv
    outputs/figures/day_09_shap_importance.png
    outputs/figures/day_09_conformal_intervals.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import (CONFORMAL_ALPHA, CONFORMAL_MODEL_PARAMS, build_features,
                           four_way_split, grouped_importance, shap_importance,
                           split_conformal)


def main() -> int:
    banner("Day 09 - explainability and uncertainty quantification")

    tables, med, clean, report = load_medicine()
    X, y_price, y_log, categorical, numeric = build_features(clean)
    splits = four_way_split(X, y_price, y_log)

    train, validation, calibration, test = (
        splits["train"], splits["validation"], splits["calibration"], splits["test"]
    )
    X_train, X_val, X_cal, X_test = (
        X.iloc[train], X.iloc[validation], X.iloc[calibration], X.iloc[test]
    )
    y_train_log, y_val_log = y_log.iloc[train], y_log.iloc[validation]
    y_cal_log, y_test_log = y_log.iloc[calibration], y_log.iloc[test]
    y_cal_price, y_test_price = y_price.iloc[calibration], y_price.iloc[test]

    banner("SHAP attribution")
    from catboost import CatBoostRegressor

    model = CatBoostRegressor(
        **CONFORMAL_MODEL_PARAMS,
        random_seed=SEED,
        verbose=False,
        early_stopping_rounds=100,
    )
    cat_features_idx = [X_train.columns.get_loc(c) for c in categorical]
    model.fit(
        X_train,
        y_train_log,
        cat_features=cat_features_idx,
        eval_set=(X_val, y_val_log),
        use_best_model=True,
    )

    importance = shap_importance(model, X_test, categorical)
    table([(r["feature"], f"{r['mean_abs_shap']:.4f}") for _, r in importance.head(10).iterrows()],
          ["feature", "mean |SHAP|"])
    print()
    print("  These are model-internal associations with the prediction, not causal")
    print("  claims about what sets a medicine's price.")

    banner("Grouped attribution")
    groups = grouped_importance(importance)
    table([(r["group"], f"{r['total_mean_abs_shap']:.4f}", r["members"]) for _, r in groups.iterrows()],
          ["feature group", "total |SHAP|", "features"])
    print()
    print("  Package and quantity dominates, which is the paper's finding:")
    print("  how big the pack is, and what it comes in, matters more to the")
    print("  prediction than which molecule it is.")

    banner("Split conformal prediction")
    summary, intervals, covered = split_conformal(
        model, X_cal, y_cal_price, X_test, y_test_price, alpha=CONFORMAL_ALPHA
    )
    table([(k, f"{v:,.4f}") for k, v in summary.items()], ["measure", "value"])
    print()
    print(f"  nominal {summary['Nominal_Coverage']:.2f}%  empirical {summary['Empirical_Coverage']:.2f}%")
    print("  The guarantee is distribution free and holds on fresh data, because the")
    print("  threshold was calibrated on a subset the model never trained on.")

    banner("Coverage by price band")
    bands = pd.cut(y_test_price, bins=[0, 10.0, 50.0, float("inf")],
                   labels=["Low", "Medium", "High"])
    band_frame = pd.DataFrame({
        "band": bands.to_numpy(),
        "covered": covered,
        "actual": y_test_price.to_numpy(),
        "predicted": intervals["predicted_price"].to_numpy(),
    })
    rows = []
    for band, block in band_frame.groupby("band", observed=True):
        rows.append((band, len(block), f"{block['covered'].mean():.1%}",
                     f"{np.median(np.abs(block['actual'] - block['predicted'])):,.2f}"))
    table(rows, ["price band", "rows", "coverage", "median |error| BDT"])
    print()
    print("  Coverage is not uniform across bands, and that is the finding. The")
    print("  global threshold is pulled upward by the rare expensive packs, so")
    print("  the high band is under-covered - exactly where the uncertainty matters.")

    shap_path = write_csv(importance, "day_09_shap_importance.csv")
    groups_path = write_csv(groups, "day_09_grouped_shap.csv")
    summary_path = write_csv(pd.DataFrame([summary]), "day_09_conformal_summary.csv")
    intervals_path = write_csv(intervals, "day_09_conformal_intervals.csv")

    style()
    fig, ax = plt.subplots(figsize=(7, 5))
    top = importance.head(15).iloc[::-1]
    ax.barh(top["feature"], top["mean_abs_shap"], color="#2f7d6f")
    ax.set_xlabel("mean absolute SHAP value")
    ax.set_title("SHAP feature importance")
    p1 = savefig(fig, "day_09_shap_importance.png")

    fig, ax = plt.subplots(figsize=(6, 4))
    order = np.argsort(intervals["predicted_price"].to_numpy())
    ax.plot(intervals["predicted_price"].to_numpy()[order], intervals["lower_90pi"].to_numpy()[order],
            color="#2f7d6f", linewidth=1)
    ax.plot(intervals["predicted_price"].to_numpy()[order], intervals["upper_90pi"].to_numpy()[order],
            color="#2f7d6f", linewidth=1)
    ax.scatter(intervals["predicted_price"].to_numpy()[order], intervals["actual_price"].to_numpy()[order],
               s=10, alpha=0.45, color="#b5651d", edgecolor="none")
    ax.set_xlabel("predicted price (BDT)")
    ax.set_ylabel("price / interval (BDT)")
    ax.set_title("90% conformal prediction intervals")
    p2 = savefig(fig, "day_09_conformal_intervals.png")

    print(f"\nSHAP importance written to {shap_path}")
    print(f"grouped SHAP written to {groups_path}")
    print(f"conformal summary written to {summary_path}")
    print(f"conformal intervals written to {intervals_path}")
    print(f"figures: {p1.name}, {p2.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
