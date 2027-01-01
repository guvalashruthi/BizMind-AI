
import hashlib
import io

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from tools.analytics import (
    clean_data,
    add_business_metrics,
    get_business_summary,
    analyze_by_dimension,
    analyze_monthly_trends,
    detect_profit_decline
)

from agent.core import run_agent


# PAGE CONFIGURATION

st.set_page_config(
    page_title="BizMind AI",
    page_icon="📊",
    layout="wide"
)
CSS_PATH = (
    Path(__file__).resolve().parent
    / "assets"
    / "style.css"
)

st.markdown(
    f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)

st.title("📊 BizMind")
st.caption("Your local AI-powered business analyst")


# SIDEBAR

st.sidebar.header("Data Workspace")

uploaded_file = st.sidebar.file_uploader(
    "Upload your sales CSV",
    type=["csv"]
)

currency = st.sidebar.selectbox(
    "Dataset currency",
    ["INR", "USD", "EUR", "GBP"]
)

symbols = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
    "GBP": "£"
}

symbol = symbols[currency]

DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "sales.csv"
)


# DATA LOADING AND VALIDATION

try:

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()
        filename = uploaded_file.name

    else:

        file_bytes = DATA_PATH.read_bytes()
        filename = DATA_PATH.name

    if len(file_bytes) > 10 * 1024 * 1024:
        raise ValueError("CSV must be smaller than 10 MB.")

    raw_df = pd.read_csv(
        io.BytesIO(file_bytes)
    )

    cleaned_df = clean_data(raw_df)

    analytics_df = add_business_metrics(
        cleaned_df
    )

except Exception as error:

    st.error(f"Unable to process dataset: {error}")
    st.stop()


# DATASET IDENTITY

dataset_id = hashlib.sha256(
    file_bytes
).hexdigest()

workspace_id = f"{dataset_id}:{currency}"

if st.session_state.get("workspace_id") != workspace_id:

    st.session_state.workspace_id = workspace_id

    st.session_state.messages = []


# SIDEBAR DATA QUALITY

st.sidebar.success(f"Loaded: {filename}")

st.sidebar.metric(
    "Original records",
    len(raw_df)
)

st.sidebar.metric(
    "Valid records",
    len(cleaned_df)
)

st.sidebar.metric(
    "Rejected records",
    len(raw_df) - len(cleaned_df)
)

st.sidebar.caption(
    "Currency selection labels values; "
    "it does not convert exchange rates."
)

if st.sidebar.button("Clear AI conversation"):

    st.session_state.messages = []


# ANALYTICAL RESULTS

summary = get_business_summary(analytics_df)

monthly = pd.DataFrame(
    analyze_monthly_trends(analytics_df)
)

products = pd.DataFrame(
    analyze_by_dimension(
        analytics_df,
        dimension="product",
        top_n=10
    )
)

regions = pd.DataFrame(
    analyze_by_dimension(
        analytics_df,
        dimension="region",
        top_n=10
    )
)

alerts = detect_profit_decline(analytics_df)


# FORMATTING

def money(value):

    if value is None:
        return "N/A"

    return f"{symbol}{value:,.2f}"


def percentage(value):

    if value is None:
        return "N/A"

    return f"{value:.2f}%"


# KPI CARDS

st.subheader("Executive Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Revenue",
    money(summary["total_revenue"])
)

c2.metric(
    "Gross Profit",
    money(summary["gross_profit"])
)

c3.metric(
    "Gross Margin",
    percentage(summary["gross_profit_margin"])
)

c4.metric(
    "Total Orders",
    summary["total_orders"]
)


# DASHBOARD TABS

overview, performance, insights, ai_chat, dataset = st.tabs([
    "Overview",
    "Performance",
    "Business Insights",
    "AI Analyst",
    "Dataset"
])


# OVERVIEW TAB

with overview:

    st.subheader("Monthly Business Performance")

    fig = px.line(
        monthly,
        x="month",
        y=["total_revenue", "gross_profit"],
        markers=True,
        title="Revenue and Gross Profit"
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title=currency,
        legend_title="Metric"
    )
    fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#151E2E",
    plot_bgcolor="#151E2E",
    font_color="#F1F5F9"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    margin_fig = px.line(
        monthly,
        x="month",
        y="profit_margin",
        markers=True,
        title="Gross Profit Margin Trend"
    )

    margin_fig.update_layout(
        yaxis_title="Margin (%)"
    )

    st.plotly_chart(
        margin_fig,
        use_container_width=True
    )

    st.dataframe(
        monthly,
        use_container_width=True,
        hide_index=True
    )


# PERFORMANCE TAB

with performance:

    ranking_metric = st.selectbox(
        "Rank by",
        [
            "total_revenue",
            "gross_profit",
            "profit_margin",
            "units_sold"
        ]
    )

    ranked_products = pd.DataFrame(
        analyze_by_dimension(
            analytics_df,
            dimension="product",
            sort_by=ranking_metric,
            top_n=10
        )
    )

    ranked_regions = pd.DataFrame(
        analyze_by_dimension(
            analytics_df,
            dimension="region",
            sort_by=ranking_metric,
            top_n=10
        )
    )

    left, right = st.columns(2)

    with left:

        product_fig = px.bar(
            ranked_products,
            x="product",
            y=ranking_metric,
            color="product",
            title="Product Performance"
        )

        st.plotly_chart(
            product_fig,
            use_container_width=True
        )

    with right:

        region_fig = px.bar(
            ranked_regions,
            x="region",
            y=ranking_metric,
            color="region",
            title="Regional Performance"
        )

        st.plotly_chart(
            region_fig,
            use_container_width=True
        )

    st.subheader("Product Breakdown")

    st.dataframe(
        ranked_products,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Regional Breakdown")

    st.dataframe(
        ranked_regions,
        use_container_width=True,
        hide_index=True
    )


# BUSINESS INSIGHTS TAB

with insights:

    st.subheader("Automated Profitability Alerts")

    st.caption(
        "These alerts are calculated by Python, "
        "not generated by the language model."
    )

    if not alerts:

        st.success(
            "No profit or margin declines detected "
            "between available consecutive months."
        )

    for alert in alerts:

        with st.container(border=True):

            st.markdown(
                f"### {alert['month']}"
            )

            for issue in alert["issues"]:

                st.warning(issue)

            a, b, c = st.columns(3)

            a.metric(
                "Revenue Change",
                money(alert["revenue_change"])
            )

            b.metric(
                "Gross Profit Change",
                money(alert["gross_profit_change"])
            )

            margin_change = alert["margin_change_pp"]

            c.metric(
                "Margin Change",
                (
                    f"{margin_change:.2f} pp"
                    if margin_change is not None
                    else "N/A"
                )
            )


# AI CHAT TAB

with ai_chat:

    st.subheader("Ask BizMind")

    st.caption(
        "Powered by local Qwen3 through Ollama. "
        "Verify AI interpretations against tool results."
    )

    def show_trace(trace):

        if trace:

            with st.expander("View tool execution logs"):

                for item in trace:

                    st.markdown(
                        f"**Step {item['step']} — "
                        f"{item['tool']}**"
                    )

                    st.caption("Original arguments")
                    st.json(item["original_arguments"])

                    st.caption("Executed arguments")
                    st.json(item["arguments"])

                    st.caption("Calculated result")
                    st.json(item["result"])


    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            show_trace(
                message.get("trace", [])
            )


    question = st.chat_input(
        "Ask a question about your business..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "BizMind is analyzing your data..."
                ):

                    result = run_agent(
                        question,
                        analytics_df,
                        currency
                    )

                st.markdown(result["answer"])

                show_trace(result["trace"])

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "trace": result["trace"]
                })

            except Exception as error:

                st.error(
                    f"AI request failed: {error}"
                )


# DATASET TAB

with dataset:

    st.subheader("Processed Business Dataset")

    st.dataframe(
        analytics_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download processed CSV",
        data=analytics_df.to_csv(index=False),
        file_name="bizmind_processed.csv",
        mime="text/csv"
    )
