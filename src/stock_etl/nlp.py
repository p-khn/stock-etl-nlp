from __future__ import annotations

import logging
from collections import Counter
from dataclasses import dataclass

import pandas as pd
from nltk import FreqDist, pos_tag
from nltk.tokenize import wordpunct_tokenize

from stock_etl.utils import unique_preserve_order

logger = logging.getLogger(__name__)

POSITIVE_WORDS = {
    "beat", "improves", "improved", "growth", "stronger", "strong", "support",
    "gain", "gains", "rise", "rises", "positive", "better", "profit",
}
NEGATIVE_WORDS = {
    "weak", "weaker", "fall", "falls", "review", "risk", "risks", "decline",
    "negative", "soft", "investigation", "loss", "regulatory",
}
TOPIC_KEYWORDS = {
    "earnings": {"earnings", "profit", "margin", "quarter", "results"},
    "regulation": {"regulator", "regulatory", "compliance", "review", "policy"},
    "commodity": {"crude", "commodity", "oil", "gas", "prices"},
    "market_move": {"shares", "stock", "market", "rally", "selloff", "fall"},
    "corporate_action": {"merger", "acquisition", "dividend", "buyback", "rights"},
}


@dataclass(slots=True)
class ClassificationResult:
    sentiment_label: str
    topic_label: str
    sentiment_score: float
    positive_hits: int
    negative_hits: int
    token_count: int
    top_nouns: list[str]
    top_verbs: list[str]


def _simple_pos_tag(tokens: list[str]) -> list[tuple[str, str]]:
    verb_keywords = {
        "improves", "improved", "beat", "beats", "reported", "rise", "rises",
        "fall", "falls", "support", "cooperating", "posted", "reacted",
    }
    tagged: list[tuple[str, str]] = []
    for token in tokens:
        if token in verb_keywords or token.endswith("ing") or token.endswith("ed"):
            tagged.append((token, "VB"))
        elif token.endswith("ly"):
            tagged.append((token, "RB"))
        else:
            tagged.append((token, "NN"))
    return tagged


def safe_pos_tag(tokens: list[str]) -> list[tuple[str, str]]:
    try:
        return pos_tag(tokens)
    except LookupError:
        logger.warning("NLTK POS tagger model not found. Falling back to heuristic tagging.")
        return _simple_pos_tag(tokens)


def tokenize_text(text: str) -> list[str]:
    return [token.lower() for token in wordpunct_tokenize(text) if token.isalpha()]


def classify_text(text: str) -> ClassificationResult:
    tokens = tokenize_text(text)
    tags = safe_pos_tag(tokens)
    token_count = len(tokens)

    positive_hits = sum(token in POSITIVE_WORDS for token in tokens)
    negative_hits = sum(token in NEGATIVE_WORDS for token in tokens)
    denominator = max(token_count, 1)
    sentiment_score = round((positive_hits - negative_hits) / denominator, 4)

    if sentiment_score > 0.02:
        sentiment_label = "positive"
    elif sentiment_score < -0.02:
        sentiment_label = "negative"
    else:
        sentiment_label = "neutral"

    topic_scores = {
        topic: sum(token in keywords for token in tokens)
        for topic, keywords in TOPIC_KEYWORDS.items()
    }
    topic_label = max(topic_scores, key=topic_scores.get)
    if topic_scores[topic_label] == 0:
        topic_label = "general"

    noun_tokens = [token for token, tag in tags if tag.startswith("NN")]
    verb_tokens = [token for token, tag in tags if tag.startswith("VB")]

    noun_freq = FreqDist(noun_tokens)
    verb_freq = FreqDist(verb_tokens)

    top_nouns = [token for token, _ in noun_freq.most_common(5)]
    top_verbs = [token for token, _ in verb_freq.most_common(5)]

    return ClassificationResult(
        sentiment_label=sentiment_label,
        topic_label=topic_label,
        sentiment_score=sentiment_score,
        positive_hits=positive_hits,
        negative_hits=negative_hits,
        token_count=token_count,
        top_nouns=unique_preserve_order(top_nouns),
        top_verbs=unique_preserve_order(top_verbs),
    )


def enrich_news(df: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    for row in df.to_dict(orient="records"):
        combined_text = f"{row['headline']} {row['content']}"
        classification = classify_text(combined_text)
        records.append(
            {
                "published_at": row["published_at"],
                "ticker": row["ticker"],
                "headline": row["headline"],
                "source": row["source"],
                "url": row["url"],
                "sentiment_label": classification.sentiment_label,
                "topic_label": classification.topic_label,
                "sentiment_score": classification.sentiment_score,
                "positive_hits": classification.positive_hits,
                "negative_hits": classification.negative_hits,
                "token_count": classification.token_count,
                "top_nouns": "|".join(classification.top_nouns),
                "top_verbs": "|".join(classification.top_verbs),
            }
        )
    return pd.DataFrame.from_records(records)
