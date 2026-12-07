"""Shared configuration and helpers for the Medprice-XAI-BD sprint.

Ten day scripts, one project. Everything that has to stay consistent across the
sprint lives here: where the data comes from, how the split is seeded, how
figures are written, and what is deliberately excluded from the model.

Import contract for a day script::

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common import *
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: no GUI windows on CI
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
SPRINT_DIR = REPO_ROOT / "iterative_sprints"
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = REPO_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
FIXTURE_PATH = REPO_ROOT / "tests" / "fixtures" / "sample_products.csv"

sys.path.insert(0, str(REPO_ROOT / "src"))

SEED = 20261207

TARGET = "mrrp_bdt"

FEATURE_NUMERIC = ["strength", "pack_size", "total_dose"]
FEATURE_CATEGORICAL = [
    "generic_name",
    "dosage_form",
    "manufacturer_type",
    "strength_unit",
    "is_essential",
]

#: columns deliberately kept out of the model, with the reason
EXCLUDED_WITH_REASON = {
    "mrrp_bdt": "the target itself",
    "price_per_mg": "derived from the target - using it would be target leakage",
    "product_id": "an identifier, not a signal",
    "brand_name": "brand is a proxy for price tier; excluded so the model generalises to unseen brands",
    "manufacturer": "free-text company name; captured by manufacturer_type instead",
    "source_id": "provenance, not a signal",
    "retrieved_at": "not a price driver",
}


def ensure_dirs() -> None:
    """Create the output directories the sprint writes into."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def style() -> None:
    """One matplotlib look for every figure in the sprint."""
    plt.rcParams.update({
        "figure.dpi": 120,
        "savefig.dpi": 150,
        "figure.autolayout": True,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
    })


def set_seed(seed: int = SEED) -> None:
    """Seed every source of randomness the sprint uses."""
    np.random.seed(seed)


def savefig(fig, name: str) -> Path:
    """Write a figure into outputs/figures and return its path."""
    ensure_dirs()
    path = FIGURE_DIR / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def write_json(payload, name: str) -> Path:
    """Write a JSON artefact into outputs/ and return its path."""
    ensure_dirs()
    path = OUTPUT_DIR / name
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    return path


def sha256(path: Path) -> str:
    """Content hash, used for provenance and reproducibility manifests."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_dataset():
    """Return (canonical dataframe, source label).

    Resolution order:
      1. ``data/processed/products.csv``  - the real build of the attached export
      2. the first ``data/raw/*.csv``       - harmonised on the fly
      3. ``tests/fixtures/sample_products.csv`` - SYNTHETIC stand-in

    The third case is clearly labelled so no artefact can silently pass off
    synthetic rows as market data.
    """
    processed = PROCESSED_DIR / "products.csv"
    if processed.exists():
        return pd.read_csv(processed), "data/processed/products.csv"

    if RAW_DIR.exists():
        raws = sorted(RAW_DIR.glob("*.csv"))
        if raws:
            from medxai import build, load_table, match_columns
            raw = raws[0]
            df = build(load_table(raw), match_columns(load_table(raw).columns), source_id=raw.stem)
            return df, f"data/raw/{raw.name} (harmonised on the fly)"

    if FIXTURE_PATH.exists():
        return pd.read_csv(FIXTURE_PATH), "tests/fixtures/sample_products.csv (SYNTHETIC)"

    raise FileNotFoundError(
        "no dataset found: expected data/processed/products.csv, data/raw/*.csv, "
        f"or {FIXTURE_PATH}"
    )


def canonical_frame():
    """Dataset plus its provenance label."""
    df, source = load_dataset()
    if "total_dose" not in df.columns:
        strength = pd.to_numeric(df["strength"], errors="coerce")
        pack = pd.to_numeric(df["pack_size"], errors="coerce")
        df = df.copy()
        df["total_dose"] = (strength * pack).round(4)
    return df, source


def build_matrix(df: pd.DataFrame):
    """Return (X, y, feature_names) for the modelling matrix.

    Categorical columns are one-hot encoded with pandas so the matrix is
    reproducible without a scikit-learn version pin. The target is logged,
    because medicine prices are multiplicatively distributed and a linear
    model on raw BDT would be badly biased toward cheap packs.
    """
    frame = df.copy()
    frame["total_dose"] = pd.to_numeric(frame.get("total_dose", 0), errors="coerce")

    numeric = frame[FEATURE_NUMERIC].apply(pd.to_numeric, errors="coerce")
    categorical = frame[FEATURE_CATEGORICAL].astype(str).fillna("unknown")

    dummies = pd.get_dummies(categorical, columns=FEATURE_CATEGORICAL, dtype=float)
    matrix = pd.concat([numeric.reset_index(drop=True), dummies.reset_index(drop=True)], axis=1)

    y = np.log(pd.to_numeric(frame[TARGET], errors="coerce").clip(lower=0.01)).to_numpy()
    return matrix, y, list(matrix.columns)


def split_indices(n: int, test_size: float = 0.2):
    """Seeded train/test split. One seed for the whole sprint."""
    from sklearn.model_selection import train_test_split
    idx = np.arange(n)
    train_idx, test_idx = train_test_split(idx, test_size=test_size, random_state=SEED)
    return np.sort(train_idx), np.sort(test_idx)


def price_metrics(y_true, y_pred) -> dict:
    """Metrics in BDT, plus metrics in log space where the model lives."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    err = yp - yt
    ss_tot = float(np.sum((yt - yt.mean()) ** 2))
    ss_res = float(np.sum(err ** 2))
    nonzero = np.maximum(np.abs(yt), 1e-9)

    log_true = np.log(np.maximum(yt, 1e-9))
    log_pred = np.log(np.maximum(yp, 1e-9))
    log_err = log_pred - log_true
    log_ss_tot = float(np.sum((log_true - log_true.mean()) ** 2))

    return {
        "MAE_BDT": float(np.mean(np.abs(err))),
        "RMSE_BDT": float(np.sqrt(np.mean(err ** 2))),
        "MAPE_pct": float(np.mean(np.abs(err) / nonzero) * 100),
        "bias_BDT": float(np.mean(err)),
        "R2": float(1 - ss_res / ss_tot) if ss_tot > 0 else float("nan"),
        "MAE_log": float(np.mean(np.abs(log_err))),
        "RMSE_log": float(np.sqrt(np.mean(log_err ** 2))),
        "R2_log": float(1 - float(np.sum(log_err ** 2)) / log_ss_tot) if log_ss_tot > 0 else float("nan"),
        "n": int(len(yt)),
    }


def banner(title: str) -> None:
    """Consistent section header in the console output of every day."""
    print()
    print(title)
    print("=" * len(title))


def table(rows, headers) -> None:
    """Print a simple fixed-width table."""
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) if rows else len(str(h))
              for i, h in enumerate(headers)]
    print("  " + "  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers)))
    for row in rows:
        print("  " + "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(row)))
