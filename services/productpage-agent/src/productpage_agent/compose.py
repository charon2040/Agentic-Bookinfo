import json
import os
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

from productpage_agent.fallback import fallback_answer


def compose_answer(query: str) -> dict[str, str]:
    books_result = _call_business_tool("list_books", {"query": query or None})
    reviews_result = _call_reviews_agent(query)

    if books_result is None:
        return {
            "answer": fallback_answer(query),
            "source": "fallback",
            "persistence": "none",
        }

    titles = _extract_titles(books_result)
    review_text = _extract_a2a_text(reviews_result) if reviews_result else "reviews-agent A2A 暂不可用。"
    title_text = "；".join(titles) if titles else json.dumps(books_result, ensure_ascii=False)
    return {
        "answer": f"已通过 MCP 获取候选图书：{title_text}。已通过 A2A 委托 reviews-agent：{review_text}",
        "source": "mcp-business-gateway+a2a-reviews-agent",
        "persistence": "none",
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


def _call_reviews_agent(query: str) -> dict[str, Any] | None:
    base_url = os.getenv("REVIEWS_AGENT_URL", "http://reviews-agent:8080").rstrip("/")
    endpoint = f"{base_url}/message:send"
    payload = {
        "message": {
            "role": "user",
            "parts": [{"kind": "text", "text": query or "summarize Bookinfo reviews"}],
        },
        "metadata": {
            "source": "productpage-agent",
            "reviews": [
                "Great bookinfo review signal from seed data.",
                "Good pacing and useful product details.",
            ],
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


def _extract_titles(result: dict[str, Any]) -> list[str]:
    content = result.get("content", result)
    if not isinstance(content, list):
        return []
    titles: list[str] = []
    for item in content:
        if not isinstance(item, dict):
            continue
        title = item.get("title")
        author = item.get("author")
        if isinstance(title, str):
            titles.append(f"{title} ({author})" if isinstance(author, str) else title)
    return titles


def _extract_a2a_text(result: dict[str, Any]) -> str:
    message = result.get("message", {})
    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""
    return "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))
