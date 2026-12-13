# InsightFlow

### Automated Data Analytics & Business Intelligence Platform

[![Tests and lint](https://github.com/Oroskar/insightflow-automated-data-analyst/actions/workflows/ci.yml/badge.svg)](https://github.com/Oroskar/insightflow-automated-data-analyst/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB)
![DuckDB SQL](https://img.shields.io/badge/DuckDB-SQL-172C3E)
[![License MIT](https://img.shields.io/badge/Code-MIT-0E8476)](LICENSE)

**A local retail analytics workspace by Or Oskar.** Upload orders, inspect data quality, explore verified SQL results and generate management reports. Built as a portfolio project for student Data Analyst, BI, Product Analyst and Data Operations roles.

![Retail performance dashboard with live calculated sales metrics](docs/screenshots/sales-analytics.jpg)

<details>
<summary>View the executive overview</summary>

![Executive dashboard](docs/screenshots/executive-overview.jpg)

</details>

[60-second demo](#try-it-in-60-seconds) · [KPI definitions](docs/KPI_DEFINITIONS.md) · [SQL portfolio](sql/README.md) · [Sample PDF](reports/samples/management.pdf) · [Sample Excel](reports/samples/management.xlsx)

## Business problem

Raw sales exports often contain duplicates, inconsistent labels and invalid values. Repeating cleanup and KPI calculations manually makes results difficult to audit. InsightFlow runs one reusable pipeline from input to dashboard and reports, with an untouched source, visible transformations and a documented metric contract.

It is an analytics and automation application. No predictive model is trained. No paid API, cloud subscription or hosting is required.

## Try it in 60 seconds

1. Launch the application and open **Executive Overview**. The synthetic demo loads automatically.
2. Select **Dirty demo · ILS**, then **Data Quality**. Inspect the original, accepted, quarantined and duplicate records with a row-level log.
3. Open **SQL Explorer**, run a production query and ask one of the five supported questions.
4. Open **Reports & Automation** and generate an Excel workbook and PDF briefing.
5. Switch to **UCI retail · GBP**. Profit becomes unavailable because the real source has no costs.

![Application walkthrough](docs/screenshots/demo.gif)

## Installation and launch

Tested locally on Apple Silicon with Python 3.12.16. Python 3.12 is recommended. The repository includes all demo CSV data, so no initial dataset download is needed.

```bash
git clone https://github.com/Oroskar/insightflow-automated-data-analyst.git
cd insightflow-automated-data-analyst
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://127.0.0.1:8501. If using uv: `uv venv --python 3.12` followed by `uv pip install -r requirements.txt`. Run commands from the repository root. The application binds to localhost. For validation use `pytest -q`, `ruff check .` and `ruff format --check .`.

## Product capabilities

| Page | What you can do |
|---|---|
| Executive Overview | Read pipeline-derived KPIs, revenue trends, category contribution, product rankings and supported signals |
| Data Upload | Upload CSV/XLSX, map required and optional columns, select currency, validate and download the original upload |
| Data Quality | Compare row counts, inspect every transformation, see excluded records, review accepted data and export the audit |
| Sales Analytics | Explore monthly performance, growth, category margin, regions, channels, discounts and returns |
| Customer Analytics | Inspect repeat purchases, calendar-month retention, acquisition cohorts and rule-based RFM segments |
| SQL Explorer | Inspect 15 real analytical queries, run constrained read-only SQL and use five verified question templates |
| AI Insights | Review deterministic alerts with evidence and thresholds; optionally use local Ollama to select approved wording |
| Reports & Automation | Download generated Excel/PDF snapshots, obtain the n8n workflow and inspect local execution history |

Date and category filters are applied before calculations. Cohorts and customer history are recalculated within the selection; boundary months may be partial. All KPI values come from actual input and SQL results.

## Architecture

```mermaid
flowchart LR
    A[CSV or XLSX] --> B[Schema mapping and validation]
    B --> C[Pandas cleaning and audit]
    C --> D[DuckDB facts and SQL]
    C --> E[Original input and quarantine]
    D --> F[Streamlit and Plotly]
    D --> G[Verified insight rules]
    G --> H[Optional local Ollama presentation]
    D --> I[Excel and PDF reports]
    J[CLI or local n8n request] --> B
    I --> K[Run folder and execution history]
```

One Python package owns data validation, SQL, insight rules and reporting. The UI and CLI call the same functions. The reporting HTTP adapter exists only for local n8n integration, without a separate analytics service or cloud dependency.

## Data contract and provenance

Each row represents one uniquely identified order line, with a single currency per input. Required columns:

| Column | Contract |
|---|---|
| line_id, order_id, product_id | Nonempty identifiers, preserved as text. line_id must be unique |
| order_date | ISO date or ISO timestamp (normalized to UTC date) |
| quantity | Positive whole units |
| unit_price | Finite nonnegative pre-discount unit price |
| discount | Fraction from 0 to 1, explicitly supplied |
| returned | true/false, yes/no, or 1/0; full-line returns only |

Optional: customer_id, product_name, category, region, channel, unit_cost, return_mode. Costs must be finite and nonnegative. Missing dimensions display Unknown; unknown customers do not share a fabricated ID. Missing costs suppress profit. `return_mode` defaults to `line_status`; `refund_event` represents separate negative credit events. See [the full metric contract](docs/KPI_DEFINITIONS.md) before adapting another source.

**Real data:** 21,583 source lines from 1,000 seeded sampled invoices in Chen's UCI Online Retail dataset, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No invented costs, profit, channel or category data. The invoice sample includes unmatched credits and is not a market-representative benchmark. [Source, licensing, transformations and limitations](docs/DATA_SOURCES.md).

**Synthetic data:** 2,400 fictional orders and 4,826 lines, with products, customer IDs, unit costs, discounts, regions, channels and returns. Clean and deliberately dirty files remain separate from UCI. Reproduce with `python -m scripts.generate_samples`.

## SQL portfolio

The SQL directory contains 15 executable business queries with business questions: executive KPIs, month-over-month revenue, ranked products, categories, regions, channels, RFM, cohorts, retention, discount associations, returns, daily anomalies, customer revenue attribution, best month and frequent customers.

```sql
-- Ranking without collapsing equal performers into arbitrary order
SELECT product_id, sum(revenue) revenue,
       DENSE_RANK() OVER (ORDER BY sum(revenue) DESC) revenue_rank
FROM sales
GROUP BY product_id;
```

Production queries demonstrate JOINs, CTEs, CASE WHEN, aggregations, calendar generation, LAG and window baselines. The explorer accepts one SELECT/WITH statement, disables external access and locks database configuration. Results are limited to 1,000 rows, with a three-second query interrupt and 512 MB database memory limit. This is for a trusted local user, not an Internet SQL sandbox.

## Automation and reports

```bash
python -m insightflow.cli run data/synthetic/orders_dirty.csv --output runtime
```

Each execution preserves the exact input and hash, writes cleaned and excluded data, calculates metrics, creates a monthly chart and Excel/PDF reports, and records UTC start/end timestamps, duration, counts, errors and outcomes. The local HTTP receiver lets n8n submit new datasets from a configured directory. The importable workflow includes a manual trigger and a disabled optional daily trigger. [Run n8n locally](automation/README.md).

An actual successful n8n execution is recorded in [execution_evidence.json](automation/execution_evidence.json). No email or external sharing is performed. Reports are static analytical snapshots; regenerate after changing data or filters.

- [Download sample management PDF](reports/samples/management.pdf)
- [Download sample management Excel](reports/samples/management.xlsx)
- [Read the sample execution receipt](reports/samples/execution.json)

## Testing and measured performance

The suite covers schema validation, missing/invalid values, duplicate and conflict handling, manually calculated KPIs, zero/empty data, every SQL portfolio query, safe exploration, reports, formula injection defense, workflow success/error history, insight grounding and Streamlit page/filter/report behavior. GitHub Actions runs lint, format and tests on push and pull requests. [Verification details](docs/VERIFICATION.md).

Measured cleaning plus analytics on this Apple Silicon Mac, Python 3.12.16, three trials per size:

| Input lines | Median seconds |
|---:|---:|
| 1,000 | 0.0303 |
| 10,000 | 0.0481 |
| 50,000 | 0.1393 |

These measurements exclude generation, file I/O, dashboard rendering and report generation. They are observations on this machine, not performance guarantees. [All trial measurements](docs/benchmarks.json). Reproduce with `python -m scripts.benchmark`.

## Repository map

```text
app.py                 Eight Streamlit pages
insightflow/           Cleaning, analytics, insights, reports and CLI
sql/                   15 analytical queries and explanations
tests/                 Unit, integration and Streamlit rendering tests
automation/            Importable n8n workflow and execution evidence
scripts/               Sample generation, UCI adapter and benchmark
data/synthetic/        Clean and dirty fictional retail data
data/real/             Licensed UCI source subset, adapter output and manifest
reports/samples/       Downloadable real generated reports
docs/                  KPI contract, sources, verification and benchmark evidence
.github/workflows/     Tests and lint CI
```

## Known limitations

- Local single-user product; no user accounts, hosted deployment or organizational permissions.
- One currency per input, with user-selected labels and no conversion or automatic currency validation.
- Full-line returns only; no partial-refund reconciliation, credit-to-order matching, VAT, shipping or operating expenses.
- Required-invalid lines are quarantined individually, so accepted portions of an order may remain. Review quality exclusions before relying on order totals.
- Missing costs suppress profit; missing customer IDs reduce cohort/RFM coverage. Source history may be incomplete.
- Discount and anomaly findings identify associations and review priorities, not causes or forecasts.
- Ask Your Data intentionally supports five exact questions; unsupported questions are rejected.
- Ollama's live model is optional. Its output is constrained to choosing approved wording; no unrestricted generated explanation or SQL is shown.
- n8n receives a named local file; there is no folder watcher, external notification or active schedule by default.
- Uploads are capped at 25 MB / 500,000 rows. Only CSV and first-sheet XLSX inputs are supported.
- Python floating-point arithmetic is suitable for analytical demonstration, not a financial ledger.


## License

Code and synthetic data: MIT, © 2026 Or Oskar. UCI source and adapted real sample: CC BY 4.0 with attribution, detailed in [DATA_SOURCES.md](docs/DATA_SOURCES.md).

Validation on 13 December 2026: **78 tests passed on GitHub Actions**, Ruff lint and formatting passed. A fresh anonymous public clone installed all pinned dependencies, passed 78 tests and launched successfully in the browser. [CI run](https://github.com/Oroskar/insightflow-automated-data-analyst/actions/runs/49149039138) · [Full verification evidence](docs/VERIFICATION.md).
