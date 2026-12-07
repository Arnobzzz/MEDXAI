"""Day 05 - feature engineering and the leakage guard.

Builds the modelling matrix and, more importantly, proves what is NOT in it.
A medicine price is the target; anything derived from that price is leakage,
and a model that reads the answer scores beautifully and is useless.

Outputs:
    outputs/day_05_feature_manifest.json
    outputs/figures/day_05_feature_correlation.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import matplotlib.pyplot as plt


def main() -> int:
    banner("Day 05 - feature engineering and the leakage guard")

    df, source = canonical_frame()
    X, y, names = build_matrix(df)
    print(f"dataset  {source}")
    print(f"matrix   {X.shape[0]} rows x {X.shape[1]} features")

    banner("Feature inventory")
    rows = []
    for name in names:
        kind = "numeric" if name in FEATURE_NUMERIC else "one-hot"
        rows.append((name, kind, float(X[name].std()) if X[name].std() == X[name].std() else 0.0))
    table([(n, k) for n, k, _ in rows], ["feature", "kind"])

    banner("Leakage guard")
    leaked = sorted(set(names) & set(EXCLUDED_WITH_REASON))
    if leaked:
        print(f"  FAIL - excluded columns present in the matrix: {leaked}")
        raise SystemExit(1)
    print("  PASS - none of the excluded columns appear in the matrix:")
    for name in sorted(EXCLUDED_WITH_REASON):
        print(f"        {name:<14} {EXCLUDED_WITH_REASON[name]}")

    banner("Target correlation (log price)")
    correlations = []
    for name in names:
        column = pd.to_numeric(X[name], errors="coerce")
        if column.std() == 0 or column.std() != column.std():
            continue
        correlations.append((name, float(np.corrcoef(column, y)[0, 1])))
    correlations.sort(key=lambda item: abs(item[1]), reverse=True)
    table([(n, f"{r:+.3f}") for n, r in correlations[:10]], ["feature", "pearson r vs log price"])

    suspicious = [(n, r) for n, r in correlations if abs(r) > 0.95]
    if suspicious:
        print(f"\n  SUSPECT - near-perfect correlation, investigate before trusting: "
              f"{', '.join(f'{n} ({r:+.3f})' for n, r in suspicious)}")
    else:
        print("\n  no feature exceeds |r| = 0.95 - no obvious proxy for the target")

    style()
    top = correlations[:12]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh([n for n, _ in reversed(top)], [abs(r) for _, r in reversed(top)], color="#2f7d6f")
    ax.set_xlabel("|pearson r| vs log price")
    ax.set_title("Feature strength against the target")
    p = savefig(fig, "day_05_feature_correlation.png")

    payload = {
        "day": 5,
        "source": source,
        "n_rows": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "numeric_features": FEATURE_NUMERIC,
        "categorical_features": FEATURE_CATEGORICAL,
        "feature_names": names,
        "excluded_from_model": EXCLUDED_WITH_REASON,
        "leakage_check": "PASS" if not leaked else f"FAIL: {leaked}",
        "top_target_correlations": [{"feature": n, "pearson_r": r} for n, r in correlations[:10]],
        "seed": SEED,
    }
    path = write_json(payload, "day_05_feature_manifest.json")
    print(f"\nfeature manifest written to {path}")
    print(f"figure written to {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
