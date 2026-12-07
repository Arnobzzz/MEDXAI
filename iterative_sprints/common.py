"""Shared helpers for the MedPrice-XAI-BD sprint.

Ten day scripts, one project. Everything that has to stay consistent across the
sprint lives here: where the data comes from, how figures are written, and how
each day's artefact is filed into its own folder.

Import contract for a day script::

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common import *
"""

from __future__ import annotations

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
OUTPUT_DIR = REPO_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
DATASET_DIR = REPO_ROOT / "data" / "bd_medicine_dataset"

sys.path.insert(0, str(REPO_ROOT / "src"))

from medprice_xai import SEED, build_clean_table, load_tables  # noqa: E402

#: The public surface of the harness. A day script takes the sprint through
#: ``from common import *``; this list makes that contract explicit, and it is
#: what ruff checks the re-exports against.
__all__ = [
    "json", "sys", "Path", "matplotlib", "plt", "np", "pd",
    "REPO_ROOT", "SPRINT_DIR", "OUTPUT_DIR", "FIGURE_DIR", "DATASET_DIR",
    "SEED", "build_clean_table", "load_tables",
    "day_dir", "ensure_dirs", "banner", "style", "savefig", "write_json",
    "write_csv", "published", "ensure_dataset", "load_all_tables",
    "load_medicine", "table",
]


def day_dir(day: str) -> Path:
    """The folder belonging to a day, e.g. ``day_04``."""
    return SPRINT_DIR / f"day_{day}"


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def banner(title: str) -> None:
    print()
    print(title)
    print("=" * len(title))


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


def write_csv(frame: pd.DataFrame, name: str) -> Path:
    """Write a CSV artefact into outputs/ and return its path."""
    ensure_dirs()
    path = OUTPUT_DIR / name
    frame.to_csv(path, index=False)
    return path


def published(day: str, filename: str) -> Path:
    """The artefact recorded by the published run of the paper."""
    return day_dir(day) / "outputs" / filename


def ensure_dataset() -> None:
    """Rebuild the two large source tables if only their chunks are present.

    `medicine.csv` and `generic.csv` are committed as numbered row chunks,
    because the connector used to publish this repository caps a request at
    roughly half a megabyte. A fresh clone therefore has the chunks and not the
    tables, so the tables are rebuilt here - on the byte level, so the CRLF line
    endings survive - before anything tries to read them.

    The operation is idempotent: a table that is already present is left alone.
    """
    for name in ("medicine.csv", "generic.csv"):
        target = DATASET_DIR / name
        if target.exists():
            continue
        parts = sorted(DATASET_DIR.glob(name + ".part-*"))
        if not parts:
            continue
        body = b"".join(part.read_bytes() for part in parts)
        target.write_bytes(body)
        print(f"  rebuilt {name} from {len(parts)} chunk(s) ({len(body):,} bytes)")


def load_all_tables():
    """Every source table, with the chunked ones rebuilt first.

    Day 02 and everything downstream read the dataset through here, so a fresh
    clone - which has the row chunks but not the two large tables - works
    without a separate restore step.
    """
    ensure_dataset()
    return load_tables(DATASET_DIR)


def load_medicine():
    """The medicine table with the target price extracted and cleaned."""
    ensure_dataset()
    tables = load_tables(DATASET_DIR)
    med = tables["medicine"].copy()
    clean, report = build_clean_table(med)
    return tables, med, clean, report


def table(rows, headers) -> None:
    """Print a simple fixed-width table."""
    widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) if rows else len(str(h))
              for i, h in enumerate(headers)]
    print("  " + "  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers)))
    for row in rows:
        print("  " + "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(row)))
