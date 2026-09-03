# E-Commerce Sales Analytics Dashboard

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
| Pandas transformation and KPI tables | Available through `analyze_sales.py` |
| Customer segmentation | Available; uses RFM-style quartile scoring |
| SQLite schema and reporting views | Available in `sql/` |
| Power BI report/template | Not included yet; use the build guidance below |
| External dataset column mapping and data-quality tests | Planned; see the backlog |

## Project structure

```text
data/
  raw/                 # Input orders.csv; ignored by Git
  processed/           # Generated reporting CSV files; ignored by Git
_docs/
  backlog.md           # Prioritised implementation tasks
  plan.md              # Phased delivery plan
sql/
  schema.sql           # fact_sales table and indexes
  reporting_views.sql  # KPI, product, geography, and RFM views
src/
  generate_sample_data.py  # Creates reproducible sample data
  analyze_sales.py         # Cleans data and creates reporting tables
.env.example            # Local configuration template
requirements.txt        # Python dependencies
```

## Quick start

Create and activate a virtual environment, install the dependencies, then create and analyse the sample dataset.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/generate_sample_data.py
python src/analyze_sales.py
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

Rows without an order ID, date, customer ID, product ID, revenue, profit, or quantity are removed. Numeric measure columns are coerced to numbers before processing.

## Generated reporting tables

Running `analyze_sales.py` writes the following files to `data/processed/`.

| File | Grain and purpose |
| --- | --- |
| `fact_sales.csv` | One cleaned order line; includes `year_month` |
| `monthly_kpis.csv` | Month-level revenue, profit, distinct orders, quantity, average order value, and MoM revenue growth |
| `product_performance.csv` | Product/category revenue, profit, quantity, and distinct orders |
| `customer_segments.csv` | Customer-level RFM metrics and segment |
| `geographic_performance.csv` | Country-level revenue, profit, orders, and customers |

Customer segments are calculated from quartile-ranked recency, frequency, and monetary metrics, then labelled `At Risk`, `Potential`, `Loyal Customers`, or `Champions`. The current implementation groups RFM calculations by both `customer_id` and `customer_name`; production data should enforce a single name per customer ID. This is a prioritised backlog item.

With the bundled sample data, the pipeline currently produces 5,000 fact rows, 24 monthly KPI rows, 12 product rows, six country rows, and 4,979 customer-segment rows.

## SQL reporting

`sql/schema.sql` creates a SQLite-compatible `fact_sales` table and indexes for date, customer, and product. `sql/reporting_views.sql` defines these reusable views:

- `vw_monthly_kpis`
- `vw_top_products`
- `vw_geographic_performance`
- `vw_customer_rfm`

Example setup:

```powershell
sqlite3 ecommerce.db ".read sql/schema.sql"
sqlite3 ecommerce.db ".read sql/reporting_views.sql"
```

Load `data/processed/fact_sales.csv` into `fact_sales` before querying the views. The scripts define the reporting layer only; automated database loading is tracked in the [project backlog](_docs/backlog.md).

## Build the Power BI report

1. In Power BI Desktop, select **Get data -> Text/CSV** and load the files from `data/processed/`.
2. Use `fact_sales` for line-level detail and the aggregated files for focused visuals.
3. Format `order_date` as a date and financial fields as currency.
4. Add measures such as:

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

Copy `.env.example` to `.env` for local values. The current Python scripts use fixed project-relative paths; reading `.env` is planned but is not implemented yet. `.env`, raw data, processed outputs, databases, Power BI binaries, local environments, and development-tool caches are excluded through `.gitignore`.

`requirements.txt` intentionally contains only the two runtime packages used by the current scripts: Pandas and NumPy. Add developer-only tools such as test runners and linters only when their configuration and automation are added.

## Project documentation

- [Backlog](_docs/backlog.md): prioritised tasks for data quality, the pipeline, testing, and dashboard delivery.
- [Plan](_docs/plan.md): phased implementation plan from validation through project delivery.
