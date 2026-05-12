# reviews-agent

MCP-facing agent for review summary and lightweight sentiment analysis.

```bash
pip install -e .
uvicorn reviews_agent.server:app --reload --port 8080
```

Exposes `GET /health`, A2A `POST /message:send`, streaming
`POST /message:stream`, and compatibility `POST /mcp`.
