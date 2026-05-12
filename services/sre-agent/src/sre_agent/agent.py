from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

from sre_agent.workflows.diagnose import diagnose
from sre_agent.workflows.traffic_shift import traffic_shift


DESTRUCTIVE_TERMS = ("traffic", "流量", "切到", "delete", "删除", "inject", "注入", "chaos")


def run_sre_agent(payload: dict[str, Any]) -> dict[str, Any]:
    message = str(payload.get("message", ""))
    service = _detect_service(message)
    if _is_destructive(message):
        return traffic_shift(service=service, target=_detect_version(message))
    return diagnose(service=service, call_tool=call_ops_tool)


def call_ops_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    endpoint = os.getenv("OPS_GATEWAY_URL", "http://mcp-ops-gateway:8000/mcp")
    payload = {
        "jsonrpc": "2.0",
        "id": f"sre-{tool_name}",
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
        "name": tool_name,
        "arguments": arguments,
    }
    request = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError) as error:
        return {"ok": False, "error": "dependency_unavailable", "detail": str(error)}


def _is_destructive(message: str) -> bool:
    lower = message.lower()
    return any(term in lower for term in DESTRUCTIVE_TERMS)


def _detect_service(message: str) -> str:
    lower = message.lower()
    for service in ("reviews", "ratings", "details", "productpage"):
        if service in lower:
            return service
    return "reviews"


def _detect_version(message: str) -> str:
    lower = message.lower()
    for version in ("v3", "v2", "v1"):
        if version in lower:
            return version
    return "v2"
