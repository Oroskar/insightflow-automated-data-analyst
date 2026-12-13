import pandas as pd
import pytest

from insightflow.analytics import QUESTIONS, SQL_DIR, analyze, ask, connect, explore
from insightflow.pipeline import clean_data


def test_manually_verified_kpis(reference):
    a = analyze(clean_data(reference).clean)
    k = a["kpis"]
    assert k["revenue"] == pytest.approx(330)
    assert k["gross_profit"] == pytest.approx(180)
    assert k["margin"] == pytest.approx(180 / 330)
    assert k["orders"] == 3
    assert k["aov"] == 110
    assert k["return_rate"] == 0.2
    assert k["repeat_rate"] == 0.5
    assert list(a["monthly"].revenue) == [230, 100]
    assert a["monthly"].iloc[-1].growth_pct == pytest.approx(100 / 230 - 1)
    assert a["retention"].iloc[-1].retention_rate == 1
    assert a["cohorts"].iloc[1].retention == 1
    assert a["customer_value"].revenue.sum() == pytest.approx(330)


def test_refund_events_subtract_revenue_without_inflating_orders(reference):
    extra = reference.iloc[[3]].copy()
    extra["line_id"] = "R1"
    extra["order_id"] = "CREDIT1"
    extra["returned"] = True
    extra["return_mode"] = "refund_event"
    reference["return_mode"] = "line_status"
    a = analyze(clean_data(pd.concat([reference, extra], ignore_index=True)).clean)
    assert a["kpis"]["revenue"] == 230
    assert a["kpis"]["orders"] == 3
    assert a["customers"].frequency.sum() == 3


def test_missing_cost_suppresses_profit(reference):
    reference = reference.drop(columns="unit_cost")
    k = analyze(clean_data(reference).clean)["kpis"]
    assert k["gross_profit"] is None
    assert k["margin"] is None
    assert k["revenue"] == 330


def test_empty_kpis(reference):
    k = analyze(clean_data(reference.iloc[:0]).clean)["kpis"]
    assert k["revenue"] == 0
    assert k["orders"] == 0
    assert k["aov"] is None
    assert k["return_rate"] is None


def test_zero_revenue(reference):
    reference["returned"] = True
    k = analyze(clean_data(reference).clean)["kpis"]
    assert k["revenue"] == 0
    assert k["margin"] is None


def test_missing_calendar_month(reference):
    reference.loc[reference.order_date.str.startswith("2025-02"), "order_date"] = "2025-03-01"
    m = analyze(clean_data(reference).clean)["monthly"]
    assert list(m.revenue) == [230, 0, 100]
    assert pd.isna(m.iloc[-1].growth_pct)


@pytest.mark.parametrize("name", [p.name for p in SQL_DIR.glob("*.sql")])
def test_portfolio_queries(reference, name):
    with connect(clean_data(reference).clean) as db:
        assert isinstance(explore(db, (SQL_DIR / name).read_text()), pd.DataFrame)


@pytest.mark.parametrize(
    "sql",
    [
        "DROP TABLE sales",
        "SELECT 1; SELECT 2",
        "SELECT * FROM read_csv('/etc/passwd')",
        "COPY sales TO '/tmp/leak.csv'",
        "SET enable_external_access=true",
        "ATTACH '/tmp/test.db' AS other",
    ],
)
def test_explorer_blocks_unsafe_operations(reference, sql):
    with connect(clean_data(reference).clean) as db:
        with pytest.raises(ValueError):
            explore(db, sql)


def test_ask_verified_templates(reference):
    with connect(clean_data(reference).clean) as db:
        for q in QUESTIONS:
            sql, answer = ask(db, q)
            assert sql and not answer.empty
        with pytest.raises(ValueError, match="Unsupported"):
            ask(db, "Why did sales fall?")
