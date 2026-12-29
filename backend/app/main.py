from __future__ import annotations
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.schemas import PredictionRequest, PredictionResponse, PayrollRequest, PayrollResponse
from app.services.predictor import SalaryPredictor, ModelNotReady
from app.services.payroll import calculate_payroll

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Indian compensation intelligence API: salary benchmarking, uncertainty ranges and CTC-to-in-hand estimates."
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
predictor = SalaryPredictor(settings.model_path, settings.metrics_path)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": settings.app_name,
        "model_ready": predictor.ready,
        "model_version": predictor.bundle.get("model_version") if predictor.ready else None,
        "training_metrics_available": bool(predictor.metrics),
    }


@app.get(f"{settings.api_prefix}/metadata")
def metadata():
    return {
        "product": "CompLens India",
        "target": "annual advertised salary midpoint (INR)",
        "dataset": "India Salary Data 2026 (12,958-row public sample)",
        "dataset_period": "2024-01 to 2026-06",
        "dataset_license": "CC BY-NC 4.0",
        "model_ready": predictor.ready,
        "metrics": predictor.metrics,
        "limitations": [
            "The sample contains advertised salary ranges, not verified employee payroll records.",
            "The sample is a subset of the documented 49,355 disclosed-pay postings.",
            "Only job title, role family, seniority, experience band, city, industry and company are model features.",
            "Education, skills, gender, age, performance, total rewards and actual in-hand pay are not in the source and are not imputed."
        ]
    }


@app.get(f"{settings.api_prefix}/options")
def options():
    defaults = {
        "role_families": ["software-eng", "data-analytics", "product", "design", "sales", "marketing", "finance", "customer-service", "hr", "operations", "other"],
        "seniority": ["intern", "entry", "mid", "senior", "lead", "manager", "director", "executive"],
        "experience_bands": ["0-1 yrs", "2-3 yrs", "4-6 yrs", "7-10 yrs", "11-15 yrs", "16+ yrs"],
        "industries": ["Information Technology", "Financial Services", "Consulting", "Manufacturing", "Healthcare", "Retail", "Telecommunications", "Education", "Other"],
        "cities": ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Delhi", "Gurugram", "Noida", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Kochi", "Indore", "Remote / Pan-India"]
    }
    if settings.processed_path.exists():
        try:
            df = pd.read_csv(settings.processed_path, usecols=["city", "industry_category", "role_family"])
            for key, column in [("cities", "city"), ("industries", "industry_category"), ("role_families", "role_family")]:
                values = sorted(value for value in df[column].dropna().astype(str).unique() if value not in {"Unknown", "Industry not disclosed"})
                if values:
                    defaults[key] = values[:500]
        except Exception:
            pass
    return defaults


@app.post(f"{settings.api_prefix}/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    try:
        result = predictor.predict(request.model_dump())
        return result
    except ModelNotReady as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {type(exc).__name__}") from exc


@app.post(f"{settings.api_prefix}/explain")
def explain(request: PredictionRequest):
    try:
        return predictor.explain(request.model_dump())
    except ModelNotReady as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Explanation failed: {type(exc).__name__}") from exc


@app.post(f"{settings.api_prefix}/payroll/calculate", response_model=PayrollResponse)
def payroll(request: PayrollRequest):
    try:
        return calculate_payroll(request.model_dump())
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Payroll estimate failed: {type(exc).__name__}") from exc


@app.get(f"{settings.api_prefix}/market/overview")
def market_overview():
    path = settings.processed_path
    if not path.exists():
        return {"available": False, "message": "Train/download data to unlock market statistics."}
    df = pd.read_csv(path)
    df["target_inr"] = pd.to_numeric(df["target_inr"], errors="coerce")
    df = df.dropna(subset=["target_inr"])
    role = df.groupby("role_family")["target_inr"].agg(count="count", median="median").reset_index()
    city = df.groupby("city")["target_inr"].agg(count="count", median="median").reset_index().sort_values("count", ascending=False).head(12)
    return {
        "available": True,
        "rows": int(len(df)),
        "salary_median_inr": float(df["target_inr"].median()),
        "salary_p25_inr": float(df["target_inr"].quantile(0.25)),
        "salary_p75_inr": float(df["target_inr"].quantile(0.75)),
        "role_family": role.to_dict(orient="records"),
        "city_sample": city.to_dict(orient="records"),
        "source_period": "2024-01 to 2026-06"
    }


@app.post(f"{settings.api_prefix}/admin/reload-model")
def reload_model():
    # Intended for local/dev deployments only; put this behind authentication in a hosted system.
    predictor.reload()
    return {"model_ready": predictor.ready}
