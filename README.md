<h1 align="center">
  E-Commerce Sales Analytics Dashboard
</h1>

<p align="center">
  <img
    src="assets/images/power_BI_preview_1.png"
    alt="Egyptian E-commerce Product Intelligence Collector - Project Cover"
    width="700"
  />

  <img
    src="assets/images/power_BI_preview_2.png"
    alt="Egyptian E-commerce Product Intelligence Collector - Project Cover"
    width="700"
  />
</p>

A portfolio-ready analytics workflow for exploring e-commerce performance with **Python**, **Pandas**, **SQL**, and **Power BI**. It transforms transaction-level sales data into clean reporting tables for revenue trends, product performance, customer segmentation, and geographic analysis.

## What it answers

- How are revenue, profit, order volume, and average order value changing by month?
- Which products and categories generate the most revenue, profit, and units sold?
- Which customers are champions, loyal, at-risk, or potential customers?
- Which countries contribute the most sales, profit, orders, and customers?

## Technology

- Python 3.10+
- Pandas and NumPy
- SQLite-compatible SQL
- Power BI Desktop

## Current implementation status

| Capability | Status |
| --- | --- |
| Deterministic sample order data | Available through `generate_sample_data.py` |
| Pandas transformation and KPI tables | Available through `analyze_sales.py`; validates input data |
| Customer segmentation | Available; uses consistent RFM-style quartile scoring |
| SQLite schema, loading, and reporting views | Available; refreshed automatically by `analyze_sales.py` |
| Automated tests | Available through `pytest` |
| Power BI report assets | Available in `powerbi/`; create the local `.pbix` in Power BI Desktop |
| External dataset column mapping | Planned; see the backlog |

## Project structure

```text
data/
  raw/                 # Input orders.csv; ignored by Git
  processed/           # Generated reporting CSV files; ignored by Git
_docs/
  data_dictionary.md   # Raw and processed data contract
  backlog.md           # Prioritised implementation tasks
  plan.md              # Phased delivery plan
sql/
  schema.sql           # fact_sales table and indexes
  reporting_views.sql  # KPI, product, geography, and RFM views
powerbi/
  README.md            # Power BI import and refresh instructions
  model.md             # Tables, relationships, and formatting
  measures.dax         # Reusable report measures
  report.md            # Page and visual specification
  theme.json           # Report theme
src/
  generate_sample_data.py  # Creates reproducible sample data
  analyze_sales.py         # Cleans data and creates reporting tables
  run_pipeline.py         # Runs generation, analysis, and tests
tests/
  test_pipeline.py        # Pipeline regression tests
.env.example            # Local configuration template
requirements.txt        # Python dependencies
```

## Quick start

Create and activate a virtual environment, install the dependencies, then create and analyse the sample dataset.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/run_pipeline.py
```

The sample generator is deterministic (`seed=42`) and produces 5,000 order lines across 12 products and six countries for 2024–2025.

## Use your own dataset

Save your source file as `data/raw/orders.csv`, then run:

```powershell
python src/analyze_sales.py
```

The analysis expects these columns. Rename source columns before running the script, or add a mapping step as described in the backlog.

| Column | Description |
| --- | --- |
| `order_id` | Order identifier; used to count distinct orders |
| `order_date` | Order date in a Pandas-readable format |
| `customer_id`, `customer_name` | Customer identifiers and labels |
| `country` | Customer or order country |
| `product_id`, `product_name`, `category` | Product dimensions |
| `quantity`, `unit_price`, `discount` | Line-item measures |
| `revenue`, `profit` | Line-level financial measures |

Rows with missing or invalid required values are rejected with a clear error instead of being silently removed. Numeric measure columns are coerced to numbers during validation.

## Generated reporting tables

Running `analyze_sales.py` writes the following files to `data/processed/`.

| File | Grain and purpose |
| --- | --- |
| `fact_sales.csv` | One cleaned order line; includes `year_month` |
| `date_dimension.csv` | Continuous calendar table for Power BI filtering and time intelligence |
| `monthly_kpis.csv` | Month-level revenue, profit, distinct orders, quantity, average order value, and MoM revenue growth |
| `product_performance.csv` | Product/category revenue, profit, quantity, and distinct orders |
| `customer_segments.csv` | Customer-level RFM metrics and segment |
| `geographic_performance.csv` | Country-level revenue, profit, orders, and customers |

Customer segments are calculated from quartile-ranked recency, frequency, and monetary metrics, then labelled `At Risk`, `Potential`, `Loyal Customers`, or `Champions`. Each customer ID is validated to have one customer name.

With the bundled sample data, the pipeline currently produces 5,000 fact rows, 24 monthly KPI rows, 12 product rows, six country rows, and 799 customer-segment rows.

The pipeline validates required columns, dates, numeric measures, discount ranges, duplicate rows, and one-to-one customer ID/name mappings before writing outputs. It also refreshes `ecommerce.db` from the cleaned fact table on every run.

## SQL reporting

`sql/schema.sql` creates a SQLite-compatible `fact_sales` table and indexes for date, customer, and product. `sql/reporting_views.sql` defines these reusable views:

- `vw_monthly_kpis`
- `vw_top_products`
- `vw_geographic_performance`
- `vw_customer_rfm`

The analysis script creates or refreshes the database automatically:

```powershell
python src/analyze_sales.py
```

The SQL files remain available for inspecting or manually recreating the reporting layer. The database contains the loaded `fact_sales` table and all reporting views after the analysis command completes.

## Build the Power BI report

The complete Power BI source package is in [`powerbi/`](powerbi/). It includes the model relationships, DAX measures, theme, and page specification. The local `.pbix` report itself remains an authored Power BI Desktop deliverable.

1. In Power BI Desktop, select **Get data -> Text/CSV** and load the files from `data/processed/`.
2. Use `fact_sales` for line-level detail and the aggregated files for focused visuals.
3. Format `order_date` as a date and financial fields as currency.
4. Add the measures in [`powerbi/measures.dax`](powerbi/measures.dax).

```DAX
Revenue = SUM(fact_sales[revenue])
Profit = SUM(fact_sales[profit])
Orders = DISTINCTCOUNT(fact_sales[order_id])
Average Order Value = DIVIDE([Revenue], [Orders])
Profit Margin = DIVIDE([Profit], [Revenue])
```

Suggested report pages:

- **Executive overview:** KPI cards, monthly revenue trend, category revenue, and country map.
- **Product performance:** top-product ranking, category breakdown, and quantity-versus-profit scatter chart.
- **Customer segments:** segment counts, segment revenue, and top customers.
- **Geographic analysis:** country ranking, sales distribution, and profit comparison.

## Configuration and version control

Copy `.env.example` to `.env` for local values. The Python scripts read input, output, and database paths from `.env`. `.env`, raw data, processed outputs, databases, Power BI binaries, local environments, and development-tool caches are excluded through `.gitignore`.

`requirements.txt` contains the runtime packages plus the configured test runner. Copy `.env.example` to `.env` to override the raw input, output, or SQLite database paths.

## Project documentation

- [Data dictionary](_docs/data_dictionary.md): raw and processed column definitions and RFM rules.
- [Backlog](_docs/backlog.md): prioritised tasks for data quality, the pipeline, testing, and dashboard delivery.
- [Plan](_docs/plan.md): phased implementation plan from validation through project delivery.
