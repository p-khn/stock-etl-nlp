from __future__ import annotations

from pathlib import Path
import json


def build_quality_report(
    price_stats: dict[str, int],
    news_stats: dict[str, int],
    classified_count: int,
) -> dict[str, object]:
    return {
        "prices": price_stats,
        "news": news_stats,
        "classified_news_rows": int(classified_count),
    }


def write_quality_report(report: dict[str, object], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
