"""Reproducible fictional retail data. No real people or company information."""

from pathlib import Path

import numpy as np
import pandas as pd


def synthetic(orders=2400, seed=42):
    rng = np.random.default_rng(seed)
    catalog = [
        ("P01", "Everyday Tote", "Accessories", 89, 31),
        ("P02", "Studio Bottle", "Lifestyle", 119, 42),
        ("P03", "Desk Lamp", "Home", 249, 113),
        ("P04", "Linen Throw", "Home", 189, 78),
        ("P05", "Travel Pouch", "Accessories", 69, 22),
        ("P06", "Ceramic Mug", "Lifestyle", 59, 19),
        ("P07", "Canvas Backpack", "Accessories", 279, 124),
        ("P08", "Oak Tray", "Home", 149, 64),
    ]
    rows = []
    for i in range(orders):
        day = int(rng.integers(0, 730))
        date = pd.Timestamp("2024-01-01") + pd.Timedelta(days=day)
        customer = f"C{rng.integers(1, max(3, orders // 3)):05}"
        channel = rng.choice(["Online", "Store", "Marketplace"], p=[0.58, 0.27, 0.15])
        region = rng.choice(["Central", "North", "South", "Jerusalem"])
        for j in range(int(rng.integers(1, 4))):
            pid, name, category, price, cost = catalog[int(rng.integers(len(catalog)))]
            rows.append(
                {
                    "line_id": f"L{i:06}-{j}",
                    "order_id": f"O{i:06}",
                    "order_date": date.date().isoformat(),
                    "customer_id": customer,
                    "product_id": pid,
                    "product_name": name,
                    "category": category,
                    "channel": channel,
                    "region": region,
                    "quantity": int(rng.integers(1, 5)),
                    "unit_price": float(price),
                    "unit_cost": float(cost),
                    "discount": float(rng.choice([0, 0.1, 0.2], p=[0.65, 0.25, 0.1])),
                    "returned": bool(rng.random() < (0.10 if pid == "P03" else 0.045)),
                }
            )
    return pd.DataFrame(rows)


def dirty(frame):
    d = frame.copy().astype(object)
    d.loc[0, "order_date"] = "not-a-date"
    d.loc[1, "quantity"] = -4
    d.loc[2, "unit_price"] = None
    d.loc[3, "discount"] = 1.5
    d.loc[4, "returned"] = "maybe"
    d.loc[5, "customer_id"] = None
    d.loc[6, "unit_cost"] = "unknown"
    d.loc[7, "category"] = "  HOME  "
    d.loc[8, "unit_price"] = 50000
    d.loc[120, "unit_cost"] = "unknown"
    d.loc[d.order_id.eq(d.loc[100, "order_id"]), "customer_id"] = None
    conflict = d.iloc[[9]].copy()
    conflict["quantity"] = 99
    return pd.concat([d, d.iloc[[10, 11]], conflict], ignore_index=True)


def write_samples(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    data = synthetic()
    data.to_csv(root / "orders_clean.csv", index=False)
    dirty(data).to_csv(root / "orders_dirty.csv", index=False)
