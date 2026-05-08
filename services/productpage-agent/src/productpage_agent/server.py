import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from productpage_agent.compose import compose_answer

app = FastAPI(title="productpage-agent")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "productpage-agent"}


@app.get("/.well-known/agent-card.json")
def agent_card() -> dict:
    return {
        "name": "productpage-agent",
        "description": "Coordinates Bookinfo business answers through MCP business tools and A2A review analysis.",
        "skills": ["book_query", "productpage_compose", "review_aware_recommendation"],
        "endpoint": {
            "message_send": "/message:send",
            "message_stream": "/message:stream",
        },
        "streaming": True,
        "auth": {"type": "none"},
        "input_modes": ["text"],
        "output_modes": ["text", "artifact"],
    }


@app.post("/message:send")
def message_send(payload: dict) -> dict:
    query = _extract_text(payload)
    content = compose_answer(query)
    metadata = payload.get("metadata", {})
    return {
        "message": {
            "role": "agent",
            "parts": [{"kind": "text", "text": content["answer"]}],
        },
        "artifacts": [{"name": "productpage_compose", "content": content}],
        "metadata": {
            "session_id": metadata.get("session_id"),
            "agent": "productpage-agent",
            "source": content["source"],
        },
    }


@app.post("/message:stream")
def message_stream(payload: dict) -> StreamingResponse:
    result = message_send(payload)
    events = [
        {"type": "task_status", "status": "working"},
        {"type": "artifact", "name": "productpage_compose", "content": result["artifacts"][0]["content"]},
        {"type": "done"},
    ]
    return StreamingResponse(_sse_events(events), media_type="text/event-stream")


@app.post("/mcp")
def mcp_call(payload: dict) -> dict:
    query = str(payload.get("arguments", {}).get("query", ""))
    return {"content": compose_answer(query)}


def _extract_text(payload: dict) -> str:
    message = payload.get("message", {})
    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""
    return "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def _sse_events(events: list[dict]):
    for event in events:
        yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
