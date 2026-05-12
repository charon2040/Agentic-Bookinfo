from __future__ import annotations

from typing import Any

from business_gateway.data.seed import find_book

POSITIVE_TERMS = {"great", "good", "useful", "stable", "clear", "excellent"}
NEGATIVE_TERMS = {"bad", "slow", "broken", "error", "unstable", "poor"}


def summarize_reviews(
    book_id: int | str = 0,
    reviews: list[str] | None = None,
    max_length: int = 200,
) -> dict[str, Any]:
    book = find_book(book_id)
    review_texts = [str(review) for review in reviews] if reviews else [str(review) for review in book.get("reviews", [])]
    sentiment = _sentiment_distribution(review_texts)
    topics = _topics(review_texts)
    summary = _summary(review_texts, max_length)
    return {
        "book_id": book["book_id"],
        "review_count": len(review_texts),
        "sentiment_distribution": sentiment,
        "topics": topics,
        "summary": summary,
        "source": book["source"],
        "error": None,
    }


def _sentiment_distribution(reviews: list[str]) -> dict[str, int]:
    distribution = {"positive": 0, "negative": 0, "neutral": 0}
    for review in reviews:
        tokens = set(review.lower().replace(".", " ").replace(",", " ").split())
        if tokens & NEGATIVE_TERMS:
            distribution["negative"] += 1
        elif tokens & POSITIVE_TERMS:
            distribution["positive"] += 1
        else:
            distribution["neutral"] += 1
    return distribution


def _topics(reviews: list[str]) -> list[str]:
    text = " ".join(reviews).lower()
    topics: list[str] = []
    for label, terms in {
        "reviews": ["review", "reviews"],
        "details": ["detail", "details", "catalog"],
        "stability": ["stable", "reliable", "fallback"],
        "demo": ["demo", "bookinfo", "service"],
    }.items():
        if any(term in text for term in terms):
            topics.append(label)
    return topics or ["general"]


def _summary(reviews: list[str], max_length: int) -> str:
    if not reviews:
        return "No reviews supplied."
    summary = f"{len(reviews)} review(s): " + " ".join(reviews[:2])
    return summary[: max(50, int(max_length))]
