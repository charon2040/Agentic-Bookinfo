import json
import os
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

from productpage_agent.fallback import fallback_answer


def compose_answer(query: str) -> dict[str, Any]:
    try:
        books_result = _require(_call_business_tool("list_books", {"query": query or None}), "list_books")
        books = _extract_books(books_result)
        preferred = books[0] if books else {"book_id": 0, "title": "Bookinfo Legacy Item", "author": "Istio Sample"}
        book_id = preferred.get("book_id", 0)
        details_result = _require(_call_business_tool("get_book_details", {"book_id": book_id}), "get_book_details")
        ratings_result = _require(_call_business_tool("get_book_ratings", {"book_id": book_id}), "get_book_ratings")
        reviews_result = _require(
            _call_reviews_agent(
                query,
                reviews=[
                    "Great Bookinfo review signal from seed data.",
                    "Good pacing and useful product details.",
                ],
            ),
            "reviews-agent",
        )
    except RuntimeError as error:
        fallback = fallback_answer(query)
        fallback["error"] = str(error)
        return fallback

    details = _extract_content(details_result)
    ratings = _extract_content(ratings_result)
    review_artifact = _extract_artifact(reviews_result, "review_analysis")
    review_text = _extract_a2a_text(reviews_result)

    title = _nested(details, "details", "title") or preferred.get("title") or "Bookinfo Legacy Item"
    author = _nested(details, "details", "author") or preferred.get("author") or "Istio Sample"
    average = ratings.get("average_rating", 0) if isinstance(ratings, dict) else 0
    summary = review_artifact.get("summary") if isinstance(review_artifact, dict) else review_text
    source = "mcp-business-gateway+a2a-reviews-agent"
    book = {
        "book_id": int(book_id),
        "title": title,
        "author": author,
        "rating_summary": f"{float(average):.1f}/5",
        "review_summary": summary or review_text,
        "source": _source(details, ratings),
    }
    return {
        "answer": (
            f"已通过 MCP 获取候选图书并委托 reviews-agent 分析评论："
            f"推荐 {title}（{author}），评分 {book['rating_summary']}，评论摘要：{book['review_summary']}"
        ),
        "books": [book],
        "citations": [
            {"tool": "list_books", "source": _content_source(books_result)},
            {"tool": "get_book_details", "book_id": int(book_id), "source": _content_source(details_result)},
            {"tool": "get_book_ratings", "book_id": int(book_id), "source": _content_source(ratings_result)},
            {"tool": "reviews-agent/message:send", "book_id": int(book_id), "source": "reviews-agent-a2a"},
        ],
        "fallback_used": False,
        "source": source,
        "error": None,
    }


def _call_business_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any] | None:
    endpoint = os.getenv("BUSINESS_GATEWAY_URL", "http://mcp-business-gateway:8000/mcp")
    payload = {
        "jsonrpc": "2.0",
        "id": f"productpage-{tool_name}",
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
        "name": tool_name,
        "arguments": arguments,
    }
    return _post_json(endpoint, payload)


def _call_reviews_agent(query: str, reviews: list[str]) -> dict[str, Any] | None:
    base_url = os.getenv("REVIEWS_AGENT_URL", "http://reviews-agent:8080").rstrip("/")
    endpoint = f"{base_url}/message:send"
    payload = {
        "message": {
            "role": "user",
            "parts": [{"kind": "text", "text": query or "summarize Bookinfo reviews"}],
        },
        "metadata": {
            "source": "productpage-agent",
            "reviews": reviews,
        },
    }
    return _post_json(endpoint, payload)


def _post_json(endpoint: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    request = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError):
        return None


def _require(result: dict[str, Any] | None, label: str) -> dict[str, Any]:
    if result is None:
        raise RuntimeError(f"{label} unavailable")
    if result.get("ok") is False:
        raise RuntimeError(f"{label} returned error: {result.get('error')}")
    return result


def _extract_books(result: dict[str, Any]) -> list[dict[str, Any]]:
    content = _extract_content(result)
    return [item for item in content if isinstance(item, dict)] if isinstance(content, list) else []


def _extract_content(result: dict[str, Any]) -> Any:
    if "content" in result:
        return result["content"]
    nested = result.get("result")
    if isinstance(nested, dict):
        return _extract_content(nested)
    return result


def _extract_artifact(result: dict[str, Any], name: str) -> dict[str, Any]:
    artifacts = result.get("artifacts", [])
    if not isinstance(artifacts, list):
        return {}
    for artifact in artifacts:
        if isinstance(artifact, dict) and artifact.get("name") == name and isinstance(artifact.get("content"), dict):
            return artifact["content"]
    return {}


def _extract_a2a_text(result: dict[str, Any]) -> str:
    message = result.get("message", {})
    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""
    return "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def _nested(source: Any, *keys: str) -> Any:
    current = source
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _content_source(result: dict[str, Any]) -> str:
    content = _extract_content(result)
    if isinstance(content, dict):
        return str(content.get("source", "mixed"))
    if isinstance(content, list):
        sources = {str(item.get("source")) for item in content if isinstance(item, dict) and item.get("source")}
        return sources.pop() if len(sources) == 1 else "mixed"
    return "mixed"


def _source(*contents: Any) -> str:
    sources = {str(content.get("source")) for content in contents if isinstance(content, dict) and content.get("source")}
    return sources.pop() if len(sources) == 1 else "mixed"
