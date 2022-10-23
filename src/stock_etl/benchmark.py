from __future__ import annotations

from pathlib import Path
from time import perf_counter
import json

import pandas as pd

from stock_etl.extract import load_prices
from stock_etl.transform_prices import cleanse_prices
from stock_etl.utils import to_numeric_series



def _naive_transform(df: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    for row in df.to_dict(orient="records"):
        try:
            close_price = float(str(row["close"]).replace(",", ""))
            volume = int(float(str(row["volume"]).replace(",", "")))
            traded_value = close_price * volume
        except Exception:
            traded_value = None
        records.append({**row, "traded_value": traded_value})
    return pd.DataFrame.from_records(records)



def _vectorized_transform(df: pd.DataFrame) -> pd.DataFrame:
    working = df.copy()
    working["close"] = to_numeric_series(working["close"])
    working["volume"] = to_numeric_series(working["volume"])
    working["traded_value"] = working["close"] * working["volume"]
    return working



def run_benchmark(prices_glob: str, output_path: Path, repeat_factor: int = 500) -> dict[str, float | int]:
    base_df = load_prices(prices_glob)
    benchmark_df = pd.concat([base_df] * repeat_factor, ignore_index=True)

    start = perf_counter()
    _naive_transform(benchmark_df)
    naive_seconds = perf_counter() - start

    start = perf_counter()
    _vectorized_transform(benchmark_df)
    vectorized_seconds = perf_counter() - start

    improvement_pct = 0.0
    if naive_seconds > 0:
        improvement_pct = round((naive_seconds - vectorized_seconds) / naive_seconds * 100, 2)

    report = {
        "benchmark_rows": int(len(benchmark_df)),
        "naive_seconds": round(naive_seconds, 4),
        "vectorized_seconds": round(vectorized_seconds, 4),
        "improvement_pct": improvement_pct,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
