"""Clean orders and produce dashboard-ready analytical tables with Pandas."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "orders.csv"
OUT_DIR = ROOT / "data" / "processed"
REQUIRED_COLUMNS = {"order_id", "order_date", "customer_id", "customer_name", "country", "product_id", "product_name", "category", "quantity", "unit_price", "discount", "revenue", "profit"}


def load_orders() -> pd.DataFrame:
    if not RAW_PATH.exists():
        raise FileNotFoundError("Run generate_sample_data.py or add data/raw/orders.csv.")
    orders = pd.read_csv(RAW_PATH, parse_dates=["order_date"])
    missing = REQUIRED_COLUMNS.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    for column in ["quantity", "unit_price", "discount", "revenue", "profit"]:
        orders[column] = pd.to_numeric(orders[column], errors="coerce")
    return orders.dropna(subset=["order_id", "order_date", "customer_id", "product_id", "revenue", "profit", "quantity"]).copy()


def customer_segments(orders: pd.DataFrame) -> pd.DataFrame:
    snapshot = orders.order_date.max() + pd.Timedelta(days=1)
    rfm = orders.groupby(["customer_id", "customer_name"], as_index=False).agg(
        recency_days=("order_date", lambda values: (snapshot - values.max()).days),
        frequency=("order_id", "nunique"), monetary_value=("revenue", "sum"),
    )
    score = pd.qcut(rfm.recency_days.rank(method="first", ascending=False), 4, labels=False) + pd.qcut(rfm.frequency.rank(method="first"), 4, labels=False) + pd.qcut(rfm.monetary_value.rank(method="first"), 4, labels=False)
    rfm["segment"] = pd.cut(score, bins=[-1, 2, 4, 6, 9], labels=["At Risk", "Potential", "Loyal Customers", "Champions"])
    return rfm.sort_values("monetary_value", ascending=False)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fact = load_orders()
    fact["year_month"] = fact.order_date.dt.to_period("M").astype(str)
    monthly = fact.groupby("year_month", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"), quantity=("quantity", "sum"))
    monthly["average_order_value"] = monthly.revenue / monthly.orders
    monthly["mom_revenue_growth_pct"] = monthly.revenue.pct_change().mul(100)
    products = fact.groupby(["product_id", "product_name", "category"], as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), quantity=("quantity", "sum"), orders=("order_id", "nunique")).sort_values("revenue", ascending=False)
    geography = fact.groupby("country", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"), customers=("customer_id", "nunique")).sort_values("revenue", ascending=False)
    fact.to_csv(OUT_DIR / "fact_sales.csv", index=False)
    monthly.to_csv(OUT_DIR / "monthly_kpis.csv", index=False)
    products.to_csv(OUT_DIR / "product_performance.csv", index=False)
    customer_segments(fact).to_csv(OUT_DIR / "customer_segments.csv", index=False)
    geography.to_csv(OUT_DIR / "geographic_performance.csv", index=False)
    print(f"Created dashboard tables in {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
