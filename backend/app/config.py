from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = "CompLens India API"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    model_path: Path = BACKEND_DIR / "artifacts" / "model_bundle.joblib"
    dataset_path: Path = BACKEND_DIR / "data" / "raw" / "india_salary_benchmarks_2026_sample.csv"
    processed_path: Path = BACKEND_DIR / "data" / "processed" / "salary_clean.csv"
    metrics_path: Path = BACKEND_DIR / "artifacts" / "training_metrics.json"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
