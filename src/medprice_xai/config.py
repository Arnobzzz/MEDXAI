"""Paths, seeds and constants for MedPrice-XAI-BD.

Every number the paper reports is reproduced from this module and the code that
imports it. Change the seed here and the whole pipeline moves together.
"""

from __future__ import annotations

from pathlib import Path

SEED = 42

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"
DATASET_DIR = DATA_DIR / "bd_medicine_dataset"
SPRINT_DIR = REPO_ROOT / "iterative_sprints"
OUTPUT_DIR = REPO_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
PAPER_DIR = REPO_ROOT / "paper"

#: the medicine table and the two package fields the price is hidden in
MEDICINE_FILE = "medicine.csv"
PRICE_SOURCE_COLUMN = "package_container"
PACKAGE_COLUMNS = ("package_container", "package_size")

#: price bands used by the classification task (Section IV-E of the paper)
PRICE_BANDS = (
    ("Low", 0.0, 10.00),
    ("Medium", 10.00, 50.00),
    ("High", 50.00, float("inf")),
)

#: four-way split (Section IV-D of the paper)
SPLIT_FRACTIONS = {
    "train": 0.60,
    "validation": 0.10,
    "calibration": 0.10,
    "test": 0.20,
}

#: conformal prediction (Section IV-F of the paper)
CONFORMAL_ALPHA = 0.10

#: columns kept verbatim as model features after price stripping
BASE_FEATURE_COLUMNS = (
    "brand_id",
    "brand_name",
    "type",
    "slug",
    "dosage_form",
    "generic",
    "strength",
    "manufacturer",
)

#: hyper-parameters, exactly as Table I of the paper lists them
MODEL_PARAMS = {
    "RandomForest": {
        "n_estimators": 500,
        "max_depth": 15,
        "min_samples_split": 5,
        "min_samples_leaf": 2,
    },
    "XGBoost": {
        "n_estimators": 1000,
        "max_depth": 6,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "objective": "reg:squarederror",
    },
    "LightGBM": {
        "n_estimators": 1000,
        "num_leaves": 31,
        "learning_rate": 0.05,
        "feature_fraction": 0.8,
        "bagging_fraction": 0.8,
    },
    "CatBoost": {
        "iterations": 1000,
        "learning_rate": 0.05,
        "depth": 6,
        "l2_leaf_reg": 3.0,
        "loss_function": "RMSE",
        "eval_metric": "RMSE",
    },
}

#: the conformal model is the same CatBoost, fitted with the validation set
#: for early stopping and the calibration set left untouched for the scores
CONFORMAL_MODEL_PARAMS = {
    "iterations": 1000,
    "learning_rate": 0.05,
    "depth": 6,
    "l2_leaf_reg": 3.0,
    "loss_function": "RMSE",
    "eval_metric": "RMSE",
}

#: patience for the boosters' early stopping, on the validation split
EARLY_STOPPING_ROUNDS = 100
