from __future__ import annotations

from typing import Any

from business_gateway.clients.details_client import fetch_legacy_details
from business_gateway.data.seed import BOOKS, find_book


def list_books() -> list[dict[str, str | int]]:
    return [
        {
            "id": book["id"],
            "book_id": book["book_id"],
            "title": book["title"],
            "author": book["author"],
            "source": book["source"],
        }
        for book in BOOKS
    ]


def get_book_details(book_id: int | str = 0) -> dict[str, Any]:
    legacy = fetch_legacy_details(book_id)
    if legacy:
        return {
            "book_id": _coerce_book_id(legacy.get("id", book_id)),
            "details": _normalize_legacy_details(legacy),
            "source": "legacy",
            "error": None,
        }

    book = find_book(book_id)
    return {
        "book_id": book["book_id"],
        "details": {
            "title": book["title"],
            "author": book["author"],
            "language": book.get("language", "English"),
            "pages": book.get("pages", 0),
            "publisher": book.get("publisher", "seed"),
            "isbn": book.get("isbn", ""),
        },
        "source": book["source"],
        "error": None,
    }


def _normalize_legacy_details(legacy: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": str(legacy.get("title") or legacy.get("name") or "Bookinfo Legacy Item"),
        "author": str(legacy.get("author") or "Istio Sample"),
        "language": str(legacy.get("language") or "English"),
        "pages": int(legacy.get("pages") or 0),
        "publisher": str(legacy.get("publisher") or "legacy-details"),
        "isbn": str(legacy.get("isbn") or legacy.get("ISBN-13") or legacy.get("ISBN-10") or ""),
    }


def _coerce_book_id(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0
