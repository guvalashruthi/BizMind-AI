
from typing import Literal

from tools.analytics import (
    get_business_summary,
    analyze_by_dimension,
    analyze_monthly_trends,
    detect_profit_decline
)


def create_business_tools(analytics_df):

    def business_summary() -> dict:
        """Get overall business KPIs."""

        return get_business_summary(analytics_df)

    def dimension_analysis(
        dimension: Literal["product", "region", "category"],
        sort_by: Literal[
            "total_revenue",
            "gross_profit",
            "profit_margin",
            "units_sold",
            "total_orders",
            "revenue_contribution"
        ] = "total_revenue",
        top_n: int = 5
    ) -> list[dict]:
        """Rank products, regions or categories.

        Args:
            dimension: product, region or category.
            sort_by: Ranking metric. Use total_revenue
                for revenue and profit_margin for margin.
            top_n: Number of results, from 1 to 10.
        """

        if type(top_n) is not int or not 1 <= top_n <= 10:
            raise ValueError("top_n must be between 1 and 10.")

        return analyze_by_dimension(
            analytics_df,
            dimension=dimension,
            sort_by=sort_by,
            top_n=top_n
        )

    def monthly_trends() -> list[dict]:
        """Get monthly revenue, profit and growth rates."""

        return analyze_monthly_trends(analytics_df)

    def profitability_alerts() -> list[dict]:
        """Detect gross profit and margin declines.
        Use this tool when asked about declining profit."""

        return detect_profit_decline(analytics_df)

    return {
        "business_summary": business_summary,
        "dimension_analysis": dimension_analysis,
        "monthly_trends": monthly_trends,
        "profitability_alerts": profitability_alerts
    }


def normalize_arguments(tool_name, arguments):

    args = dict(arguments)

    if tool_name == "dimension_analysis":

        dimension_aliases = {
            "products": "product",
            "regions": "region",
            "categories": "category"
        }

        metric_aliases = {
            "revenue": "total_revenue",
            "sales": "total_revenue",
            "profit": "gross_profit",
            "gross_profit_margin": "profit_margin",
            "gross_margin": "profit_margin",
            "margin": "profit_margin",
            "quantity": "units_sold",
            "orders": "total_orders"
        }

        if isinstance(args.get("dimension"), str):

            value = args["dimension"].strip().lower()

            args["dimension"] = dimension_aliases.get(
                value, value
            )

        if isinstance(args.get("sort_by"), str):

            value = args["sort_by"].strip().lower()

            args["sort_by"] = metric_aliases.get(
                value, value
            )

    return args


def execute_tool(registry, tool_name, arguments):

    if tool_name not in registry:
        return {"error": f"Unknown tool: {tool_name}"}

    if not isinstance(arguments, dict):
        return {"error": "Invalid arguments."}

    try:

        arguments = normalize_arguments(
            tool_name, arguments
        )

        return registry[tool_name](**arguments)

    except (ValueError, TypeError) as error:

        return {"error": str(error)}
