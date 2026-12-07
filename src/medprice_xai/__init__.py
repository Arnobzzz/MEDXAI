"""MedPrice-XAI-BD.

An explainable and uncertainty-aware machine learning framework for medicine
price prediction in Bangladesh, from pharmaceutical data scraped from the
national medicine index.

The library holds the method; ``iterative_sprints/`` holds the ten-day build
that applies it, one day at a time, with the paper's figures and result tables
alongside.
"""

from medprice_xai.config import (
    CONFORMAL_ALPHA,
    CONFORMAL_MODEL_PARAMS,
    DATASET_DIR,
    EARLY_STOPPING_ROUNDS,
    MODEL_PARAMS,
    PRICE_BANDS,
    SEED,
    SPLIT_FRACTIONS,
)
from medprice_xai.conformal import conformal_threshold, split_conformal
from medprice_xai.explain import grouped_importance, shap_importance
from medprice_xai.extraction import build_clean_table, extract_taka_amount, strip_prices
from medprice_xai.features import build_features, engineer_package_features, leakage_report
from medprice_xai.io import extract_first_number, find_col, load_tables, read_csv_safely
from medprice_xai.models import evaluate_log_predictions, train_classifier, train_regressors
from medprice_xai.splits import four_way_split, price_bands

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "CONFORMAL_ALPHA",
    "CONFORMAL_MODEL_PARAMS",
    "DATASET_DIR",
    "EARLY_STOPPING_ROUNDS",
    "MODEL_PARAMS",
    "PRICE_BANDS",
    "SEED",
    "SPLIT_FRACTIONS",
    "build_clean_table",
    "build_features",
    "conformal_threshold",
    "engineer_package_features",
    "evaluate_log_predictions",
    "extract_first_number",
    "extract_taka_amount",
    "find_col",
    "four_way_split",
    "grouped_importance",
    "leakage_report",
    "load_tables",
    "price_bands",
    "read_csv_safely",
    "shap_importance",
    "split_conformal",
    "strip_prices",
    "train_classifier",
    "train_regressors",
]
