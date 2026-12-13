"""Portable management reports. Values are snapshots of the verified SQL output."""

from io import BytesIO
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from insightflow.insights import insights


def safe_cell(value):
    """Neutralize spreadsheet formulas supplied through untrusted business text."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    return value.item() if hasattr(value, "item") else value


def excel_report(result, analytics, currency="ILS", source="Synthetic demo"):
    wb = Workbook()
    wb.remove(wb.active)
    tables = {
        "Executive Summary": pd.DataFrame(
            [
                {"Metric": "Source", "Value": source},
                {"Metric": "Currency", "Value": currency},
                {"Metric": "Scope", "Value": "Snapshot; rerun pipeline to refresh"},
                *[{"Metric": k, "Value": v} for k, v in analytics["kpis"].items()],
            ]
        ),
        "Cleaned Data": result.clean,
        "KPI Tables": pd.DataFrame([analytics["kpis"]]),
        "Categories": analytics["categories"],
        "Monthly Performance": analytics["monthly"].assign(
            month=analytics["monthly"].month.dt.strftime("%Y-%m")
        ),
        "Data Quality": result.findings,
        "Quarantine": result.quarantine,
    }
    for title, frame in tables.items():
        ws = wb.create_sheet(title)
        ws.sheet_view.showGridLines = False
        ws.cell(2, 2, f"InsightFlow | {title}").font = Font(
            name="Helvetica Neue", size=14, bold=True, color="172C3E"
        )
        ws.cell(3, 2, title)
        ws.column_dimensions["A"].width = 2
        for c in range(2, max(4, len(frame.columns) + 2)):
            ws.cell(2, c).border = Border(bottom=Side(style="thin", color="D4DDE4"))
        for j, col in enumerate(frame.columns, 2):
            ws.cell(5, j, str(col))
        for i, row in enumerate(frame.itertuples(index=False, name=None), 6):
            for j, value in enumerate(row, 2):
                cell = ws.cell(i, j, safe_cell(value))
                if isinstance(value, (float, int)):
                    cell.number_format = "#,##0.00;[Red](#,##0.00);0"
                if isinstance(value, pd.Timestamp):
                    cell.number_format = "yyyy-mm-dd"
                if any(
                    word in str(frame.columns[j - 2])
                    for word in ["margin", "rate", "coverage", "growth", "discount"]
                ):
                    cell.number_format = "0.0%"
        for row in ws.iter_rows(min_row=3, max_row=ws.max_row, min_col=2):
            for cell in row:
                cell.font = Font(name="Helvetica Neue", size=10, color="172C3E")
                cell.alignment = Alignment(
                    vertical="center", horizontal="right" if cell.data_type == "n" else "left"
                )
        for cell in ws[5][1:]:
            cell.fill = PatternFill("solid", fgColor="E8F0F2")
            cell.font = Font(name="Helvetica Neue", size=10, bold=True, color="172C3E")
        for column in ws.columns:
            letter = column[0].column_letter
            if letter != "A":
                ws.column_dimensions[letter].width = min(
                    65, max(18, max(len(str(c.value or "")) for c in column[4:]) + 2)
                )
        ws.freeze_panes = "C6"
        ws.auto_filter.ref = f"B5:{ws.cell(max(5, ws.max_row), max(2, ws.max_column)).coordinate}"
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "1:5"
        ws.sheet_properties.tabColor = "0E8476"
    summary = wb["Executive Summary"]
    summary.column_dimensions["C"].width = 58
    summary.freeze_panes = None
    for i, key in enumerate(["Source", "Currency", "Scope", *analytics["kpis"]], 6):
        if any(word in key for word in ["margin", "rate", "coverage"]):
            summary.cell(i, 3).number_format = "0.0%"
        if key in ["orders", "customers"]:
            summary.cell(i, 3).number_format = "#,##0"
    for ws in wb:
        for cell in ws[5][1:]:
            cell.alignment = Alignment(horizontal="center", vertical="center")
    chart = BarChart()
    chart.title = f"Monthly net revenue ({currency})"
    monthly = wb["Monthly Performance"]
    if len(analytics["monthly"]):
        chart.add_data(
            Reference(monthly, min_col=3, min_row=5, max_row=monthly.max_row), titles_from_data=True
        )
        chart.set_categories(Reference(monthly, min_col=2, min_row=6, max_row=monthly.max_row))
        chart.width, chart.height = 22, 10
        chart.series[0].graphicalProperties.solidFill = "0E8476"
        chart.legend = None
        summary.add_chart(chart, "E5")
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


def pdf_report(result, analytics, currency="ILS", source="Synthetic demo"):
    out = BytesIO()
    doc = SimpleDocTemplate(
        out, pagesize=(595, 842), leftMargin=42, rightMargin=42, topMargin=40, bottomMargin=38
    )
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#172C3E")
    styles["BodyText"].fontSize = 9
    styles["BodyText"].leading = 13
    story = [
        Paragraph("INSIGHTFLOW", styles["Title"]),
        Paragraph("Management report | Retail performance", styles["Heading2"]),
        Paragraph(escape(f"Source: {source} | Currency: {currency}"), styles["BodyText"]),
        Paragraph(
            "Returned line statuses contribute zero revenue; separate refund events subtract revenue. Costs must be complete for profit. "
            "Comparisons include boundary months, which may be partial.",
            styles["BodyText"],
        ),
        Spacer(1, 14),
    ]
    k = analytics["kpis"]
    rows = [["Metric", "Observed result"]]
    for name in [
        "revenue",
        "orders",
        "gross_profit",
        "margin",
        "aov",
        "return_rate",
        "repeat_rate",
    ]:
        value = k[name]
        formatted = (
            "Unavailable"
            if value is None
            else (
                f"{value:.1%}"
                if name in ["margin", "return_rate", "repeat_rate"]
                else f"{value:,.2f}"
            )
        )
        rows.append([name.replace("_", " ").title(), formatted])
    table = Table(rows, colWidths=[280, 225], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172C3E")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F0F6F6"), colors.white]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.extend([table, Spacer(1, 10)])
    fig, ax = plt.subplots(figsize=(8, 2.8))
    m = analytics["monthly"]
    if not m.empty:
        ax.plot(pd.to_datetime(m.month), m.revenue, color="#0E8476", linewidth=2.5)
        ax.fill_between(pd.to_datetime(m.month), m.revenue, color="#0E8476", alpha=0.10)
    ax.set_title(f"Monthly net revenue ({currency})", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.15)
    fig.autofmt_xdate()
    fig.tight_layout()
    png = BytesIO()
    fig.savefig(png, format="png", dpi=150)
    plt.close(fig)
    png.seek(0)
    story.extend(
        [
            Image(png, width=7 * inch, height=2.45 * inch),
            PageBreak(),
            Paragraph("Signals and recommended next steps", styles["Heading2"]),
        ]
    )
    for item in insights(analytics)[:4]:
        story.append(Paragraph(escape(item["title"]), styles["Heading3"]))
        story.append(Paragraph(escape(item["recommendation"]), styles["BodyText"]))
        evidence = []
        for label, value in item["evidence"].items():
            if isinstance(value, (int, float)):
                value = (
                    f"{value:.1%}"
                    if any(x in label for x in ["rate", "margin", "pct"])
                    else f"{value:,.2f}"
                )
            evidence.append(f"{label.replace('_', ' ').capitalize()}: {value}")
        story.append(Paragraph(escape("Evidence: " + "; ".join(evidence)), styles["BodyText"]))
    story.extend(
        [
            Spacer(1, 12),
            Paragraph("Data quality and interpretation", styles["Heading2"]),
            Paragraph(
                escape(
                    "Input lines: {input_rows:,}. Accepted: {accepted_rows:,}. Quarantined: {quarantined_rows:,}. Duplicate copies excluded: {duplicate_rows:,}. Rows with findings: {flagged_rows:,}.".format(
                        **result.summary
                    )
                ),
                styles["BodyText"],
            ),
            Paragraph(
                "No causal conclusions are inferred. RFM uses fixed, documented thresholds. "
                "Customer metrics exclude unknown IDs. CLI runs preserve originals and exclusions beside reports. "
                "Dashboard uploads remain downloadable from Data Upload. Real UCI data has no cost, category or channel "
                "fields; profit is unavailable and return share describes recorded events.",
                styles["BodyText"],
            ),
        ]
    )

    def footer(canvas, document):
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#6A7D8D"))
        canvas.drawString(42, 22, "InsightFlow | Or Oskar | Analytical snapshot")
        canvas.drawRightString(553, 22, str(document.page))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out.getvalue()
