# SQL portfolio

All files run against real materialized DuckDB tables created in `insightflow/analytics.py`. `sales` has one row per accepted order line, plus list_revenue, booked_revenue, revenue, cost, profit and purchase. `customers` has one row per known purchasing customer. The UI shows the exact same query text.

| Query | Business question | SQL concepts |
|---|---|---|
| 01_executive | What are overall revenue, orders, margin, repeat rate and coverage? | CASE, filtered aggregation, scalar subquery, NULLIF |
| 02_monthly_growth | How does each calendar month compare to the preceding month? | CTE, calendar series, LEFT JOIN, LAG |
| 03_product_ranking | Which products generate the most revenue? | GROUP BY, DENSE_RANK, deterministic tie display |
| 04_categories | Which categories generate revenue and supported profit? | Aggregations, completeness checks, safe division |
| 05_regions | Where is revenue generated? | Grouped revenue and distinct orders |
| 06_channels | How do channels compare in revenue and AOV? | Multiple aggregations and ratios |
| 07_rfm | Which known customers are loyal, at risk or one-time? | CTE, date_diff, CASE WHEN |
| 08_cohorts | Which acquisition cohorts return over observable months? | Multi-stage CTE, JOIN, calendar expansion, zero fill |
| 09_retention | What share of last month's customers purchased again? | Self JOIN, month alignment, LEFT JOIN |
| 10_discounts | How do discount bands differ observationally? | CASE, aggregation, weighted unit value |
| 11_returns | Which categories have highest returned-unit share? | Conditional sums and NULLIF |
| 12_daily_anomalies | Which observed days differ from the previous seven observed days? | Window frames, standard deviation, thresholds |
| 13_customer_join | How do repeat, one-time and unidentified groups contribute? | One-to-many-safe LEFT JOIN, classification |
| 14_best_month | Which month has the highest observed revenue? | DATE_TRUNC, ORDER BY, LIMIT |
| 15_frequent_customers | Which known customers place most purchase orders? | Ranked sort with deterministic tie-break |

`purchase` excludes separate refund events, but includes original lines marked returned in line-status mode. Gross profit/margin are unavailable when any selected cost is missing. Monthly growth fills calendar gaps. Cohort zeros are generated only through the latest observed data month; future cells remain absent. RFM rules and all metric denominators are defined in `docs/KPI_DEFINITIONS.md`.

The explorer disables DuckDB external access, locks its configuration, rejects non-SELECT or multiple statements, limits output and interrupts long queries. Tests exercise every portfolio query and block writes, external file reads, ATTACH and configuration changes. These controls protect the local demo; they are not a claim of a hardened public SQL execution service.
