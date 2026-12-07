"""The four regression models and the metrics the paper reports.

CatBoost is fitted on the raw frame with its native categorical handling;
the other three are fitted on a standardised and one-hot encoded matrix. The
target is log-transformed during training and exponentiated before scoring, so
every reported error is in Bangladeshi Taka rather than in log space.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from medprice_xai.config import EARLY_STOPPING_ROUNDS, MODEL_PARAMS, SEED


def rmse_score(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def evaluate_log_predictions(name, y_true_log, pred_log) -> dict:
    """Score a log-space prediction on the BDT scale."""
    y_true = np.expm1(np.asarray(y_true_log, dtype=float))
    pred = np.maximum(np.expm1(np.asarray(pred_log, dtype=float)), 0)
    return {
        "model": name,
        "MAE_BDT": float(mean_absolute_error(y_true, pred)),
        "RMSE_BDT": rmse_score(y_true, pred),
        "R2": float(r2_score(y_true, pred)),
        "MAPE_percent": float(np.mean(np.abs((y_true - pred) / np.maximum(y_true, 1e-9))) * 100),
    }


def build_preprocessor(categorical, numeric):
    """Standardise the numeric block, one-hot the categorical block."""
    # The imputer sits inside the pipeline on purpose: the median is learned
    # from the training rows only, so no test statistic leaks into the model.
    return ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("impute", SimpleImputer(strategy="median")),
                ("scale", StandardScaler()),
            ]), list(numeric)),
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=5), list(categorical)),
        ],
        remainder="drop",
    )


def train_regressors(X_train, y_train_log, X_val, y_val_log, X_test, y_test_log,
                     categorical, numeric, seed: int = SEED):
    """Fit all four regressors and score them on the held-out test set.

    The validation split is what the early stopping watches. The test split is
    only ever read at the very end, to score a model that was already frozen.
    Letting early stopping look at the test labels would leak them into model
    selection and inflate every number below.

    Returns ``(results_frame, fitted_models)``.
    """
    from catboost import CatBoostRegressor
    from lightgbm import LGBMRegressor
    from xgboost import XGBRegressor

    preprocess = build_preprocessor(categorical, numeric)
    results = []
    fitted = {}

    sklearn_models = {
        "RandomForest": RandomForestRegressor(
            n_estimators=MODEL_PARAMS["RandomForest"]["n_estimators"],
            max_depth=MODEL_PARAMS["RandomForest"]["max_depth"],
            min_samples_split=MODEL_PARAMS["RandomForest"]["min_samples_split"],
            min_samples_leaf=MODEL_PARAMS["RandomForest"]["min_samples_leaf"],
            random_state=seed,
            n_jobs=-1,
        ),
        "XGBoost": XGBRegressor(
            **MODEL_PARAMS["XGBoost"],
            random_state=seed,
            n_jobs=-1,
        ),
        "LightGBM": LGBMRegressor(
            **MODEL_PARAMS["LightGBM"],
            random_state=seed,
            n_jobs=-1,
        ),
    }

    for name, estimator in sklearn_models.items():
        pipe = Pipeline([("prep", preprocess), ("model", estimator)])
        pipe.fit(X_train, y_train_log)
        results.append(evaluate_log_predictions(name, y_test_log, pipe.predict(X_test)))
        fitted[name] = pipe

    cat_model = CatBoostRegressor(
        **MODEL_PARAMS["CatBoost"],
        random_seed=seed,
        verbose=False,
        early_stopping_rounds=EARLY_STOPPING_ROUNDS,
    )
    cat_features_idx = [X_train.columns.get_loc(c) for c in categorical]
    cat_model.fit(
        X_train,
        y_train_log,
        cat_features=cat_features_idx,
        eval_set=(X_val, y_val_log),
        use_best_model=True,
    )
    results.append(evaluate_log_predictions("CatBoost", y_test_log, cat_model.predict(X_test)))
    fitted["CatBoost"] = cat_model

    frame = pd.DataFrame(results).sort_values("RMSE_BDT").reset_index(drop=True)
    return frame, fitted


def train_classifier(X_train, y_train, X_val, y_val, X_test, y_test, categorical, seed: int = SEED):
    """Price category classifier: the second publishable task.

    As with the regressors, early stopping watches the validation split and the
    test split is only read once, to score the finished model.
    """
    from catboost import CatBoostClassifier
    from sklearn.metrics import accuracy_score, f1_score

    model = CatBoostClassifier(
        iterations=MODEL_PARAMS["CatBoost"]["iterations"],
        learning_rate=MODEL_PARAMS["CatBoost"]["learning_rate"],
        depth=MODEL_PARAMS["CatBoost"]["depth"],
        l2_leaf_reg=MODEL_PARAMS["CatBoost"]["l2_leaf_reg"],
        loss_function="MultiClass",
        eval_metric="MultiClass",
        random_seed=seed,
        verbose=False,
        early_stopping_rounds=EARLY_STOPPING_ROUNDS,
    )
    cat_features_idx = [X_train.columns.get_loc(c) for c in categorical]
    model.fit(
        X_train,
        y_train,
        cat_features=cat_features_idx,
        eval_set=(X_val, y_val),
        use_best_model=True,
    )
    predicted = model.predict(X_test)
    metrics = {
        "Accuracy": float(accuracy_score(y_test, predicted)),
        "Macro_F1": float(f1_score(y_test, predicted, average="macro")),
    }
    return model, metrics
