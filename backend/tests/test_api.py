from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint_exposes_readiness():
    response = client.get('/health')
    assert response.status_code == 200
    assert 'model_ready' in response.json()


def test_payroll_endpoint_returns_take_home():
    response = client.post('/api/v1/payroll/calculate', json={
        'annual_ctc': 1800000,
        'variable_pay_pct': 10,
        'basic_pct_of_fixed': 40,
        'hra_pct_of_basic': 50,
        'pf_mode': 'statutory_cap',
        'professional_tax_annual': 2400,
        'tax_regime': 'new',
        'resident_individual': True,
    })
    assert response.status_code == 200
    body = response.json()
    assert body['monthly_take_home'] > 0
    assert body['employer_epf'] + body['employer_eps'] <= body['employer_pf'] + 1


def test_prediction_is_not_fabricated_without_model():
    if not client.get('/health').json()['model_ready']:
        response = client.post('/api/v1/predict', json={
            'job_title': 'Software Engineer', 'role_family': 'software-eng',
            'seniority': 'mid', 'experience_band': '2-3 yrs', 'city': 'Bengaluru',
            'industry_category': 'Information Technology'
        })
        assert response.status_code == 503
