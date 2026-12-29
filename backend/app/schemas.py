from typing import Literal
from pydantic import BaseModel, Field, field_validator

Seniority = Literal["intern", "entry", "mid", "senior", "lead", "manager", "director", "executive"]
ExperienceBand = Literal["0-1 yrs", "2-3 yrs", "4-6 yrs", "7-10 yrs", "11-15 yrs", "16+ yrs", "Not stated"]


class PredictionRequest(BaseModel):
    job_title: str = Field(min_length=2, max_length=120)
    role_family: str = Field(min_length=2, max_length=60)
    seniority: Seniority
    experience_band: ExperienceBand
    city: str = Field(min_length=2, max_length=80)
    industry_category: str = Field(min_length=2, max_length=80)
    company: str | None = Field(default=None, max_length=120)

    @field_validator("job_title", "city", "industry_category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = " ".join(value.strip().split())
        if not value:
            raise ValueError("This field cannot be blank")
        return value

    @field_validator("company")
    @classmethod
    def clean_company(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = " ".join(value.strip().split())
        return cleaned or None


class PayrollRequest(BaseModel):
    annual_ctc: float = Field(gt=0, le=100_000_000)
    variable_pay_pct: float = Field(default=10, ge=0, le=80)
    basic_pct_of_fixed: float = Field(default=40, ge=20, le=60)
    hra_pct_of_basic: float = Field(default=50, ge=0, le=100)
    pf_mode: Literal["statutory_cap", "full_basic", "none"] = "statutory_cap"
    professional_tax_annual: float = Field(default=2400, ge=0, le=50_000)
    tax_regime: Literal["new"] = "new"
    resident_individual: bool = True


class PredictionResponse(BaseModel):
    currency: str = "INR"
    annual_midpoint_inr: float
    annual_low_inr: float
    annual_high_inr: float
    monthly_midpoint_inr: float
    confidence_label: str
    data_cutoff: str
    model_version: str
    caveats: list[str]


class PayrollResponse(BaseModel):
    currency: str = "INR"
    tax_year: str
    annual_ctc: float
    variable_pay: float
    fixed_ctc_component: float
    employer_pf: float
    employer_epf: float
    employer_eps: float
    gratuity_provision: float
    annual_fixed_gross: float
    basic_annual: float
    hra_annual: float
    special_allowance_annual: float
    employee_pf: float
    professional_tax: float
    standard_deduction: float
    estimated_tax: float
    annual_take_home: float
    monthly_take_home: float
    monthly_tds: float
    monthly_employee_pf: float
    effective_tax_rate_pct: float
    assumptions: list[str]
