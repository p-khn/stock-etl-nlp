from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from stock_etl.utils import normalize_text, parse_datetime_series


@dataclass(slots=True)
class NewsTransformResult:
    valid: pd.DataFrame
    rejected: pd.DataFrame
    stats: dict[str, int]


REQUIRED_NEWS_COLUMNS = ["published_at", "ticker", "headline", "content", "source", "url"]


def cleanse_news(df: pd.DataFrame) -> NewsTransformResult:
    working = df.copy()
    working.columns = [column.strip().lower() for column in working.columns]

    missing_columns = [column for column in REQUIRED_NEWS_COLUMNS if column not in working.columns]
    if missing_columns:
        raise ValueError(f"Missing required news columns: {missing_columns}")

    original_rows = len(working)
    working["published_at"] = parse_datetime_series(working["published_at"])
    for column in ["ticker", "headline", "content", "source", "url"]:
        working[column] = working[column].map(normalize_text)

    working["ticker"] = working["ticker"].str.upper()
    working.loc[working["content"].eq(""), "content"] = working["headline"]

    deduped = working.drop_duplicates(subset=["published_at", "ticker", "headline"], keep="last").copy()
    duplicates_removed = original_rows - len(deduped)

    deduped["rejection_reason"] = ""
    deduped.loc[deduped["published_at"].isna(), "rejection_reason"] += "invalid_published_at;"
    deduped.loc[deduped["ticker"].eq(""), "rejection_reason"] += "missing_ticker;"
    deduped.loc[deduped["headline"].eq(""), "rejection_reason"] += "missing_headline;"

    rejected = deduped[deduped["rejection_reason"] != ""].copy()
    valid = deduped[deduped["rejection_reason"] == ""].copy()

    valid["headline_length"] = valid["headline"].str.len()
    valid["content_length"] = valid["content"].str.len()
    valid["published_at"] = valid["published_at"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    valid = valid.sort_values(["published_at", "ticker"]).reset_index(drop=True)

    if not rejected.empty:
        rejected["published_at"] = rejected["published_at"].astype(str)

    stats = {
        "input_rows": int(original_rows),
        "duplicates_removed": int(duplicates_removed),
        "valid_rows": int(len(valid)),
        "rejected_rows": int(len(rejected)),
    }
    return NewsTransformResult(valid=valid, rejected=rejected, stats=stats)
