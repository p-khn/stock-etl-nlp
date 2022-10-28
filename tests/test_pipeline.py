import json
from pathlib import Path
import sqlite3

from stock_etl.config import PipelineConfig
from stock_etl.pipeline import run_pipeline



def test_run_pipeline_creates_outputs(tmp_path: Path) -> None:
    output_dir = tmp_path / "processed"
    report_dir = tmp_path / "reports"
    db_path = tmp_path / "warehouse" / "market_data.sqlite"

    config = PipelineConfig(
        prices_glob="sample_data/raw/prices/*.csv",
        news_glob="sample_data/raw/news/*.csv",
        output_dir=output_dir,
        db_path=db_path,
        report_dir=report_dir,
    )

    result = run_pipeline(config)

    assert (output_dir / "prices_clean.csv").exists()
    assert (output_dir / "news_classified.csv").exists()
    assert (report_dir / "quality_report.json").exists()
    assert db_path.exists()

    report = json.loads((report_dir / "quality_report.json").read_text(encoding="utf-8"))
    assert report["prices"]["valid_rows"] >= 1
    assert report["news"]["valid_rows"] >= 1

    connection = sqlite3.connect(db_path)
    try:
        count = connection.execute("SELECT COUNT(*) FROM fact_news_classification").fetchone()[0]
    finally:
        connection.close()
    assert count >= 1
    assert result["db_path"].endswith("market_data.sqlite")
