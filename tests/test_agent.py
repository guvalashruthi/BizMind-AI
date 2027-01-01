
import pandas as pd
import pytest

from types import SimpleNamespace

from agent.business_tools import (
    create_business_tools,
    normalize_arguments,
    execute_tool
)

from agent.core import run_agent
from tools.analytics import (
    clean_data,
    add_business_metrics
)


@pytest.fixture
def sample_df():

    df = pd.DataFrame([
        {
            "order_id": "1",
            "date": "2026-01-01",
            "product": "Laptop",
            "category": "Electronics",
            "region": "South",
            "quantity": 2,
            "unit_price": 50000,
            "unit_cost": 40000
        }
    ])

    return add_business_metrics(clean_data(df))


def test_metric_normalization():

    result = normalize_arguments(
        "dimension_analysis",
        {"sort_by": "revenue"}
    )

    assert result["sort_by"] == "total_revenue"


def test_margin_normalization():

    result = normalize_arguments(
        "dimension_analysis",
        {"sort_by": "gross_profit_margin"}
    )

    assert result["sort_by"] == "profit_margin"


def test_dimension_normalization():

    result = normalize_arguments(
        "dimension_analysis",
        {"dimension": "products"}
    )

    assert result["dimension"] == "product"


def test_unknown_tool(sample_df):

    registry = create_business_tools(sample_df)

    result = execute_tool(
        registry,
        "delete_database",
        {}
    )

    assert "error" in result


def test_invalid_top_n(sample_df):

    registry = create_business_tools(sample_df)

    result = execute_tool(
        registry,
        "dimension_analysis",
        {"dimension": "product", "top_n": -1}
    )

    assert "error" in result


def test_business_summary_tool(sample_df):

    registry = create_business_tools(sample_df)

    result = execute_tool(
        registry,
        "business_summary",
        {}
    )

    assert result["total_revenue"] == 100000
    assert result["gross_profit"] == 20000


def test_dataset_isolation(sample_df):

    second_df = sample_df.copy()

    second_df["quantity"] = 4

    second_df = add_business_metrics(second_df)

    registry_one = create_business_tools(sample_df)
    registry_two = create_business_tools(second_df)

    assert registry_one["business_summary"]()[
        "total_revenue"
    ] == 100000

    assert registry_two["business_summary"]()[
        "total_revenue"
    ] == 200000


def test_agent_tool_execution(sample_df, monkeypatch):

    tool_call = SimpleNamespace(
        function=SimpleNamespace(
            name="business_summary",
            arguments={}
        )
    )

    responses = iter([
        SimpleNamespace(
            message=SimpleNamespace(
                content="",
                tool_calls=[tool_call]
            ),
            done_reason="stop"
        ),
        SimpleNamespace(
            message=SimpleNamespace(
                content="Revenue is INR 100000.",
                tool_calls=[]
            ),
            done_reason="stop"
        )
    ])

    monkeypatch.setattr(
        "agent.core.client.chat",
        lambda **kwargs: next(responses)
    )

    result = run_agent(
        "What is my revenue?",
        sample_df
    )

    assert len(result["trace"]) == 1

    assert result["trace"][0]["tool"] == "business_summary"

    assert result["trace"][0]["result"][
        "total_revenue"
    ] == 100000

    assert "100000" in result["answer"]
