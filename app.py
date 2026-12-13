"""InsightFlow Streamlit application. Launch from the repository root."""

import json
from html import escape
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from insightflow.analytics import QUESTIONS, SQL_DIR, analyze, ask, connect, explore
from insightflow.insights import insights, ollama_explanations
from insightflow.pipeline import OPTIONAL, REQUIRED, clean_data, read_upload
from insightflow.reports import excel_report, pdf_report

px.defaults.color_discrete_sequence = ["#0E8476", "#3D7599", "#E6AE58", "#7F82AB"]
ROOT = Path(__file__).parent
st.set_page_config(page_title="InsightFlow | Retail intelligence", page_icon="◈", layout="wide")
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"],.stApp {font-family:'DM Sans',sans-serif}
h1,h2,h3 {font-family:'Manrope',sans-serif!important;letter-spacing:-.045em}
.block-container {padding:2.1rem 2.8rem 3rem;max-width:1600px}
[data-testid="stSidebar"] {background:#142D3E;border-right:0}
[data-testid="stSidebar"] * {color:#D7E6EF}
[data-testid="stSidebar"] [role="combobox"] {color:#172C3E!important}
[data-testid="stSidebar"] label {font-size:14px}
[data-testid="stSidebar"] hr {border-color:#355061}
[data-testid="stSidebar"] .stRadio label {padding:8px 4px}
[data-testid="stMetric"] {background:#fff;border:1px solid #DFE7EC;border-radius:14px;padding:20px 22px;min-height:126px}
[data-testid="stMetricLabel"] {color:#687E8E;font-size:13px}
[data-testid="stMetricValue"] {font-family:'Manrope',sans-serif;font-size:23px;font-weight:800;color:#173448}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:14px}
.eyebrow {color:#728694;font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;margin-bottom:10px}
.hero {background:linear-gradient(115deg,#163B48,#115F61);border-radius:18px;padding:28px 32px;color:white;margin:20px 0 24px;position:relative}
.hero h2 {color:white;font-size:29px;margin:0 0 8px;letter-spacing:-1px}
.hero p {color:#BFDDDD;font-size:14px;margin:0;max-width:760px}
.tag {display:inline-block;background:#DFF3EA;color:#12715A;border-radius:20px;padding:5px 11px;font-size:11px;font-weight:700}
.insight {background:white;border:1px solid #DEE7EB;border-left:4px solid #0E8476;border-radius:10px;padding:18px 20px;margin:10px 0}
.insight b {color:#193B4C}.insight p {font-size:13px;color:#627B89;margin:6px 0 0}
.brand {font-family:Manrope,sans-serif;font-weight:800;font-size:25px;color:white;margin-bottom:3px}
.brand small {color:#64CEBE}.sidebar-note {font-size:12px;line-height:1.65;color:#9DB7C6!important}
button[kind="primary"] {border-radius:8px}
[data-testid="stDataFrame"] {border-radius:10px}
div[data-testid="stAlert"] {border-radius:10px}
@media(max-width:800px){.block-container{padding:1rem}.hero{padding:20px}[data-testid="stMetricValue"]{font-size:23px}}
</style>""",
    unsafe_allow_html=True,
)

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


def load_demo(name):
    path = ROOT / (
        "data/real/uci_orders.csv"
        if name == "UCI retail · GBP"
        else "data/synthetic/orders_dirty.csv"
        if name == "Dirty demo · ILS"
        else "data/synthetic/orders_clean.csv"
    )
    return read_upload(path.read_bytes(), path.name)


def processed(raw):
    result = clean_data(raw)
    return result, analyze(result.clean)


def chart(fig, height=330):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=25, b=10),
        font=dict(family="DM Sans", color="#527080", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=["#0E8476", "#3D7599", "#E6AE58", "#7F82AB"],
        legend=dict(orientation="h", y=-0.2),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EAF0F3", zeroline=False)
    st.plotly_chart(fig, width="stretch")


def show_insight(item):
    st.markdown(
        f'<div class="insight"><b>{escape(item["title"])}</b><p>{escape(item["recommendation"])}</p></div>',
        unsafe_allow_html=True,
    )
    with st.expander("Supporting metrics and rule"):
        st.json(item["evidence"])
        st.caption(item["rule"])


with st.sidebar:
    st.markdown('<div class="brand"><small>◈</small> InsightFlow</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-note">RETAIL INTELLIGENCE WORKSPACE</div>', unsafe_allow_html=True
    )
    st.divider()
    page = st.radio("Workspace", PAGES, label_visibility="collapsed")
    st.divider()
    demo = st.selectbox(
        "Active dataset", ["Synthetic retail · ILS", "Dirty demo · ILS", "UCI retail · GBP"]
    )
    if st.session_state.get("uploaded") is not None:
        use_upload = st.toggle("Use uploaded dataset", value=True)
    else:
        use_upload = False
    st.markdown(
        '<br><div class="sidebar-note">BUILT BY OR OSKAR<br>Python · SQL · Business intelligence<br><br>Local analysis. No paid services.</div>',
        unsafe_allow_html=True,
    )

if use_upload:
    raw, source, currency = (
        st.session_state.uploaded,
        st.session_state.upload_name,
        st.session_state.currency,
    )
else:
    raw = load_demo(demo)
    source, currency = demo, "GBP" if demo.startswith("UCI") else "ILS"
try:
    result, full = processed(raw)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.markdown('<div class="eyebrow">Workspace / Retail intelligence</div>', unsafe_allow_html=True)
title_col, badge_col = st.columns([5, 1])
with title_col:
    st.title(page)
    st.caption("Automated Data Analytics & Business Intelligence Platform")
with badge_col:
    st.markdown('<br><span class="tag">● LOCAL WORKSPACE</span>', unsafe_allow_html=True)

data = result.clean.copy()
if data.empty:
    st.warning("No accepted rows. Inspect Data Quality or upload a valid dataset.")
filtered = data
if (
    page
    in [
        "Executive Overview",
        "Sales Analytics",
        "Customer Analytics",
        "SQL Explorer",
        "AI Insights",
        "Reports & Automation",
    ]
    and not data.empty
):
    c1, c2, c3 = st.columns([3, 2, 2])
    dates = c1.date_input(
        "Date range",
        (data.order_date.min().date(), data.order_date.max().date()),
        key="date_" + source,
    )
    categories = c2.multiselect(
        "Categories",
        sorted(data.category.unique()),
        placeholder="All categories",
        key="category_" + source,
    )
    with c3:
        st.caption(f"SOURCE: {source}")
        st.caption(f"{len(data):,} accepted lines · Currency: {currency}")
    if isinstance(dates, tuple) and len(dates) == 2:
        filtered = filtered.loc[
            filtered.order_date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
        ]
    if categories:
        filtered = filtered.loc[filtered.category.isin(categories)]
    st.caption(
        f"Analysis scope: {len(filtered):,} lines. Customer history and cohorts are recalculated within this selection. Boundary months may be partial."
    )
a = analyze(filtered)
k = a["kpis"]


def money(x):
    if x is None:
        return "Unavailable"
    if abs(x) >= 1000000:
        return f"{currency} {x / 1000000:.2f}M"
    return f"{currency} {x:,.0f}"


def pct(x):
    return "Unavailable" if x is None else f"{x:.1%}"


if page == "Executive Overview":
    st.markdown(
        '<div class="hero"><div class="eyebrow" style="color:#89C9C3">PERFORMANCE AT A GLANCE</div><h2>From raw records to business clarity.</h2><p>Track commercial performance, surface data issues and turn verified results into your next business decision.</p></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    for col, label, val in zip(
        cols,
        ["Net revenue", "Gross profit", "Average order value", "Recorded return share"],
        [money(k["revenue"]), money(k["gross_profit"]), money(k["aov"]), pct(k["return_rate"])],
        strict=True,
    ):
        col.metric(label, val)
    left, right = st.columns([1.8, 1])
    with left, st.container(border=True):
        st.subheader("Revenue over time")
        st.caption(f"Monthly net sales · {currency}")
        chart(px.area(a["monthly"], x="month", y="revenue"))
    with right, st.container(border=True):
        st.subheader("Category contribution")
        st.caption("Share of net revenue")
        chart(px.pie(a["categories"], names="category", values="revenue", hole=0.72))
    left, right = st.columns([1.1, 1])
    with left, st.container(border=True):
        st.subheader("Products driving sales")
        st.dataframe(a["products"].head(5), hide_index=True, width="stretch")
    with right:
        st.subheader("Business signals")
        for item in insights(a)[:2]:
            show_insight(item)
    st.caption(
        f"Data quality: {result.summary['quarantined_rows']} quarantined rows, {result.summary['duplicate_rows']} duplicate rows excluded. Originals preserved. Profit requires complete unit costs."
    )

elif page == "Data Upload":
    st.subheader("Bring your retail data")
    st.write(
        "One row per order line. Map your columns to the documented schema, then validate before analysis."
    )
    with st.expander("Required schema and business rules", expanded=True):
        st.write("Required: " + ", ".join(REQUIRED))
        st.write("Optional: " + ", ".join(OPTIONAL))
        st.caption(
            "quantity: positive whole units; unit_price: before discount; discount: fraction 0–1; returned: true/false for a fully returned line. Dates: ISO 8601. IDs: text. One currency per dataset. Costs are per unit. No partial returns. Optional return_mode: line_status (default) or refund_event for separate credits. ISO timestamps use UTC dates."
        )
    file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])
    upload_currency = st.selectbox("Dataset currency", ["ILS", "GBP", "USD", "EUR"])
    if file:
        try:
            incoming = read_upload(file.getvalue(), file.name)
            st.dataframe(incoming.head(8), hide_index=True)
            st.subheader("Column mapping")
            mapping = {}
            columns = st.columns(3)
            for i, target in enumerate(REQUIRED + OPTIONAL):
                options = ["(unmapped)"] + list(incoming.columns)
                choice = columns[i % 3].selectbox(
                    target + (" *" if target in REQUIRED else ""),
                    options,
                    index=options.index(target) if target in options else 0,
                    key="map_" + target,
                )
                if choice != "(unmapped)":
                    mapping[target] = choice
            if st.button("Validate & use dataset", type="primary"):
                if len(set(mapping.values())) != len(mapping):
                    raise ValueError("Each source column can map to only one target.")
                mapped = incoming[[mapping[t] for t in mapping]].rename(
                    columns={v: t for t, v in mapping.items()}
                )
                validated = clean_data(mapped)
                if validated.clean.empty:
                    raise ValueError("No accepted rows. Correct required fields and upload again.")
                st.session_state.uploaded = mapped
                st.session_state.upload_original = file.getvalue()
                st.session_state.upload_name = file.name
                st.session_state.currency = upload_currency
                st.success(
                    f"Validated {len(validated.clean):,} accepted lines. Open Data Quality to inspect the audit trail."
                )
                st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    for name in ["orders_clean.csv", "orders_dirty.csv"]:
        st.download_button(
            "Download " + name, (ROOT / "data/synthetic" / name).read_bytes(), name, "text/csv"
        )
    if use_upload:
        st.download_button(
            "Download untouched uploaded file", st.session_state.upload_original, source
        )

elif page == "Data Quality":
    st.write("Full input audit. Dashboard filters do not alter this report.")
    cols = st.columns(4)
    for col, label, key in zip(
        cols,
        ["Original rows", "Accepted rows", "Quarantined", "Duplicates excluded"],
        ["input_rows", "accepted_rows", "quarantined_rows", "duplicate_rows"],
        strict=True,
    ):
        col.metric(label, result.summary[key])
    st.info(
        "Ambiguous required values and conflicting identifiers are quarantined. High outliers remain in the analysis and are flagged. Missing costs stay missing; profit is suppressed."
    )
    st.json(result.summary, expanded=False)
    tabs = st.tabs(["Transformation log", "Accepted data", "Excluded records", "Original input"])
    for tab, frame in zip(
        tabs, [result.findings, result.clean, result.quarantine, result.original], strict=True
    ):
        with tab:
            st.dataframe(frame, hide_index=True, width="stretch")
    st.download_button("Download audit log", result.findings.to_csv(index=False), "quality_log.csv")
    st.download_button(
        "Download excluded records", result.quarantine.to_csv(index=False), "excluded.csv"
    )

elif page == "Sales Analytics":
    cols = st.columns(4)
    for col, label, val in zip(
        cols,
        ["Orders", "Net revenue", "Gross margin", "Repeat purchase rate"],
        [f"{k['orders']:,.0f}", money(k["revenue"]), pct(k["margin"]), pct(k["repeat_rate"])],
        strict=True,
    ):
        col.metric(label, val)
    tabs = st.tabs(["Performance", "Regions & channels", "Discounts & returns"])
    with tabs[0]:
        chart(px.bar(a["monthly"], x="month", y="revenue"))
        st.dataframe(a["monthly"], hide_index=True, width="stretch")
        st.dataframe(a["categories"], hide_index=True, width="stretch")
    with tabs[1]:
        left_col, right_col = st.columns(2)
        with left_col:
            chart(px.bar(a["regions"], x="region", y="revenue"))
        with right_col:
            chart(px.bar(a["channels"], x="channel", y="revenue"))
    with tabs[2]:
        st.warning(
            "Discount comparisons are observational associations. Product mix, stock and seasonality can affect results."
        )
        st.dataframe(a["discounts"], hide_index=True, width="stretch")
        chart(px.bar(a["returns"], x="category", y="return_rate"))

elif page == "Customer Analytics":
    st.caption(
        f"Known customer-ID coverage: {pct(k['customer_coverage'])}. Unknown IDs excluded. RFM uses the selection’s last date as the reference date."
    )
    left_col, right_col = st.columns(2)
    with left_col:
        st.subheader("RFM segments")
        customers = a["customers"]
        if not customers.empty:
            segments = customers.groupby("segment", as_index=False).agg(
                customers=("customer_id", "count")
            )
            chart(px.bar(segments, x="segment", y="customers"))
    with right_col:
        st.subheader("Monthly customer retention")
        chart(px.line(a["retention"], x="month", y="retention_rate", markers=True))
    st.subheader("Acquisition cohorts")
    cohort = a["cohorts"]
    if not cohort.empty:
        matrix = cohort.pivot(index="cohort", columns="month_number", values="retention")
        matrix.index = pd.to_datetime(matrix.index).strftime("%Y-%m")
        chart(
            px.imshow(
                matrix,
                aspect="auto",
                color_continuous_scale="Teal",
                zmin=0,
                zmax=1,
                labels={
                    "x": "Months since first observed order",
                    "y": "Cohort",
                    "color": "Retention",
                },
            ),
            460,
        )
    st.caption(
        "Unobserved cohort periods remain blank. Cohorts and first purchase dates are limited to the selected data, not lifetime history."
    )
    st.dataframe(a["customers"], hide_index=True, width="stretch")

elif page == "SQL Explorer":
    st.write(
        "Inspect the exact production queries or explore the filtered sales and customers tables."
    )
    st.caption(
        "Single SELECT/WITH only. External access disabled. 1,000-row result limit, 3-second execution timeout, 512 MB database memory limit."
    )
    selected = st.selectbox("SQL portfolio", sorted(p.name for p in SQL_DIR.glob("*.sql")))
    sql = st.text_area("SQL query", (SQL_DIR / selected).read_text(), height=260, key=selected)
    if st.button("Run read-only query", type="primary"):
        try:
            with connect(filtered) as db:
                st.dataframe(explore(db, sql), hide_index=True, width="stretch")
        except ValueError as exc:
            st.error(str(exc))
    st.subheader("Ask your data")
    st.caption(
        "Five supported questions, each mapped to verified SQL. Free-form SQL generation is intentionally constrained."
    )
    question = st.text_input("Business question", next(iter(QUESTIONS)))
    with st.expander("Supported questions"):
        st.write(list(QUESTIONS))
    if st.button("Answer with verified SQL"):
        try:
            with connect(filtered) as db:
                executed, answer = ask(db, question)
            st.code(executed, language="sql")
            st.dataframe(answer, hide_index=True, width="stretch")
        except ValueError as exc:
            st.warning(str(exc))

elif page == "AI Insights":
    st.subheader("Verified signals, visible evidence")
    st.write(
        "Deterministic business rules work offline. Every signal includes the exact supporting values and threshold."
    )
    verified = insights(a)
    for item in verified:
        show_insight(item)
    with st.expander("Optional local Ollama presentation"):
        st.caption(
            "Ollama selects concise or detailed wording from approved evidence-based explanations. It cannot insert generated facts into the report. Install a local model yourself; no paid API is used."
        )
        model = st.text_input("Installed model name", "llama3.2:latest")
        if st.button("Use local model"):
            try:
                with st.spinner("Requesting local presentation choices…"):
                    for text in ollama_explanations(verified, model):
                        st.write(text)
            except Exception:
                st.info(
                    "Ollama or the requested model is unavailable, or its response failed validation. The verified signals above remain available."
                )

elif page == "Reports & Automation":
    st.subheader("Your management briefing, ready to share")
    st.caption(
        "Reports use the current selection. Excel includes the full input quality log and exclusions; cleaned rows and KPIs use the filtered selection. Original uploads remain downloadable from Data Upload."
    )
    if st.button("Generate management reports", type="primary"):
        from dataclasses import replace

        with st.spinner("Preparing Excel and PDF reports…"):
            scoped = replace(result, clean=filtered)
            st.session_state.report_bundle = {
                "xlsx": excel_report(scoped, a, currency, source),
                "pdf": pdf_report(scoped, a, currency, source),
                "scope": f"{source}; {len(filtered)} lines; {currency}",
            }
    if "report_bundle" in st.session_state:
        bundle = st.session_state.report_bundle
        st.caption(
            "Generated snapshot: " + bundle["scope"] + ". Regenerate after changing filters."
        )
        st.download_button("Download Excel workbook", bundle["xlsx"], "insightflow-management.xlsx")
        st.download_button("Download PDF briefing", bundle["pdf"], "insightflow-management.pdf")
    st.divider()
    st.subheader("Automated reporting pipeline")
    st.write(
        "Dataset received → validate → clean → SQL analytics → chart → Excel & PDF → execution history"
    )
    st.code(
        "python -m insightflow.cli run data/synthetic/orders_dirty.csv --output runtime\npython -m insightflow.cli serve --data-dir data/synthetic",
        language="bash",
    )
    workflow = ROOT / "automation/n8n_workflow.json"
    if workflow.exists():
        st.download_button(
            "Download n8n workflow", workflow.read_bytes(), workflow.name, "application/json"
        )
    history = ROOT / "runtime/history.jsonl"
    if history.exists():
        st.subheader("Local execution history")
        st.dataframe(
            pd.DataFrame([json.loads(line) for line in history.read_text().splitlines()]).drop(
                columns=["kpis", "quality"], errors="ignore"
            ),
            hide_index=True,
        )
    else:
        st.info("Run the CLI or n8n workflow to create execution history.")

st.divider()
st.caption(
    "INSIGHTFLOW / OR OSKAR · Transparent calculations. Traceable transformations. Practical business decisions."
)
