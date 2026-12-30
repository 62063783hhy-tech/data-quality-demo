# Customer support ticket data quality audit

A small reproducible Python portfolio demonstration using **entirely synthetic data**, prepared with AI assistance for review and practice. It is not a real client engagement, not an assessment of a real business, and contains no personal or confidential research data.

## Objective

Build a reproducible pipeline that checks and standardises a fictional support ticket dataset before calculating descriptive service metrics. The dataset contains deliberately introduced duplicate records, category/priority formatting issues, missing values and invalid resolution times.

## How to run

Use Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python analysis.py
```

The script regenerates the synthetic CSV with a fixed random seed (42) and writes the results to `outputs/`.

## Cleaning logic

1. Remove exact duplicate rows.
2. Standardise text categories and priority labels; parse dates and numeric values.
3. Quarantine records with missing or invalid essential fields, negative resolution times or conflicting ticket IDs. Preserve each rejected record and its reason rather than guessing an imputed value.
4. Verify row-count reconciliation, unique ticket IDs, nonnegative resolution times and complete required fields.
5. Summarise valid records by category and visualise median resolution times.

## Results

| Audit stage | Rows |
|:--|--:|
| Raw input | 123 |
| Exact duplicates removed | 3 |
| Unique records quarantined | 5 |
| Valid records retained | 115 |

The counts reconcile: 123 = 3 + 5 + 115. No missing or invalid values were silently replaced with zero.

![Median resolution time by category](outputs/resolution_by_category.png)

In this synthetic dataset, technical tickets have the longest median resolution time (13.6 hours), while account tickets have the shortest (4.5 hours). These differences are built into the simulation; they illustrate an analysis workflow, not evidence about any company or population.

## Files

- `analysis.py`: data generation, cleaning, quality checks, summary and chart
- `data/raw_tickets.csv`: synthetic raw dataset
- `outputs/clean_tickets.csv`: validated records
- `outputs/quarantined_tickets.csv`: excluded records with reasons
- `outputs/quality_audit.csv`: counts at each step
- `outputs/category_summary.csv`: summary by ticket category
- `outputs/resolution_by_category.png` and `.svg`: chart
- `outputs/summary.json`: machine-readable audit summary

## Limitations

The audit rules are illustrative; real projects should agree on a data dictionary and acceptable treatment of missing values before cleaning. No causal or predictive claims are made.
