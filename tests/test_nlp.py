from stock_etl.nlp import classify_text



def test_classify_text_detects_positive_earnings_signal() -> None:
    result = classify_text("Tenaga earnings beat expectations and profit improves strongly")
    assert result.sentiment_label == "positive"
    assert result.topic_label == "earnings"
    assert result.positive_hits >= 2



def test_classify_text_detects_negative_regulation_signal() -> None:
    result = classify_text("CIMB faces regulatory review and compliance risk after weak guidance")
    assert result.sentiment_label == "negative"
    assert result.topic_label == "regulation"
    assert result.negative_hits >= 2

