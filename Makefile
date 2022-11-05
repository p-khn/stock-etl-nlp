.PHONY: install test lint run benchmark

install:
	python -m pip install -e .[dev]

test:
	pytest

lint:
	ruff check src tests

run:
	python -m stock_etl.cli run-pipeline --prices-glob "sample_data/raw/prices/*.csv" --news-glob "sample_data/raw/news/*.csv" --output-dir data/processed --db-path data/warehouse/market_data.sqlite

benchmark:
	python -m stock_etl.cli benchmark --prices-glob "sample_data/raw/prices/*.csv" --output-path data/reports/benchmark_report.json
