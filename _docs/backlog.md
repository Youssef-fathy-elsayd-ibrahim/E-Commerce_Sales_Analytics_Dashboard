# Project Backlog

## Task 1: Improve Data Quality

- [x] Validate required input columns before starting the analysis.
- [x] Detect duplicate order lines and invalid quantity values.
- [x] Validate revenue, profit, and discount values against expected ranges.
- [x] Enforce one customer name for each customer ID.

## Task 2: Improve the Data Pipeline

- [ ] Add column mappings for Kaggle Superstore datasets.
- [ ] Add column mappings for Online Retail datasets.
- [x] Read input and output paths from the `.env` file.
- [x] Load the processed fact table into SQLite automatically.

## Task 3: Add Testing and Documentation

- [x] Add a data dictionary for raw and processed columns.
- [x] Add tests for data cleaning and validation rules.
- [x] Add tests for monthly KPI calculations.
- [x] Add tests to ensure RFM output has one row per customer ID.

## Task 4: Build the Power BI Dashboard

- [ ] Create the executive overview page in the local `.pbix` report.
- [ ] Create product and category performance visuals in the local `.pbix` report.
- [ ] Create customer segmentation and top-customer visuals in the local `.pbix` report.
- [ ] Create geographic sales and profitability visuals in the local `.pbix` report.

## Later Log Updates and Enhancements

- [x] Add a date dimension and time-intelligence measures.
- [ ] Add cohort retention and repeat-purchase analysis.
- [ ] Add revenue forecasting and anomaly detection.
- [ ] Add GitHub Actions for linting and automated tests.
