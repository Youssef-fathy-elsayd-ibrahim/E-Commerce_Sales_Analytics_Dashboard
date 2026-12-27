"""Validate orders and produce dashboard-ready analytical tables."""

import os
import sqlite3
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "orders.csv"
OUT_DIR = ROOT / "data" / "processed"
DB_PATH = ROOT / "ecommerce.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"
VIEWS_PATH = ROOT / "sql" / "reporting_views.sql"
REQUIRED_COLUMNS = {"order_id", "order_date", "customer_id", "customer_name", "country", "product_id", "product_name", "category", "quantity", "unit_price", "discount", "revenue", "profit"}
NUMERIC_COLUMNS = ["quantity", "unit_price", "discount", "revenue", "profit"]
OUTPUT_COLUMNS = ["order_id", "order_date", "customer_id", "customer_name", "country", "product_id", "product_name", "category", "quantity", "unit_price", "discount", "revenue", "profit", "year_month"]


def load_orders(raw_path: Path = RAW_PATH) -> pd.DataFrame:
    if not raw_path.exists():
        raise FileNotFoundError(f"Add an input file at {raw_path} or run generate_sample_data.py.")
    orders = pd.read_csv(raw_path)
    missing = REQUIRED_COLUMNS.difference(orders.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
    for column in ["quantity", "unit_price", "discount", "revenue", "profit"]:
        orders[column] = pd.to_numeric(orders[column], errors="coerce")
    required_values = ["order_id", "order_date", "customer_id", "customer_name", "country", "product_id", "product_name", "category", *NUMERIC_COLUMNS]
    invalid_rows = orders[required_values].isna().any(axis=1)
    if invalid_rows.any():
        raise ValueError(f"Input contains {int(invalid_rows.sum())} rows with missing or invalid required values.")
    duplicate_rows = orders.duplicated(keep=False).sum()
    if duplicate_rows:
        raise ValueError(f"Input contains {int(duplicate_rows)} duplicate order-line rows.")
    if ((orders["quantity"] % 1) != 0).any():
        raise ValueError("Quantity must be a whole number.")
    if (orders["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")
    if (orders["unit_price"] < 0).any() or (orders["revenue"] < 0).any():
        raise ValueError("Unit price and revenue must not be negative.")
    if ((orders["discount"] < 0) | (orders["discount"] > 1)).any():
        raise ValueError("Discount must be between 0 and 1.")
    names_per_customer = orders.groupby("customer_id")["customer_name"].nunique()
    if (names_per_customer > 1).any():
        raise ValueError("Each customer_id must map to exactly one customer_name.")
    return orders


def _quartile_score(values: pd.Series, ascending: bool) -> pd.Series:
    ranks = values.rank(method="first", ascending=ascending, pct=True)
    return pd.cut(ranks, bins=[0, 0.25, 0.5, 0.75, 1], labels=[1, 2, 3, 4], include_lowest=True).astype(int)


def customer_segments(orders: pd.DataFrame) -> pd.DataFrame:
    snapshot = orders.order_date.max() + pd.Timedelta(days=1)
    rfm = orders.groupby("customer_id", as_index=False).agg(
        customer_name=("customer_name", "first"),
        recency_days=("order_date", lambda values: (snapshot - values.max()).days),
        frequency=("order_id", "nunique"), monetary_value=("revenue", "sum"),
    )
    rfm["recency_score"] = _quartile_score(rfm.recency_days, ascending=False)
    rfm["frequency_score"] = _quartile_score(rfm.frequency, ascending=True)
    rfm["monetary_score"] = _quartile_score(rfm.monetary_value, ascending=True)
    score = rfm[["recency_score", "frequency_score", "monetary_score"]].sum(axis=1)
    rfm["segment"] = pd.cut(score, bins=[0, 5, 7, 9, 12], labels=["At Risk", "Potential", "Loyal Customers", "Champions"])
    rfm = rfm.drop(columns=["recency_score", "frequency_score", "monetary_score"])
    rfm["monetary_value"] = rfm["monetary_value"].round(2)
    return rfm.sort_values("monetary_value", ascending=False)


def build_reporting_tables(fact: pd.DataFrame) -> dict[str, pd.DataFrame]:
    fact = fact.copy()
    fact["order_date"] = pd.to_datetime(fact["order_date"], errors="raise")
    fact["year_month"] = fact.order_date.dt.to_period("M").astype(str)
    dates = pd.date_range(fact.order_date.min().normalize(), fact.order_date.max().normalize(), freq="D")
    date_dimension = pd.DataFrame({"date": dates})
    date_dimension["year"] = date_dimension.date.dt.year
    date_dimension["quarter"] = "Q" + date_dimension.date.dt.quarter.astype(str)
    date_dimension["month_number"] = date_dimension.date.dt.month
    date_dimension["month_name"] = date_dimension.date.dt.month_name()
    date_dimension["year_month"] = date_dimension.date.dt.to_period("M").astype(str)
    monthly = fact.groupby("year_month", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"), quantity=("quantity", "sum"))
    monthly["average_order_value"] = (monthly.revenue / monthly.orders).round(2)
    monthly["mom_revenue_growth_pct"] = monthly.revenue.pct_change().mul(100).round(2)
    products = fact.groupby(["product_id", "product_name", "category"], as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), quantity=("quantity", "sum"), orders=("order_id", "nunique")).sort_values("revenue", ascending=False)
    geography = fact.groupby("country", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"), customers=("customer_id", "nunique")).sort_values("revenue", ascending=False)
    for table in [monthly, products, geography]:
        table[["revenue", "profit"]] = table[["revenue", "profit"]].round(2)
    return {
        "fact_sales": fact[OUTPUT_COLUMNS],
        "date_dimension": date_dimension,
        "monthly_kpis": monthly,
        "product_performance": products,
        "customer_segments": customer_segments(fact),
        "geographic_performance": geography,
    }


def write_reporting_tables(tables: dict[str, pd.DataFrame], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(out_dir / f"{name}.csv", index=False)


def load_sqlite(fact: pd.DataFrame, db_path: Path = DB_PATH) -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    views = VIEWS_PATH.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as connection:
        connection.executescript("""
            DROP VIEW IF EXISTS vw_monthly_kpis;
            DROP VIEW IF EXISTS vw_top_products;
            DROP VIEW IF EXISTS vw_geographic_performance;
            DROP VIEW IF EXISTS vw_customer_rfm;
            DROP TABLE IF EXISTS fact_sales;
        """)
        connection.executescript(schema)
        fact.to_sql("fact_sales", connection, if_exists="append", index=False)
        connection.executescript(views)


def _configured_path(value: str | None, default: Path) -> Path:
    if not value:
        return default
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def main() -> None:
    load_dotenv(ROOT / ".env")
    raw_path = _configured_path(os.getenv("RAW_DATA_PATH"), RAW_PATH)
    out_dir = _configured_path(os.getenv("OUTPUT_DATA_PATH"), OUT_DIR)
    db_path = _configured_path(os.getenv("DATABASE_PATH"), DB_PATH)
    fact = load_orders(raw_path)
    tables = build_reporting_tables(fact)
    write_reporting_tables(tables, out_dir)
    load_sqlite(tables["fact_sales"], db_path)
    print(f"Created dashboard tables in {out_dir.relative_to(ROOT)} and refreshed {db_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
