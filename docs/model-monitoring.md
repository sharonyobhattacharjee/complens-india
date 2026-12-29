# Model monitoring and retraining runbook

## Before release

- Confirm the dataset licence allows the intended use and model distribution.
- Run schema, missingness, salary range, duplicate and category-frequency checks.
- Verify that the release date / data coverage is recent enough for the intended context.
- Train with company-group holdout and save the raw source checksum.
- Compare MAE and RMSE with the median baseline; inspect errors by role family, seniority, city and experience band.
- Check q10–q90 empirical coverage and interval width by segment.
- Review SHAP explanations for feature leakage or surprising reliance on employer names.
- Reject training if too few valid rows remain.

## After deployment

Capture (with user consent and a documented retention period) only the minimum telemetry needed: model version, feature categories, prediction range, latency, and whether an outcome label is later available. Do not store names, emails or other direct identifiers in prediction logs.

Monitor weekly / monthly:
- Input drift: category frequency, unseen city / title rates, missing company rates.
- Prediction drift: median prediction and q10–q90 width by major role family.
- Outcome error: MAE / MAPE when a valid licensed outcome label becomes available.
- Coverage: q10–q90 interval hit rate on newly observed outcomes.
- Segment health: minimum counts and error / coverage for cities, role families and experience bands.

## Retraining gates

Do not retrain automatically on arbitrary scraped data. Require:
1. Approved source and licence review.
2. Data quality report and row-level deduplication.
3. Time-based validation, plus employer holdout where feasible.
4. Fairness / segment validation and calibration review.
5. Model-card update and owner sign-off.
6. Canary deployment, rollback artifact and monitored release.

## Production gaps in this starter

This repository does not include a hosted MLflow registry, scheduled jobs, auth, alerting, feature store, database or telemetry warehouse. Those belong in a secured deployment environment with a defined data governance owner.
