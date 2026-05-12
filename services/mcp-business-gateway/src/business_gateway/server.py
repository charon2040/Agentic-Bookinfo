from fastapi import FastAPI

from business_gateway.mcp import handle_mcp_call, list_tool_names

app = FastAPI(title="mcp-business-gateway")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mcp-business-gateway"}


@app.get("/tools")
def tools() -> dict[str, list[str]]:
    return {"tools": list_tool_names()}


@app.post("/mcp")
def mcp_call(payload: dict) -> dict:
    return handle_mcp_call(payload)
