from __future__ import annotations

import argparse
import json
from pathlib import Path

from stock_etl.benchmark import run_benchmark
from stock_etl.config import PipelineConfig
from stock_etl.logging_config import configure_logging
from stock_etl.pipeline import run_pipeline



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Malaysia stock ETL and NLP pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run-pipeline", help="Run the ETL + NLP pipeline")
    run_parser.add_argument("--prices-glob", required=True)
    run_parser.add_argument("--news-glob", required=False)
    run_parser.add_argument("--output-dir", default="data/processed")
    run_parser.add_argument("--db-path", default="data/warehouse/market_data.sqlite")
    run_parser.add_argument("--report-dir", default="data/reports")
    run_parser.add_argument("--log-level", default="INFO")

    benchmark_parser = subparsers.add_parser("benchmark", help="Benchmark naive vs vectorized ETL")
    benchmark_parser.add_argument("--prices-glob", required=True)
    benchmark_parser.add_argument("--output-path", default="data/reports/benchmark_report.json")
    benchmark_parser.add_argument("--log-level", default="INFO")

    return parser



def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.log_level)

    if args.command == "run-pipeline":
        config = PipelineConfig(
            prices_glob=args.prices_glob,
            news_glob=args.news_glob,
            output_dir=Path(args.output_dir),
            db_path=Path(args.db_path),
            report_dir=Path(args.report_dir),
        )
        result = run_pipeline(config)
        print(json.dumps(result, indent=2))
        return

    if args.command == "benchmark":
        result = run_benchmark(args.prices_glob, Path(args.output_path))
        print(json.dumps(result, indent=2))
        return

    raise ValueError(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    main()
