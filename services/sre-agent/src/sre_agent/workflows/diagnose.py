from __future__ import annotations

from typing import Any, Callable


ToolCaller = Callable[[str, dict[str, Any]], dict[str, Any]]


def diagnose(service: str, call_tool: ToolCaller) -> dict[str, Any]:
    evidence = [
        _collect(call_tool, "k8s.get_pods", {"namespace": "bookinfo", "label_selector": f"app={service}"}),
        _collect(call_tool, "k8s.get_deployments", {"namespace": "bookinfo", "label_selector": f"app={service}"}),
        _collect(call_tool, "prom.query", {"expr": f'up{{destination_service=~"{service}.*"}}'}),
    ]
    healthy = _looks_healthy(evidence)
    conclusion = f"{service} service appears reachable" if healthy else f"{service} service needs attention"
    impact = "Business traffic can continue." if healthy else "Users may see degraded product or review content."
    advice = "Keep observing pods and request rate." if healthy else "Check pod readiness and Prometheus availability first."
    summary = "\n".join(
        [
            f"结论：{conclusion}",
            f"证据：{_evidence_sentence(evidence)}",
            f"影响：{impact}",
            f"建议：{advice}",
            "是否需要执行操作：否",
        ]
    )
    return {
        "confirmation_required": False,
        "summary": summary,
        "evidence": evidence,
        "next_actions": [] if healthy else ["inspect_unready_pods", "check_prometheus_connectivity"],
    }


def _collect(call_tool: ToolCaller, tool: str, args: dict[str, Any]) -> dict[str, Any]:
    try:
        result = call_tool(tool, args)
    except Exception as error:  # noqa: BLE001 - evidence should preserve dependency failures.
        result = {"ok": False, "error": "dependency_unavailable", "detail": str(error)}
    return {"tool": tool, "args": args, "result": result}


def _looks_healthy(evidence: list[dict[str, Any]]) -> bool:
    for item in evidence:
        result = item.get("result", {})
        content = result.get("content", result) if isinstance(result, dict) else {}
        if isinstance(content, dict) and content.get("ok") is False:
            return False
        if item.get("tool") == "k8s.get_pods" and isinstance(content, dict):
            pods = content.get("pods", [])
            if pods and not all(pod.get("ready") for pod in pods if isinstance(pod, dict)):
                return False
    return True


def _evidence_sentence(evidence: list[dict[str, Any]]) -> str:
    names = [item["tool"] for item in evidence]
    failures = [
        item["tool"]
        for item in evidence
        if isinstance(item.get("result"), dict)
        and isinstance(item["result"].get("content", item["result"]), dict)
        and item["result"].get("content", item["result"]).get("ok") is False
    ]
    if failures:
        return f"Called {', '.join(names)}; unavailable dependencies: {', '.join(failures)}."
    return f"Called {', '.join(names)} and collected runtime signals."
