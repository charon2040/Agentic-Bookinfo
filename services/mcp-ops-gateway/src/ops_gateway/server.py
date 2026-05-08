from fastapi import FastAPI

app = FastAPI(title="mcp-ops-gateway")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mcp-ops-gateway"}


@app.get("/tools")
def tools() -> dict[str, list[str]]:
    return {
        "tools": [
            "k8s.get_pods",
            "k8s.get_deployments",
            "prom.query",
            "jaeger.search_traces",
            "istio.get_virtual_service",
            "istio.patch_traffic_weight",
            "chaos.list_experiments",
            "chaos.inject_stress",
            "chaos.delete_experiment",
        ]
    }


@app.post("/mcp")
def mcp_call(payload: dict) -> dict:
    tool_name = str(payload.get("name", ""))
    if tool_name.startswith(("istio.", "chaos.")):
        return {
            "confirmation_required": True,
            "tool": tool_name,
            "message": "Destructive ops tool requires confirmation before execution.",
        }
    return {"content": {"tool": tool_name, "message": "ops tool placeholder"}}
