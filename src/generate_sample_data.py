"""Create a deterministic sample retail dataset for local development."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "orders.csv"


def main() -> None:
    rng = np.random.default_rng(42)
    rows = 5_000
    products = pd.DataFrame({
        "product_id": [f"P{i:03d}" for i in range(1, 13)],
        "product_name": ["Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Laptop Stand", "Webcam", "Headphones", "Monitor Arm", "Desk Lamp", "Notebook Set", "Office Chair", "Standing Desk", "Portable SSD"],
        "category": ["Technology"] * 8 + ["Office Supplies", "Furniture", "Furniture", "Technology"],
        "unit_price": [28, 89, 42, 36, 65, 149, 72, 31, 12, 220, 410, 118],
        "margin": [0.36, 0.31, 0.29, 0.34, 0.28, 0.25, 0.30, 0.35, 0.42, 0.18, 0.16, 0.27],
    })
    customers = pd.DataFrame({
        "customer_id": [f"C{i:04d}" for i in range(1, 801)],
        "customer_name": [f"Customer {i:04d}" for i in range(1, 801)],
    })
    product = products.iloc[rng.integers(0, len(products), rows)].reset_index(drop=True)
    customer = customers.iloc[rng.integers(0, len(customers), rows)].reset_index(drop=True)
    quantity = rng.integers(1, 7, rows)
    discount = rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], rows, p=[.45, .20, .18, .10, .07])
    revenue = (product.unit_price.to_numpy() * quantity * (1 - discount)).round(2)
    profit = (revenue * product.margin.to_numpy() - revenue * discount * .15).round(2)
    orders = pd.DataFrame({
        "order_id": [f"ORD-{i:05d}" for i in rng.integers(1, 2_100, rows)],
        "order_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 731, rows), unit="D"),
        "customer_id": customer.customer_id,
        "customer_name": customer.customer_name,
        "country": rng.choice(["United States", "United Kingdom", "Germany", "Canada", "Australia", "France"], rows, p=[.40, .16, .14, .11, .10, .09]),
        "product_id": product.product_id, "product_name": product.product_name, "category": product.category,
        "quantity": quantity, "unit_price": product.unit_price, "discount": discount, "revenue": revenue, "profit": profit,
    }).sort_values("order_date")
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    orders.to_csv(RAW_PATH, index=False)
    print(f"Created {len(orders):,} order lines at {RAW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
