from io import BytesIO

import numpy as np
import pandas as pd
import pytest

from insightflow.data import dirty, synthetic
from insightflow.pipeline import REQUIRED, clean_data, read_upload


def test_preserves_original(reference):
    raw = pd.concat([reference, reference.iloc[[0]]], ignore_index=True)
    before = raw.copy(deep=True)
    result = clean_data(raw)
    pd.testing.assert_frame_equal(raw, before)
    pd.testing.assert_frame_equal(result.original, before)
    assert result.summary["duplicate_rows"] == 1
    assert len(result.clean) == 4
    assert len(result.quarantine) == 1


@pytest.mark.parametrize(
    "field,value",
    [
        ("order_date", "bad"),
        ("order_date", 42),
        ("order_date", "01/02/2025"),
        ("quantity", -1),
        ("quantity", 1.5),
        ("unit_price", np.inf),
        ("unit_price", -2),
        ("discount", 1.1),
        ("returned", "maybe"),
        ("line_id", None),
    ],
)
def test_bad_required_values_quarantined(reference, field, value):
    raw = reference.astype(object)
    raw.loc[0, field] = value
    result = clean_data(raw)
    assert 2 in result.quarantine.source_row.values
    assert not result.findings.empty


@pytest.mark.parametrize("field", REQUIRED)
def test_missing_schema(reference, field):
    with pytest.raises(ValueError, match="Missing required"):
        clean_data(reference.drop(columns=field))


def test_missing_cost_not_imputed(reference):
    reference.loc[0, "unit_cost"] = np.nan
    result = clean_data(reference)
    assert pd.isna(result.clean.loc[0, "unit_cost"])
    assert len(result.clean) == 4
    assert "set_missing" in result.findings.action.values


def test_unknown_customer_preserved(reference):
    reference.loc[3, "customer_id"] = None
    result = clean_data(reference)
    assert len(result.clean) == 4
    assert result.clean.customer_id.isna().sum() == 1


def test_conflicting_lines_quarantined(reference):
    extra = reference.iloc[[0]].copy()
    extra["quantity"] = 10
    result = clean_data(pd.concat([reference, extra], ignore_index=True))
    assert not result.clean.line_id.eq("L1").any()


def test_order_date_conflict(reference):
    reference.loc[1, "order_date"] = "2025-01-11"
    result = clean_data(reference)
    assert not result.clean.order_id.eq("A").any()


def test_normalization(reference):
    reference.loc[0, "category"] = "  HOME  "
    assert clean_data(reference).clean.loc[0, "category"] == "Home"


def test_outliers_retained():
    raw = synthetic(30)
    raw.loc[0, "unit_price"] = 1000000
    result = clean_data(raw)
    assert len(result.clean) == len(raw)
    assert result.findings.issue.str.contains("outlier").any()


def test_dirty_sample():
    raw = synthetic(100)
    result = clean_data(dirty(raw))
    assert result.summary["duplicate_rows"] == 2
    assert result.summary["quarantined_rows"] >= 7
    assert result.summary["input_rows"] == len(result.clean) + len(result.quarantine)


@pytest.mark.parametrize(
    "name,content", [("a.csv", b""), ("a.xlsx", b"not excel"), ("a.exe", b"a,b\n1,2")]
)
def test_invalid_upload(name, content):
    with pytest.raises(ValueError):
        read_upload(content, name)


def test_csv_excel_upload(reference):
    assert len(read_upload(reference.to_csv(index=False).encode(), "a.csv")) == 4
    stream = BytesIO()
    reference.to_excel(stream, index=False)
    assert len(read_upload(stream.getvalue(), "a.xlsx")) == 4


def test_empty(reference):
    result = clean_data(reference.iloc[:0])
    assert result.clean.empty


def test_unmapped_identifiers_keep_leading_zeros():
    raw = read_upload(b"ExternalOrder,ExternalCustomer\n0007,0012\n", "custom.csv")
    assert raw.iloc[0].ExternalOrder == "0007"
    assert raw.iloc[0].ExternalCustomer == "0012"
