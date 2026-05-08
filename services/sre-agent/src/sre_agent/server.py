import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from sre_agent.agent import run_sre_agent

app = FastAPI(title="sre-agent")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "sre-agent"}


@app.get("/.well-known/agent-card.json")
def agent_card() -> dict:
    return {
        "name": "sre-agent",
        "description": "Diagnoses and proposes Bookinfo operations through MCP ops gateway with harness confirmation for writes.",
        "skills": ["service_diagnosis", "traffic_governance", "chaos_drill_planning"],
        "endpoint": {
            "message_send": "/message:send",
            "message_stream": "/message:stream",
        },
        "streaming": True,
        "auth": {"type": "none"},
        "input_modes": ["text"],
        "output_modes": ["text", "artifact"],
        "write_policy": "All write or destructive operations must be confirmed by agent-harness before execution.",
    }


@app.post("/message:send")
def message_send(payload: dict) -> dict:
    metadata = payload.get("metadata", {})
    result = run_sre_agent(
        {
            "session_id": metadata.get("session_id"),
            "message": _extract_text(payload),
            "source": metadata.get("source", "a2a"),
        }
    )
    return {
        "message": {
            "role": "agent",
            "parts": [{"kind": "text", "text": result["summary"]}],
        },
        "artifacts": [{"name": "sre_result", "content": result}],
        "metadata": {
            "session_id": metadata.get("session_id"),
            "agent": "sre-agent",
            "confirmation_required": result.get("confirmation_required", False),
        },
    }


@app.post("/message:stream")
def message_stream(payload: dict) -> StreamingResponse:
    result = message_send(payload)
    events = [
        {"type": "task_status", "status": "working"},
        {"type": "artifact", "name": "sre_result", "content": result["artifacts"][0]["content"]},
        {"type": "done"},
    ]
    return StreamingResponse(_sse_events(events), media_type="text/event-stream")


@app.post("/v1/run")
def run(payload: dict) -> dict:
    return run_sre_agent(payload)


def _extract_text(payload: dict) -> str:
    message = payload.get("message", {})
    parts = message.get("parts", [])
    if not isinstance(parts, list):
        return ""
    return "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def _sse_events(events: list[dict]):
    for event in events:
        yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
