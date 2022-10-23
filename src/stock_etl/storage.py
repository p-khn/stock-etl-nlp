from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


class Warehouse:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)

    def close(self) -> None:
        self.connection.close()

    def initialize(self) -> None:
        cursor = self.connection.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS dim_company (
                ticker TEXT PRIMARY KEY,
                company_name TEXT NOT NULL,
                market TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS fact_daily_prices (
                trade_date TEXT NOT NULL,
                ticker TEXT NOT NULL,
                company_name TEXT NOT NULL,
                open_price REAL NOT NULL,
                high_price REAL NOT NULL,
                low_price REAL NOT NULL,
                close_price REAL NOT NULL,
                volume INTEGER NOT NULL,
                market TEXT NOT NULL,
                daily_return_pct REAL NOT NULL,
                traded_value REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rejected_price_rows (
                trade_date TEXT,
                ticker TEXT,
                company_name TEXT,
                open_price REAL,
                high_price REAL,
                low_price REAL,
                close_price REAL,
                volume INTEGER,
                market TEXT,
                rejection_reason TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS fact_news (
                published_at TEXT NOT NULL,
                ticker TEXT NOT NULL,
                headline TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT NOT NULL,
                url TEXT NOT NULL,
                headline_length INTEGER NOT NULL,
                content_length INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rejected_news_rows (
                published_at TEXT,
                ticker TEXT,
                headline TEXT,
                content TEXT,
                source TEXT,
                url TEXT,
                rejection_reason TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS fact_news_classification (
                published_at TEXT NOT NULL,
                ticker TEXT NOT NULL,
                headline TEXT NOT NULL,
                source TEXT NOT NULL,
                url TEXT NOT NULL,
                sentiment_label TEXT NOT NULL,
                topic_label TEXT NOT NULL,
                sentiment_score REAL NOT NULL,
                positive_hits INTEGER NOT NULL,
                negative_hits INTEGER NOT NULL,
                token_count INTEGER NOT NULL,
                top_nouns TEXT NOT NULL,
                top_verbs TEXT NOT NULL
            );
            """
        )
        self.connection.commit()

    def replace_table(self, table_name: str, df: pd.DataFrame) -> None:
        df.to_sql(table_name, self.connection, if_exists="replace", index=False)
        self.connection.commit()
        logger.info("Wrote %s row(s) into %s", len(df), table_name)

    def create_indexes(self) -> None:
        cursor = self.connection.cursor()
        cursor.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_prices_ticker_date ON fact_daily_prices(ticker, trade_date);
            CREATE INDEX IF NOT EXISTS idx_news_ticker_time ON fact_news(ticker, published_at);
            CREATE INDEX IF NOT EXISTS idx_classification_ticker ON fact_news_classification(ticker);
            """
        )
        self.connection.commit()


def write_csv_outputs(output_dir: Path, tables: dict[str, pd.DataFrame]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    name_map = {
        "fact_daily_prices": "prices_clean.csv",
        "rejected_price_rows": "rejected_prices.csv",
        "fact_news": "news_clean.csv",
        "rejected_news_rows": "rejected_news.csv",
        "fact_news_classification": "news_classified.csv",
        "dim_company": "dim_company.csv",
    }
    for table_name, df in tables.items():
        output_path = output_dir / name_map[table_name]
        df.to_csv(output_path, index=False)
        logger.info("Wrote %s", output_path)
