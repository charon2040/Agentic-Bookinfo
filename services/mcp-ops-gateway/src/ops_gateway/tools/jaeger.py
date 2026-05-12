from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def search_traces(service: str = "reviews", limit: int = 5) -> dict[str, Any]:
    if os.getenv("AGENTIC_BOOKINFO_OPS_MOCK", "").lower() in {"1", "true", "yes"}:
        return {"service": service, "traces": [], "error": None}

    base_url = os.getenv("JAEGER_URL", "http://jaeger-query:16686").rstrip("/")
    request = Request(
        f"{base_url}/api/traces?{urlencode({'service': service, 'limit': int(limit)})}",
        headers={"accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError) as error:
        return {"ok": False, "error": "dependency_unavailable", "detail": str(error)}
    return {"service": service, "traces": payload.get("data", []), "error": None}
