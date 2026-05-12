from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services" / "productpage-agent" / "src"))

from productpage_agent import compose  # noqa: E402


def test_scenario1_book_query_mentions_book_and_review_summary(monkeypatch):
    def fake_post_json(endpoint: str, payload: dict):
        if endpoint.endswith("/mcp"):
            tool = payload["params"]["name"]
            if tool == "list_books":
                return {
                    "ok": True,
                    "content": [
                        {
                            "id": "bookinfo-0",
                            "book_id": 0,
                            "title": "The Comedy of Errors",
                            "author": "William Shakespeare",
                            "source": "seed",
                        }
                    ],
                }
            if tool == "get_book_details":
                return {
                    "ok": True,
                    "content": {
                        "book_id": 0,
                        "details": {"title": "The Comedy of Errors", "author": "William Shakespeare"},
                        "source": "seed",
                        "error": None,
                    },
                }
            if tool == "get_book_ratings":
                return {
                    "ok": True,
                    "content": {
                        "book_id": 0,
                        "ratings": [{"stars": 5, "reviewer": "Reviewer1"}],
                        "average_rating": 5.0,
                        "source": "seed",
                        "error": None,
                    },
                }
        if endpoint.endswith("/message:send"):
            return {
                "message": {
                    "role": "agent",
                    "parts": [{"kind": "text", "text": "评论摘要：positive review signal."}],
                },
                "artifacts": [
                    {
                        "name": "review_analysis",
                        "content": {
                            "summary": "2 review(s) analyzed with positive sentiment.",
                            "sentiment": {"positive": 2, "neutral": 0, "negative": 0},
                            "topics": ["reviews"],
                            "source": "reviews-agent-a2a",
                        },
                    }
                ],
            }
        raise AssertionError(endpoint)

    monkeypatch.setattr(compose, "_post_json", fake_post_json)

    result = compose.compose_answer("推荐一本评论好的书")

    assert result["fallback_used"] is False
    assert "The Comedy of Errors" in result["answer"]
    assert "评论摘要" in result["answer"]
    assert result["source"] == "mcp-business-gateway+a2a-reviews-agent"
