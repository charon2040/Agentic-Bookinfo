from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services" / "sre-agent" / "src"))

from sre_agent import agent  # noqa: E402


def test_scenario2_diagnose_response_contains_required_sections(monkeypatch):
    def fake_call_ops_tool(tool_name: str, arguments: dict):
        if tool_name == "k8s.get_pods":
            return {"ok": True, "content": {"pods": [{"name": "reviews-v1", "ready": True}]}}
        if tool_name == "k8s.get_deployments":
            return {"ok": True, "content": {"deployments": [{"name": "reviews-v1", "ready_replicas": 1}]}}
        if tool_name == "prom.query":
            return {"ok": True, "content": {"status": "success", "result": []}}
        raise AssertionError(tool_name)

    monkeypatch.setattr(agent, "call_ops_tool", fake_call_ops_tool)

    result = agent.run_sre_agent({"message": "reviews 现在怎么样？"})

    assert result["confirmation_required"] is False
    assert "结论：" in result["summary"]
    assert "证据：" in result["summary"]
    assert "建议：" in result["summary"]
    assert [item["tool"] for item in result["evidence"]] == [
        "k8s.get_pods",
        "k8s.get_deployments",
        "prom.query",
    ]


def test_scenario2_traffic_shift_returns_confirmation():
    result = agent.run_sre_agent({"message": "请把 reviews 流量切到 v2"})

    assert result["confirmation_required"] is True
    assert result["operation"] == "istio.patch_traffic_weight"
    assert "diff" in result
    assert "impact" in result
