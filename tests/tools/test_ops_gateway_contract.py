from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OPS_SRC = ROOT / "services" / "mcp-ops-gateway" / "src"
sys.path.insert(0, str(OPS_SRC))

from ops_gateway import mcp  # noqa: E402


def _call(name: str, arguments: dict | None = None) -> dict:
    return {
        "jsonrpc": "2.0",
        "id": "contract-test",
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments or {}},
        "name": name,
        "arguments": arguments or {},
    }


def test_ops_gateway_lists_expected_tools():
    assert mcp.list_tool_names() == [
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


def test_ops_gateway_read_only_tools_return_success_envelopes(monkeypatch):
    monkeypatch.setenv("AGENTIC_BOOKINFO_OPS_MOCK", "1")

    pods = mcp.handle_mcp_call(_call("k8s.get_pods", {"namespace": "bookinfo"}))
    deployments = mcp.handle_mcp_call(_call("k8s.get_deployments", {"namespace": "bookinfo"}))
    prom = mcp.handle_mcp_call(_call("prom.query", {"expr": "up"}))

    assert pods["ok"] is True
    assert pods["content"]["pods"][0]["ready"] is True
    assert deployments["content"]["deployments"][0]["ready_replicas"] == 1
    assert prom["content"]["status"] == "success"


def test_ops_gateway_accepts_top_level_payload():
    result = mcp.handle_mcp_call({"name": "istio.get_virtual_service", "arguments": {"name": "reviews"}})

    assert result["ok"] is True
    assert result["content"]["name"] == "reviews"


def test_ops_gateway_destructive_tools_return_confirmation_envelope():
    result = mcp.handle_mcp_call(
        _call(
            "istio.patch_traffic_weight",
            {"namespace": "bookinfo", "name": "reviews", "route": "reviews", "weights": {"v1": 0, "v2": 100}},
        )
    )

    assert result["confirmation_required"] is True
    assert result["operation"] == "istio.patch_traffic_weight"
    assert "diff" in result
    assert "impact" in result
