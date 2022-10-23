from __future__ import annotations

from pathlib import Path

import pandas as pd

from stock_etl.config import PipelineConfig
from stock_etl.extract import load_news, load_prices
from stock_etl.nlp import enrich_news
from stock_etl.quality import build_quality_report, write_quality_report
from stock_etl.storage import Warehouse, write_csv_outputs
from stock_etl.transform_news import cleanse_news
from stock_etl.transform_prices import cleanse_prices



def build_dim_company(prices_df: pd.DataFrame) -> pd.DataFrame:
    columns = ["ticker", "company_name", "market"]
    dim_company = prices_df[columns].drop_duplicates().sort_values("ticker").reset_index(drop=True)
    return dim_company


def run_pipeline(config: PipelineConfig) -> dict[str, object]:
    raw_prices = load_prices(config.prices_glob)
    raw_news = load_news(config.news_glob)

    price_result = cleanse_prices(raw_prices)
    news_result = cleanse_news(raw_news)
    classified_news = enrich_news(news_result.valid)
    dim_company = build_dim_company(price_result.valid)

    warehouse = Warehouse(config.db_path)
    warehouse.initialize()
    warehouse.replace_table("dim_company", dim_company)
    warehouse.replace_table("fact_daily_prices", price_result.valid)
    warehouse.replace_table("rejected_price_rows", price_result.rejected)
    warehouse.replace_table("fact_news", news_result.valid)
    warehouse.replace_table("rejected_news_rows", news_result.rejected)
    warehouse.replace_table("fact_news_classification", classified_news)
    warehouse.create_indexes()
    warehouse.close()

    tables = {
        "dim_company": dim_company,
        "fact_daily_prices": price_result.valid,
        "rejected_price_rows": price_result.rejected,
        "fact_news": news_result.valid,
        "rejected_news_rows": news_result.rejected,
        "fact_news_classification": classified_news,
    }
    write_csv_outputs(config.output_dir, tables)

    quality_report = build_quality_report(
        price_stats=price_result.stats,
        news_stats=news_result.stats,
        classified_count=len(classified_news),
    )
    write_quality_report(quality_report, config.report_dir / "quality_report.json")

    return {
        "quality_report": quality_report,
        "output_dir": str(config.output_dir),
        "db_path": str(config.db_path),
    }
