# Metric contract

The analytical grain is one uniquely identified order line, in one currency. No conversion, VAT, shipping, overhead or tax estimates are made. Numbers use floating-point arithmetic; display rounding does not change calculations.

## Return conventions

- `line_status` (default): each row describes the original sold line. A fully returned line contributes zero net revenue and zero recognized cost. It remains a recorded order and purchasing activity.
- `refund_event`: a return is a separate credit document. Returned units contribute negative revenue and reverse the supplied cost. Credit-only documents do not count as purchase orders or purchase activity. UCI uses this mode.

Never mix a returned original line and a separate refund for the same units. Partial returns require preprocessing into separate lines. The application cannot reconcile credits to original orders. Return timing follows the source record date.

| Metric | Definition and edge cases |
|---|---|
| Net revenue | Sum of quantity × unit price × (1 − discount), adjusted by the return convention above. Empty data = 0. |
| Gross profit | Revenue less recognized product cost. Unavailable if **any** selected line lacks valid unit cost, including return lines. No overhead or operating-profit claim. |
| Gross margin | Gross profit / net revenue. Undefined when revenue = 0 or costs incomplete. Negative net revenue can make this ratio difficult to interpret. |
| Orders | Distinct purchase order IDs; includes returned original lines in line_status mode. Credit-only refund documents excluded. |
| AOV | Net revenue / purchase orders. Includes refunds in the numerator. Undefined if no purchase orders. |
| Monthly growth | Current calendar month revenue / prior calendar month revenue − 1. Missing intermediate months have 0 revenue. Prior 0 => unavailable. First month unavailable. Boundary months may be partial, so this is not an equal-duration comparison. |
| Repeat purchase rate | Identified customers with > 1 distinct purchase order / all identified purchasing customers in the selection. Unknown IDs excluded. |
| Customer retention | Identified customers active in both current and immediately preceding calendar months / identified customers active in the preceding month. No prior cohort => unavailable. |
| Return rate | Returned units / all recorded units. This is a **recorded returned-unit share**, not returned orders or lifetime product probability. In event mode the denominator includes both purchase and credit units. |
| Cohort retention | Known customers in each first-observed purchase month who purchase in month offset N / original cohort size. Observable periods with no activity = 0. Future periods absent. First-observed month is not necessarily lifetime acquisition. |
| RFM | Recency: days since most recent selected purchase to latest selected data date. Frequency: distinct purchase orders. Monetary: net revenue including recorded refunds. Loyal = frequency ≥ 3 and recency ≤ 90; At risk = recency > 180; New / one-time = frequency = 1; otherwise Returning. Fixed business rules, no trained model. |
| Product/category/region/channel performance | Revenue grouped by recorded dimension. Missing labels = Unknown. Product display name = lexicographically minimum observed name. Rankings use DENSE_RANK. |
| Discount comparison | Recorded discount bands compared by revenue, line count, units per line and booked unit value. Observational association; **no causal lift or elasticity estimate**. |

## Filters, coverage and exclusions

Date and category filters apply before analytics, SQL exploration, insights and report generation. Customer history, cohorts and RFM are recalculated inside this selection. Data Quality always audits the entire active input. Reports contain filtered accepted data and the full input quality log; their source row counts describe the entire input. Uploaded originals remain downloadable from Data Upload. CLI runs preserve exact input bytes with SHA-256.

Missing customer IDs do not share a placeholder customer. Customer coverage = selected lines with an ID / selected lines. Cost coverage = selected lines with valid unit cost / selected lines. Empty denominators are unavailable, not zero. Exact normalized duplicates are excluded with a log; conflicting line IDs and inconsistent order date/customer IDs are quarantined. Required-invalid rows are quarantined individually; remaining lines of that order may still be analyzed, so accepted-order totals can be partial. Inspect exclusions before using results for accounting.

Text labels have whitespace removed and category/region/channel case standardized. This is not a semantic taxonomy resolver. ISO timestamps are normalized to UTC dates. Source row = data row position + 2 for a one-header input; Excel physical row references assume a normal first-row header. Suspicious high quantity/price outliers exceed Q3 + 3 × max(IQR, 10% × Q3); they remain included and flagged.

## Manually calculated reference

Order A has 2 × 100 × 90% = 180 revenue and 80 cost, plus 1 × 50 = 50 revenue and 20 cost. Order B is a fully returned original line with 1 unit, so it contributes zero. Order C has 1 × 100 = 100 revenue and 50 cost. Thus revenue = 330, gross profit = 180, margin = 54.545%, orders = 3, AOV = 110, returned-unit share = 1/5 = 20%, repeat rate = 1/2 = 50%. January revenue = 230; February = 100; growth = −56.522%. The executable fixture is `tests/conftest.py`.
