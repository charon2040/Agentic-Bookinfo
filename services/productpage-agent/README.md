# productpage-agent

MCP-facing orchestration agent for Bookinfo product-page answers. It does not
persist book data; it composes gateway calls and can fall back to legacy REST.

```bash
pip install -e .
uvicorn productpage_agent.server:app --reload --port 8080
```

Current scaffold exposes `GET /health` and `POST /mcp`.
