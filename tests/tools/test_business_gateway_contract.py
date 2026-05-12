from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BUSINESS_SRC = ROOT / "services" / "mcp-business-gateway" / "src"
sys.path.insert(0, str(BUSINESS_SRC))

from business_gateway import mcp  # noqa: E402
from business_gateway.tools import books, ratings  # noqa: E402


def _call(name: str, arguments: dict | None = None) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": "contract-test",
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments or {}},
        "name": name,
        "arguments": arguments or {},
    }


def test_business_gateway_lists_expected_tools():
    assert mcp.list_tool_names() == [
        "list_books",
        "get_book_details",
        "get_book_ratings",
        "summarize_reviews",
        "productpage_compose",
    ]


def test_business_gateway_prefers_params_payload_and_lists_books():
    result = mcp.handle_mcp_call(_call("list_books"))

    assert result["ok"] is True
    assert result["tool"] == "list_books"
    assert result["content"][0]["id"] == "bookinfo-0"
    assert {"id", "title", "author", "source"}.issubset(result["content"][0])


def test_business_gateway_falls_back_to_top_level_payload():
    result = mcp.handle_mcp_call({"name": "summarize_reviews", "arguments": {"book_id": 0}})

    assert result["ok"] is True
    assert result["content"]["review_count"] >= 1
    assert result["content"]["source"] in {"legacy", "seed", "mixed"}


def test_business_gateway_compose_envelope_uses_seed_when_legacy_missing(monkeypatch):
    monkeypatch.setattr(books, "fetch_legacy_details", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(ratings, "fetch_legacy_ratings", lambda *_args, **_kwargs: None)

    result = mcp.handle_mcp_call(_call("productpage_compose", {"query": "recommend a good book"}))
    content = result["content"]

    assert result["ok"] is True
    assert content["fallback_used"] is False
    assert content["error"] is None
    assert "The Comedy of Errors" in content["answer"]
    assert content["citations"][0]["tool"] == "get_book_details"
