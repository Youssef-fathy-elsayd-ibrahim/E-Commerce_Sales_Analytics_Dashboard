CREATE VIEW IF NOT EXISTS vw_monthly_kpis AS
SELECT strftime('%Y-%m', order_date) AS year_month,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value
FROM fact_sales GROUP BY 1;

CREATE VIEW IF NOT EXISTS vw_top_products AS
SELECT product_id, product_name, category, ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit, SUM(quantity) AS quantity_sold,
       RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank
FROM fact_sales GROUP BY 1, 2, 3;

CREATE VIEW IF NOT EXISTS vw_geographic_performance AS
SELECT country, ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit,
       COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS customers
FROM fact_sales GROUP BY country;

CREATE VIEW IF NOT EXISTS vw_customer_rfm AS
WITH customer_metrics AS (
    SELECT customer_id, customer_name,
           CAST(julianday((SELECT MAX(order_date) FROM fact_sales)) - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
           COUNT(DISTINCT order_id) AS frequency, ROUND(SUM(revenue), 2) AS monetary_value
    FROM fact_sales GROUP BY customer_id, customer_name
)
SELECT *, CASE WHEN frequency >= 5 AND monetary_value >= 1000 THEN 'Champions'
               WHEN frequency >= 3 THEN 'Loyal Customers'
               WHEN recency_days <= 90 THEN 'Potential' ELSE 'At Risk' END AS segment
FROM customer_metrics;
