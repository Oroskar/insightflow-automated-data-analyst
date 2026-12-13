import pandas as pd
import pytest


@pytest.fixture
def reference():
    return pd.DataFrame(
        [
            dict(
                line_id="L1",
                order_id="A",
                order_date="2025-01-10",
                customer_id="C1",
                product_id="P1",
                category="Home",
                quantity=2,
                unit_price=100,
                unit_cost=40,
                discount=0.1,
                returned=False,
            ),
            dict(
                line_id="L2",
                order_id="A",
                order_date="2025-01-10",
                customer_id="C1",
                product_id="P2",
                category="Lifestyle",
                quantity=1,
                unit_price=50,
                unit_cost=20,
                discount=0,
                returned=False,
            ),
            dict(
                line_id="L3",
                order_id="B",
                order_date="2025-02-10",
                customer_id="C1",
                product_id="P1",
                category="Home",
                quantity=1,
                unit_price=200,
                unit_cost=100,
                discount=0,
                returned=True,
            ),
            dict(
                line_id="L4",
                order_id="C",
                order_date="2025-02-11",
                customer_id="C2",
                product_id="P2",
                category="Lifestyle",
                quantity=1,
                unit_price=100,
                unit_cost=50,
                discount=0,
                returned=False,
            ),
        ]
    )
