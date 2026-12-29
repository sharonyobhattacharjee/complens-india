from __future__ import annotations
from dataclasses import asdict, dataclass

TAX_YEAR = "2026–27 (New Tax Regime)"
STANDARD_DEDUCTION = 75_000.0
PF_WAGE_CEILING_MONTHLY = 25_000.0


def _new_regime_tax(taxable_income: float, resident_individual: bool = True) -> float:
    """Approximate individual tax under the Tax Year 2026-27 new-regime slabs.

    This deliberately excludes special-rate income, surcharge complexity, and other income.
    The rebate is applied to resident individuals only. The 4% cess is applied after rebate.
    """
    income = max(0.0, taxable_income)
    slabs = [
        (400_000, 0.00), (800_000, 0.05), (1_200_000, 0.10),
        (1_600_000, 0.15), (2_000_000, 0.20), (2_400_000, 0.25), (float("inf"), 0.30)
    ]
    lower = 0.0
    tax = 0.0
    for upper, rate in slabs:
        taxable_in_band = max(0.0, min(income, upper) - lower)
        tax += taxable_in_band * rate
        lower = upper
        if income <= upper:
            break

    # Section 87A resident rebate and marginal relief around ₹12 lakh taxable income.
    if resident_individual and income <= 1_200_000:
        tax = max(0.0, tax - min(tax, 60_000.0))
    elif resident_individual and income > 1_200_000:
        excess = income - 1_200_000
        tax = min(tax, excess)  # marginal relief; no tax jump beyond income above threshold
    return tax * 1.04  # 4% Health & Education Cess


def calculate_payroll(payload: dict) -> dict:
    ctc = float(payload["annual_ctc"])
    variable_pct = float(payload.get("variable_pay_pct", 10)) / 100
    basic_pct = float(payload.get("basic_pct_of_fixed", 40)) / 100
    hra_pct = float(payload.get("hra_pct_of_basic", 50)) / 100
    pf_mode = payload.get("pf_mode", "statutory_cap")
    pt = float(payload.get("professional_tax_annual", 2400))
    resident = bool(payload.get("resident_individual", True))

    variable_pay = ctc * variable_pct
    basic = max(0.0, (ctc - variable_pay) * basic_pct)
    employer_pf = employee_pf = employer_eps = employer_epf = gratuity = 0.0

    # Solve the small circularity created when employer PF / gratuity are inside CTC.
    for _ in range(12):
        monthly_basic = basic / 12
        if pf_mode == "none":
            pf_wage_base_annual = 0.0
        elif pf_mode == "full_basic":
            pf_wage_base_annual = basic
        else:
            pf_wage_base_annual = min(monthly_basic, PF_WAGE_CEILING_MONTHLY) * 12

        employer_pf = pf_wage_base_annual * 0.12
        employee_pf = pf_wage_base_annual * 0.12
        # EPS is capped at the statutory wage ceiling; the remainder of the employer's
        # 12% contribution is credited to EPF. Actual establishment rules can differ.
        employer_eps = min(monthly_basic, PF_WAGE_CEILING_MONTHLY) * 12 * 0.0833 if pf_mode != "none" else 0.0
        employer_epf = max(0.0, employer_pf - employer_eps)
        gratuity = basic * (15 / 26) / 12
        fixed_gross = max(0.0, ctc - variable_pay - employer_pf - gratuity)
        updated_basic = fixed_gross * basic_pct
        if abs(updated_basic - basic) < 0.01:
            basic = updated_basic
            break
        basic = updated_basic

    # Final components after the CTC structure converges.
    monthly_basic = basic / 12
    if pf_mode == "none":
        pf_wage_base_annual = 0.0
    elif pf_mode == "full_basic":
        pf_wage_base_annual = basic
    else:
        pf_wage_base_annual = min(monthly_basic, PF_WAGE_CEILING_MONTHLY) * 12
    employer_pf = pf_wage_base_annual * 0.12
    employee_pf = pf_wage_base_annual * 0.12
    employer_eps = min(monthly_basic, PF_WAGE_CEILING_MONTHLY) * 12 * 0.0833 if pf_mode != "none" else 0.0
    employer_epf = max(0.0, employer_pf - employer_eps)
    gratuity = basic * (15 / 26) / 12
    annual_fixed_gross = max(0.0, ctc - variable_pay - employer_pf - gratuity)
    basic = annual_fixed_gross * basic_pct
    hra = basic * hra_pct
    special_allowance = max(0.0, annual_fixed_gross - basic - hra)

    taxable_income = max(0.0, annual_fixed_gross + variable_pay - STANDARD_DEDUCTION - pt)
    income_tax = _new_regime_tax(taxable_income, resident)
    annual_take_home = max(0.0, annual_fixed_gross + variable_pay - employee_pf - pt - income_tax)
    monthly_take_home = max(0.0, (annual_fixed_gross - employee_pf - pt - income_tax) / 12)

    return {
        "currency": "INR",
        "tax_year": TAX_YEAR,
        "annual_ctc": round(ctc, 2),
        "variable_pay": round(variable_pay, 2),
        "fixed_ctc_component": round(ctc - variable_pay, 2),
        "employer_pf": round(employer_pf, 2),
        "employer_epf": round(employer_epf, 2),
        "employer_eps": round(employer_eps, 2),
        "gratuity_provision": round(gratuity, 2),
        "annual_fixed_gross": round(annual_fixed_gross, 2),
        "basic_annual": round(basic, 2),
        "hra_annual": round(hra, 2),
        "special_allowance_annual": round(special_allowance, 2),
        "employee_pf": round(employee_pf, 2),
        "professional_tax": round(pt, 2),
        "standard_deduction": STANDARD_DEDUCTION,
        "estimated_tax": round(income_tax, 2),
        "annual_take_home": round(annual_take_home, 2),
        "monthly_take_home": round(monthly_take_home, 2),
        "monthly_tds": round(income_tax / 12, 2),
        "monthly_employee_pf": round(employee_pf / 12, 2),
        "effective_tax_rate_pct": round((income_tax / max(1.0, annual_fixed_gross + variable_pay)) * 100, 2),
        "assumptions": [
            "New tax regime for Tax Year 2026–27; ₹75,000 standard deduction and resident rebate/marginal relief are approximated from published rules.",
            "Employee and employer PF are modelled at 12%. Statutory-cap mode uses the ₹25,000 monthly PF wage ceiling effective 17 September 2026; EPS is estimated at 8.33% of the capped wage base. Full-basic mode uses the full basic salary. Existing-member / employer-specific treatment can differ.",
            "The employer's 12% contribution is shown as an estimated EPS (8.33%, capped wage base) and EPF balance. EDLI / administrative charges are not added to this CTC estimate.",
            "Gratuity is an annual CTC provision estimate using 15/26 of monthly basic; eligibility, wage definition and payment timing depend on current law and employment terms.",
            "HRA is a salary-structure estimate, not a tax exemption claim under the new regime. Professional tax is supplied by the user because state rules differ.",
            "Variable pay is assumed fully paid for annual take-home; monthly take-home excludes the variable-pay cashflow until payout.",
            "This is an educational estimate, not payroll, tax, or legal advice. Other income, special-rate income, surcharge, reimbursements, benefits and employer policies are excluded."
        ]
    }
