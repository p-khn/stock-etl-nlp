from pathlib import Path

from stock_etl.benchmark import run_benchmark



def test_run_benchmark_writes_report(tmp_path: Path) -> None:
    output_path = tmp_path / "benchmark_report.json"
    report = run_benchmark("sample_data/raw/prices/*.csv", output_path, repeat_factor=20)
    assert output_path.exists()
    assert report["benchmark_rows"] > 0
    assert "improvement_pct" in report
