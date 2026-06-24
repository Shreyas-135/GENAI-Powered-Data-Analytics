from __future__ import annotations

import os
import re

from .database import get_schema_context


DEFAULT_SQL = """
SELECT
  campaign,
  channel,
  ROUND(SUM(spend), 2) AS total_spend,
  ROUND(SUM(revenue), 2) AS total_revenue,
  ROUND((SUM(revenue) - SUM(spend)) / SUM(spend), 3) AS roi,
  SUM(conversions) AS conversions
FROM campaign_performance
GROUP BY campaign, channel
ORDER BY roi DESC
LIMIT 5;
""".strip()


def clean_sql(sql: str) -> str:
    sql = re.sub(r"```(?:sql)?", "", sql, flags=re.IGNORECASE).replace("```", "").strip()
    sql = sql.rstrip(";") + ";"
    if not sql.lower().lstrip().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    blocked = [" insert ", " update ", " delete ", " drop ", " alter ", " create ", " pragma "]
    lowered = f" {sql.lower()} "
    if any(token in lowered for token in blocked):
        raise ValueError("The generated SQL contains a blocked operation.")
    return sql


def generate_sql(question: str) -> tuple[str, str]:
    if os.getenv("OPENAI_API_KEY"):
        try:
            return clean_sql(_generate_with_langchain(question)), "GPT + LangChain"
        except Exception:
            return _generate_locally(question), "Local fallback"
    return _generate_locally(question), "Local fallback"


def _generate_with_langchain(question: str) -> str:
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You generate safe SQLite SELECT queries for a BI assistant. "
                "Return SQL only. Do not include markdown. Use the provided schema.",
            ),
            ("human", "Schema:\n{schema}\n\nQuestion: {question}"),
        ]
    )
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = prompt | model
    response = chain.invoke({"schema": get_schema_context(), "question": question})
    return response.content


def _generate_locally(question: str) -> str:
    q = question.lower()

    if "channel" in q and ("revenue" in q or "sales" in q):
        return """
SELECT
  channel,
  ROUND(SUM(revenue), 2) AS total_revenue,
  ROUND(SUM(spend), 2) AS total_spend,
  ROUND((SUM(revenue) - SUM(spend)) / SUM(spend), 3) AS roi
FROM campaign_performance
GROUP BY channel
ORDER BY total_revenue DESC;
""".strip()

    if "cost per acquisition" in q or "cpa" in q:
        return """
SELECT
  campaign,
  channel,
  ROUND(SUM(spend) / SUM(conversions), 2) AS cpa,
  ROUND(SUM(spend), 2) AS total_spend,
  SUM(conversions) AS conversions
FROM campaign_performance
GROUP BY campaign, channel
ORDER BY cpa ASC;
""".strip()

    if "conversion" in q and "region" in q:
        return """
SELECT
  region,
  SUM(clicks) AS clicks,
  SUM(conversions) AS conversions,
  ROUND(1.0 * SUM(conversions) / SUM(clicks), 4) AS conversion_rate
FROM campaign_performance
GROUP BY region
ORDER BY conversion_rate DESC;
""".strip()

    if "roi" in q or "return" in q or "highest" in q or "best" in q:
        return DEFAULT_SQL

    if "spend" in q:
        return """
SELECT
  campaign,
  channel,
  ROUND(SUM(spend), 2) AS total_spend,
  ROUND(SUM(revenue), 2) AS total_revenue,
  ROUND((SUM(revenue) - SUM(spend)) / SUM(spend), 3) AS roi
FROM campaign_performance
GROUP BY campaign, channel
ORDER BY total_spend DESC;
""".strip()

    return DEFAULT_SQL

