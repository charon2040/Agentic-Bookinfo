from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def query(expr: str, time: str | None = None) -> dict[str, Any]:
    if os.getenv("AGENTIC_BOOKINFO_OPS_MOCK", "").lower() in {"1", "true", "yes"}:
        return {
            "status": "success",
            "result_type": "vector",
            "result": [{"metric": {"job": "bookinfo", "service": "reviews"}, "value": [0, "1"]}],
            "error": None,
        }

    base_url = os.getenv("PROMETHEUS_URL", "http://prometheus:9090").rstrip("/")
    params = {"query": expr}
    if time:
        params["time"] = str(time)
    request = Request(f"{base_url}/api/v1/query?{urlencode(params)}", headers={"accept": "application/json"})
    try:
        with urlopen(request, timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError) as error:
        return {"ok": False, "error": "dependency_unavailable", "detail": str(error)}

    data = payload.get("data", {}) if isinstance(payload, dict) else {}
    return {
        "status": str(payload.get("status", "error")),
        "result_type": str(data.get("resultType", "vector")),
        "result": data.get("result", []),
        "error": None if payload.get("status") == "success" else payload.get("error"),
    }
