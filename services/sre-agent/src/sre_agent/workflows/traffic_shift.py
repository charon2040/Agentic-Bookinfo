from __future__ import annotations

from typing import Any


def traffic_shift(service: str = "reviews", target: str = "v2") -> dict[str, Any]:
    diff = f"{service} route weights: v1=0, {target}=100"
    return {
        "confirmation_required": True,
        "operation": "istio.patch_traffic_weight",
        "args": {
            "namespace": "bookinfo",
            "name": service,
            "route": service,
            "weights": {"v1": 0, target: 100},
        },
        "diff": diff,
        "impact": "May change live traffic distribution.",
        "summary": "\n".join(
            [
                "结论：检测到流量切换意图，必须先人工确认。",
                f"证据：请求目标为 {service} -> {target}。",
                "影响：May change live traffic distribution.",
                "建议：在 UI 确认后再由 ops gateway 执行 istio.patch_traffic_weight。",
                "是否需要执行操作：是",
            ]
        ),
        "evidence": [{"tool": "intent_router", "result": {"service": service, "target": target}}],
        "next_actions": ["confirm_istio.patch_traffic_weight"],
    }
