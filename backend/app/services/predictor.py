from __future__ import annotations
import json
from pathlib import Path
import joblib
import pandas as pd
from catboost import Pool
from app.services.data import CATEGORICAL_FEATURES, DATA_CUTOFF


class ModelNotReady(RuntimeError):
    pass


class SalaryPredictor:
    def __init__(self, model_path: Path, metrics_path: Path):
        self.model_path = Path(model_path)
        self.metrics_path = Path(metrics_path)
        self.bundle = None
        self.metrics = {}
        self.reload()

    def reload(self) -> None:
        self.bundle = None
        self.metrics = {}
        if self.model_path.exists():
            self.bundle = joblib.load(self.model_path)
        if self.metrics_path.exists():
            try:
                self.metrics = json.loads(self.metrics_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.metrics = {}

    @property
    def ready(self) -> bool:
        return self.bundle is not None

    def predict(self, payload: dict) -> dict:
        if not self.ready:
            raise ModelNotReady(
                "The model has not been trained yet. Download the licensed India salary dataset and run backend/scripts/train.py."
            )
        row = {feature: str(payload.get(feature) or ("Company not disclosed" if feature == "company" else "Unknown")) for feature in CATEGORICAL_FEATURES}
        frame = pd.DataFrame([row], columns=CATEGORICAL_FEATURES)
        cat_indices = list(range(len(CATEGORICAL_FEATURES)))
        pool = Pool(frame, cat_features=cat_indices)
        q10 = float(self.bundle["q10"].predict(pool)[0])
        q50 = float(self.bundle["q50"].predict(pool)[0])
        q90 = float(self.bundle["q90"].predict(pool)[0])
        # The models train on log1p(INR); invert back to rupees.
        import math
        low, mid, high = sorted([math.expm1(q10), math.expm1(q50), math.expm1(q90)])
        # Avoid impossible intervals due to numerical issues.
        low = max(30_000.0, low)
        mid = max(low, mid)
        high = max(mid, high)
        confidence = "Indicative" if self.metrics.get("holdout", {}).get("interval_80_coverage", 0) < 0.65 else "Modelled range"
        return {
            "currency": "INR",
            "annual_midpoint_inr": mid,
            "annual_low_inr": low,
            "annual_high_inr": high,
            "monthly_midpoint_inr": mid / 12,
            "confidence_label": confidence,
            "data_cutoff": DATA_CUTOFF,
            "model_version": self.bundle.get("model_version", "unversioned"),
            "caveats": [
                "This estimates the midpoint of advertised salary on Indian job postings, not verified employee payroll or a guaranteed offer.",
                "The public sample covers salary-disclosing postings and is not representative of every employer or worker in India.",
                "The source data ends in June 2026; market conditions may have changed since then.",
                "An 80% model interval is a historical calibration range, not a promise that an offer will fall inside it."
            ]
        }

    def explain(self, payload: dict, limit: int = 7) -> dict:
        if not self.ready:
            raise ModelNotReady("Train the model before requesting explanations.")
        row = {feature: str(payload.get(feature) or ("Company not disclosed" if feature == "company" else "Unknown")) for feature in CATEGORICAL_FEATURES}
        frame = pd.DataFrame([row], columns=CATEGORICAL_FEATURES)
        pool = Pool(frame, cat_features=list(range(len(CATEGORICAL_FEATURES))))
        shap_values = self.bundle["q50"].get_feature_importance(pool, type="ShapValues")[0]
        base = float(shap_values[-1])
        contributions = []
        for feature, value in zip(CATEGORICAL_FEATURES, shap_values[:-1]):
            contributions.append({"feature": feature, "value": row[feature], "impact_log": float(value)})
        contributions.sort(key=lambda item: abs(item["impact_log"]), reverse=True)
        return {
            "baseline_log_salary": base,
            "contributions": contributions[:limit],
            "note": "Local CatBoost SHAP contributions on log-annual-pay scale. Positive values push the estimate upward relative to the model baseline."
        }
