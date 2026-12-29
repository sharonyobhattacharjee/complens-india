# Model card — CompLens India Salary Estimator

## Intended use

Non-commercial research / portfolio demonstration of salary-posting benchmark estimation for Indian roles. It can support exploratory market comparisons and career-planning conversations where users understand that the target is disclosed advertised pay, not verified compensation paid to an employee.

## Not intended for

- Setting an individual's pay, hiring / promotion decisions, credit, insurance or other high-impact decisions.
- Determining a guaranteed offer, employee base pay, CTC, net pay or tax liability.
- Commercial use of the provided public sample or models trained from it without separate rights.
- Extrapolation to groups / regions with poor coverage or to roles outside the source distribution.

## Target and data

Target: `salary_mid_inr`, annualised INR midpoint of the posted salary range (or the single disclosed figure). Training uses `log1p(target)` and inverse-transforms predictions.

Dataset: Fliar Research (2026), India Salary Data 2026 public sample, 12,958 rows; the sample is a fixed company subset of the wider 49,355-posting collection. Data dates: Jan 2024–Jun 2026. Licence: CC BY-NC 4.0.

The sample is not payroll survey data. Disclosed-pay postings are a selected subset of employers and jobs. Posted figures may omit variable compensation and benefits. Role family and seniority are keyword-based / inferred for some records. Temporal coverage is uneven. These are material limitations, not footnotes.

## Features

- Job title
- Role family
- Seniority
- Experience band
- City
- Industry category
- Company (optional at inference)

No age, gender, caste, religion, disability, health, family status or other sensitive personal data is used. Education, skill proficiency, employer level, performance, work mode and employee payroll are not part of the source schema and are not represented as model features.

## Model architecture

Three CatBoost gradient-boosted decision tree regressors consume native categorical variables:
- q10: `Quantile:alpha=0.10`
- q50: RMSE on log target (central point estimate)
- q90: `Quantile:alpha=0.90`

The training pipeline supports optional Optuna tuning with GroupKFold (group = company). The final test split holds out entire company labels with GroupShuffleSplit. This makes the evaluation more demanding than random row split and reduces same-employer leakage.

## Evaluation

The training process writes `backend/artifacts/training_metrics.json`, containing held-out company MAE, RMSE, R², MAPE, median APE, median-baseline MAE, q10–q90 interval coverage, interval width, data checksum and split metadata. **No performance score is claimed in this project before the real dataset has been downloaded and training has run.** Evaluate the metrics and compare against the median baseline before using the model.

A single grouped holdout is not sufficient for production validation. Add rolling time-based tests, external-source validation, segment-level errors, calibration and minimum group-size checks before any business use.

## Uncertainty

The q10 / q90 models produce a modelled central 80% quantile band. Its actual holdout coverage is measured and reported. The band should not be described as a guaranteed 80% confidence interval unless it is calibrated and validated on relevant future data. Sparse or unseen combinations may have wider unmeasured error.

## Known biases / limitations

1. **Disclosure bias:** salary-disclosing employers differ from employers that do not disclose.
2. **Industry bias:** source notes under-representation of large IT services employers.
3. **Time bias:** the release's collection is uneven across months and stops in June 2026.
4. **Target mismatch:** advertised salary midpoint is not realised pay or total rewards.
5. **Coverage gaps:** city, role, experience and employer combinations may be sparse.
6. **Categorical inference:** title/seniority/role normalisation may misclassify unusual job titles.
7. **Company dependence:** employer labels can encode a large part of a market salary signal; company-held-out evaluation is therefore important.

## Ethical / operational safeguards

- Do not use predictions to rank or screen applicants.
- Show the data source, cut-off and interval next to the estimate.
- Do not hide low sample support or poor subgroup performance.
- Do not use sensitive personal attributes as features or proxy labels.
- Store the training checksum and metrics with each model release.
- Obtain a commercial licence / data partnership before commercial use.
- Add model monitoring and an accountable human review process before deployment.

## Versioning

Model bundle label: `complens-catboost-1.0.0` (created by the training script). This label does not mean an artifact has already been trained in the delivered ZIP. It is written to the artifact when the script completes.
