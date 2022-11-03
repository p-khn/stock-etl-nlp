-- Top traded Malaysian stocks by total notional value
SELECT ticker, ROUND(SUM(traded_value), 2) AS total_traded_value
FROM fact_daily_prices
GROUP BY ticker
ORDER BY total_traded_value DESC;

-- Average close price by ticker
SELECT ticker, ROUND(AVG(close_price), 2) AS avg_close
FROM fact_daily_prices
GROUP BY ticker
ORDER BY avg_close DESC;

-- Negative-news counts per ticker
SELECT ticker, COUNT(*) AS negative_news_count
FROM fact_news_classification
WHERE sentiment_label = 'negative'
GROUP BY ticker
ORDER BY negative_news_count DESC;

-- Topic distribution
SELECT topic_label, COUNT(*) AS article_count
FROM fact_news_classification
GROUP BY topic_label
ORDER BY article_count DESC;
