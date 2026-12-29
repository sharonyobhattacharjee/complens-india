from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "posting_id", "posted_month", "company", "job_title", "role_family", "seniority",
    "experience_band", "city", "industry_category", "salary_min_inr", "salary_max_inr", "salary_mid_inr"
}
CATEGORICAL_FEATURES = [
    "job_title", "role_family", "seniority", "experience_band", "city", "industry_category", "company"
]
DATA_CUTOFF = "2026-06"


def normalise_text(series: pd.Series, fallback: str = "Unknown") -> pd.Series:
    values = series.fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    return values.replace({"": fallback, "nan": fallback, "None": fallback})


def normalise_city(value: str) -> str:
    if pd.isna(value):
        return "Remote / Pan-India"
    value = re.sub(r"\s+", " ", str(value or "")).strip()
    aliases = {
        "Bangalore": "Bengaluru", "Bangalore Urban": "Bengaluru", "Gurgaon": "Gurugram",
        "New Delhi": "Delhi", "Bombay": "Mumbai", "Madras": "Chennai", "Hyd": "Hyderabad",
        "Navi Mumbai": "Navi Mumbai", "Remote": "Remote / Pan-India", "Pan India": "Remote / Pan-India"
    }
    return aliases.get(value, value or "Unknown")


def load_and_clean(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Run: python backend/scripts/download_dataset.py"
        )
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    for col in ["job_title", "role_family", "seniority", "experience_band", "industry_category", "company"]:
        df[col] = normalise_text(df[col])
    df["city"] = df["city"].map(normalise_city)
    df["posted_month"] = pd.to_datetime(df["posted_month"], errors="coerce")

    for col in ["salary_min_inr", "salary_max_inr", "salary_mid_inr"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # The source's documented quality screen uses annual INR values between ₹30k and ₹2.5cr.
    df = df.dropna(subset=["salary_mid_inr", "job_title", "role_family", "seniority", "city"])
    df = df[df["salary_mid_inr"].between(30_000, 25_000_000)].copy()
    df = df[df["job_title"].str.len().between(2, 120)]
    df = df.drop_duplicates(subset=["posting_id"], keep="first")

    # Stable group labels are retained; missing/blank attributes remain explicit categories.
    df["company"] = df["company"].replace({"Unknown": "Company not disclosed"})
    df["industry_category"] = df["industry_category"].replace({"Unknown": "Industry not disclosed"})
    df["experience_band"] = df["experience_band"].replace({"Unknown": "Not stated"})
    df["seniority"] = df["seniority"].str.lower().replace({"unknown": "entry"})
    df["role_family"] = df["role_family"].str.lower()

    # Categorical values are always strings for CatBoost consistency.
    for col in CATEGORICAL_FEATURES:
        df[col] = df[col].astype(str)
    df["target_inr"] = df["salary_mid_inr"].astype(float)
    df["target_log"] = np.log1p(df["target_inr"])
    return df.reset_index(drop=True)
