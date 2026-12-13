import json
from io import BytesIO

import pytest
from openpyxl import load_workbook
from pypdf import PdfReader

from insightflow.analytics import analyze
from insightflow.cli import run_pipeline
from insightflow.insights import insights, ollama_explanations
from insightflow.pipeline import clean_data
from insightflow.reports import excel_report, pdf_report


def test_excel_report_contents_and_formula_safety(reference):
    reference["product_name"] = '=HYPERLINK("https://example.com","click")'
    result = clean_data(reference)
    a = analyze(result.clean)
    wb = load_workbook(BytesIO(excel_report(result, a)), data_only=False)
    assert len(wb.sheetnames) == 7
    assert wb["Monthly Performance"]["C6"].value == 230
    assert wb["Monthly Performance"]["C7"].value == 100
    assert len(wb["Executive Summary"]._charts) == 1
    for ws in wb:
        for row in ws:
            assert not any(c.data_type == "f" for c in row)


def test_pdf_report(reference):
    result = clean_data(reference)
    reader = PdfReader(BytesIO(pdf_report(result, analyze(result.clean))))
    text = " ".join(page.extract_text() for page in reader.pages)
    assert "330.00" in text
    assert "180.00" in text
    assert "Evidence:" in text
    assert 1 <= len(reader.pages) <= 4


def test_automation_success_and_error_history(reference, tmp_path):
    dataset = tmp_path / "orders.csv"
    dataset.write_text(reference.to_csv(index=False))
    out = tmp_path / "runs"
    entry = run_pipeline(dataset, out)
    assert entry["status"] == "success"
    assert entry["kpis"]["revenue"] == 330
    assert entry["duration_seconds"] > 0
    dataset.write_text("invalid\n1\n")
    with pytest.raises(ValueError):
        run_pipeline(dataset, out)
    history = [json.loads(line) for line in (out / "history.jsonl").read_text().splitlines()]
    assert [x["status"] for x in history] == ["success", "error"]
    assert history[-1]["error"]


def test_rule_grounding(reference):
    a = analyze(clean_data(reference).clean)
    signals = insights(a)
    growth = next(s for s in signals if s["title"] == "Revenue changed materially")
    assert growth["evidence"]["previous_revenue"] == 230
    assert growth["evidence"]["latest_revenue"] == 100
    assert all(s["evidence"] and s["rule"] for s in signals)


def test_ollama_does_not_display_unverified_text(reference, monkeypatch):
    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self):
            return json.dumps(
                {"response": json.dumps({"choices": ["Invented 999 sales"]})}
            ).encode()

    monkeypatch.setattr("insightflow.insights.urlopen", lambda *args, **kwargs: Response())
    with pytest.raises(ValueError):
        ollama_explanations(insights(analyze(clean_data(reference).clean)))
