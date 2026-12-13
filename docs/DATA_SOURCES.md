# Data sources and licensing

## Real: UCI Online Retail

Chen, D. (2015). *Online Retail*. UCI Machine Learning Repository. DOI: [10.24432/C5BW33](https://doi.org/10.24432/C5BW33).

- Source: https://archive.ics.uci.edu/dataset/352/online+retail
- Original download: https://archive.ics.uci.edu/static/public/352/online+retail.zip
- License: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
- Original: 541,909 transaction lines from a UK online retailer, December 2010 to December 2011. Currency GBP.
- Included subset: **21,583 rows**, all lines from a deterministic random sample of 1,000 invoice identifiers (NumPy seed 42). This is an invoice sample, not a representative market benchmark.
- `data/real/uci_source_sample.csv`: sampled source columns, including source workbook row numbers.
- `data/real/uci_orders.csv`: adapted canonical schema. `line_id` references the source row; negative Quantity becomes positive quantity plus returned=true, return_mode=refund_event. Price remains the observed UnitPrice. Discount=0 means no *additional* discount is applied to that observed price; the original promotion is unknown.
- No costs, category taxonomy or channel data exist. Profit remains unavailable. Country maps to region. No fabricated channel or product cost is added. Missing customers and source anomalies are audited by the same pipeline.
- Credits are not linked to original sales. Net revenue includes recorded credit events, but AOV and repeat purchases exclude credit-only documents. Returned-unit share is an event share, not a matched return probability. Sampling can include a credit without its original invoice.
- Workbook SHA-256, sampling details and source metadata: `data/real/manifest.json`.
- Reproduce with `python -m scripts.fetch_uci` (network required). The 22.6 MB original workbook is not committed.

The adapted sample is a derivative of the UCI dataset and retains its CC BY 4.0 license. The project's MIT license applies to project code, not to the UCI data.

## Synthetic: fictional Israeli retail business

`data/synthetic/` is independently generated from seed 42. There are 2,400 purchase orders and 4,826 lines, January 2024 through December 30, 2025. All IDs, products, prices, unit costs and business outcomes are fictional. Currency ILS. No customer personal information.

`orders_clean.csv` contains the complete fictional dataset. `orders_dirty.csv` adds invalid dates/numbers/return flags, exact duplicates, conflicting identifiers, absent customer/cost fields, case inconsistencies and a retained high-price outlier. It is a separate demo, never mixed with real data. Its anomalous retained price intentionally changes revenue: cleaning does not silently discard uncomfortable values.

Regenerate with `python -m scripts.generate_samples`. Synthetic data is released under the project's MIT license. The seed makes the demonstration reproducible; it does not make the data representative of a real retailer.
