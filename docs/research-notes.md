# Research notes — choosing a defensible Indian salary dataset

Research snapshot: 29 December 2026.

## Primary source selected

**India Salary Data 2026 — Fliar Research sample release**

Hugging Face dataset card: https://huggingface.co/datasets/HarshitKZ/india-salary-benchmarks-2026

The card reports 12,958 rows in the public sample, representing a fixed company-stable sample from a wider 49,355-posting collection. The wider scope covers Indian postings with a stated salary, from 1 January 2024 through 30 June 2026. Each posting includes a job title, employer, role family, seniority, experience band, city, industry category and an annualised INR midpoint (plus min / max where available). Its documented collection description uses public job postings and company career pages parsed through the Radar API, followed by normalisation and deduplication.

Why selected:
- It is directly India-specific and salary-labelled.
- Its schema includes role, seniority, experience, city, industry and company — the core inputs the first model can actually support.
- It has an explicit licence and a written limitations section.
- It is small enough for a laptop-scale CatBoost training workflow.

What it is not:
- Not an employee payroll microdata table.
- Not an offer acceptance or realised paid-salary dataset.
- Not representative of all employers / all Indian workers.
- Not current beyond June 2026.

The dataset author explicitly notes that only a minority of job postings publish salary; employers who disclose pay are over-represented; large IT services firms are under-represented; posted pay is an offer range and can exclude variable pay / benefits; temporal capture is uneven; and some title classification or pay-unit errors may remain.

Licence: CC BY-NC 4.0. This is a hard non-commercial restriction for the public sample. A commercial product needs a different source or a separate licence.

## Sources considered but not used as the primary model data

### India Tech Career Intelligence [1M]

https://huggingface.co/datasets/Uzaib52/indian-tech-career-intelligence-2026

The dataset card advertises one million records and an MIT licence. The Hugging Face viewer in the research snapshot exposed a 100k-row split, while some fields had very small distinct-value counts (for example a limited set of companies, cities, skill strings and experience levels). Its methodology describes aggregation from public sources and open career datasets but does not document a row-level traceable salary collection pipeline in the card. It may be useful for exploratory job-market analysis, but its scale headline is insufficient evidence for a salary model. It was not combined with the Fliar data because mixing records with uncertain provenance would create a misleading training target and inconsistent salary distributions.

### Indian Tech Job Market Analysis (23k postings)

https://github.com/snehakhandelwal-909/Indian-Tech-Job-Market-Analysis

The project README reports 23,201 job listings and 2,768 with disclosed salary. It reports a useful set of fields including skills, experience, location and work mode. However, it is a third-party Kaggle-derived analysis repository, its publicly visible README notes that the job-description field is often truncated boilerplate, and this project did not independently validate the raw data licence / source coverage. It is a promising candidate for a future licensed / provenance-checked secondary validation set, but was not merged into the core model.

### Official MoSPI Periodic Labour Force Survey (PLFS)

https://microdata.gov.in/nada/index.php/catalog/284

PLFS is an official sample survey with employment, occupation, industry, earnings and hours-worked measures. It is highly valuable for population-level labour-market context and for understanding earnings across wider worker segments. But it uses a household / sample-survey design and is not a direct employee-job-title-company offer dataset. Combining it naively with salary-posting records would mix different statistical populations and targets. A careful future research track could fit an occupation / worker earnings model to PLFS separately and compare broad directional patterns, respecting sampling weights and microdata access terms.

## Payroll rules are intentionally separate

The CTC calculator is not trained from the salary-posting data. Its visible assumptions are a deterministic rules layer. Sources used for the default 2026–27 new-regime tax assumptions include:
- Income Tax Department, Budget 2026 FAQs: https://www.incometaxindia.gov.in/documents/20117/15766092/FAQs-Budget-2026.pdf
- Income Tax Department, Income-tax Act 2025 (salary deductions / standard deduction): https://www.incometaxindia.gov.in/documents/20117/43006/Income-tax-Act-2025_2026_2026-08-25_10-41-45_a1d3cd_en.pdf
- EPF Scheme 2026: https://pdunass.epfo.gov.in/wp-content/uploads/pdunass-documents/research/e-resources/labour-codes/schemes-2026/epf-scheme-2026.pdf
- The EPFO wage ceiling for mandatory coverage increased from ₹15,000 to ₹25,000 per month effective 17 September 2026. The Employees’ Pension Scheme 2026 calculates employer pension contributions at 8.33% of wages up to the wage ceiling notified by the Central Government. The calculator uses ₹25,000 as a simplified current statutory-cap assumption; existing-member / establishment-specific treatment can differ. Sources: Ministry of Labour & Employment / PIB release https://www.pib.gov.in/PressReleasePage.aspx?PRID=2310973 and Gazette of India, Employees’ Pension Scheme 2026 https://egazette.gov.in/WriteReadData/2026/273951.pdf
- India Code, Payment of Gratuity Act: https://www.indiacode.nic.in/bitstream/123456789/1703/1/A1972-39.pdf

The model intentionally does not claim that all states have the same professional tax, all employers calculate PF on the same basis, or that CTC converts to cash in one universal way.

## References

1. Fliar Research, *India Salary Data 2026: 49k Job Postings* (sample release), CC BY-NC 4.0.
2. Uzaib Saiyad et al., *India Tech Career Intelligence [1M]*, Hugging Face dataset card, MIT.
3. S. Khandelwal, *Indian Tech Job Market Analysis*, GitHub repository.
4. Ministry of Statistics and Programme Implementation, *Periodic Labour Force Survey (PLFS), Calendar Year 2025*, Government of India.
5. Income Tax Department, Government of India, Budget 2026 FAQs and Income-tax Act 2025.
6. Employees' Provident Fund Organisation, EPF Scheme 2026.
7. India Code, Payment of Gratuity Act 1972.
