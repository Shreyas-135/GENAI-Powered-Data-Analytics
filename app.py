from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.database import get_schema_context, initialize_database, load_campaign_data, run_sql
from src.insights import build_answer, metric_cards
from src.sql_generator import generate_sql


st.set_page_config(
    page_title="GenAI BI Assistant",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_connection():
    return initialize_database()


@st.cache_data
def get_data():
    return load_campaign_data()


conn = get_connection()
campaign_df = get_data()

st.title("GenAI-Powered Business Intelligence Assistant")
st.caption("Ask campaign performance questions in plain English and inspect the SQL-backed answer.")

with st.sidebar:
    st.header("Dataset")
    selected_regions = st.multiselect("Regions", sorted(campaign_df["region"].unique()), default=sorted(campaign_df["region"].unique()))
    selected_channels = st.multiselect("Channels", sorted(campaign_df["channel"].unique()), default=sorted(campaign_df["channel"].unique()))
    st.divider()
    st.subheader("Example questions")
    examples = [
        "Which campaign generated highest ROI?",
        "Show revenue by channel.",
        "What is the cost per acquisition by campaign?",
        "Which region had the best conversion rate?",
    ]
    selected_example = st.radio("Choose one", examples, label_visibility="collapsed")

filtered_df = campaign_df[
    campaign_df["region"].isin(selected_regions) & campaign_df["channel"].isin(selected_channels)
]

metric_values = metric_cards(filtered_df)
cols = st.columns(4)
for col, (label, value) in zip(cols, metric_values.items()):
    col.metric(label, value)

tab_ask, tab_dashboard, tab_schema = st.tabs(["Assistant", "Dashboard", "SQL Schema"])

with tab_ask:
    question = st.text_input("Business question", value=selected_example)
    ask = st.button("Generate insight", type="primary")

    if ask or question:
        sql, generation_mode = generate_sql(question)
        result = run_sql(conn, sql)
        answer = build_answer(question, result)

        st.success(answer)
        st.caption(f"SQL generation mode: {generation_mode}")

        left, right = st.columns([1.1, 0.9])
        with left:
            st.subheader("Generated SQL")
            st.code(sql, language="sql")
        with right:
            st.subheader("Result")
            st.dataframe(result, use_container_width=True, hide_index=True)

        if not result.empty:
            numeric_columns = result.select_dtypes("number").columns.tolist()
            label_columns = [column for column in result.columns if column not in numeric_columns]
            if numeric_columns and label_columns:
                chart = px.bar(
                    result,
                    x=label_columns[0],
                    y=numeric_columns[0],
                    color=label_columns[1] if len(label_columns) > 1 else label_columns[0],
                    title=f"{numeric_columns[0].replace('_', ' ').title()} by {label_columns[0].replace('_', ' ').title()}",
                )
                chart.update_layout(height=420, margin=dict(l=10, r=10, t=60, b=10))
                st.plotly_chart(chart, use_container_width=True)

with tab_dashboard:
    campaign_summary = (
        filtered_df.groupby(["campaign", "channel"], as_index=False)
        .agg(spend=("spend", "sum"), revenue=("revenue", "sum"), conversions=("conversions", "sum"))
    )
    campaign_summary["roi"] = (campaign_summary["revenue"] - campaign_summary["spend"]) / campaign_summary["spend"]

    left, right = st.columns(2)
    with left:
        roi_chart = px.bar(
            campaign_summary.sort_values("roi", ascending=False),
            x="campaign",
            y="roi",
            color="channel",
            title="ROI by Campaign",
        )
        roi_chart.update_layout(yaxis_tickformat=".0%", height=420, margin=dict(l=10, r=10, t=60, b=10))
        st.plotly_chart(roi_chart, use_container_width=True)

    with right:
        revenue_chart = px.pie(
            campaign_summary,
            names="channel",
            values="revenue",
            title="Revenue Share by Channel",
            hole=0.45,
        )
        revenue_chart.update_layout(height=420, margin=dict(l=10, r=10, t=60, b=10))
        st.plotly_chart(revenue_chart, use_container_width=True)

    st.subheader("Campaign Performance Data")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

with tab_schema:
    st.code(get_schema_context(), language="text")
    st.info("The assistant only executes SELECT queries against the campaign_performance table.")

