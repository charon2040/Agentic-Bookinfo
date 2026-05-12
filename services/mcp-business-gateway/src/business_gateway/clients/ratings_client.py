from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen


def ratings_endpoint(book_id: int | str = 0) -> str:
    base_url = os.getenv("LEGACY_RATINGS_URL", "http://ratings:9080")
    if base_url.endswith("/ratings") or "/ratings/" in base_url:
        return base_url
    return f"{base_url.rstrip('/')}/ratings/{book_id}"


def fetch_legacy_ratings(book_id: int | str = 0, timeout: float = 0.5) -> dict[str, Any] | None:
    request = Request(ratings_endpoint(book_id), headers={"accept": "application/json"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError):
        return None
