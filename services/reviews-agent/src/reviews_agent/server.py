import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from reviews_agent.analyzer import analyze_sentiment, extract_topics
from reviews_agent.summarizer import summarize

app = FastAPI(title="reviews-agent")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "reviews-agent"}


@app.get("/.well-known/agent-card.json")
def agent_card() -> dict:
    return {
        "name": "reviews-agent",
        "description": "Summarizes and classifies Bookinfo review signals for other A2A agents.",
        "skills": ["review_summary", "sentiment_analysis"],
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
    text = _extract_text(payload)
    metadata = payload.get("metadata", {})
    reviews = metadata.get("reviews", [])
    if not isinstance(reviews, list):
        reviews = []

    review_texts = [str(review) for review in reviews]
    if not review_texts and text:
        review_texts = [text]

    content = {
        "summary": summarize(review_texts),
        "sentiment": analyze_sentiment(review_texts),
        "topics": extract_topics(review_texts),
        "source": "reviews-agent-a2a",
    }
    answer = (
        f"评论摘要：{content['summary']} "
        f"情感倾向：{content['sentiment']}。"
    )
    return {
        "message": {
            "role": "agent",
            "parts": [{"kind": "text", "text": answer}],
        },
        "artifacts": [{"name": "review_analysis", "content": content}],
        "metadata": {
            "session_id": metadata.get("session_id"),
            "agent": "reviews-agent",
        },
    }


@app.post("/message:stream")
def message_stream(payload: dict) -> StreamingResponse:
    result = message_send(payload)
    events = [
        {"type": "task_status", "status": "working"},
        {"type": "artifact", "name": "review_analysis", "content": result["artifacts"][0]["content"]},
        {"type": "done"},
    ]
    return StreamingResponse(_sse_events(events), media_type="text/event-stream")


@app.post("/mcp")
def mcp_call(payload: dict) -> dict:
    reviews = payload.get("arguments", {}).get("reviews", [])
    return {
        "content": {
            "summary": summarize(reviews),
            "sentiment": analyze_sentiment(reviews),
            "topics": extract_topics(reviews),
            "source": "reviews-agent-a2a",
        }
    }


def _extract_text(payload: dict) -> str:
    message = payload.get("message", {})
    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""
    return "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def _sse_events(events: list[dict]):
    for event in events:
        yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
