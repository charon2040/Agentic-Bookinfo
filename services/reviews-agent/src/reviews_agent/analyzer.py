POSITIVE_TERMS = {"good", "great", "useful", "clear", "excellent", "stable", "reliable"}
NEGATIVE_TERMS = {"bad", "slow", "broken", "error", "unstable", "poor", "fail"}


def analyze_sentiment(reviews: list[str]) -> dict[str, int]:
    distribution = {"positive": 0, "neutral": 0, "negative": 0}
    for review in reviews:
        tokens = set(review.lower().replace(".", " ").replace(",", " ").split())
        if tokens & NEGATIVE_TERMS:
            distribution["negative"] += 1
        elif tokens & POSITIVE_TERMS:
            distribution["positive"] += 1
        else:
            distribution["neutral"] += 1
    return distribution


def extract_topics(reviews: list[str]) -> list[str]:
    text = " ".join(reviews).lower()
    topics: list[str] = []
    for label, terms in {
        "details": ["detail", "details", "catalog", "metadata"],
        "reviews": ["review", "reviews", "sentiment"],
        "stability": ["stable", "reliable", "fallback"],
        "performance": ["slow", "latency", "fast"],
        "demo": ["bookinfo", "demo", "service"],
    }.items():
        if any(term in text for term in terms):
            topics.append(label)
    return topics or ["general"]
