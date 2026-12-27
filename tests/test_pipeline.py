import sqlite3

import pandas as pd
import pytest

from src.analyze_sales import build_reporting_tables, load_orders, load_sqlite


def _orders() -> pd.DataFrame:
    return pd.DataFrame([
        {"order_id": "O1", "order_date": "2025-01-15", "customer_id": "C1", "customer_name": "Customer 1", "country": "US", "product_id": "P1", "product_name": "Product 1", "category": "Technology", "quantity": 2, "unit_price": 10, "discount": 0, "revenue": 20, "profit": 5},
        {"order_id": "O2", "order_date": "2025-01-31", "customer_id": "C1", "customer_name": "Customer 1", "country": "US", "product_id": "P1", "product_name": "Product 1", "category": "Technology", "quantity": 1, "unit_price": 10, "discount": 0, "revenue": 10, "profit": 3},
        {"order_id": "O3", "order_date": "2025-02-15", "customer_id": "C2", "customer_name": "Customer 2", "country": "GB", "product_id": "P2", "product_name": "Product 2", "category": "Furniture", "quantity": 1, "unit_price": 50, "discount": 0.1, "revenue": 45, "profit": 10},
        {"order_id": "O4", "order_date": "2025-02-28", "customer_id": "C3", "customer_name": "Customer 3", "country": "FR", "product_id": "P2", "product_name": "Product 2", "category": "Furniture", "quantity": 3, "unit_price": 50, "discount": 0.1, "revenue": 135, "profit": 30},
    ])


def test_reporting_tables_calculate_monthly_metrics(tmp_path):
    input_path = tmp_path / "orders.csv"
    _orders().to_csv(input_path, index=False)

    tables = build_reporting_tables(load_orders(input_path))
    monthly = tables["monthly_kpis"]

    assert len(tables["fact_sales"]) == 4
    assert len(tables["date_dimension"]) == 45
    assert monthly["year_month"].tolist() == ["2025-01", "2025-02"]
    assert monthly.loc[1, "revenue"] == 180.0
    assert monthly.loc[1, "mom_revenue_growth_pct"] == 500.0
    assert len(tables["customer_segments"]) == 3


def test_load_orders_rejects_inconsistent_customer_names(tmp_path):
    orders = _orders()
    orders.loc[1, "customer_name"] = "Different Name"
    input_path = tmp_path / "orders.csv"
    orders.to_csv(input_path, index=False)

    with pytest.raises(ValueError, match="customer_id"):
        load_orders(input_path)


def test_load_orders_rejects_duplicate_rows(tmp_path):
    orders = pd.concat([_orders(), _orders().iloc[[0]]], ignore_index=True)
    input_path = tmp_path / "orders.csv"
    orders.to_csv(input_path, index=False)

    with pytest.raises(ValueError, match="duplicate"):
        load_orders(input_path)


def test_load_orders_rejects_non_integer_quantity(tmp_path):
    orders = _orders().astype({"quantity": float})
    orders.loc[0, "quantity"] = 1.5
    input_path = tmp_path / "orders.csv"
    orders.to_csv(input_path, index=False)

    with pytest.raises(ValueError, match="whole number"):
        load_orders(input_path)


def test_load_orders_rejects_invalid_discount(tmp_path):
    orders = _orders()
    orders.loc[0, "discount"] = 1.1
    input_path = tmp_path / "orders.csv"
    orders.to_csv(input_path, index=False)

    with pytest.raises(ValueError, match="Discount"):
        load_orders(input_path)


def test_load_sqlite_refreshes_fact_table_and_views(tmp_path):
    tables = build_reporting_tables(_orders())
    db_path = tmp_path / "analytics.db"
    load_sqlite(tables["fact_sales"], db_path)

    with sqlite3.connect(db_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0] == 4
        assert connection.execute("SELECT COUNT(*) FROM vw_monthly_kpis").fetchone()[0] == 2
        assert connection.execute("SELECT COUNT(*) FROM vw_customer_rfm").fetchone()[0] == 3