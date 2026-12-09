"""Synthetic retail sales, the same generator used by the dbt and SQL repos.

Fixed seed, so every run produces identical data. All data is synthetic.
"""
import random
from datetime import date, timedelta

import pandas as pd

CATEGORIES = {
    "Outerwear": (60, 220),
    "Knitwear": (30, 120),
    "Denim": (40, 110),
    "Footwear": (50, 180),
    "Accessories": (10, 60),
}
STORES = [1, 2, 3, 4, 5, 6]


def generate(seed: int = 42, days: int = 365, start: date = date(2025, 1, 1)) -> pd.DataFrame:
    """Return one row per order line: date, store_id, category, quantity, unit_price, status."""
    rng = random.Random(seed)
    products = []
    pid = 100
    for cat, (lo, hi) in CATEGORIES.items():
        for _ in range(8):
            pid += 1
            products.append((pid, cat, round(rng.uniform(lo, hi), 2)))
            rng.uniform(0.35, 0.6)  # unit cost draw, kept so the sequence matches the dbt seeds

    rows = []
    for d in range(days):
        day = start + timedelta(days=d)
        weekend = day.weekday() >= 5
        seasonal = 1.4 if day.month in (11, 12) else 1.0
        for store in STORES:
            n_orders = int(rng.randint(2, 5) * seasonal * (1.3 if weekend else 1.0))
            for _ in range(n_orders):
                status = rng.choices(["completed", "returned", "cancelled"], [0.88, 0.08, 0.04])[0]
                rng.randint(1, 900)  # customer id draw
                for _ in range(rng.randint(1, 3)):
                    _, cat, price = rng.choice(products)
                    discount = rng.choice([0, 0, 0, 0.1, 0.2, 0.3])
                    qty = rng.randint(1, 3)
                    rows.append((day, store, cat, qty, round(price * (1 - discount), 2), status))
    return pd.DataFrame(rows, columns=["date", "store_id", "category", "quantity", "unit_price", "status"])
