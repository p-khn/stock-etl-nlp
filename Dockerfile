FROM python:3.11-slim
WORKDIR /app
COPY src ./src
COPY sample_data ./sample_data
RUN pip install --no-cache-dir .

CMD ["python", "-m", "stock_etl.cli", "run-pipeline", "--prices-glob", "sample_data/raw/prices/*.csv", "--news-glob", "sample_data/raw/news/*.csv", "--output-dir", "data/processed", "--db-path", "data/warehouse/market_data.sqlite"]
