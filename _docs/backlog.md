# Project Backlog

## Task 1: Improve Data Quality

- [ ] Validate required input columns before starting the analysis.
- [ ] Detect duplicate order lines and invalid quantity values.
- [ ] Validate revenue, profit, and discount values against expected ranges.
- [ ] Enforce one customer name for each customer ID.

## Task 2: Improve the Data Pipeline

- [ ] Add column mappings for Kaggle Superstore datasets.
- [ ] Add column mappings for Online Retail datasets.
- [ ] Read input and output paths from the `.env` file.
- [ ] Load the processed fact table into SQLite automatically.

## Task 3: Add Testing and Documentation

- [ ] Add a data dictionary for raw and processed columns.
- [ ] Add tests for data cleaning and validation rules.
- [ ] Add tests for monthly KPI calculations.
- [ ] Add tests to ensure RFM output has one row per customer ID.

## Task 4: Build the Power BI Dashboard

- [ ] Create the executive overview page with KPI cards and revenue trends.
- [ ] Create product and category performance visuals.
- [ ] Create customer segmentation and top-customer visuals.
- [ ] Create geographic sales and profitability visuals.

## Later Log Updates and Enhancements

- [ ] Add a date dimension and time-intelligence measures.
- [ ] Add cohort retention and repeat-purchase analysis.
- [ ] Add revenue forecasting and anomaly detection.
- [ ] Add GitHub Actions for linting and automated tests.
