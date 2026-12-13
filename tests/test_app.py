from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = [
    "Executive Overview",
    "Data Upload",
    "Data Quality",
    "Sales Analytics",
    "Customer Analytics",
    "SQL Explorer",
    "AI Insights",
    "Reports & Automation",
]


@pytest.mark.parametrize("page", PAGES)
def test_all_pages_render(page):
    app = AppTest.from_file(APP).run(timeout=20)
    app.radio[0].set_value(page).run(timeout=20)
    assert not app.exception
    assert not app.error


def test_filters_change_calculated_revenue():
    app = AppTest.from_file(APP).run(timeout=20)
    before = app.metric[0].value
    app.multiselect[0].set_value(["Home"]).run(timeout=20)
    assert app.metric[0].value != before
    assert not app.exception


@pytest.mark.parametrize("dataset", ["Dirty demo · ILS", "UCI retail · GBP"])
def test_demos_and_profit_availability(dataset):
    app = AppTest.from_file(APP).run(timeout=20)
    app.selectbox[0].set_value(dataset).run(timeout=20)
    assert not app.exception
    assert app.metric[1].value == "Unavailable"


def test_report_button():
    app = AppTest.from_file(APP).run(timeout=20)
    app.radio[0].set_value("Reports & Automation").run(timeout=20)
    app.button[0].click().run(timeout=20)
    assert not app.exception
    assert app.session_state["report_bundle"]["pdf"].startswith(b"%PDF")


def test_date_filter_recalculates_metrics():
    from datetime import date

    app = AppTest.from_file(APP).run(timeout=20)
    before = app.metric[0].value
    app.date_input[0].set_value((date(2025, 1, 1), date(2025, 12, 30))).run(timeout=20)
    assert app.metric[0].value != before
    assert not app.exception
