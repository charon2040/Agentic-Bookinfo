def run_sre_agent(payload: dict) -> dict:
    message = str(payload.get("message", ""))
    destructive = any(term in message.lower() for term in ["traffic", "delete", "inject", "流量", "删除", "注入"])
    if destructive:
        return {
            "confirmation_required": True,
            "summary": "SRE write action is blocked until the harness records human approval.",
        }
    return {
        "confirmation_required": False,
        "summary": "SRE diagnosis scaffold. Real ops tools will be wired in the next milestone.",
    }
