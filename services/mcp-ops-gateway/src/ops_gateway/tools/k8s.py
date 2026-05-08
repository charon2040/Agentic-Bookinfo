def list_pods(namespace: str = "bookinfo") -> dict[str, str]:
    return {"namespace": namespace, "status": "placeholder"}
