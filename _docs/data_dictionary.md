# Data Dictionary

## Raw: `data/raw/orders.csv`

| Column | Type | Description | Validation |
| --- | --- | --- | --- |
| `order_id` | Text | Order identifier; may contain multiple order-line rows | Required, non-null |
| `order_date` | Date | Transaction date | Required, readable date |
| `customer_id` | Text | Stable customer identifier | Required, non-null |
| `customer_name` | Text | Customer display name | Required; exactly one name per ID |
| `country` | Text | Customer or order country | Required, non-null |
| `product_id` | Text | Stable product identifier | Required, non-null |
| `product_name` | Text | Product display name | Required, non-null |
| `category` | Text | Product category | Required, non-null |
| `quantity` | Integer | Units on the order line | Required, whole number above zero |
| `unit_price` | Decimal | Price before discount | Required, zero or greater |
| `discount` | Decimal | Discount rate from 0 to 1 | Required, in range |
| `revenue` | Decimal | Line revenue after discount | Required, zero or greater |
| `profit` | Decimal | Line profit | Required |

## Processed: `data/processed/fact_sales.csv`

Uses the raw columns plus `year_month` in `YYYY-MM` format.

## Aggregate tables

| File | Grain |
| --- | --- |
| `monthly_kpis.csv` | One row per year-month |
| `product_performance.csv` | One row per product and category |
| `customer_segments.csv` | One row per customer ID |
| `geographic_performance.csv` | One row per country |
| `date_dimension.csv` | One row per calendar date |

## RFM segmentation

- Recency: days since the customer's latest order, relative to one day after the latest order in the dataset.
- Frequency: count of distinct order IDs.
- Monetary: sum of revenue.
- Each metric is rank-scored into four quartiles, combining scores from 3 to 12.
- 10-12: Champions
- 8-9: Loyal Customers
- 6-7: Potential
- 3-5: At Risk
