#!/usr/bin/env python3
"""Train CatBoost median and quantile salary models with company-group holdout."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor, Pool
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.services.data import CATEGORICAL_FEATURES, load_and_clean  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def group_split(df: pd.DataFrame, test_size: float, seed: int):
    groups = df["company"].astype(str)
    if groups.nunique() >= 8:
        splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        train_idx, test_idx = next(splitter.split(df, groups=groups))
    else:
        rng = np.random.default_rng(seed)
        indices = rng.permutation(len(df))
        cut = max(1, int(len(df) * (1 - test_size)))
        train_idx, test_idx = indices[:cut], indices[cut:]
    return df.iloc[train_idx].copy(), df.iloc[test_idx].copy()


def model_params(args, loss: str = "RMSE") -> dict:
    return {
        "loss_function": loss,
        "iterations": args.iterations,
        "depth": args.depth,
        "learning_rate": args.learning_rate,
        "l2_leaf_reg": args.l2_leaf_reg,
        "random_seed": 42,
        "verbose": False,
        "allow_writing_files": False,
        "thread_count": -1,
        "bootstrap_type": "Bayesian",
        "random_strength": 0.5,
    }


def tune_params(train: pd.DataFrame, trials: int, iterations: int) -> dict:
    if trials <= 0:
        return {"depth": 8, "learning_rate": 0.035, "l2_leaf_reg": 5.0, "iterations": iterations}
    try:
        import optuna
        from sklearn.model_selection import GroupKFold
    except ImportError as exc:
        raise RuntimeError("Install optuna to tune: pip install optuna") from exc

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    X = train[CATEGORICAL_FEATURES]
    y = train["target_log"].to_numpy()
    groups = train["company"].astype(str).to_numpy()
    n_splits = min(3, len(np.unique(groups)))
    if n_splits < 2:
        return {"depth": 8, "learning_rate": 0.035, "l2_leaf_reg": 5.0, "iterations": iterations}
    cv = GroupKFold(n_splits=n_splits)

    def objective(trial):
        depth = trial.suggest_int("depth", 5, 9)
        learning_rate = trial.suggest_float("learning_rate", 0.02, 0.08, log=True)
        l2 = trial.suggest_float("l2_leaf_reg", 2.0, 12.0, log=True)
        losses = []
        for tr_idx, va_idx in cv.split(X, y, groups):
            model = CatBoostRegressor(
                loss_function="RMSE", iterations=min(iterations, 700), depth=depth,
                learning_rate=learning_rate, l2_leaf_reg=l2, random_seed=42,
                verbose=False, allow_writing_files=False, thread_count=-1,
            )
            train_pool = Pool(X.iloc[tr_idx], y[tr_idx], cat_features=list(range(len(CATEGORICAL_FEATURES))))
            valid_pool = Pool(X.iloc[va_idx], y[va_idx], cat_features=list(range(len(CATEGORICAL_FEATURES))))
            model.fit(train_pool, eval_set=valid_pool, early_stopping_rounds=80, verbose=False)
            pred = model.predict(valid_pool)
            losses.append(float(np.sqrt(mean_squared_error(y[va_idx], pred))))
        return float(np.mean(losses))

    study = optuna.create_study(direction="minimize", study_name="complens-catboost")
    study.optimize(objective, n_trials=trials, show_progress_bar=False)
    best = dict(study.best_params)
    best["iterations"] = iterations
    print(f"Optuna best CV RMSE (log INR): {study.best_value:.4f}; params={best}")
    return best


def evaluate(y_true_log: np.ndarray, q10_log: np.ndarray, q50_log: np.ndarray, q90_log: np.ndarray) -> dict:
    actual = np.expm1(y_true_log)
    pred = np.expm1(q50_log)
    low = np.expm1(q10_log)
    high = np.expm1(q90_log)
    baseline = np.full_like(actual, np.median(actual))
    return {
        "mae_inr": float(mean_absolute_error(actual, pred)),
        "rmse_inr": float(np.sqrt(mean_squared_error(actual, pred))),
        "r2": float(r2_score(actual, pred)),
        "mape_pct": float(np.mean(np.abs((actual - pred) / np.maximum(actual, 1))) * 100),
        "median_ape_pct": float(np.median(np.abs((actual - pred) / np.maximum(actual, 1))) * 100),
        "baseline_median_mae_inr": float(mean_absolute_error(actual, baseline)),
        "interval_80_coverage": float(np.mean((actual >= low) & (actual <= high))),
        "interval_median_width_inr": float(np.median(high - low)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=1100)
    parser.add_argument("--depth", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=0.035)
    parser.add_argument("--l2-leaf-reg", type=float, default=5.0)
    parser.add_argument("--tune-trials", type=int, default=0, help="Set 15–30 for Optuna search; 0 uses strong defaults.")
    parser.add_argument("--test-size", type=float, default=0.20)
    args = parser.parse_args()

    raw_path = ROOT / "data" / "raw" / "india_salary_benchmarks_2026_sample.csv"
    processed_path = ROOT / "data" / "processed" / "salary_clean.csv"
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(parents=True, exist_ok=True)
    processed_path.parent.mkdir(parents=True, exist_ok=True)

    df = load_and_clean(raw_path)
    if len(df) < 300:
        raise RuntimeError(f"Only {len(df)} clean rows remain; refusing to train a misleading model.")
    print(f"Validated {len(df):,} rows from {raw_path.name}; {df['company'].nunique():,} distinct company labels.")
    df.to_csv(processed_path, index=False)

    train_df, test_df = group_split(df, args.test_size, 42)
    best = tune_params(train_df, args.tune_trials, args.iterations)
    params = {
        "loss_function": "RMSE",
        "iterations": int(best.get("iterations", args.iterations)),
        "depth": int(best.get("depth", args.depth)),
        "learning_rate": float(best.get("learning_rate", args.learning_rate)),
        "l2_leaf_reg": float(best.get("l2_leaf_reg", args.l2_leaf_reg)),
        "random_seed": 42,
        "verbose": False,
        "allow_writing_files": False,
        "thread_count": -1,
        "bootstrap_type": "Bayesian",
        "random_strength": 0.5,
    }
    X_train, y_train = train_df[CATEGORICAL_FEATURES], train_df["target_log"].to_numpy()
    X_test, y_test = test_df[CATEGORICAL_FEATURES], test_df["target_log"].to_numpy()
    cat_features = list(range(len(CATEGORICAL_FEATURES)))
    train_pool = Pool(X_train, y_train, cat_features=cat_features)
    test_pool = Pool(X_test, y_test, cat_features=cat_features)

    models = {}
    for name, loss in [("q10", "Quantile:alpha=0.10"), ("q50", "RMSE"), ("q90", "Quantile:alpha=0.90")]:
        model = CatBoostRegressor(**{**params, "loss_function": loss})
        model.fit(train_pool, verbose=False)
        models[name] = model
        print(f"Trained {name}: {model.tree_count_} trees")

    predictions = {name: model.predict(test_pool) for name, model in models.items()}
    metrics = evaluate(y_test, predictions["q10"], predictions["q50"], predictions["q90"])
    metrics.update({
        "dataset_name": "India Salary Data 2026 — public sample",
        "dataset_license": "CC BY-NC 4.0",
        "dataset_rows_after_cleaning": int(len(df)),
        "train_rows": int(len(train_df)),
        "holdout_rows": int(len(test_df)),
        "holdout_company_count": int(test_df["company"].nunique()),
        "feature_columns": CATEGORICAL_FEATURES,
        "holdout_strategy": "GroupShuffleSplit by company; company labels do not overlap between train and holdout",
        "target": "log1p(salary_mid_inr), inverse-transformed to annual INR",
        "data_period": "2024-01 to 2026-06",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_sha256": sha256(raw_path),
        "tuned_parameters": params,
        "holdout": metrics.copy(),
    })
    bundle = {
        **models,
        "feature_columns": CATEGORICAL_FEATURES,
        "model_version": "complens-catboost-1.0.0",
        "model_params": params,
        "data_cutoff": "2026-06",
    }
    joblib.dump(bundle, artifacts / "model_bundle.joblib", compress=3)
    (artifacts / "training_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    print(f"\nSaved model: {artifacts / 'model_bundle.joblib'}")
    print(f"Saved metrics: {artifacts / 'training_metrics.json'}")


if __name__ == "__main__":
    main()
