from __future__ import annotations

import pandas as pd


def format_currency(value: float) -> str:
    return f"${value:,.0f}"


def build_answer(question: str, result: pd.DataFrame) -> str:
    if result.empty:
        return "No matching campaign records were found for that question."

    row = result.iloc[0]
    q = question.lower()

    if "cpa" in q or "cost per acquisition" in q:
        return (
            f"{row['campaign']} has the lowest CPA at ${row['cpa']:,.2f}. "
            f"It generated {int(row['conversions']):,} conversions from {format_currency(row['total_spend'])} in spend."
        )

    if "conversion" in q and "region" in q:
        return (
            f"{row['region']} has the strongest conversion rate at {row['conversion_rate']:.2%}, "
            f"with {int(row['conversions']):,} conversions from {int(row['clicks']):,} clicks."
        )

    if "channel" in q and "revenue" in q:
        return (
            f"{row['channel']} generated the most revenue at {format_currency(row['total_revenue'])}. "
            f"Its ROI was {row['roi']:.1%}."
        )

    if "roi" in result.columns:
        return (
            f"{row['campaign']} generated the highest ROI at {row['roi']:.1%}. "
            f"It produced {format_currency(row['total_revenue'])} revenue on {format_currency(row['total_spend'])} spend."
        )

    return "The query completed successfully. Review the result table and chart for the detailed breakdown."


def metric_cards(df: pd.DataFrame) -> dict[str, str]:
    spend = df["spend"].sum()
    revenue = df["revenue"].sum()
    conversions = int(df["conversions"].sum())
    roi = (revenue - spend) / spend
    return {
        "Total Revenue": format_currency(revenue),
        "Total Spend": format_currency(spend),
        "Blended ROI": f"{roi:.1%}",
        "Conversions": f"{conversions:,}",
    }

