from __future__ import annotations

from typing import Any

from business_gateway.clients.ratings_client import fetch_legacy_ratings
from business_gateway.data.seed import find_book


def get_book_ratings(book_id: int | str = 0) -> dict[str, Any]:
    legacy = fetch_legacy_ratings(book_id)
    if legacy:
        ratings = _normalize_legacy_ratings(legacy)
        return {
            "book_id": _coerce_book_id(legacy.get("id", book_id)),
            "ratings": ratings,
            "average_rating": _average(ratings),
            "source": "legacy",
            "error": None,
        }

    book = find_book(book_id)
    ratings = list(book.get("ratings", []))
    return {
        "book_id": book["book_id"],
        "ratings": ratings,
        "average_rating": _average(ratings),
        "source": book["source"],
        "error": None,
    }


def _normalize_legacy_ratings(legacy: dict[str, Any]) -> list[dict[str, Any]]:
    raw = legacy.get("ratings", {})
    if isinstance(raw, dict):
        return [{"reviewer": str(name), "stars": int(stars), "version": "legacy"} for name, stars in raw.items()]
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict)]
    return []


def _average(ratings: list[dict[str, Any]]) -> float:
    stars = [float(item["stars"]) for item in ratings if isinstance(item.get("stars"), (int, float))]
    return sum(stars) / len(stars) if stars else 0.0


def _coerce_book_id(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0
