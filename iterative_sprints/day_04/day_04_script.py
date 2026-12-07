"""Day 04 - data quality audit.

Before any model, the data gets judged: what is missing, what is extreme, what
is duplicated, and how the price actually behaves. The last part matters most -
medicine price is strongly grouped by dosage form, and a model that has not
seen that structure will look fine on average and be useless per subgroup.

Outputs:
    outputs/day_04_quality_report.md
    outputs/figures/day_04_*.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt


def main() -> int:
    banner("Day 04 - data quality audit")

    df, source = canonical_frame()
    print(f"dataset  {source}   rows {len(df)}")

    price = pd.to_numeric(df[TARGET], errors="coerce")
    strength = pd.to_numeric(df["strength"], errors="coerce")

    banner("Completeness")
    null_rows = []
    for column in df.columns:
        rate = float(df[column].isna().mean() * 100)
        if rate > 0:
            null_rows.append((column, f"{rate:.1f}%"))
    if null_rows:
        table(null_rows, ["column", "null rate"])
    else:
        print("  no nulls in any canonical column")

    banner("Price distribution (BDT)")
    stats = {
        "min": float(price.min()),
        "p05": float(price.quantile(0.05)),
        "median": float(price.median()),
        "mean": float(price.mean()),
        "p95": float(price.quantile(0.95)),
        "max": float(price.max()),
    }
    table([(k, f"{v:,.2f}") for k, v in stats.items()], ["statistic", "BDT"])

    q1, q3 = price.quantile(0.25), price.quantile(0.75)
    iqr = q3 - q1
    outliers = int(((price < q1 - 1.5 * iqr) | (price > q3 + 1.5 * iqr)).sum())
    print(f"  IQR outliers   {outliers}  (bounds {q1 - 1.5 * iqr:,.2f} .. {q3 + 1.5 * iqr:,.2f})")

    banner("Price by dosage form")
    frame = df.copy()
    frame["log_price"] = np.log(price.clip(lower=0.01))
    grouped = frame.groupby("dosage_form")["log_price"].agg(["count", "median", "std"]).sort_values("median")
    table([(idx, f"{int(r['count'])}", f"{np.exp(r['median']):,.2f}", f"{r['std']:.3f}")
           for idx, r in grouped.iterrows()], ["dosage form", "rows", "median BDT", "std log"])

    banner("Price by manufacturer type")
    grouped2 = frame.groupby("manufacturer_type")["log_price"].agg(["count", "median"]).sort_values("median")
    table([(idx, f"{int(r['count'])}", f"{np.exp(r['median']):,.2f}") for idx, r in grouped2.iterrows()],
          ["manufacturer type", "rows", "median BDT"])

    style()

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(price.dropna(), bins=40, color="#2f7d6f", edgecolor="white")
    ax.set_yscale("log")
    ax.set_title("MRP distribution (log count)")
    ax.set_xlabel("MRP (BDT)")
    ax.set_ylabel("packs")
    p1 = savefig(fig, "day_04_price_distribution.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    forms = list(grouped.index)
    data = [frame.loc[frame["dosage_form"] == f, "log_price"].dropna().values for f in forms]
    ax.boxplot(data, tick_labels=forms)
    ax.set_title("Log price by dosage form")
    ax.set_ylabel("log(MRP)")
    p2 = savefig(fig, "day_04_price_by_form.png")

    fig, ax = plt.subplots(figsize=(7, 3.5))
    rates = [(c, float(df[c].isna().mean() * 100)) for c in df.columns]
    rates = [r for r in rates if r[1] > 0] or [("none", 0.0)]
    ax.bar([r[0] for r in rates], [r[1] for r in rates], color="#b5651d")
    ax.set_title("Null rate by canonical column")
    ax.set_ylabel("%")
    p3 = savefig(fig, "day_04_null_rates.png")

    report = OUTPUT_DIR / "day_04_quality_report.md"
    ensure_dirs()
    lines = [
        "# Day 04 - data quality report",
        "",
        f"Dataset: `{source}`",
        f"Rows: {len(df)}",
        "",
        "## Price distribution (BDT)",
        "",
    ]
    lines += [f"- {k}: {v:,.2f}" for k, v in stats.items()]
    lines += ["", f"- IQR outliers: {outliers}", "", "## Median price by dosage form", ""]
    lines += [f"- {idx}: {np.exp(r['median']):,.2f} BDT ({int(r['count'])} packs)"
              for idx, r in grouped.iterrows()]
    lines += ["", "## Median price by manufacturer type", ""]
    lines += [f"- {idx}: {np.exp(r['median']):,.2f} BDT ({int(r['count'])} packs)"
              for idx, r in grouped2.iterrows()]
    lines += ["", "## Figures", "", f"- `{p1.name}`", f"- `{p2.name}`", f"- `{p3.name}`", ""]
    report.write_text("\n".join(lines), encoding="utf-8")

    print(f"\nquality report written to {report}")
    print(f"figures: {p1.name}, {p2.name}, {p3.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
