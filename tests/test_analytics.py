
import pandas as pd
import pytest
import json

from tools.analytics import (
    clean_data,
    add_business_metrics,
    get_business_summary,
    analyze_by_dimension,
    analyze_monthly_trends,
    detect_profit_decline
)


@pytest.fixture
def sample_data():

    df = pd.DataFrame({
        "order_id": [1, 2],
        "date": ["2026-01-01", "2026-02-01"],
        "product": ["Laptop", "Laptop"],
        "category": ["Electronics", "Electronics"],
        "region": ["South", "North"],
        "quantity": [2, 3],
        "unit_price": [1000, 1000],
        "unit_cost": [600, 900]
    })

    return add_business_metrics(clean_data(df))


def test_total_revenue(sample_data):

    result = get_business_summary(sample_data)

    assert result["total_revenue"] == 5000


def test_gross_profit(sample_data):

    result = get_business_summary(sample_data)

    assert result["gross_profit"] == 1100


def test_profit_margin(sample_data):

    result = get_business_summary(sample_data)

    assert result["gross_profit_margin"] == pytest.approx(22)


def test_regional_analysis(sample_data):

    result = analyze_by_dimension(
        sample_data, "region"
    )

    assert len(result) == 2

    assert result[0]["region"] == "North"


def test_invalid_dimension(sample_data):

    with pytest.raises(ValueError):

        analyze_by_dimension(
            sample_data, "invalid"
        )


def test_monthly_growth(sample_data):

    result = analyze_monthly_trends(sample_data)

    assert result[0]["revenue_growth_pct"] is None

    assert result[1]["revenue_growth_pct"] == pytest.approx(50)


def test_profit_decline(sample_data):

    alerts = detect_profit_decline(sample_data)

    assert len(alerts) == 1

    assert alerts[0]["month"] == "2026-02"

    assert alerts[0]["gross_profit_change"] == -500


def test_json_serialization(sample_data):

    result = analyze_monthly_trends(sample_data)

    json.dumps(result, allow_nan=False)
