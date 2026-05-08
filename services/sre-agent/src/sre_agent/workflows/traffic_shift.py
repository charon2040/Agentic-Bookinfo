def traffic_shift(service: str) -> dict[str, bool | str]:
    return {
        "service": service,
        "workflow": "traffic_shift",
        "confirmation_required": True,
    }
