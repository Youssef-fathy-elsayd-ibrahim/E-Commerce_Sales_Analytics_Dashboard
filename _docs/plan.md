# Project Plan

## Phase 1: Validate and Standardise Data

1. Define the raw and processed data dictionary. This is maintained in `_docs/data_dictionary.md`.
2. Add input validation for required columns, data types, duplicate rows, and invalid values.
3. Standardise customer identity so each `customer_id` maps to one customer name.
4. Add mappings for Kaggle Superstore and Online Retail source files.

**Deliverable:** A validated, documented input dataset that can be processed consistently.

## Phase 2: Strengthen the Data Pipeline

1. Read local paths and source settings from `.env`.
2. Keep the Pandas transformation outputs in `data/processed/`.
3. Load `fact_sales.csv` into SQLite automatically.
4. Run and verify the SQL reporting views against the loaded data.

**Deliverable:** A repeatable source-to-SQL reporting workflow.

## Phase 3: Test the Analytics Layer

1. Test cleaning and validation rules.
2. Test monthly revenue, order, and growth calculations.
3. Test product and geographic aggregations.
4. Test RFM segmentation produces one row per customer ID.

**Deliverable:** Automated checks for the core analytical outputs.

## Phase 4: Build the Power BI Dashboard

1. Create an executive overview with KPI cards, monthly trends, and country performance.
2. Create product and category performance visuals.
3. Create customer-segment and top-customer visuals.
4. Create a geographic sales and profitability page.

**Deliverable:** A Power BI dashboard supported by the generated reporting tables.

## Phase 5: Deliver and Enhance

1. Add a Power BI template and dashboard screenshots.
2. Document business findings and recommended actions.
3. Add GitHub Actions for automated tests and linting.
4. Add future analyses such as cohort retention, forecasting, and anomaly detection.

**Deliverable:** A portfolio-ready project with clear business insights and repeatable quality checks.
