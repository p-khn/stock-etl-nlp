# stock-etl-nlp

A Python pipeline for extracting, cleaning, enriching, and storing stock market price and news data.

## Overview

`stock-etl-nlp` is a compact data engineering project that combines ETL and lightweight NLP for market data workflows. It ingests stock prices and news records, applies data quality checks, classifies news content, and writes curated outputs to CSV files and a SQLite warehouse.

The project is designed to demonstrate practical work in:
- ETL / ELT workflows
- data cleansing and validation
- analytical storage
- lightweight NLP enrichment
- benchmarking data transformations

## Features

- Load stock price and news data from CSV files
- Clean and validate raw records
- Classify news by sentiment and topic
- Store curated outputs in SQLite and CSV
- Generate quality reports
- Benchmark naive vs. vectorized transformations
- Docker and Docker Compose support
- Test coverage for pipeline behavior

## Tech Stack

- Python
- Pandas
- SQLite
- NLTK
- Docker
- Docker Compose

## Project Structure

```text
sample_data/raw/   # raw stock prices and news files
sql/               # SQL analytics queries
src/stock_etl/     # ETL pipeline and CLI
tests/             # test suite
Dockerfile
docker-compose.yml
Makefile
```

## Quick Start

Run the pipeline locally:

```bash
make run
```

Or with Docker Compose:

```bash
docker compose up --build
```

## CLI Commands

Run the ETL and NLP pipeline:

```bash
python -m stock_etl.cli run-pipeline   --prices-glob "sample_data/raw/prices/*.csv"   --news-glob "sample_data/raw/news/*.csv"   --output-dir data/processed   --db-path data/warehouse/market_data.sqlite
```

Run the benchmark:

```bash
python -m stock_etl.cli benchmark   --prices-glob "sample_data/raw/prices/*.csv"   --output-path data/reports/benchmark_report.json
```

## Outputs

The pipeline produces:
- cleaned price data
- cleaned news data
- classified news outputs
- rejected rows for invalid records
- a quality report
- a SQLite warehouse for downstream analysis


## License

MIT
