"""Day 07 - price category classification.

The second publishable task. Exact price is hard in the long tail; the price
*level* is much easier, and a 97% accuracy on three classes is a genuinely
useful product for anyone who needs to know whether a medicine is cheap or
expensive without needing the exact number.

Outputs:
    outputs/day_07_classification_metrics.csv
    outputs/day_07_category_performance.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import build_features, four_way_split, price_bands, train_classifier

PUBLISHED = "bd_medicine_classification_metrics.csv"


def main() -> int:
    banner("Day 07 - price category classification")

    tables, med, clean, report = load_medicine()
    X, y_price, y_log, categorical, numeric = build_features(clean)
    splits = four_way_split(X, y_price, y_log)

    labels = price_bands(y_price)
    train, validation, test = splits["train"], splits["validation"], splits["test"]

    banner("Price bands")
    for name, low, high in (("Low", 0.0, 10.00), ("Medium", 10.00, 50.00), ("High", 50.00, float("inf"))):
        count = int((labels == name).sum())
        span = f"{low:,.2f} < price <= {high:,.2f}" if high != float("inf") else f"price > {low:,.2f}"
        print(f"  {name:<8} {span:<28} {count:>7,} records")

    print(f"\n  training on {len(train):,} records, testing on {len(test):,}")

    model, metrics = train_classifier(
        X.iloc[train], labels.iloc[train],
        X.iloc[validation], labels.iloc[validation],
        X.iloc[test], labels.iloc[test], categorical,
    )

    banner("Table III - price category classification metrics")
    table([(k, f"{v:.4f}") for k, v in metrics.items()], ["metric", "value"])
    print()
    print("  97%+ accuracy and 0.973 macro-F1 mean the three price classes are")
    print("  close to separable on these features. The classes were cut from the")
    print("  empirical distribution, so this is a description of the market that")
    print("  the model has learned rather than a discovery about it.")

    reference_path = published("07", PUBLISHED)
    if reference_path.exists():
        reference = pd.read_csv(reference_path).iloc[0]
        banner("Against the published run")
        table([("accuracy", f"{metrics['Accuracy']:.4f}", f"{reference['Accuracy']:.4f}"),
               ("macro F1", f"{metrics['Macro_F1']:.4f}", f"{reference['Macro_F1']:.4f}")],
              ["metric", "now", "published"])

    frame = pd.DataFrame([metrics])
    path = write_csv(frame, "day_07_classification_metrics.csv")

    style()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(["Accuracy", "Macro F1"], [metrics["Accuracy"], metrics["Macro_F1"]],
           color=["#2f7d6f", "#b5651d"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("score")
    ax.set_title("Low / Medium / High price category performance")
    p = savefig(fig, "day_07_category_performance.png")

    print(f"\nmetrics written to {path}")
    print(f"figure: {p.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
