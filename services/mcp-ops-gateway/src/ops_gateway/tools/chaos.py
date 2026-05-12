from __future__ import annotations

from typing import Any
from uuid import uuid4


def list_experiments(namespace: str = "bookinfo") -> dict[str, Any]:
    return {"namespace": namespace, "experiments": [], "error": None}


def inject_stress(args: dict[str, Any]) -> dict[str, Any]:
    namespace = str(args.get("namespace", "bookinfo"))
    name = str(args.get("name", "reviews-cpu-stress"))
    target = str(args.get("target_service", "reviews"))
    duration = int(args.get("duration_seconds", 60))
    stressors = args.get("stressors", {"cpu_workers": 1})
    return {
        "confirmation_required": True,
        "confirmation_id": str(args.get("confirmation_id") or f"ops-{uuid4()}"),
        "operation": "chaos.inject_stress",
        "args": {
            "namespace": namespace,
            "name": name,
            "target_service": target,
            "duration_seconds": duration,
            "stressors": stressors,
        },
        "diff": f"Create StressChaos {namespace}/{name} targeting app={target} for {duration}s.",
        "impact": "May degrade selected Bookinfo pods during the demo window.",
    }


def delete_experiment(args: dict[str, Any]) -> dict[str, Any]:
    namespace = str(args.get("namespace", "bookinfo"))
    name = str(args.get("name", "reviews-cpu-stress"))
    kind = str(args.get("kind", "StressChaos"))
    return {
        "confirmation_required": True,
        "confirmation_id": str(args.get("confirmation_id") or f"ops-{uuid4()}"),
        "operation": "chaos.delete_experiment",
        "args": {"namespace": namespace, "name": name, "kind": kind},
        "diff": f"Delete {kind} {namespace}/{name}.",
        "impact": "Removes an active or planned chaos experiment.",
    }
