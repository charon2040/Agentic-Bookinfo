def fallback_answer(query: str) -> dict:
    return {
        "answer": f"Legacy Bookinfo fallback response for: {query or 'empty query'}",
        "books": [],
        "citations": [{"tool": "legacy_productpage", "source": "legacy"}],
        "fallback_used": True,
        "source": "legacy-fallback",
        "error": "business gateway or reviews-agent unavailable",
    }
