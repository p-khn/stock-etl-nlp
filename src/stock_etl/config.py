from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class PipelineConfig:
    prices_glob: str
    news_glob: str
    output_dir: Path = Path("data/processed")
    db_path: Path = Path("data/warehouse/market_data.sqlite")
    report_dir: Path = Path("data/reports")
