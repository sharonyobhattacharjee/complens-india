from pathlib import Path
import pandas as pd
import pytest
from app.services.data import load_and_clean, REQUIRED_COLUMNS


def test_dataset_contract_rejects_missing_columns(tmp_path: Path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"posting_id": ["1"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="missing required columns"):
        load_and_clean(path)


def test_required_schema_has_source_target_fields():
    assert {"posting_id", "job_title", "city", "salary_mid_inr"}.issubset(REQUIRED_COLUMNS)
