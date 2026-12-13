"""Reproduce the licensed invoice sample from UCI's original workbook."""

import hashlib
import json
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def main():
    root = Path("data/real")
    root.mkdir(parents=True, exist_ok=True)
    with urlopen(URL, timeout=120) as response:
        content = response.read()
    with ZipFile(BytesIO(content)) as archive:
        raw = pd.read_excel(
            archive.open("Online Retail.xlsx"),
            dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": str},
        )
    raw["source_row"] = np.arange(len(raw)) + 2
    invoices = np.random.default_rng(42).choice(raw.InvoiceNo.unique(), size=1000, replace=False)
    sample = raw[raw.InvoiceNo.isin(invoices)].copy()
    sample.to_csv(root / "uci_source_sample.csv", index=False)
    adapted = pd.DataFrame(
        {
            "line_id": "UCI-" + sample.source_row.astype(str),
            "order_id": sample.InvoiceNo,
            "order_date": sample.InvoiceDate.dt.strftime("%Y-%m-%d"),
            "customer_id": sample.CustomerID,
            "product_id": sample.StockCode,
            "product_name": sample.Description,
            "region": sample.Country,
            "quantity": sample.Quantity.abs(),
            "unit_price": sample.UnitPrice,
            "discount": 0.0,
            "returned": sample.Quantity.lt(0),
            "return_mode": "refund_event",
        }
    )
    adapted.to_csv(root / "uci_orders.csv", index=False)
    manifest = json.loads((root / "manifest.json").read_text())
    manifest.update(
        original_rows=len(raw),
        sample_rows=len(sample),
        archive_sha256=hashlib.sha256(content).hexdigest(),
    )
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
