# CompLens India — Compensation Intelligence Platform

A portfolio-grade India-first salary benchmarking and employee take-home estimation platform. It combines a React analytics UI, a FastAPI inference service, a CatBoost quantile-regression pipeline, a data-quality contract, SHAP explanations, grouped holdout evaluation, and an Indian CTC-to-in-hand calculator.

> **Data honesty:** the estimator targets the *midpoint of salary ranges disclosed in Indian job postings*. It does not learn verified payroll, employee payslips, or take-home pay. The chosen public sample is CC BY-NC 4.0 and is suitable for non-commercial research / portfolio use only. Do not deploy it commercially without separate data rights.

> **Training status of this ZIP:** this runtime could not resolve external dataset hosts, so the real-data CSV and trained model artifact are not included and I have not claimed a real-data training run. The downloader, training pipeline, API and frontend are included. Run the two data/model commands below on a network-enabled machine to create the trained artifact.

---

## Product scope

### 1. Salary Intelligence Lab
- Inputs: job title, role family, seniority, experience band, Indian city, industry and optional employer.
- Output: predicted annual advertised-pay midpoint, monthly equivalent, q10–q90 modelled range, model version, data cut-off and explicit caveats.
- Model: three CatBoost models (lower quantile, central estimator, upper quantile), fitted on `log1p(salary_mid_inr)`.
- Explanation: local CatBoost SHAP contributions are available via the `/api/v1/explain` endpoint.

### 2. Market Intelligence
- Dataset-derived record count, median, 25th / 75th percentiles, city and role-family summaries.
- The UI intentionally shows no fabricated market statistics before the real source file has been ingested.

### 3. Indian CTC → In-hand Calculator
- CTC decomposition into variable pay, fixed gross, basic, HRA, special allowance, employer PF and gratuity provision.
- Employee PF, employer EPF / EPS split, user-entered professional tax, new-regime tax estimate, annual cash after deductions and monthly cash equivalent. The statutory-cap assumption uses the ₹25,000 monthly wage ceiling effective 17 September 2026.
- Tax year: **2026–27** new tax regime assumptions. Payroll calculations are separate deterministic rules, not ML predictions.

### 4. Engineering / governance
- Dataset schema validation, basic range checks, deduplication, company-group holdout, model metrics and dataset checksum.
- CatBoost native categorical handling; unseen categories can be passed to the inference API.
- No age, gender, caste, religion, health or other sensitive personal attributes are used.
- No user profile or prediction is persisted by the API.
- Health and model readiness endpoints, automated tests, Dockerfile and CI workflow.

---

## Dataset choice and licence

**Primary training source:** [India Salary Data 2026 — Fliar Research sample on Hugging Face](https://huggingface.co/datasets/HarshitKZ/india-salary-benchmarks-2026)

- Public sample: 12,958 rows; a fixed company-stable sample of a documented 49,355 salary-disclosing Indian job postings.
- Published scope: postings from 2024-01-01 to 2026-06-30.
- Main fields: posting month, company, job title, role family, seniority, experience band, city, industry category, salary minimum, salary maximum and annual INR midpoint.
- Collection description: public job postings / company career pages parsed through the Radar API and company-data index, with repost deduplication and salary normalisation.
- Licence: **CC BY-NC 4.0**. Attribution is required and commercial use is not permitted by that licence.
- Source authors note that disclosed-pay jobs are a minority, large IT services firms are under-represented, posted pay is not realised pay, time coverage is uneven, and role classification / salary unit errors can remain.

See [`docs/research-notes.md`](docs/research-notes.md) and [`docs/model-card.md`](docs/model-card.md) before interpreting results.

### Why not the other large datasets?
A separate Hugging Face dataset titled *India Tech Career Intelligence [1M]* advertises one million records, but its public viewer reports a 100k-row split and exposes very small category counts for some columns; the card describes aggregated sources at a high level without a row-level collection trail. I did not use it as the primary source because volume alone is not a quality guarantee. The official MoSPI PLFS is an important household labour survey with earnings / occupation statistics, but it is not a directly interchangeable role-company-job-posting salary table. These comparisons are documented in the research note.

---

## Quick start (macOS / Linux)

### A. Backend and real-data model

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt

# Downloads the licensed public sample into backend/data/raw/
python backend/scripts/download_dataset.py

# Train three CatBoost quantile models, validate by held-out employers,
# and write model + metrics into backend/artifacts/
python backend/scripts/train.py
```

Optional deeper hyperparameter search:

```bash
python backend/scripts/train.py --tune-trials 20 --iterations 1300
```

This uses Optuna with 3-fold GroupKFold by company. It will take longer and is not required for the first run. The default training run uses fixed, strong CatBoost parameters. Keep the dataset and model artifacts local; do not commit them to a public repository unless the licence terms have been reviewed.

### B. Run the API

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  
Health: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### C. Run the frontend (new terminal)

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

### D. Run tests

From the project root with the virtual environment active:

```bash
PYTHONPATH=backend pytest backend/tests -q
```

### Windows note
Use `py -m venv .venv`, activate `.venv\Scripts\activate`, and run the same pip / Python commands.

---

## API contract

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API status + model readiness |
| GET | `/api/v1/metadata` | Dataset provenance, model status, metrics and limitations |
| GET | `/api/v1/options` | UI dropdown options |
| GET | `/api/v1/market/overview` | Dataset-derived market statistics |
| POST | `/api/v1/predict` | Salary estimate + lower / upper range |
| POST | `/api/v1/explain` | Local CatBoost SHAP contribution list |
| POST | `/api/v1/payroll/calculate` | Rules-based CTC / take-home estimate |
| POST | `/api/v1/admin/reload-model` | Reload local model artifact (development only) |

Example request:

```json
{
  "job_title": "Senior Data Engineer",
  "role_family": "data-analytics",
  "seniority": "senior",
  "experience_band": "7-10 yrs",
  "city": "Bengaluru",
  "industry_category": "Information Technology",
  "company": "Example employer"
}
```

The admin reload endpoint is unauthenticated and intended only for local development. Add authentication / authorisation and deployment-level access control before hosting it publicly.

---

## Training design

1. Download the public dataset into `backend/data/raw/`.
2. Validate the required schema; normalise blank categories and city aliases; coerce INR values; drop duplicate posting IDs; apply the source-documented broad annual-pay bounds.
3. Persist a clean local snapshot to `backend/data/processed/salary_clean.csv`.
4. Split train / holdout by **company group**, so the same employer labels do not appear in both groups.
5. Train CatBoost on categorical job title, role family, seniority, experience band, city, industry and company.
6. Train q10 / q50 / q90 regressors on log annual salary.
7. Evaluate on unseen companies using MAE, RMSE, R², MAPE, median APE, median-baseline MAE and q10–q90 interval coverage.
8. Save the model bundle, metrics JSON and training metadata including the source checksum.

Do not treat one random train/test split as proof of deployment quality. Before production use, add rolling time-based validation, external employer validation, calibration by job family / seniority, sample-size gates, monitoring and a licensed payroll or compensation survey dataset.

---

## Configuration

Copy `backend/.env.example` to `backend/.env` if you need to change CORS origins. Set frontend API base URL with `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## Important limitations

- The model predicts posted annual salary range midpoint, not a specific individual's actual or guaranteed salary.
- It only knows the attributes available in the release. Education, skills, performance, company level, notice period, remote status, benefits, stock, bonus policy, and employee payroll are not source features.
- Job ads that reveal salaries are a biased subset of the Indian labour market.
- Data ends June 2026. The model should be refreshed with a newly licensed dataset before 2027+ business decisions.
- The payroll calculator is a transparent planning estimate, not a payroll engine or tax return computation. State-specific professional tax is entered by the user. Old-regime tax, special-rate income, surcharge cases, exemptions, other income and employer-specific allowances are not modelled.

## Suggested production hardening

1. Obtain licensed payroll / survey data with actual paid compensation and legal redistribution rights.
2. Build tenant-isolated ingestion, row-level access controls, encryption at rest, retention controls and audit logs.
3. Add time-based / employer-held-out validation, fairness checks, calibration and segment-level minimum sample thresholds.
4. Add MLflow registry, signed model artefacts, canary rollout, rollback, scheduled drift monitoring and retraining approval gates.
5. Secure admin routes, rate-limit public prediction, add request tracing and structured logs, and deploy behind HTTPS.

---

## Licence

Source code in this project is released under the MIT License. This does **not** change the separate licence of the external salary dataset or any model artefact trained from it. See [`DATASET_NOTICE.md`](DATASET_NOTICE.md).
