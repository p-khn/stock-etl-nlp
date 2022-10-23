from __future__ import annotations

import logging
from pathlib import Path
from glob import glob

import pandas as pd

logger = logging.getLogger(__name__)


def _read_csv_files(pattern: str) -> pd.DataFrame:
    paths = [Path(path) for path in glob(pattern)]
    if not paths:
        raise FileNotFoundError(f"No files matched pattern: {pattern}")

    logger.info("Reading %s file(s) from %s", len(paths), pattern)
    frames = [pd.read_csv(path) for path in sorted(paths)]
    return pd.concat(frames, ignore_index=True)


def load_prices(pattern: str) -> pd.DataFrame:
    return _read_csv_files(pattern)


def load_news(pattern: str) -> pd.DataFrame:
    return _read_csv_files(pattern)
