from __future__ import annotations

from typing import Any

from business_gateway.tools.books import get_book_details, list_books
from business_gateway.tools.ratings import get_book_ratings
from business_gateway.tools.reviews_proxy import summarize_reviews


TOOLS = [
    "list_books",
    "get_book_details",
    "get_book_ratings",
    "summarize_reviews",
    "productpage_compose",
]


def list_tool_names() -> list[str]:
    return TOOLS.copy()


def parse_tool_call(payload: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    params = payload.get("params")
    params = params if isinstance(params, dict) else {}
    name = params.get("name") or payload.get("name")
    arguments = params.get("arguments") if "arguments" in params else payload.get("arguments")

    if not isinstance(name, str) or not name:
        raise ValueError("missing_tool_name")
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        raise ValueError("invalid_tool_arguments")
    return name, arguments


def handle_mcp_call(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        tool_name, arguments = parse_tool_call(payload)
    except ValueError as error:
        return {
            "ok": False,
            "error": {"code": str(error), "message": "Invalid MCP tools/call payload."},
        }

    if tool_name == "list_books":
        return {"ok": True, "tool": tool_name, "content": list_books()}
    if tool_name == "get_book_details":
        return {"ok": True, "tool": tool_name, "content": get_book_details(arguments.get("book_id", 0))}
    if tool_name == "get_book_ratings":
        return {"ok": True, "tool": tool_name, "content": get_book_ratings(arguments.get("book_id", 0))}
    if tool_name == "summarize_reviews":
        return {
            "ok": True,
            "tool": tool_name,
            "content": summarize_reviews(
                arguments.get("book_id", 0),
                reviews=arguments.get("reviews"),
                max_length=arguments.get("max_length", 200),
            ),
        }
    if tool_name == "productpage_compose":
        return {"ok": True, "tool": tool_name, "content": _compose(arguments)}

    return {
        "ok": False,
        "tool": tool_name,
        "error": {"code": "unknown_tool", "message": f"Unknown business tool: {tool_name}"},
    }


def _compose(arguments: dict[str, Any]) -> dict[str, Any]:
    book_id = arguments.get("preferred_book_id", 0)
    books = list_books()
    details = get_book_details(book_id)
    ratings = get_book_ratings(book_id)
    reviews = summarize_reviews(book_id)

    selected = {
        "book_id": details["book_id"],
        "title": details["details"]["title"],
        "author": details["details"]["author"],
        "rating_summary": f"{ratings['average_rating']:.1f}/5 from {len(ratings['ratings'])} rating(s)",
        "review_summary": reviews["summary"],
        "source": _merge_sources(details["source"], ratings["source"], reviews["source"]),
    }
    return {
        "answer": (
            f"Recommended {selected['title']} by {selected['author']}. "
            f"Rating: {selected['rating_summary']}. Reviews: {selected['review_summary']}"
        ),
        "books": [selected],
        "available_books": books,
        "citations": [
            {"tool": "get_book_details", "book_id": details["book_id"], "source": details["source"]},
            {"tool": "get_book_ratings", "book_id": ratings["book_id"], "source": ratings["source"]},
            {"tool": "summarize_reviews", "book_id": reviews["book_id"], "source": reviews["source"]},
        ],
        "fallback_used": False,
        "source": selected["source"],
        "error": None,
    }


def _merge_sources(*sources: str) -> str:
    unique = {source for source in sources if source}
    if len(unique) == 1:
        return unique.pop()
    return "mixed"
