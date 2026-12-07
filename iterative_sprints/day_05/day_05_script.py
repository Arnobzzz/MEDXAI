"""Day 05 - the split, and what the price distribution actually looks like.

Four subsets, not three: the calibration set is spent on conformal scores, so
it cannot also be used for fitting or tuning. And the price distribution is
heavily skewed enough that any summary statistic that ignores that is
misleading.

Outputs:
    outputs/day_05_split_report.json
    outputs/day_05_price_distribution.csv
    outputs/day_05_top_manufacturers.csv
    outputs/figures/day_05_price_distribution.png
    outputs/figures/day_05_top_manufacturers.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

from medprice_xai import build_features, four_way_split


def main() -> int:
    banner("Day 05 - splitting strategy and price distribution")

    tables, med, clean, report = load_medicine()
    X, y_price, y_log, categorical, numeric = build_features(clean)
    splits = four_way_split(X, y_price, y_log)

    banner("Four-way split")
    rows = []
    for name in ("train", "validation", "calibration", "test"):
        rows.append((name, f"{splits['report'][name]:,}",
                     f"{splits['report'][name] / splits['report']['total']:.0%}",
                     ", ".join([purpose for key, purpose in (
                         ("train", "fitting"), ("validation", "hyper-parameters"),
                         ("calibration", "conformal scores"), ("test", "final evaluation"))
                         if key == name])))
    table(rows, ["subset", "rows", "share", "spent on"])
    print()
    print("  The calibration subset is the reason there are four. It is held back")
    print("  from fitting so the conformal threshold is calibrated on residuals")
    print("  the model has never seen.")

    banner("Price distribution")
    price = pd.to_numeric(clean["target_price"], errors="coerce")
    stats = {
        "minimum": price.min(), "5th percentile": price.quantile(0.05),
        "lower quartile": price.quantile(0.25), "median": price.median(),
        "mean": price.mean(), "upper quartile": price.quantile(0.75),
        "95th percentile": price.quantile(0.95), "maximum": price.max(),
    }
    table([(k, f"{v:,.2f}") for k, v in stats.items()], ["statistic", "BDT"])
    print()
    print("  Median 16.04 BDT, maximum 340,000 BDT. The range spans four orders")
    print("  of magnitude, which is why the target is logged and why the errors")
    print("  are reported per price band later on.")

    distribution = pd.DataFrame([{k: float(v) for k, v in stats.items()}])
    path = write_csv(distribution, "day_05_price_distribution.csv")

    banner("Top manufacturers by brand count")
    counts = clean["manufacturer"].value_counts().head(15).reset_index()
    counts.columns = ["manufacturer", "brand_records"]
    print("  " + "  ".join(f"{c:<34}" for c in counts.columns))
    for _, row in counts.iterrows():
        print(f"  {row['manufacturer'][:33]:<34} {row['brand_records']:>6}")
    manufacturers_path = write_csv(counts, "day_05_top_manufacturers.csv")

    style()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(price.dropna(), bins=80, color="#2f7d6f", edgecolor="white")
    ax.set_xscale("log")
    ax.set_xlabel("extracted price (BDT, log scale)")
    ax.set_ylabel("medicine records")
    ax.set_title("Distribution of extracted medicine prices")
    p1 = savefig(fig, "day_05_price_distribution.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    top = counts.head(10).iloc[::-1]
    ax.barh(top["manufacturer"].str[:28], top["brand_records"], color="#2f7d6f")
    ax.set_xlabel("brand records")
    ax.set_title("Top manufacturers by number of brand records")
    p2 = savefig(fig, "day_05_top_manufacturers.png")

    payload = dict(splits["report"])
    payload["day"] = 5
    payload["price_stats"] = {k: float(v) for k, v in stats.items()}
    split_path = write_json(payload, "day_05_split_report.json")
    print(f"\nsplit report written to {split_path}")
    print(f"price distribution written to {path}")
    print(f"manufacturer counts written to {manufacturers_path}")
    print(f"figures: {p1.name}, {p2.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
