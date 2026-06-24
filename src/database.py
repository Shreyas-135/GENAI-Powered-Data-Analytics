from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "campaign_performance.csv"
DB_PATH = ROOT_DIR / "work" / "campaigns.db"


def load_campaign_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    df["roi"] = ((df["revenue"] - df["spend"]) / df["spend"]).round(4)
    df["conversion_rate"] = (df["conversions"] / df["clicks"]).round(4)
    df["cpa"] = (df["spend"] / df["conversions"]).round(2)
    return df


def initialize_database() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    load_campaign_data().to_sql("campaign_performance", conn, if_exists="replace", index=False)
    return conn


def run_sql(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)


def get_schema_context() -> str:
    return """
Table: campaign_performance
Columns:
- date: campaign week date
- campaign: marketing campaign name
- channel: marketing platform/channel
- region: sales region
- spend: campaign spend in dollars
- revenue: attributed revenue in dollars
- clicks: ad or message clicks
- impressions: campaign impressions
- conversions: customer conversions
- roi: return on investment, calculated as (revenue - spend) / spend
- conversion_rate: conversions / clicks
- cpa: cost per acquisition, calculated as spend / conversions
""".strip()

