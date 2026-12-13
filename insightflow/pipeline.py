"""Deterministic cleaning with a row-level audit trail and explicit quarantine."""

from dataclasses import dataclass
from io import BytesIO

import numpy as np
import pandas as pd

REQUIRED = [
    "line_id",
    "order_id",
    "order_date",
    "product_id",
    "quantity",
    "unit_price",
    "discount",
    "returned",
]
OPTIONAL = [
    "customer_id",
    "product_name",
    "category",
    "region",
    "channel",
    "unit_cost",
    "return_mode",
]


@dataclass
class CleanResult:
    original: pd.DataFrame
    clean: pd.DataFrame
    quarantine: pd.DataFrame
    findings: pd.DataFrame
    summary: dict


def read_upload(content: bytes, name: str) -> pd.DataFrame:
    if len(content) > 25 * 1024 * 1024:
        raise ValueError("Upload exceeds the 25 MB limit.")
    try:
        if name.lower().endswith(".csv"):
            result = pd.read_csv(
                BytesIO(content),
                dtype=str,
            )
        elif name.lower().endswith(".xlsx"):
            result = pd.read_excel(
                BytesIO(content),
                dtype=str,
            )
        else:
            raise ValueError("Use a CSV or XLSX file.")
    except Exception as exc:
        raise ValueError(f"Cannot read this file: {type(exc).__name__}.") from exc
    if len(result) > 500_000:
        raise ValueError("Maximum 500,000 rows per local analysis.")
    return result


def clean_data(raw: pd.DataFrame) -> CleanResult:
    missing = set(REQUIRED) - set(raw.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if raw.columns.duplicated().any():
        raise ValueError("Duplicate column names are not supported.")
    original = raw.copy(deep=True)
    d = raw.copy().reset_index(drop=True)
    d["source_row"] = np.arange(len(d)) + 2
    issues = []
    reject = pd.Series(False, index=d.index)

    def flag(mask, field, issue, action):
        mask = pd.Series(mask, index=d.index).fillna(False)
        for idx in d.index[mask]:
            issues.append(
                {
                    "source_row": int(d.at[idx, "source_row"]),
                    "field": field,
                    "issue": issue,
                    "action": action,
                }
            )
        if action in ("quarantine", "exclude_duplicate"):
            reject.loc[mask] = True

    for col in OPTIONAL:
        if col not in d:
            d[col] = (
                "line_status" if col == "return_mode" else np.nan if col == "unit_cost" else pd.NA
            )
    d["return_mode"] = d.return_mode.astype("string").str.strip().str.lower()
    flag(
        ~d.return_mode.isin(["line_status", "refund_event"]),
        "return_mode",
        "Use line_status or refund_event",
        "quarantine",
    )
    for col in [
        "line_id",
        "order_id",
        "product_id",
        "customer_id",
        "product_name",
        "category",
        "region",
        "channel",
    ]:
        before = d[col].astype("string")
        after = before.str.strip().replace("", pd.NA)
        if col in ("category", "region", "channel"):
            after = after.str.casefold().str.title()
        flag(
            before.notna() & before.ne(after).fillna(True),
            col,
            "Whitespace/case standardized",
            "normalize",
        )
        d[col] = after
    for col in ["line_id", "order_id", "product_id"]:
        flag(d[col].isna(), col, "Required identifier missing", "quarantine")
    date_text = d.order_date.astype("string")
    iso = date_text.str.match(r"^\d{4}-\d{2}-\d{2}([ T].*)?$").fillna(False)
    parsed = pd.to_datetime(date_text.where(iso), errors="coerce", format="mixed", utc=True)
    d["order_date"] = parsed.dt.tz_convert(None).dt.normalize()
    flag(d.order_date.isna(), "order_date", "Invalid or missing ISO date", "quarantine")
    for col in ["quantity", "unit_price", "discount", "unit_cost"]:
        d[col] = pd.to_numeric(d[col], errors="coerce").astype(float)
        bad = ~np.isfinite(d[col])
        if col == "unit_cost":
            bad |= d[col].lt(0)
            flag(bad, col, "Cost unavailable or invalid; profit suppressed", "set_missing")
            d.loc[bad, col] = np.nan
        else:
            bad |= d[col].lt(0)
            if col == "quantity":
                bad |= d[col].le(0) | d[col].mod(1).ne(0)
            if col == "discount":
                bad |= d[col].gt(1)
            flag(bad, col, "Missing, non-finite or out-of-range number", "quarantine")
    boolean = (
        d.returned.astype("string")
        .str.strip()
        .str.lower()
        .map({"true": True, "false": False, "1": True, "0": False, "yes": True, "no": False})
    )
    flag(boolean.isna(), "returned", "Unknown return status", "quarantine")
    d["returned"] = boolean.fillna(False).astype(bool)
    compare = REQUIRED + OPTIONAL
    duplicates = d.duplicated(compare, keep="first")
    flag(duplicates, "record", "Exact normalized duplicate", "exclude_duplicate")
    remaining = d.loc[~duplicates]
    conflict_ids = remaining.loc[remaining.line_id.duplicated(keep=False), "line_id"]
    flag(d.line_id.isin(conflict_ids), "line_id", "Conflicting line identifier", "quarantine")
    # All lines in an order must agree on the order's date and customer.
    usable = d.loc[~reject]
    inconsistent = usable.groupby("order_id")[["order_date", "customer_id"]].nunique(dropna=False)
    conflict_orders = inconsistent.index[inconsistent.gt(1).any(axis=1)]
    flag(
        d.order_id.isin(conflict_orders),
        "order_id",
        "Inconsistent order date/customer",
        "quarantine",
    )
    for col in ["category", "region", "channel", "product_name"]:
        flag(d[col].isna(), col, "Missing dimension labeled Unknown", "label_unknown")
        d[col] = d[col].fillna("Unknown")
    flag(d.customer_id.isna(), "customer_id", "Excluded from customer metrics", "flag_only")
    for col in ["quantity", "unit_price"]:
        valid = d.loc[~reject, col]
        if len(valid) >= 8:
            q1, q3 = valid.quantile([0.25, 0.75])
            threshold = q3 + 3 * max(q3 - q1, q3 * 0.1)
            flag(
                (~reject) & d[col].gt(threshold),
                col,
                "High outlier (3 IQR); retained for review",
                "flag_only",
            )
    findings = pd.DataFrame(issues, columns=["source_row", "field", "issue", "action"])
    clean = d.loc[~reject].reset_index(drop=True)
    quarantine = d.loc[reject].reset_index(drop=True)
    return CleanResult(
        original,
        clean,
        quarantine,
        findings,
        {
            "input_rows": len(raw),
            "accepted_rows": len(clean),
            "quarantined_rows": int((reject & ~duplicates).sum()),
            "duplicate_rows": int(duplicates.sum()),
            "flagged_rows": int(findings.source_row.nunique()),
            "missing_cells_before": int(raw.isna().sum().sum()),
            "missing_cells_after": int(clean[REQUIRED + OPTIONAL].isna().sum().sum()),
        },
    )
