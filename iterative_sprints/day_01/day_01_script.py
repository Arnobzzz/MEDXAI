"""Day 01 - the framework and the environment it runs in.

Before any data is touched: what the project claims, what it refuses to do, and
which versions of the libraries the results depend on. The environment record
matters more than it looks - a reproducibility claim that does not name its
library versions is not a reproducibility claim.

Outputs:
    outputs/day_01_environment.json
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import *  # noqa: F401,F403

import medprice_xai

PILLARS = [
    ("Explainability",
     "SHAP attribution over the shipped model, reported globally and per feature group."),
    ("Uncertainty",
     "Split conformal prediction giving distribution-free 90% intervals with a coverage guarantee."),
    ("Dual task",
     "Exact price regression alongside low/medium/high price category classification."),
    ("Leakage control",
     "Price text stripped before modelling; the raw package fields never reach a model."),
]


def main() -> int:
    banner("Day 01 - MedPrice-XAI-BD: framework and environment")

    print()
    print("MedPrice-XAI-BD: an explainable and uncertainty-aware machine learning")
    print("framework for medicine price prediction in Bangladesh.")
    print()
    print("Venue: 11th IEEE Asia-Pacific Conference on Computer Science and Data")
    print("        Engineering (IEEE CSDE 2026), Cox's Bazar, Bangladesh")

    banner("What the framework promises")
    for name, claim in PILLARS:
        print(f"  {name:<16} {claim}")
    print()
    print("  What it refuses to do: claim causality from SHAP values, quote a global")
    print("  coverage number without also reporting coverage per subgroup, or train")
    print("  on the raw package text that carries the price.")

    banner("Environment")
    versions = {}
    for module in ("numpy", "pandas", "sklearn", "catboost", "xgboost", "lightgbm", "matplotlib", "shap"):
        try:
            imported = __import__(module)
            versions[module] = getattr(imported, "__version__", "unknown")
        except ImportError:
            versions[module] = "NOT INSTALLED"

    table([(k, v) for k, v in versions.items()], ["library", "version"])
    print()
    print(f"  python           {sys.version.split()[0]}")
    print(f"  seed             {SEED}")
    print(f"  package version  {medprice_xai.__version__}")

    missing = [k for k, v in versions.items() if v == "NOT INSTALLED"]
    if missing:
        print(f"\n  WARNING - missing libraries: {', '.join(missing)}")
        print("  pip install -r requirements.txt")

    payload = {
        "day": 1,
        "project": "MedPrice-XAI-BD",
        "venue": "IEEE CSDE 2026",
        "pillars": [{"name": n, "claim": c} for n, c in PILLARS],
        "seed": SEED,
        "python": sys.version.split()[0],
        "libraries": versions,
        "package_version": medprice_xai.__version__,
    }
    path = write_json(payload, "day_01_environment.json")
    print(f"\nenvironment record written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
