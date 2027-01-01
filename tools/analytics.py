
import pandas as pd
import numpy as np

REQUIRED_COLUMNS = [
    "order_id",
    "date",
    "product",
    "category",
    "region",
    "quantity",
    "unit_price",
    "unit_cost"
]


def validate_columns(df):
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return True

def clean_data(df):
    validate_columns(df)

    df = df.copy()

    df = df.drop_duplicates()

    text_columns = [
        "order_id", "product", "category", "region"
    ]

    for col in text_columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    for col in ["product", "category", "region"]:
        df[col] = df[col].str.title()

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    numeric_columns = [
        "quantity", "unit_price", "unit_cost"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df[numeric_columns] = df[numeric_columns].replace(
        [np.inf, -np.inf], np.nan
    )

    df = df.dropna(subset=REQUIRED_COLUMNS)

    df = df[
        (df["quantity"] > 0) &
        (df["quantity"] % 1 == 0) &
        (df["unit_price"] >= 0) &
        (df["unit_cost"] >= 0)
    ]

    df = df.drop_duplicates()

    if df.empty:
        raise ValueError("No valid sales records remain.")

    return df.reset_index(drop=True)



def add_business_metrics(df):
    df = df.copy()

    df["revenue"] = (
        df["quantity"] * df["unit_price"]
    )

    df["cogs"] = (
        df["quantity"] * df["unit_cost"]
    )

    df["gross_profit"] = (
        df["revenue"] - df["cogs"]
    )

    safe_revenue = df["revenue"].replace(0, np.nan)

    df["profit_margin"] = (
        df["gross_profit"] / safe_revenue
    ) * 100

    df["month"] = (
        df["date"].dt.to_period("M").astype(str)
    )

    return df



def get_business_summary(df: pd.DataFrame) -> dict:
    total_revenue = float(df["revenue"].sum())

    total_cogs = float(df["cogs"].sum())

    gross_profit = total_revenue - total_cogs

    total_orders = int(df["order_id"].nunique())

    units_sold = int(df["quantity"].sum())

    unique_products = int(df["product"].nunique())

    unique_regions = int(df["region"].nunique())

    gross_margin = (
        (gross_profit / total_revenue) * 100
        if total_revenue > 0
        else None
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0
        else None
    )

    return {
        "total_revenue": round(total_revenue, 2),
        "total_cogs": round(total_cogs, 2),
        "gross_profit": round(gross_profit, 2),
        "gross_profit_margin": (
            round(gross_margin, 2)
            if gross_margin is not None
            else None
        ),
        "total_orders": total_orders,
        "units_sold": units_sold,
        "unique_products": unique_products,
        "unique_regions": unique_regions,
        "average_order_value": (
            round(average_order_value, 2)
            if average_order_value is not None
            else None
        )
    }


def analyze_products(
    df: pd.DataFrame,
    sort_by: str = "total_revenue",
    top_n: int = 5
) -> list[dict]:

    return analyze_by_dimension(
        df,
        dimension="product",
        sort_by=sort_by,
        top_n=top_n
    )



def analyze_by_dimension(
    df: pd.DataFrame,
    dimension: str,
    sort_by: str = "total_revenue",
    top_n: int = 10
) -> list[dict]:

    allowed_dimensions = [
        "product", "region", "category"
    ]

    allowed_metrics = [
        "total_revenue",
        "gross_profit",
        "profit_margin",
        "units_sold",
        "revenue_contribution",
        "total_orders"
    ]

    if dimension not in allowed_dimensions:
        raise ValueError("Invalid dimension.")

    if sort_by not in allowed_metrics:
        raise ValueError("Invalid sorting metric.")

    if type(top_n) is not int or top_n < 1:
        raise ValueError("Invalid top_n.")

    summary = (
        df.groupby(dimension, as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            total_cogs=("cogs", "sum"),
            gross_profit=("gross_profit", "sum"),
            units_sold=("quantity", "sum"),
            total_orders=("order_id", "nunique")
        )
    )

    safe_revenue = summary["total_revenue"].replace(
        0, np.nan
    )

    summary["profit_margin"] = (
        summary["gross_profit"] / safe_revenue
    ) * 100

    total_revenue = df["revenue"].sum()

    summary["revenue_contribution"] = (
        summary["total_revenue"] / total_revenue * 100
        if total_revenue > 0
        else np.nan
    )

    summary = summary.sort_values(
        by=[sort_by, dimension],
        ascending=[False, True],
        na_position="last"
    ).head(top_n)

    summary = summary.round(2).astype(object)

    summary = summary.where(
        pd.notna(summary), None
    )

    return summary.to_dict(orient="records")



def analyze_monthly_trends(
    df: pd.DataFrame
) -> list[dict]:

    monthly = (
        df.groupby("month", as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            total_cogs=("cogs", "sum"),
            gross_profit=("gross_profit", "sum"),
            total_orders=("order_id", "nunique"),
            units_sold=("quantity", "sum")
        )
        .sort_values("month")
        .reset_index(drop=True)
    )

    safe_revenue = monthly["total_revenue"].replace(
        0, np.nan
    )

    monthly["profit_margin"] = (
        monthly["gross_profit"] / safe_revenue
    ) * 100

    monthly["revenue_growth_pct"] = (
        monthly["total_revenue"]
        .pct_change(fill_method=None) * 100
    )

    previous_profit = monthly["gross_profit"].shift(1)

    monthly["profit_growth_pct"] = (
        monthly["gross_profit"]
        .pct_change(fill_method=None) * 100
    ).where(previous_profit > 0)

    monthly["margin_change_pp"] = (
        monthly["profit_margin"].diff()
    )

    periods = pd.PeriodIndex(
        monthly["month"], freq="M"
    )

    month_numbers = pd.Series(
        periods.asi8, index=monthly.index
    )

    consecutive = month_numbers.diff().eq(1)

    change_columns = [
        "revenue_growth_pct",
        "profit_growth_pct",
        "margin_change_pp"
    ]

    monthly.loc[
        ~consecutive, change_columns
    ] = np.nan

    monthly = monthly.replace(
        [np.inf, -np.inf], np.nan
    )

    monthly = monthly.round(2).astype(object)

    monthly = monthly.where(
        pd.notna(monthly), None
    )

    return monthly.to_dict(orient="records")



def detect_profit_decline(
    df: pd.DataFrame
) -> list[dict]:

    monthly = pd.DataFrame(
        analyze_monthly_trends(df)
    )

    alerts = []

    for i in range(1, len(monthly)):

        current = monthly.iloc[i]
        previous = monthly.iloc[i - 1]

        current_month = pd.Period(
            current["month"], freq="M"
        )

        previous_month = pd.Period(
            previous["month"], freq="M"
        )

        if current_month.ordinal - previous_month.ordinal != 1:
            continue

        revenue_change = (
            current["total_revenue"]
            - previous["total_revenue"]
        )

        profit_change = (
            current["gross_profit"]
            - previous["gross_profit"]
        )

        issues = []

        if revenue_change > 0 and profit_change < 0:
            issues.append(
                "Revenue increased but gross profit declined."
            )

        elif profit_change < 0:
            issues.append(
                "Gross profit declined."
            )

        margin_change = current["margin_change_pp"]

        if pd.notna(margin_change) and margin_change < 0:
            issues.append(
                "Gross profit margin decreased."
            )

        if issues:
            alerts.append({
                "month": str(current["month"]),
                "previous_month": str(previous["month"]),
                "revenue_change": round(float(revenue_change), 2),
                "gross_profit_change": round(float(profit_change), 2),
                "margin_change_pp": (
                    float(margin_change)
                    if pd.notna(margin_change)
                    else None
                ),
                "issues": issues
            })

    return alerts


def analyze_by_dimension(
    df: pd.DataFrame,
    dimension: str,
    sort_by: str = "total_revenue",
    top_n: int = 10
) -> list[dict]:

    if dimension not in ["product", "region", "category"]:
        raise ValueError("Invalid dimension.")

    allowed_metrics = [
        "total_revenue",
        "gross_profit",
        "profit_margin",
        "units_sold",
        "total_orders",
        "revenue_contribution"
    ]

    if sort_by not in allowed_metrics:
        raise ValueError("Invalid sorting metric.")

    if type(top_n) is not int or top_n < 1:
        raise ValueError("Invalid top_n.")

    summary = df.groupby(
        dimension, as_index=False
    ).agg(
        total_revenue=("revenue", "sum"),
        total_cogs=("cogs", "sum"),
        gross_profit=("gross_profit", "sum"),
        units_sold=("quantity", "sum"),
        total_orders=("order_id", "nunique")
    )

    summary["profit_margin"] = (
        summary["gross_profit"]
        / summary["total_revenue"].replace(0, np.nan)
    ) * 100

    total = df["revenue"].sum()

    summary["revenue_contribution"] = (
        summary["total_revenue"] / total * 100
        if total > 0 else np.nan
    )

    summary = summary.sort_values(
        [sort_by, dimension],
        ascending=[False, True],
        na_position="last"
    ).head(top_n)

    summary = summary.round(2).astype(object)

    return summary.where(
        pd.notna(summary), None
    ).to_dict(orient="records")



def analyze_monthly_trends(
    df: pd.DataFrame
) -> list[dict]:

    monthly = df.groupby(
        "month", as_index=False
    ).agg(
        total_revenue=("revenue", "sum"),
        total_cogs=("cogs", "sum"),
        gross_profit=("gross_profit", "sum"),
        units_sold=("quantity", "sum")
    ).sort_values("month").reset_index(drop=True)

    monthly["profit_margin"] = (
        monthly["gross_profit"]
        / monthly["total_revenue"].replace(0, np.nan)
    ) * 100

    monthly["revenue_growth_pct"] = (
        monthly["total_revenue"]
        .pct_change(fill_method=None) * 100
    )

    previous_profit = monthly["gross_profit"].shift(1)

    monthly["profit_growth_pct"] = (
        monthly["gross_profit"]
        .pct_change(fill_method=None) * 100
    ).where(previous_profit > 0)

    monthly["margin_change_pp"] = (
        monthly["profit_margin"].diff()
    )

    periods = pd.PeriodIndex(
        monthly["month"], freq="M"
    )

    consecutive = pd.Series(
        periods.asi8, index=monthly.index
    ).diff().eq(1)

    monthly.loc[~consecutive, [
        "revenue_growth_pct",
        "profit_growth_pct",
        "margin_change_pp"
    ]] = np.nan

    monthly = monthly.replace(
        [np.inf, -np.inf], np.nan
    )

    monthly = monthly.round(2).astype(object)

    return monthly.where(
        pd.notna(monthly), None
    ).to_dict(orient="records")



def detect_profit_decline(
    df: pd.DataFrame
) -> list[dict]:

    monthly = analyze_monthly_trends(df)

    alerts = []

    for previous, current in zip(
        monthly, monthly[1:]
    ):

        current_period = pd.Period(
            current["month"], freq="M"
        )

        previous_period = pd.Period(
            previous["month"], freq="M"
        )

        if current_period.ordinal - previous_period.ordinal != 1:
            continue

        revenue_change = (
            current["total_revenue"]
            - previous["total_revenue"]
        )

        profit_change = (
            current["gross_profit"]
            - previous["gross_profit"]
        )

        issues = []

        if revenue_change > 0 and profit_change < 0:
            issues.append(
                "Revenue increased but gross profit declined."
            )

        elif profit_change < 0:
            issues.append(
                "Gross profit declined."
            )

        margin_change = current["margin_change_pp"]

        if margin_change is not None and margin_change < 0:
            issues.append(
                "Gross profit margin decreased."
            )

        if issues:
            alerts.append({
                "month": current["month"],
                "revenue_change": round(revenue_change, 2),
                "gross_profit_change": round(profit_change, 2),
                "margin_change_pp": margin_change,
                "issues": issues
            })

    return alerts
