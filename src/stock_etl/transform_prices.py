from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from stock_etl.utils import normalize_text, parse_datetime_series, to_numeric_series


@dataclass(slots=True)
class PriceTransformResult:
    valid: pd.DataFrame
    rejected: pd.DataFrame
    stats: dict[str, int]


REQUIRED_PRICE_COLUMNS = [
    "trade_date",
    "ticker",
    "company_name",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "market",
]


def cleanse_prices(df: pd.DataFrame) -> PriceTransformResult:
    working = df.copy()
    working.columns = [column.strip().lower() for column in working.columns]

    missing_columns = [column for column in REQUIRED_PRICE_COLUMNS if column not in working.columns]
    if missing_columns:
        raise ValueError(f"Missing required price columns: {missing_columns}")

    original_rows = len(working)
    working["trade_date"] = parse_datetime_series(working["trade_date"])
    for column in ["ticker", "company_name", "market"]:
        working[column] = working[column].map(normalize_text).str.upper()

    working["company_name"] = working["company_name"].str.title()

    for column in ["open", "high", "low", "close", "volume"]:
        working[column] = to_numeric_series(working[column])

    working["volume"] = working["volume"].astype("Int64")
    deduped = working.drop_duplicates(subset=["trade_date", "ticker"], keep="last").copy()
    duplicates_removed = original_rows - len(deduped)

    deduped["rejection_reason"] = ""
    deduped.loc[deduped["trade_date"].isna(), "rejection_reason"] += "invalid_trade_date;"
    deduped.loc[deduped["ticker"].eq(""), "rejection_reason"] += "missing_ticker;"

    numeric_required = ["open", "high", "low", "close", "volume"]
    for column in numeric_required:
        deduped.loc[deduped[column].isna(), "rejection_reason"] += f"missing_{column};"

    deduped.loc[(deduped["open"] <= 0) | (deduped["close"] <= 0), "rejection_reason"] += "non_positive_price;"
    deduped.loc[(deduped["low"] > deduped["high"]), "rejection_reason"] += "low_above_high;"
    deduped.loc[(deduped["close"] < deduped["low"]) | (deduped["close"] > deduped["high"]), "rejection_reason"] += "close_outside_range;"
    deduped.loc[deduped["volume"] < 0, "rejection_reason"] += "negative_volume;"

    rejected = deduped[deduped["rejection_reason"] != ""].copy()
    valid = deduped[deduped["rejection_reason"] == ""].copy()

    valid = valid.sort_values(["ticker", "trade_date"])
    valid["daily_return_pct"] = (
        valid.groupby("ticker")["close"].pct_change().fillna(0).mul(100).round(4)
    )
    valid["traded_value"] = (valid["close"] * valid["volume"]).round(2)
    valid["trade_date"] = valid["trade_date"].dt.date.astype(str)

    if not rejected.empty:
        rejected["trade_date"] = rejected["trade_date"].astype(str)

    valid = valid.rename(
        columns={
            "open": "open_price",
            "high": "high_price",
            "low": "low_price",
            "close": "close_price",
        }
    )
    rejected = rejected.rename(
        columns={
            "open": "open_price",
            "high": "high_price",
            "low": "low_price",
            "close": "close_price",
        }
    )

    stats = {
        "input_rows": int(original_rows),
        "duplicates_removed": int(duplicates_removed),
        "valid_rows": int(len(valid)),
        "rejected_rows": int(len(rejected)),
    }
    return PriceTransformResult(valid=valid, rejected=rejected, stats=stats)
