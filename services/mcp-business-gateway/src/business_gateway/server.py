from fastapi import FastAPI

from business_gateway.tools.books import list_books

app = FastAPI(title="mcp-business-gateway")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mcp-business-gateway"}


@app.get("/tools")
def tools() -> dict[str, list[str]]:
    return {
        "tools": [
            "list_books",
            "get_book_details",
            "get_book_ratings",
            "summarize_reviews",
            "productpage_compose",
        ]
    }


@app.post("/mcp")
def mcp_call(payload: dict) -> dict:
    tool_name = payload.get("name")
    if tool_name == "list_books":
        return {"content": list_books()}
    return {
        "content": {
            "message": "business tool placeholder",
            "tool": tool_name,
            "source": "seed",
        }
    }
