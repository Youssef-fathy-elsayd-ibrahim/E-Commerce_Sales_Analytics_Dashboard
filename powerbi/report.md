# Report Pages

## 1. Executive Overview

Purpose: give a decision-maker the current business position at a glance.

- Four KPI cards: `Revenue`, `Profit`, `Orders`, and `Profit Margin`.
- Line and clustered column chart: `fact_sales[order_date]` by month with `Revenue` and `Profit`.
- Bar chart: `fact_sales[category]` by `Revenue`.
- Filled map or bar chart: `fact_sales[country]` by `Revenue`.
- Slicers: `date_dimension[date]`, `fact_sales[country]`, `fact_sales[category]`, and `customer_segments[segment]`.

## 2. Product Performance

- Sorted bar chart: `product_performance[product_name]` by `Revenue`.
- Scatter chart: `Revenue` on X, `Profit` on Y, `Units Sold` as size, and product name as details.
- Matrix: category, product, revenue, profit, profit margin, and orders.
- Cards: top product revenue and product count.

## 3. Customer Segments

- Donut chart: `customer_segments[segment]` by customer count.
- Bar chart: segment by monetary value.
- Table: customer name, recency days, frequency, monetary value, and segment.
- Cards: `Customers`, `Revenue per Customer`, and `At Risk Customers`.
- Slicer: `customer_segments[segment]`.

## 4. Geographic Analysis

- Filled map or shape map: country by revenue.
- Ranked bar chart: country by profit.
- Table: country, revenue, profit, orders, customers, and profit margin.
- Scatter chart: customers on X, revenue on Y, and profit as size.

## Interaction rules

- Add a page-level date slicer to pages 1, 2, and 4.
- Use Edit interactions so KPI cards respond to slicers and charts cross-filter each other.
- Keep the monthly KPI trend disconnected from fact-level slicers unless a separate date relationship is added.
- Add descriptive tooltips to charts showing revenue, profit, margin, orders, and customers.