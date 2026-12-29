from app.services.payroll import calculate_payroll, _new_regime_tax


def test_low_income_new_regime_rebate_zeroes_tax():
    assert _new_regime_tax(1_200_000, resident_individual=True) == 0


def test_marginal_relief_prevents_tax_spike():
    tax = _new_regime_tax(1_200_001, resident_individual=True)
    assert tax < 2


def test_payroll_components_are_non_negative_and_consistent():
    result = calculate_payroll({
        "annual_ctc": 1_800_000,
        "variable_pay_pct": 10,
        "basic_pct_of_fixed": 40,
        "hra_pct_of_basic": 50,
        "pf_mode": "statutory_cap",
        "professional_tax_annual": 2400,
        "resident_individual": True,
    })
    for key in ["employer_pf", "employee_pf", "gratuity_provision", "estimated_tax", "monthly_take_home"]:
        assert result[key] >= 0
    assert result["annual_ctc"] == 1_800_000
    assert result["monthly_take_home"] < result["annual_fixed_gross"] / 12


def test_zero_pf_mode():
    result = calculate_payroll({"annual_ctc": 900_000, "pf_mode": "none", "professional_tax_annual": 0})
    assert result["employee_pf"] == 0
    assert result["employer_pf"] == 0


def test_current_statutory_pf_cap_uses_25000_monthly_ceiling():
    result = calculate_payroll({
        "annual_ctc": 3_600_000,
        "variable_pay_pct": 0,
        "basic_pct_of_fixed": 50,
        "pf_mode": "statutory_cap",
        "professional_tax_annual": 0,
    })
    # At this CTC, the basic wage exceeds the current ₹25,000 monthly cap.
    assert result["employee_pf"] == 36_000
    assert result["employer_pf"] == 36_000
    assert result["employer_eps"] == 24_990
