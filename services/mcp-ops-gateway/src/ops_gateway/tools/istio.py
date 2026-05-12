from __future__ import annotations

from uuid import uuid4
from typing import Any


def get_virtual_service(namespace: str = "bookinfo", name: str = "reviews") -> dict[str, Any]:
    return {
        "namespace": namespace,
        "name": name,
        "routes": [
            {"destination": "reviews", "subset": "v1", "weight": 100},
            {"destination": "reviews", "subset": "v2", "weight": 0},
        ],
        "source": "planned-demo",
        "error": None,
    }


def patch_traffic_weight(args: dict[str, Any]) -> dict[str, Any]:
    namespace = str(args.get("namespace", "bookinfo"))
    name = str(args.get("name", "reviews"))
    route = str(args.get("route", "reviews"))
    weights = args.get("weights", {"v1": 0, "v2": 100})
    return {
        "confirmation_required": True,
        "confirmation_id": str(args.get("confirmation_id") or f"ops-{uuid4()}"),
        "operation": "istio.patch_traffic_weight",
        "args": {"namespace": namespace, "name": name, "route": route, "weights": weights},
        "diff": f"Patch VirtualService {namespace}/{name} route {route} weights to {weights}.",
        "impact": "May change live traffic distribution for Bookinfo reviews.",
    }
