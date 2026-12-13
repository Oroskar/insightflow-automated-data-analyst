"""Single source of KPI truth: materialized DuckDB facts and reusable SQL."""

from pathlib import Path
from threading import Timer

import duckdb
import pandas as pd

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"


def connect(frame):
    db = duckdb.connect(
        config={"threads": 2, "memory_limit": "512MB", "allow_unsigned_extensions": False}
    )
    db.register("input_frame", frame)
    db.execute("""CREATE TABLE sales AS
        SELECT *, quantity * unit_price AS list_revenue,
          quantity * unit_price * (1-discount) AS booked_revenue,
          NOT (returned AND return_mode='refund_event') AS purchase,
          CASE WHEN returned AND return_mode='refund_event' THEN -quantity * unit_price * (1-discount)
               WHEN returned THEN 0 ELSE quantity * unit_price * (1-discount) END AS revenue,
          CASE WHEN returned AND return_mode='refund_event' THEN -quantity * unit_cost
               WHEN returned THEN 0 ELSE quantity * unit_cost END AS cost,
          CASE WHEN returned AND return_mode='refund_event' THEN -quantity * (unit_price * (1-discount)-unit_cost)
               WHEN returned THEN 0 ELSE quantity * (unit_price * (1-discount)-unit_cost) END AS profit
        FROM input_frame""")
    db.unregister("input_frame")
    db.execute("""CREATE TABLE customers AS SELECT customer_id,
        min(order_date) FILTER(WHERE purchase) first_order,
        max(order_date) FILTER(WHERE purchase) last_order,
        count(DISTINCT order_id) FILTER(WHERE purchase) frequency,
        sum(revenue) monetary FROM sales WHERE customer_id IS NOT NULL GROUP BY customer_id
        HAVING count(*) FILTER(WHERE purchase)>0""")
    db.execute("SET enable_external_access=false")
    db.execute("SET lock_configuration=true")
    return db


def query(db, name):
    return db.execute((SQL_DIR / name).read_text()).df()


def explore(db, sql):
    if not sql.strip() or len(sql) > 10000:
        raise ValueError("Enter one SELECT query (maximum 10,000 characters).")
    try:
        statements = db.extract_statements(sql)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            raise ValueError("Only a single read-only SELECT or WITH query is supported.")
        timer = Timer(3, db.interrupt)
        timer.start()
        try:
            return db.execute(f"SELECT * FROM ({sql.rstrip().rstrip(';')}) q LIMIT 1000").df()
        finally:
            timer.cancel()
    except duckdb.Error as exc:
        raise ValueError(f"Query rejected: {exc}") from exc


def analyze(frame):
    with connect(frame) as db:
        k = query(db, "01_executive.sql").iloc[0].to_dict()
        tables = {
            name: query(db, filename)
            for name, filename in {
                "monthly": "02_monthly_growth.sql",
                "products": "03_product_ranking.sql",
                "categories": "04_categories.sql",
                "regions": "05_regions.sql",
                "channels": "06_channels.sql",
                "customers": "07_rfm.sql",
                "cohorts": "08_cohorts.sql",
                "retention": "09_retention.sql",
                "discounts": "10_discounts.sql",
                "returns": "11_returns.sql",
                "daily": "12_daily_anomalies.sql",
                "customer_value": "13_customer_join.sql",
            }.items()
        }
    k = {key: None if pd.isna(value) else float(value) for key, value in k.items()}
    return {"kpis": k, **tables}


QUESTIONS = {
    "Which products generated the most revenue?": "03_product_ranking.sql",
    "What was the best-performing month?": "14_best_month.sql",
    "Which category has the highest return rate?": "11_returns.sql",
    "How did revenue change compared with the previous month?": "02_monthly_growth.sql",
    "Which customers purchase most frequently?": "15_frequent_customers.sql",
}


def ask(db, question):
    match = next(
        (v for k, v in QUESTIONS.items() if k.casefold() == question.strip().casefold()), None
    )
    if match is None:
        raise ValueError(
            "Unsupported or ambiguous question. Choose one of the five verified questions."
        )
    sql = (SQL_DIR / match).read_text()
    return sql, explore(db, sql)
