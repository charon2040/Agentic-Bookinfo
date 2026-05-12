from __future__ import annotations

from typing import Any

from ops_gateway.tools.chaos import delete_experiment, inject_stress, list_experiments
from ops_gateway.tools.istio import get_virtual_service, patch_traffic_weight
from ops_gateway.tools.jaeger import search_traces
from ops_gateway.tools.k8s import get_deployments, get_pods
from ops_gateway.tools.prom import query


TOOLS = [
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


def list_tool_names() -> list[str]:
    return TOOLS.copy()


def parse_tool_call(payload: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    params = payload.get("params")
    params = params if isinstance(params, dict) else {}
    name = params.get("name") or payload.get("name")
    arguments = params.get("arguments") if "arguments" in params else payload.get("arguments")

    if not isinstance(name, str) or not name:
        raise ValueError("missing_tool_name")
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        raise ValueError("invalid_tool_arguments")
    return name, arguments


def handle_mcp_call(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        tool_name, arguments = parse_tool_call(payload)
    except ValueError as error:
        return {
            "ok": False,
            "error": {"code": str(error), "message": "Invalid MCP tools/call payload."},
        }

    if tool_name == "k8s.get_pods":
        return {"ok": True, "tool": tool_name, "content": get_pods(**_filter(arguments, "namespace", "label_selector"))}
    if tool_name == "k8s.get_deployments":
        return {
            "ok": True,
            "tool": tool_name,
            "content": get_deployments(**_filter(arguments, "namespace", "label_selector")),
        }
    if tool_name == "prom.query":
        expr = str(arguments.get("expr") or arguments.get("query") or "up")
        return {"ok": True, "tool": tool_name, "content": query(expr, time=arguments.get("time"))}
    if tool_name == "jaeger.search_traces":
        return {"ok": True, "tool": tool_name, "content": search_traces(**_filter(arguments, "service", "limit"))}
    if tool_name == "istio.get_virtual_service":
        return {"ok": True, "tool": tool_name, "content": get_virtual_service(**_filter(arguments, "namespace", "name"))}
    if tool_name == "istio.patch_traffic_weight":
        return patch_traffic_weight(arguments)
    if tool_name == "chaos.list_experiments":
        return {"ok": True, "tool": tool_name, "content": list_experiments(**_filter(arguments, "namespace"))}
    if tool_name == "chaos.inject_stress":
        return inject_stress(arguments)
    if tool_name == "chaos.delete_experiment":
        return delete_experiment(arguments)

    return {
        "ok": False,
        "tool": tool_name,
        "error": {"code": "unknown_tool", "message": f"Unknown ops tool: {tool_name}"},
    }


def _filter(source: dict[str, Any], *keys: str) -> dict[str, Any]:
    return {key: source[key] for key in keys if key in source}
