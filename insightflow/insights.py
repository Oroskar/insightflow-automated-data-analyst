"""Rules emit evidence, never invented causes. Ollama can select approved wording."""

import json
from urllib.request import Request, urlopen


def insights(a):
    result = []

    def add(title, evidence, recommendation, rule):
        result.append(
            {"title": title, "evidence": evidence, "recommendation": recommendation, "rule": rule}
        )

    m = a["monthly"]
    if len(m) >= 2:
        prev, now = m.iloc[-2], m.iloc[-1]
        growth = now.growth_pct
        if growth == growth and abs(growth) >= 0.1:
            add(
                "Revenue changed materially",
                {
                    "previous_revenue": float(prev.revenue),
                    "latest_revenue": float(now.revenue),
                    "change_pct": float(growth),
                },
                "Check period completeness, order volume and channel mix before attributing a cause.",
                "Absolute month-over-month change >= 10%; boundary months may be partial",
            )
        if (
            now.margin == now.margin
            and prev.margin == prev.margin
            and now.margin < prev.margin - 0.03
        ):
            add(
                "Gross margin declined",
                {"previous_margin": float(prev.margin), "latest_margin": float(now.margin)},
                "Review discounts, product mix and recorded costs.",
                "Margin fell by > 3 percentage points",
            )
        if now.return_rate > prev.return_rate + 0.02:
            add(
                "Return activity increased",
                {"previous_rate": float(prev.return_rate), "latest_rate": float(now.return_rate)},
                "Inspect product-level returns and validate the return recording process.",
                "Returned-unit share rose by > 2 percentage points",
            )
        if now.customer_count < prev.customer_count * 0.8 and prev.customer_count > 0:
            add(
                "Fewer identified customers purchased",
                {
                    "previous_customers": float(prev.customer_count),
                    "latest_customers": float(now.customer_count),
                },
                "Check customer-ID coverage and acquisition channels.",
                "Known customers declined > 20%",
            )
    p = a["products"]
    if len(p) > 1:
        low = p.loc[p.revenue < p.revenue.median() * 0.5]
        if not low.empty:
            row = low.iloc[-1]
            add(
                "Product revenue below peer median",
                {
                    "product_id": str(row.product_id),
                    "revenue": float(row.revenue),
                    "peer_median": float(p.revenue.median()),
                },
                "Check availability and selling days before changing assortment.",
                "Product revenue < 50% of observed product median",
            )
    daily = a["daily"]
    anomalies = daily.loc[daily.unusual == 1]
    if not anomalies.empty:
        row = anomalies.iloc[-1]
        add(
            "Unusual daily sales",
            {
                "date": str(row.day),
                "revenue": float(row.revenue),
                "prior_7_day_mean": float(row.prior_mean),
            },
            "Review source records and calendar effects. This rule does not establish a cause.",
            "At least 7 observed days; > 3 prior standard deviations (floor 1)",
        )
    if not result:
        add(
            "No rule thresholds crossed",
            {k: v for k, v in a["kpis"].items() if v is not None},
            "Continue monitoring. No detected signal is not proof of stable performance.",
            "No supported deterministic alert met its threshold",
        )
    return result


def ollama_explanations(verified, model="llama3.2:latest"):
    """Use local AI only to choose a concise or detailed approved explanation.

    The model cannot insert numbers, facts or unverified prose into the UI.
    """
    prompt = {
        "task": "For each insight choose concise or detailed. Return JSON {choices: [...]}. "
        "Use detailed if evidence needs context. Never generate additional facts.",
        "verified_insights": verified,
    }
    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(
            {
                "model": model,
                "prompt": json.dumps(prompt),
                "stream": False,
                "options": {"temperature": 0},
                "format": {
                    "type": "object",
                    "properties": {
                        "choices": {
                            "type": "array",
                            "items": {"type": "string", "enum": ["concise", "detailed"]},
                            "minItems": len(verified),
                            "maxItems": len(verified),
                        }
                    },
                    "required": ["choices"],
                    "additionalProperties": False,
                },
            }
        ).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=30) as response:
        choices = json.loads(json.loads(response.read())["response"])["choices"]
    if len(choices) != len(verified) or any(c not in ["concise", "detailed"] for c in choices):
        raise ValueError("Local model returned an unsupported response; use verified rule output.")
    return [
        v["recommendation"]
        if c == "concise"
        else f"{v['title']}. {v['recommendation']} Evidence rule: {v['rule']}."
        for v, c in zip(verified, choices, strict=True)
    ]
