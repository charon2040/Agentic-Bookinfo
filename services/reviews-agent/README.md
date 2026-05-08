# reviews-agent

MCP-facing agent for review summary and lightweight sentiment analysis.

```bash
pip install -e .
uvicorn reviews_agent.server:app --reload --port 8080
```

Current scaffold exposes `GET /health` and `POST /mcp`.
