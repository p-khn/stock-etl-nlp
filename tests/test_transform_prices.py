import pandas as pd

from stock_etl.transform_prices import cleanse_prices



def test_cleanse_prices_splits_valid_and_rejected() -> None:
    df = pd.DataFrame(
        [
            {
                "trade_date": "2026-03-24",
                "ticker": " MAYBANK ",
                "company_name": "Malayan Banking Bhd",
                "open": "10.00",
                "high": "10.20",
                "low": "9.90",
                "close": "10.10",
                "volume": "1,000",
                "market": "BURSA",
            },
            {
                "trade_date": "2026-03-24",
                "ticker": " MAYBANK ",
                "company_name": "Malayan Banking Bhd",
                "open": "10.00",
                "high": "10.20",
                "low": "9.90",
                "close": "10.10",
                "volume": "1,000",
                "market": "BURSA",
            },
            {
                "trade_date": "2026-03-24",
                "ticker": "BROKEN",
                "company_name": "Broken Bhd",
                "open": "-1",
                "high": "0.5",
                "low": "0.1",
                "close": "0.2",
                "volume": "100",
                "market": "BURSA",
            },
        ]
    )

    result = cleanse_prices(df)

    assert len(result.valid) == 1
    assert len(result.rejected) == 1
    assert result.stats["duplicates_removed"] == 1
    assert result.valid.iloc[0]["ticker"] == "MAYBANK"
    assert "traded_value" in result.valid.columns
