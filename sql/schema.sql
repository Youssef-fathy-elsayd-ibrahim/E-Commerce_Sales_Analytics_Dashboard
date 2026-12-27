CREATE TABLE IF NOT EXISTS fact_sales (
    order_id TEXT NOT NULL,
    order_date DATE NOT NULL,
    customer_id TEXT NOT NULL,
    customer_name TEXT,
    country TEXT,
    product_id TEXT NOT NULL,
    product_name TEXT,
    category TEXT,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC NOT NULL,
    discount NUMERIC DEFAULT 0,
    revenue NUMERIC NOT NULL,
    profit NUMERIC NOT NULL,
    year_month TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(order_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON fact_sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON fact_sales(product_id);
