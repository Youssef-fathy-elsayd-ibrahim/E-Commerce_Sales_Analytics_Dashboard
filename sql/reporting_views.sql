CREATE VIEW vw_monthly_kpis AS
WITH monthly AS (
    SELECT year_month,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit,
       COUNT(DISTINCT order_id) AS orders,
       SUM(quantity) AS quantity,
       ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value
    FROM fact_sales GROUP BY year_month
)
SELECT *, ROUND((revenue - LAG(revenue) OVER (ORDER BY year_month)) / NULLIF(LAG(revenue) OVER (ORDER BY year_month), 0) * 100, 2) AS mom_revenue_growth_pct
FROM monthly;

CREATE VIEW vw_top_products AS
SELECT product_id, product_name, category, ROUND(SUM(revenue), 2) AS revenue,
       ROUND(SUM(profit), 2) AS profit, SUM(quantity) AS quantity_sold,
       RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank
FROM fact_sales GROUP BY 1, 2, 3;

CREATE VIEW vw_geographic_performance AS
SELECT country, ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit,
       COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS customers
FROM fact_sales GROUP BY country;

CREATE VIEW vw_customer_rfm AS
WITH customer_metrics AS (
    SELECT customer_id, customer_name,
           CAST(julianday((SELECT MAX(order_date) FROM fact_sales)) + 1 - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
           COUNT(DISTINCT order_id) AS frequency, ROUND(SUM(revenue), 2) AS monetary_value
    FROM fact_sales GROUP BY customer_id, customer_name
), scored AS (
    SELECT *,
           5 - NTILE(4) OVER (ORDER BY recency_days) AS recency_score,
           NTILE(4) OVER (ORDER BY frequency) AS frequency_score,
           NTILE(4) OVER (ORDER BY monetary_value) AS monetary_score
    FROM customer_metrics
), totals AS (
    SELECT *, recency_score + frequency_score + monetary_score AS rfm_score
    FROM scored
)
SELECT *, CASE WHEN rfm_score >= 10 THEN 'Champions'
               WHEN rfm_score >= 8 THEN 'Loyal Customers'
               WHEN rfm_score >= 6 THEN 'Potential'
               ELSE 'At Risk' END AS segment
FROM totals;
