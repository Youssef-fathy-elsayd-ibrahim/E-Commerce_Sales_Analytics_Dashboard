# Power BI Model

## Tables

Use `fact_sales` as the detailed table and the other four CSVs as purpose-built aggregate tables for lightweight visuals.

| Table | Use |
| --- | --- |
| `fact_sales` | Transaction-level measures, dates, products, customers, and countries |
| `date_dimension` | Continuous calendar for filtering and time intelligence |
| `monthly_kpis` | Monthly trend and month-over-month growth |
| `product_performance` | Product ranking visuals |
| `customer_segments` | RFM segment visuals and customer ranking |
| `geographic_performance` | Country comparison visuals |

## Relationships

Create these single-direction, one-to-many relationships, with the lookup table filtering `fact_sales`:

- `date_dimension[date]` (one) -> `fact_sales[order_date]` (many)
- `product_performance[product_id]` (one) -> `fact_sales[product_id]` (many)
- `geographic_performance[country]` (one) -> `fact_sales[country]` (many)
- `customer_segments[customer_id]` (one) -> `fact_sales[customer_id]` (many)

Keep `monthly_kpis` disconnected. It is a pre-aggregated trend table and should be used only for its dedicated trend visual. Use `fact_sales` measures for KPI cards and slicer-driven analysis. Mark `date_dimension` as the model's date table using `date_dimension[date]`.

## Formatting

- Revenue, profit, and average order value: currency with two decimals.
- Profit margin and growth: percentage with one decimal.
- Quantity and orders: whole numbers.
- `order_date`: Date, not Date/Time.
- Sort `monthly_kpis[year_month]` by its text value because it uses ISO `YYYY-MM` ordering.