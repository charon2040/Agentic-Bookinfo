from __future__ import annotations

import json
import os
import subprocess
from typing import Any


def get_pods(namespace: str = "bookinfo", label_selector: str | None = None) -> dict[str, Any]:
    if _mock_mode():
        return {
            "namespace": namespace,
            "pods": [
                {
                    "name": "reviews-v1-mock",
                    "phase": "Running",
                    "ready": True,
                    "restarts": 0,
                    "node": "mock-node",
                    "age_seconds": 60,
                    "labels": {"app": "reviews", "version": "v1"},
                }
            ],
            "error": None,
        }

    result = _kubectl_json(["get", "pods", "-n", namespace, *(_selector_args(label_selector)), "-o", "json"])
    if result["ok"] is False:
        return _dependency_unavailable(result["detail"])
    return {"namespace": namespace, "pods": [_pod(item) for item in result["data"].get("items", [])], "error": None}


def get_deployments(namespace: str = "bookinfo", label_selector: str | None = None) -> dict[str, Any]:
    if _mock_mode():
        return {
            "namespace": namespace,
            "deployments": [
                {
                    "name": "reviews-v1",
                    "replicas": 1,
                    "ready_replicas": 1,
                    "available_replicas": 1,
                    "updated_replicas": 1,
                    "labels": {"app": "reviews", "version": "v1"},
                }
            ],
            "error": None,
        }

    result = _kubectl_json(["get", "deployments", "-n", namespace, *(_selector_args(label_selector)), "-o", "json"])
    if result["ok"] is False:
        return _dependency_unavailable(result["detail"])
    return {
        "namespace": namespace,
        "deployments": [_deployment(item) for item in result["data"].get("items", [])],
        "error": None,
    }


def _kubectl_json(args: list[str]) -> dict[str, Any]:
    try:
        completed = subprocess.run(
            ["kubectl", *args],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        )
        return {"ok": True, "data": json.loads(completed.stdout)}
    except (FileNotFoundError, subprocess.SubprocessError, json.JSONDecodeError) as error:
        return {"ok": False, "detail": str(error)}


def _selector_args(label_selector: str | None) -> list[str]:
    return ["-l", label_selector] if label_selector else []


def _pod(item: dict[str, Any]) -> dict[str, Any]:
    statuses = item.get("status", {}).get("containerStatuses", [])
    ready = bool(statuses) and all(status.get("ready") for status in statuses)
    restarts = sum(int(status.get("restartCount", 0)) for status in statuses)
    return {
        "name": item.get("metadata", {}).get("name", ""),
        "phase": item.get("status", {}).get("phase", "Unknown"),
        "ready": ready,
        "restarts": restarts,
        "node": item.get("spec", {}).get("nodeName", ""),
        "age_seconds": 0,
        "labels": item.get("metadata", {}).get("labels", {}),
    }


def _deployment(item: dict[str, Any]) -> dict[str, Any]:
    status = item.get("status", {})
    spec = item.get("spec", {})
    return {
        "name": item.get("metadata", {}).get("name", ""),
        "replicas": int(spec.get("replicas", 0) or 0),
        "ready_replicas": int(status.get("readyReplicas", 0) or 0),
        "available_replicas": int(status.get("availableReplicas", 0) or 0),
        "updated_replicas": int(status.get("updatedReplicas", 0) or 0),
        "labels": item.get("metadata", {}).get("labels", {}),
    }


def _dependency_unavailable(detail: str) -> dict[str, Any]:
    return {"ok": False, "error": "dependency_unavailable", "detail": detail}


def _mock_mode() -> bool:
    return os.getenv("AGENTIC_BOOKINFO_OPS_MOCK", "").lower() in {"1", "true", "yes"}
