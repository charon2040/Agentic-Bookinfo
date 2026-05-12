# productpage-agent

MCP-facing orchestration agent for Bookinfo product-page answers. It does not
persist book data; it composes gateway calls and can fall back to legacy REST.

```bash
pip install -e .
uvicorn productpage_agent.server:app --reload --port 8080
```

Exposes `GET /health`, A2A `POST /message:send`, streaming
`POST /message:stream`, and compatibility `POST /mcp`.
