def analyze_sentiment(reviews: list[str]) -> str:
    text = " ".join(reviews).lower()
    if "bad" in text or "slow" in text:
        return "negative"
    if "good" in text or "great" in text:
        return "positive"
    return "neutral"
